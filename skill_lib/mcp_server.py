# ratios: loc_comments=147:27 imports_exports=16:2 calls_definitions=75:12
"""Serve the skill library over MCP. Run skill-lib-mcp or python -m skill_lib.mcp_server."""
from __future__ import annotations

import argparse
import asyncio
import subprocess
import json
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ResourceNotFoundError, ToolError
from mcp.types import ToolAnnotations

from .mcp_assets import SkillAssets
from .mcp_catalog import CatalogError, SkillCatalog
from .mcp_data import catalog_root


def _json_text(payload: dict) -> str:
    """Encode one text block for clients that forward MCP results to a model."""
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def _catalog_call(function, *args, error=ToolError):
    """Report anticipated catalog failures using the MCP tool or resource error channel."""
    try:
        return function(*args)
    except CatalogError as exc:
        raise error(str(exc)) from exc


def create_server(root: Path, *, allowed: list[str] | None = None,
                  scorer_roots: tuple[Path, Path, Path, Path] | None = None,
                  enable_obligation_plan: bool = False, repo_audit_dir: Path | None = None,
                  rust_scorer_roots: tuple[Path, Path, Path] | None = None) -> MCPServer:
    """Load one library snapshot and expose its admitted skills and supporting text."""
    catalog = SkillCatalog(root, allowed=allowed)
    assets = SkillAssets(root, catalog)
    server = MCPServer(
        "skill-lib",
        instructions=(
            "Search list_skills to find relevant skills. Use activate_skills to obtain "
            "the instructions and dependency reasons for a task. An empty retained map "
            "requests all instructions. Supporting text is available through list_skill_files."
        ),
        subscriptions=False,
    )
    readonly = ToolAnnotations(readOnlyHint=True, idempotentHint=True, openWorldHint=False)

    @server.tool(annotations=readonly, structured_output=False)
    def list_skills(query: str = "") -> str:
        """List visible skill names, descriptions and instruction hashes. Filter by substring."""
        needle = query.strip().casefold()
        skills = [row for row in catalog.discover()
                  if needle in row["name"].casefold() or needle in row["description"].casefold()]
        return _json_text({"catalog_sha256": catalog.catalog_sha256, "skills": skills})

    @server.tool(annotations=readonly, structured_output=False)
    def read_skill(name: str) -> str:
        """Read one visible skill's exact Markdown instructions and their SHA-256 revision."""
        return _json_text(_catalog_call(catalog.read, name))

    @server.tool(annotations=readonly, structured_output=False)
    def activate_skills(roots: list[str], retained: dict[str, str] | None = None) -> str:
        """Resolve task skills, their prerequisites and co-loads. Return ordered skills and reasons.

        A client may supply retained name-to-SHA-256 pairs confirmed in the current model
        context on this call. Omit retained to receive every required instruction body.
        """
        return _json_text(_catalog_call(catalog.activate, roots, retained))

    @server.tool(annotations=readonly, structured_output=False)
    def list_skill_files(name: str) -> str:
        """List a visible skill's admitted supporting files, relative paths and resource URIs."""
        return _json_text({"files": _catalog_call(assets.list_files, name)})

    @server.tool(annotations=readonly, structured_output=False)
    def read_skill_file(name: str, path: str) -> str:
        """Read the exact supporting text at a path returned by list_skill_files."""
        return _json_text(_catalog_call(assets.read_file, name, path))

    visible = {row["name"] for row in catalog.discover()}
    if repo_audit_dir is not None and {"repo-audit-repair", "msdmd"} <= visible:
        from .repo_audit import graph_file, read_page, write_audit

        @server.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=True),
                     structured_output=False)
        async def audit_repository(url: str) -> str:
            """Clone a public Git URL and produce an offline human graph and model JSON at the observed commit."""
            try:
                return _json_text(await asyncio.to_thread(write_audit, url, repo_audit_dir))
            except (ValueError, OSError, subprocess.SubprocessError) as exc:
                raise ToolError(str(exc)) from exc

        @server.tool(annotations=readonly, structured_output=False)
        def read_audit_graph(audit_id: str, name: str, offset: int = 0, limit: int = 8192) -> str:
            """Page through human.html or model.json. Resume at next_offset until it is null."""
            try:
                return _json_text(read_page(repo_audit_dir, audit_id, name, offset, limit))
            except (ValueError, OSError) as exc:
                raise ToolError(str(exc)) from exc

        @server.resource("skill-lib://repo-audit/{audit_id}/human.html", mime_type="text/html")
        def human_audit(audit_id: str) -> str:
            """Read the complete offline graph for a human."""
            try:
                return graph_file(repo_audit_dir, audit_id, "human.html").read_text(encoding="utf-8")
            except (ValueError, OSError) as exc:
                raise ResourceNotFoundError(str(exc)) from exc

        @server.resource("skill-lib://repo-audit/{audit_id}/model.json", mime_type="application/json")
        def model_audit(audit_id: str) -> str:
            """Read the complete source graph and declaration comparison."""
            try:
                return graph_file(repo_audit_dir, audit_id, "model.json").read_text(encoding="utf-8")
            except (ValueError, OSError) as exc:
                raise ResourceNotFoundError(str(exc)) from exc

    if scorer_roots is not None and "action-calibration" in visible:
        from .qualification import qualify_scorer

        @server.tool(annotations=readonly, structured_output=False)
        def qualify_rule_scorer() -> str:
            """Evaluate the packaged scorer through its pinned native geometry runtime."""
            asset = _catalog_call(assets.read_file, "action-calibration", "scripts/identify_rules.py")
            try:
                receipt = qualify_scorer(*scorer_roots, asset["text"])
            except ValueError as exc:
                raise ToolError(str(exc)) from exc
            return _json_text(receipt)

    if scorer_roots is not None and rust_scorer_roots is not None and "action-calibration" in visible:
        from .skill_qualification import qualify_skill as run_qualification

        @server.tool(annotations=ToolAnnotations(readOnlyHint=True, idempotentHint=True, openWorldHint=True),
                     structured_output=False)
        def qualify_skill(profile: str) -> str:
            """Run a registered skill qualification; currently rule-scorer/1 only.

            Uses operator-configured producer checkouts and the installed skill,
            not caller-supplied code, commands or expected outcomes.
            """
            try:
                return _json_text(run_qualification(profile, scorer_roots, rust_scorer_roots, assets=assets))
            except (ValueError, OSError) as exc:
                raise ToolError(str(exc)) from exc

    if enable_obligation_plan and "test-build" in visible:
        from .obligation_plan import obligation_plan

        @server.tool(annotations=readonly, structured_output=False)
        def plan_obligation_tests(collection: dict, required_fields: list[str] | None = None) -> str:
            """Plan test candidates from a supplied MSDMD schema-2 JSON collection.
            Optional field selectors use FILE::BLOCK::ID::FIELD.
            """
            try:
                report = obligation_plan(collection, required_fields or [])
            except ValueError as exc:
                raise ToolError(str(exc)) from exc
            return _json_text(report)

    @server.resource("skill-lib://catalog/index", mime_type="application/json")
    def skill_index() -> str:
        """Discover visible skills and their instruction revisions."""
        return list_skills()

    @server.resource("skill-lib://catalog/skills/{name}", mime_type="text/markdown")
    def skill_instructions(name: str) -> str:
        """Read the canonical Markdown instructions of a visible skill."""
        return _catalog_call(catalog.read, name, error=ResourceNotFoundError)["instructions"]

    @server.resource("skill-lib://support/{name}/{sha256}", mime_type="text/plain")
    def skill_support(name: str, sha256: str) -> str:
        """Read a supporting text resource listed for this skill and revision."""
        return _catalog_call(assets.read_digest, name, sha256, error=ResourceNotFoundError)

    return server


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transport", choices=("stdio", "streamable-http"), default="stdio")
    parser.add_argument("--port", type=int, default=8000, help="loopback HTTP port (default 8000)")
    parser.add_argument("--catalog-root", type=Path, help="use the catalog at this local directory")
    parser.add_argument("--allow-skill", dest="allowed", action="append", metavar="NAME",
                        help="admit this skill (repeat for every member of the permitted scope)")
    parser.add_argument("--scorer-roots", type=Path, nargs=4, metavar=("STACK", "UCHC", "UCNS", "EDCM"),
                        help="enable the fixed rule-scorer replay using these four local checkouts")
    parser.add_argument("--rust-scorer-roots", type=Path, nargs=3, metavar=("STACK", "UCHC", "UCNS"),
                        help="enable registered cross-language qualification with --scorer-roots")
    parser.add_argument("--enable-obligation-plan", action="store_true",
                        help="expose the test-build planner for caller-supplied MSDMD collections")
    parser.add_argument("--repo-audit-dir", type=Path, help="enable URL audits and retain graph pairs here")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    server = create_server(args.catalog_root or catalog_root(), allowed=args.allowed,
                           scorer_roots=tuple(args.scorer_roots) if args.scorer_roots else None,
                           enable_obligation_plan=args.enable_obligation_plan, repo_audit_dir=args.repo_audit_dir,
                           rust_scorer_roots=tuple(args.rust_scorer_roots) if args.rust_scorer_roots else None)
    if args.transport == "streamable-http":
        server.run(transport="streamable-http", host="127.0.0.1", port=args.port,
                   streamable_http_path="/mcp", stateless_http=True, json_response=True)
    else:
        server.run(transport="stdio")


if __name__ == "__main__":
    main()
# ratios: loc_comments=147:27 imports_exports=16:2 calls_definitions=75:12
