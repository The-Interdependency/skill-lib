# msdmd Compliance Audit — The Interdependency

**Date:** 2026-12-24
**Supersedes:** the 2026-07-26 audit, which walked each repo with the legacy
block parser (`msdmd/parsers/universal.py`) and counted block presence. This
audit replaces that method with the **native-first schema-2 collector**
(`msdmd/collect.py`, schema `the-interdependency.msdmd-collection` 2.0.0). The
July figures are not restated here: the two methods use different file scopes
and different definitions, so their numbers are not directly comparable.
**Scope:** 30 org repositories cloned read-only at their default-branch heads on
2026-12-24 (29 measured; see "Scope & limits").
**Canonical collector:** skill-lib `main` at `0c72e3a`.

> **⚠️ `a0-betatest` is READ-ONLY.** It is mirrored from Emergent, which
> force-pushes. It is included for visibility only and must not be modified or
> propagated into.

## Method

Each repository was shallow-cloned (`--depth 1`) and left unmodified. The
collector ran from the skill-lib checkout so it loaded skill-lib's own pinned
reader runtime:

    python -m msdmd.collect --root <repo> --repo The-Interdependency/<repo> --snapshot-identity --json --strict

Runtime: Python 3.13.5, Node v24.24.0, TypeScript 5.8.3, with the pinned
packages in `msdmd/requirements.txt` (PyYAML 6.0.3, docstring-parser 0.18.0,
tree-sitter 0.25.2 and its Rust/Java/C/C++/Go grammars). Collector source
sha256 `6760908ea195cc3fe1b5e8254ef714090c7443387ee97a0eba8013a9c811683c`
(`--print-generator-identity`). The collector registers 19 native readers.

Column meanings, all taken from the collector's JSON output:

- **Discovered** — `coverage.denominator.count`: in-scope files git lists after
  the collector's configured exclusions. The collector excludes `**/.agents/**`,
  so vendored skill copies are not counted, but it does **not** exclude
  `archive/` or embedded copies of other repos.
- **Supported / partial / unsupported / invalid** — discovery status per file.
  Unsupported mostly means a file type with no native reader.
- **Excluded** — files skipped for size limits, the secret-file disclosure
  boundary, or because they are generated collection output.
- **Native facts** — `coverage.native_facts`. **Declarations** —
  `coverage.supplemental_declarations` (MSDMD blocks).
- **Files w/ block** — distinct files carrying at least one collected
  supplemental declaration.
- **Code files w/ block** — the same, restricted to
  `.py/.pyi/.ts/.tsx/.js/.jsx/.mjs/.cjs`, over all discovered files with those
  extensions.
- **Ratios files** — distinct files emitting `composition-ratio` facts through
  the `msdmd-ratios` reader, plus `misplaced_ratios_boundary` diagnostics. This
  is not the July "both ends" placement measure. a0's canonical `N:M C:D I:O`
  seal is a different form and is not counted by this reader.
- **Readers** — readers with status `applied`, out of 19 registered.
- **Exit** — collector exit status: 0 ok, 2 strict diagnostics present.

## Native-first scorecard (2026-12-24)

