# When does the audit stop?

The [source instruction](https://github.com/The-Interdependency/skill-lib/blob/40fa4548896dcd5863a817fe7d7267d82ea71e97/repo-audit-repair/SKILL.md) says “If repository identity or governing authority cannot be resolved, stop that boundary as `hmmm`.” At that revision the compressor produced the same output when `or` was replaced with `and`. The repair retains the connective at token ordinal 3. Its spelling distinguishes the two instructions.

| Identity unresolved | Authority unresolved | Stop with OR | Stop with AND |
|---|---|---|---|
| False | False | False | False |
| False | True | True | False |
| True | False | True | False |
| True | True | True | True |

The test reads the actual skill and compresses both wordings. It maps the recovered connective to UCHC's explicit Boolean profile, evaluates all four input pairs, and replays each reading. Separately, it constructs and recovers two Rust programs with UCHC, compiles the recovered bytes with rustc and checks each output against the table. Rust executes the Boolean decisions. UCHC's Rust witness covers physical source recovery. The scope is one binary decision with the indicated interpretation of its inputs. Nested English scope remains unresolved.

## Replay from the matching skill-lib checkout

The Linux CI run uses CPython 3.12.16, rustc 1.100.1 (edition 2021), UCHC 0.2.0a11 and UCNS commit `1edfa593ae9d8c9ad394b5462638bcc717f99fbd`. The requirements file verifies both downloaded archives by SHA-256. UCNS's source archive declares its build dependencies. The tested imports only require the two listed distributions.

```sh
rustup toolchain install 1.100.1 --profile minimal
export RUSTUP_TOOLCHAIN=1.100.1
python3.12 -m venv /tmp/skill-lib-compression-proof
/tmp/skill-lib-compression-proof/bin/python -m pip install --require-hashes --no-deps -r char-compress/references/compression-proof-requirements.txt
/tmp/skill-lib-compression-proof/bin/python tests/test_compression_predicate.py -v
```

The direct command requires all four tests to run. Missing native tools, failed replay, wrong connective positions and truth-table mismatches produce a nonzero exit. Through skill-lib MCP, call `list_skill_files` with `name=char-compress` and `read_skill_file` with the returned reference or requirements path.
