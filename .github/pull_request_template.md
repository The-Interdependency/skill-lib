## Summary

<!-- What changed and why. -->

## Checklist

- [ ] If this PR changes collection inputs (tracked files, skills, indexes or metadata), `skill-lib_msdmd.ts` was regenerated and checked:

  ```bash
  python -m msdmd.collect --root . --repo The-Interdependency/skill-lib --snapshot-identity --import-path ./msdmd/collection --out skill-lib_msdmd.ts --strict
  python -m msdmd.collect --root . --repo The-Interdependency/skill-lib --snapshot-identity --import-path ./msdmd/collection --out skill-lib_msdmd.ts --strict --check
  ```

- [ ] If a skill was added, renamed or removed, `skills.json`, `README.md`, `ORG_DISTRIBUTION.md`, `AGENTS.md`, `CLAUDE.md`, the Codex adapters and `llms.txt` were kept in sync.
- [ ] Unknowns are written `hmmm`, not guessed.