| Repo | Head | Discovered | Supported | Partial | Unsupported | Invalid | Excluded | Native facts | Declarations | Files w/ block | Code files w/ block | Ratios files | Readers | Exit |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **.github** | `fffd70d` | 2 | 2 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0/0 | 0 | 3/19 | 0 |
| **The-Interdependency.github.io** | `c2a6804` | 245 | 138 | 3 | 103 | 0 | 1 | 3581 | 115 | 42 | 42/56 | 0 | 11/19 | 0 |
| **VOICE** | `95b09b2` | 7 | 4 | 0 | 3 | 0 | 0 | 1 | 0 | 0 | 0/0 | 0 | 1/19 | 0 |
| **a0** | `32903f1` | 680 | 588 | 9 | 82 | 0 | 1 | 14541 | 238 | 106 | 104/432 | 0 | 14/19 | 0 |
| **a0-betatest** 🔒 | `29835bc` | 947 | 820 | 6 | 82 | 2 | 37 | 22229 | 711 | 178 | 178/651 | 116 | 14/19 | 2 |
| **a0ucns** | `09f6db4` | 2224 | 1992 | 36 | 175 | 4 | 17 | 115007 | 1366 | 405 | 405/1665 | 183 | 15/19 | 2 |
| **ai-tiw** | `96f9d2d` | 21 | 18 | 1 | 2 | 0 | 0 | 10 | 0 | 0 | 0/0 | 0 | 4/19 | 0 |
| **aimmh** | `69b0c80` | 240 | 226 | 5 | 9 | 0 | 0 | 5019 | 0 | 0 | 0/168 | 53 | 12/19 | 0 |
| **edcm** | `2a30ed9` | 207 | 205 | 0 | 2 | 0 | 0 | 2665 | 138 | 63 | 63/71 | 0 | 10/19 | 0 |
| **edcmbone** | `ef83555` | 299 | 276 | 0 | 3 | 20 | 0 | 2850 | 27 | 20 | 20/206 | 82 | 10/19 | 2 |
| **eml_ucns** | `f84b350` | 17 | 13 | 0 | 4 | 0 | 0 | 28 | 1 | 1 | 1/2 | 0 | 8/19 | 0 |
| **epac** | `7f51340` | 125 | 121 | 0 | 2 | 0 | 2 | 1693 | 142 | 23 | 22/38 | 0 | 11/19 | 0 |
| **faces** | `8eb17e6` | 185 | 166 | 8 | 10 | 1 | 0 | 3458 | 33 | 12 | 12/74 | 0 | 10/19 | 2 |
| **hovel** | `b4e6dab` | 3 | 2 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 0/0 | 0 | 1/19 | 0 |
| **hyperspace-construct** | `3c56a8c` | 60 | 16 | 3 | 40 | 0 | 1 | 599 | 12 | 4 | 4/7 | 1 | 7/19 | 0 |
| infisical | `9e57768` | hmmm | | | | | | | | | | | hmmm |
| **interdependent-lib** | `bc7bf88` | 164 | 161 | 1 | 0 | 2 | 0 | 4781 | 476 | 106 | 106/131 | 64 (+1 misplaced) | 11/19 | 2 |
| **metapat** | `548420b` | 98 | 95 | 0 | 3 | 0 | 0 | 723 | 170 | 23 | 23/26 | 0 | 11/19 | 0 |
| **observer-patch-holography** | `86efad3` | 3496 | 2723 | 4 | 749 | 3 | 17 | 36825 | 21 | 2 | 2/1475 | 7 | 11/19 | 2 |
| **odysseus-a0** | `6da7ca9` (dev) | 930 | 873 | 23 | 29 | 0 | 5 | 84501 | 689 | 229 | 229/824 | 0 | 13/19 | 0 |
| **openbao** | `25cb25a` | 5437 | 4042 | 19 | 1320 | 16 | 40 | 109504 | 5 | 2 | 2/1404 | 2 | 15/19 | 2 |
| **pcea** | `fe03380` | 20 | 19 | 1 | 0 | 0 | 0 | 252 | 14 | 6 | 6/8 | 8 | 10/19 | 0 |
| **ptcna** | `4a39655` | 68 | 68 | 0 | 0 | 0 | 0 | 1380 | 78 | 26 | 26/47 | 41 | 10/19 | 0 |
| **pubskill-lib** | `24b7172` | 81 | 73 | 2 | 5 | 0 | 1 | 965 | 4 | 2 | 2/37 | 3 | 13/19 | 0 |
| **skill-lib** | `0c72e3a` | 261 | 258 | 2 | 1 | 0 | 0 | 2806 | 84 | 27 | 23/60 | 64 | 15/19 | 0 |
| **stack** | `4818d2e` | 2392 | 1992 | 19 | 364 | 4 | 13 | 25450 | 1559 | 392 | 385/692 | 273 (+1 misplaced) | 16/19 | 1 (write failed); 2 via audit wrapper |
| **tiwcg** | `6b86bb8` | 125 | 120 | 0 | 4 | 0 | 1 | 439 | 0 | 0 | 0/11 | 9 | 11/19 | 0 |
| **uchc** | `ab5604d` | 296 | 275 | 1 | 16 | 4 | 0 | 4000 | 237 | 77 | 77/129 | 46 (+3 misplaced) | 9/19 | 2 |
| **ucns** | `39b950c` | 156 | 151 | 1 | 3 | 1 | 0 | 3469 | 410 | 81 | 80/80 | 22 (+1 misplaced) | 11/19 | 2 |
| **zfae** | `dc97038` | 23 | 21 | 1 | 0 | 0 | 1 | 225 | 5 | 2 | 2/13 | 8 | 9/19 | 0 |

🔒 read-only mirror; observed only.

## Collection points and vendored skills

"Schema-1 block-only" means the file imports `defineMsdmdCollection` and has no
`schema_version`. Drift was checked with `--check` only for collections in the
skill-lib schema-2 family, using each file's own `--repo`, `--import-path` and
identity flags. Nothing was written into any consumer repo.

| Repo | Collection file(s) | Format and drift vs current collector | Top-level vendored skills |
|---|---|---|---|
| .github | none | no collection point | no top-level `.agents/skills/` |
| The-Interdependency.github.io | `The-Interdependency.github.io_msdmd.ts` | schema-1 block-only; not compared | 1 skill; msdmd not vendored |
| VOICE | none | no collection point | no top-level `.agents/skills/` |
| a0 | `archive/a0_msdmd.ts` | schema-1, under `archive/`; not compared | no top-level `.agents/skills/` |
| a0-betatest | `archive/a0-betatest_msdmd.ts` | schema-1, under `archive/`; not compared | no top-level `.agents/skills/` |
| a0ucns | `archive/a0ucns_msdmd.ts` | schema-1, under `archive/`; not compared | no top-level `.agents/skills/` |
| ai-tiw | `ai-tiw_msdmd.ts` | schema 2.0.0; `--check` drift (exit 1); differs from regeneration only in reader `implementation_sha256` | 3 skills; msdmd vendored |
| aimmh | `aimmh_msdmd.ts` | schema 2.0.0; `--check` drift (exit 1) | 4 skills; msdmd vendored |
| edcm | `edcm_msdmd.ts` | schema 1.1.0; `--check` drift (exit 1) | 8 skills; msdmd vendored |
| edcmbone | `edcmbone_msdmd.ts` | schema-1 block-only; not compared | 5 skills; msdmd vendored |
| eml_ucns | `eml_ucns_msdmd.ts` | schema 2.0.0; `--check` drift (exit 1) | 3 skills; msdmd vendored |
| epac | none | no collection point | no top-level `.agents/skills/` |
| faces | none | no collection point | no top-level `.agents/skills/` |
| hovel | none | no collection point | no top-level `.agents/skills/` |
| hyperspace-construct | `docs/hc_msdmd.ts` | schema 2.0.0 under `docs/`; regeneration with `docs/` as root differs | no top-level `.agents/skills/` |
| infisical | none | hmmm | 2 skills; msdmd not vendored |
| interdependent-lib | `interdependent-lib_msdmd.ts` | schema 2.0.0; `--check` drift (exit 1) | 4 skills; msdmd vendored |
| metapat | `metapat_msdmd.ts` | schema-1 block-only; not compared | 12 skills; msdmd vendored |
| observer-patch-holography | `observer-patch-holography_msdmd.ts` | repo-specific `oph.msdmd.native/v1` format; not compared | 15 skills; msdmd vendored |
| odysseus-a0 | `odysseus-a0_msdmd.ts` | schema-1 block-only; not compared | no top-level `.agents/skills/` |
| openbao | none | no collection point | 9 skills; msdmd vendored |
| pcea | `pcea_msdmd.ts` | schema 2.0.0; `--check` drift (exit 1) | 4 skills; msdmd vendored |
| ptcna | `ptcna_msdmd.ts` | schema 1.0.0; `--check` drift (exit 1) | 9 skills; msdmd vendored |
| pubskill-lib | none | no collection point | 15 skills; msdmd vendored |
| skill-lib | `skill-lib_msdmd.ts` | schema 2.0.0; `--check` passes (exit 0) | no top-level `.agents/skills/` |
| stack | `libs/edcm/edcm_msdmd.ts`, `libs/metapat/metapat_msdmd.ts`, `libs/pcea/pcea_msdmd.ts`, `libs/ptcna/ptcna_msdmd.ts`, `skill-lib/skill-lib_msdmd.ts` | no root collection; 5 nested copies of other repos' collections | 1 skill; msdmd not vendored |
| tiwcg | `scared-sacred_msdmd.ts` | schema-1 block-only, named `scared-sacred_msdmd.ts`; not compared | 6 skills; msdmd vendored |
| uchc | none | no collection point | 6 skills; msdmd not vendored |
| ucns | `ucns_msdmd.ts` | schema 0.1.0; `--check` drift (exit 1) | 9 skills; msdmd vendored |
| zfae | `archive/zfae_msdmd.ts` | schema 2.0.0, under `archive/`; regeneration differs | no top-level `.agents/skills/` |

## Findings

1. **Only skill-lib's own collection is current.** `skill-lib_msdmd.ts` passes
   `--check`. Every other checked schema-2 family collection (ai-tiw, aimmh,
   edcm, eml_ucns, interdependent-lib, pcea, ptcna, ucns) reports drift.
   ai-tiw differs only in reader `implementation_sha256` values, i.e. it was
   generated by an older reader build. The others also differ in content.
2. **Some committed collections still list files that are no longer tracked.**
   Examples: aimmh's and pcea's collections reference test files that are absent
   from the current trees (aimmh head `69b0c80` is "Merge pull request #26 …
   remove-tests"; pcea head `fe03380` is "Merge pull request #47 …
   remove-tests"). ucns's collection references 57 paths that are not tracked
   now, 56 of them test-like.
3. **Collection formats are mixed.** Schema-1 block-only collections remain in
   The-Interdependency.github.io, metapat, tiwcg (`scared-sacred_msdmd.ts`),
   odysseus-a0 and edcmbone, and under `archive/` in a0, a0-betatest and a0ucns.
   edcm uses schema 1.1.0, ptcna 1.0.0 and ucns 0.1.0 inside the V2 helper.
   observer-patch-holography uses its own `oph.msdmd.native/v1` format.
   zfae's schema-2 collection sits under `archive/`.
4. **No collection point** in .github, VOICE, epac, faces, hovel, openbao,
   pubskill-lib or uchc. stack has no root collection; it carries nested copies
   of edcm, metapat, pcea, ptcna and skill-lib collections.
5. **tiwcg block fences sit inside docstrings.** 9 of tiwcg's 10 Python files
   contain a `# === MODULE_BUILD ===` fence inside a string token (module
   docstring), not as a comment. The collector reads Python blocks only from
   comment tokens, so it reports 0 supplemental declarations for tiwcg. The July
   audit counted scared-sacred at 16/16 files with blocks.
6. **aimmh still has zero supplemental declarations** (0 declarations, 0 files
   with a block, across 168 code files), as in July. It has 53 files with
   ratios facts.
7. **Strict diagnostics (exit 2)** appear in a0-betatest, a0ucns, edcmbone
   (20 `invalid_json`), interdependent-lib, faces, observer-patch-holography,
   openbao, uchc and ucns. Misplaced ratios boundaries: uchc 3,
   interdependent-lib 1, ucns 1, stack 1.
8. **stack cannot be written by the collector as shipped.** The plain CLI exits
   1 in the output step with
   `UnicodeEncodeError: 'utf-8' codec can't encode character '\ud800' in position 69380276: surrogates not allowed`
   (reproduced on stack head `4818d2e`; the saved `stack.err` from the audit
   run is empty). Source files in stack
   contain the JSON escape for a lone surrogate (for example
   `research/rust-gonol/qualify_program.py`), and the collector renders with
   `ensure_ascii=False` before UTF-8 encoding. The stack row above comes from an
   audit-only wrapper that re-renders with `ensure_ascii=True`; the parsed
   collection is the same. This is a collector defect to fix in skill-lib.
9. **Running the collector from inside a skill-lib checkout that has no
   `msdmd/node_modules` fails.** With the working directory in such a checkout,
   Python imports that checkout's `msdmd` package, the TypeScript reader is
   reported unavailable, and the run exits 3. Running from the checkout that
   has the runtime installed avoids this.

## Per-repo detail

- **.github**: block adoption (files) — none. Unsupported by extension — none. Excluded files — none. Error diagnostics — none. Warnings — 0. snapshot_complete=True.
- **The-Interdependency.github.io**: block adoption (files) — MODULE_BUILD 42, BOUNDARIES 29, CONTRACTS 12, LLMS 1. Unsupported by extension — .njk 51, .html 33, .css 11, CNAME 2, .txt 2. Excluded files — size-limit 1. Error diagnostics — none. Warnings — 7. snapshot_complete=False.
- **VOICE**: block adoption (files) — none. Unsupported by extension — .jsonl 2, .html 1. Excluded files — none. Error diagnostics — none. Warnings — 0. snapshot_complete=True.
- **a0**: block adoption (files) — MODULE_BUILD 99, CONTRACTS 32, BOUNDARIES 11, CHECKS 2. Unsupported by extension — .png 28, .html 13, .gradle 6, .txt 6, .css 3. Excluded files — generated-collection-output 1. Error diagnostics — none. Warnings — 24. snapshot_complete=True.
- **a0-betatest**: block adoption (files) — MODULE_BUILD 172, BOUNDARIES 168, CAPABILITIES 167, CONTRACTS 142. Unsupported by extension — .png 25, .html 13, .txt 12, .zip 10, .jsonl 6. Excluded files — size-limit 35, generated-collection-output 1, secret-file-disclosure-boundary 1. Error diagnostics — python_parse_error 1, native_reader_error 1. Warnings — 38. snapshot_complete=False.
- **a0ucns**: block adoption (files) — BOUNDARIES 391, CAPABILITIES 391, MODULE_BUILD 391, CONTRACTS 147. Unsupported by extension — .png 49, .html 27, .txt 20, .zip 17, .css 8. Excluded files — generated-collection-output 1, secret-file-disclosure-boundary 3, size-limit 13. Error diagnostics — python_parse_error 2, native_reader_error 1, invalid_json 1. Warnings — 470. snapshot_complete=False.
- **ai-tiw**: block adoption (files) — none. Unsupported by extension — .gitkeep 2. Excluded files — none. Error diagnostics — none. Warnings — 1. snapshot_complete=True.
- **aimmh**: block adoption (files) — none. Unsupported by extension — .gitkeep 3, .txt 2, .css 2, .gitconfig 1, .html 1. Excluded files — none. Error diagnostics — none. Warnings — 47. snapshot_complete=True.
- **edcm**: block adoption (files) — MODULE_BUILD 63, CONTRACTS 19, BOUNDARIES 1, CAPABILITIES 1, DOCS 1. Unsupported by extension — .in 1, .typed 1. Excluded files — none. Error diagnostics — none. Warnings — 7. snapshot_complete=True.
- **edcmbone**: block adoption (files) — MODULE_BUILD 20, BOUNDARIES 1, CONTRACTS 1, DEPENDENCIES 1, DOCS 1. Unsupported by extension — .zip 1, .ini 1, .txt 1. Excluded files — none. Error diagnostics — invalid_json 20. Warnings — 4. snapshot_complete=True.
- **eml_ucns**: block adoption (files) — MODULE_BUILD 1. Unsupported by extension — .txt 3, PKG-INFO 1. Excluded files — none. Error diagnostics — none. Warnings — 0. snapshot_complete=True.
- **epac**: block adoption (files) — CONTRACTS 23, MODULE_BUILD 23, BOUNDARIES 2, CAPABILITIES 2, DOCS 2, DEPENDENCIES 1, OWNERS 1. Unsupported by extension — .in 1, SHA256SUMS 1. Excluded files — size-limit 2. Error diagnostics — none. Warnings — 4. snapshot_complete=False.
- **faces**: block adoption (files) — CONTRACTS 12, MODULE_BUILD 5. Unsupported by extension — .png 3, .css 2, .txt 1, .prettierrc 1, .sql 1. Excluded files — none. Error diagnostics — invalid_json 1. Warnings — 13. snapshot_complete=True.
- **hovel**: block adoption (files) — none. Unsupported by extension — CNAME 1. Excluded files — none. Error diagnostics — none. Warnings — 0. snapshot_complete=True.
- **hyperspace-construct**: block adoption (files) — CONTRACTS 4. Unsupported by extension — .gnl 36, .gitattributes 1, .mmd 1, .html 1, .css 1. Excluded files — generated-collection-output 1. Error diagnostics — none. Warnings — 6. snapshot_complete=True.
- **interdependent-lib**: block adoption (files) — MODULE_BUILD 104, CONTRACTS 92, BOUNDARIES 13, DOCS 3. Unsupported by extension — none. Excluded files — none. Error diagnostics — msdmd_fence_interrupted 1, msdmd_fence_unmatched_close 1, misplaced_ratios_boundary 1. Warnings — 1. snapshot_complete=True.
- **metapat**: block adoption (files) — MODULE_BUILD 23, CONTRACTS 18, BOUNDARIES 11, CAPABILITIES 11, DOCS 10, DEPENDENCIES 2, OWNERS 2. Unsupported by extension — .pdf 1, .png 1, .typed 1. Excluded files — none. Error diagnostics — none. Warnings — 1. snapshot_complete=True.
- **observer-patch-holography**: block adoption (files) — CHECKS 1, CONTRACTS 1. Unsupported by extension — .lean 498, .tex 99, .pdf 71, .ots 35, .bak 12. Excluded files — size-limit 17. Error diagnostics — invalid_json 3. Warnings — 33. snapshot_complete=False.
- **odysseus-a0**: block adoption (files) — BOUNDARIES 229, CAPABILITIES 229, MODULE_BUILD 229, CONTRACTS 2. Unsupported by extension — .webm 7, .woff2 6, .html 3, .txt 3, .gif 2. Excluded files — secret-file-disclosure-boundary 1, size-limit 4. Error diagnostics — none. Warnings — 377. snapshot_complete=False.
- **openbao**: block adoption (files) — CHECKS 1, CONTRACTS 1, MODULE_BUILD 1. Unsupported by extension — .hbs 496, .txt 488, .scss 105, .hcl 103, .png 31. Excluded files — secret-file-disclosure-boundary 38, size-limit 2. Error diagnostics — native_reader_error 4, go_grammar_error 6, invalid_json 2, invalid_svg_xml 4. Warnings — 50. snapshot_complete=False.
- **pcea**: block adoption (files) — MODULE_BUILD 6, CONTRACTS 4. Unsupported by extension — none. Excluded files — none. Error diagnostics — none. Warnings — 1. snapshot_complete=True.
- **ptcna**: block adoption (files) — MODULE_BUILD 24, CONTRACTS 15, BOUNDARIES 13. Unsupported by extension — none. Excluded files — none. Error diagnostics — none. Warnings — 0. snapshot_complete=True.
- **pubskill-lib**: block adoption (files) — CONTRACTS 2, MODULE_BUILD 2. Unsupported by extension — .tmpl 2, Dockerfile 1, .in 1, .html 1. Excluded files — secret-file-disclosure-boundary 1. Error diagnostics — none. Warnings — 7. snapshot_complete=False.
- **skill-lib**: block adoption (files) — MODULE_BUILD 24, CONTRACTS 16, BOUNDARIES 2, CAPABILITIES 2, DOCS 1, LLMS 1. Unsupported by extension — .tmpl 1. Excluded files — none. Error diagnostics — none. Warnings — 6. snapshot_complete=True.
- **stack**: block adoption (files) — MODULE_BUILD 364, CONTRACTS 281, BOUNDARIES 35, DOCS 16, CAPABILITIES 14, DEPENDENCIES 4, CHECKS 3, OWNERS 2, LLMS 1. Unsupported by extension — .jsonl 232, .gz 23, .txt 17, .html 15, .log 15. Excluded files — generated-collection-output 5, size-limit 8. Error diagnostics — source_grammar_error 1, misplaced_ratios_boundary 1, invalid_json 1, invalid_svg_xml 1. Warnings — 161. snapshot_complete=False.
- **tiwcg**: block adoption (files) — none. Unsupported by extension — .kts 3, .properties 1. Excluded files — generated-collection-output 1. Error diagnostics — none. Warnings — 0. snapshot_complete=True.
- **uchc**: block adoption (files) — CONTRACTS 68, MODULE_BUILD 62. Unsupported by extension — .txt 9, .sha256 5, .in 1, NOTICE 1. Excluded files — none. Error diagnostics — invalid_json 1, misplaced_ratios_boundary 3. Warnings — 13. snapshot_complete=True.
- **ucns**: block adoption (files) — CONTRACTS 81, MODULE_BUILD 81, DOCS 3. Unsupported by extension — .in 1, .html 1, .jsonl 1. Excluded files — none. Error diagnostics — misplaced_ratios_boundary 1. Warnings — 1. snapshot_complete=True.
- **zfae**: block adoption (files) — MODULE_BUILD 2, CONTRACTS 1. Unsupported by extension — none. Excluded files — generated-collection-output 1. Error diagnostics — none. Warnings — 1. snapshot_complete=True.

## Recommendations (no changes made by this audit)

1. Regenerate stale consumer collections after the collection inputs change,
   starting with the repos whose collections list removed files (finding 2).
   Any consumer change needs Erin's decision.
2. Decide whether schema-1 block-only collections should move to schema 2.
3. Fix the lone-surrogate write failure in `msdmd/collect.py` (finding 8).
4. Decide whether docstring-embedded block fences, as in tiwcg, should count
   (finding 5).
5. aimmh blocks remain the largest unchanged gap (finding 6).

## Scope & limits (hmmm)

- infisical (fork, 13,957 tracked files, 8,054 of them `.ts`/`.tsx`): hmmm.
  `msdmd.collect` timed out on it because of its TypeScript tree size, and no
  collection output was written (`infisical.json` is empty). It was not retried.
- The private org repository is omitted from this public report.
- Not cloned: archived `a0replite`, `pcna`, `pcsa`, `pcta`, and the
  `termux-app`, `termux-packages`, `termux-tools` forks.
- `scared-sacred` from the July scope now resolves to `tiwcg`.
- Whole-tree counts include `archive/` trees and embedded copies (a0ucns,
  stack), unlike the July audit, which excluded some of them.
- Block presence is not executor validity. Declared behavior was not run.
- Schema-1 collections were not compared against regenerated output.
- No claim of theorem, proof or metric status is implied for any repo.
