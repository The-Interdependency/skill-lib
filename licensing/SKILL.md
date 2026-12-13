---
name: licensing
description: Load this when reviewing software license discovery, SPDX conflicts, compatibility, provenance, redistribution rights or relicensing authorization, including MIT versus MPL 2.0. Do not load for metadata extraction alone or CODEOWNERS routing.
---

# Licensing review

Produce a read-only decision record. Leave license files, notices, manifests,
release settings and other repositories untouched. This review cannot grant rights.

## Workflow

1. Pin the repository, revision, release artifact and proposed terms. Identify
   the actor, recipients, private use versus distribution, source versus binary,
   and whether material is copied, modified, linked or shipped separately.
2. Load [msdmd](../msdmd/SKILL.md) and reuse its schema-2 collection at that
   revision. If the collection is unavailable, record the gap and continue manual discovery.
   Keep each `license-declaration` fact's address, source path and location,
   subject scope, standing, native value and diagnostics. For `license-text`,
   a declared SPDX line and a derived exact MPL header have different standing.
   `legal_interpretation: not-performed` applies even to a recognized expression.
   Plain MIT prose may yield `hmmm`. Inspect the full text in every case.
3. Compare the shipped inventory against root and nested LICENSE, COPYING,
   NOTICE and LICENSES files, SPDX headers, REUSE rules, package manifests,
   lockfiles, SBOMs and upstream releases. Include vendored code, copied
   fragments, generated outputs and their inputs, docs, data, fonts and art.
   Report reviewed/total, exclusions and unsupported sources. Preserve competing
   declarations with their scopes. Never resolve a conflict by root-file priority.
4. Trace each component to its upstream version or digest, import and change
   history, authors, rights holders and applicable grants. Distinguish copyright,
   patent and trademark permissions. Public visibility, commit authorship,
   CODEOWNERS and admin access alone establish no relicensing authority.
5. Test compatibility in the proposed direction. For each input and output
   boundary, cite the controlling clause and how the release satisfies it.
   Preserve parentheses, require all AND terms, document the chosen OR branch
   and apply WITH only to its named license. Resolve custom LicenseRef texts.
   Missing grants or ambiguous scope block clearance. Identify any incompatible
   obligations and test separation, exclusion or permission as alternatives.
6. For relicensing or dual licensing, map every affected contribution to
   documented ownership, assignment, sufficient inbound terms or explicit
   consent covering the requested change. Read the actual CLA and employer
   terms. A DCO sign-off alone cannot authorize arbitrary new terms. Keep
   third-party obligations and previously granted rights visible. Require
   evidence for every affected right plus separate human approval of the exact
   scope and target before any implementation. Refer disputed rights to counsel.

## Terms to check

- [MIT](https://opensource.org/license/mit) permits modification, distribution
  and sublicensing. Retain copyright and permission notices in copies or
  substantial portions. Preserve the disclaimer. MIT imposes no source delivery
  condition and contains no express patent grant.
- [MPL 2.0](https://www.mozilla.org/en-US/MPL/2.0/) §§1–3 covers modified
  files and new files containing covered code. Distribution of covered source
  requires MPL terms, preserved notices and directions to the license.
  For executables, tell recipients how to obtain covered source under MPL
  promptly by reasonable means at no more than distribution cost. Different
  executable terms must preserve source rights. Separate files in a Larger
  Work can carry other terms. Check contributor patent grants and limits,
  trademark exclusions, and §3.3 and Exhibit B before relying on secondary
  licensing. MIT is outside the defined Secondary Licenses.

## Output

Lead with the proposed action and a plain-language recommendation. Give one
row per component and use, with evidence pointers, declared versus inferred
terms, holder and authority, obligations, fulfillment evidence and outcome.
Use **supported** only with evidence for every required condition, **blocked**
for a demonstrated conflict and **hmmm** for missing proof. Either of the last
two prevents clearance for the affected scope. Separate executed checks and
results from proposed checks and the human decision. Cite private agreements
by restricted reference without reproducing sensitive contents.

## Anti-patterns

Reject a single repository-wide compatibility verdict that omits mixed terms,
or a clean scanner result offered as proof of contributor consent.

## Validation

Replay these cases against the report. Fail if any expected boundary disappears.

| Request | Expected outcome |
| --- | --- |
| Extract SPDX tags only | Route to msdmd alone |
| MIT library shipped without its required notices | Block until the distribution includes them |
| Ship a modified MPL file in a binary alongside independent MIT files | Verify covered source access and notices, keep separate MIT terms |
| Replace MPL with MIT based only on admin approval | hmmm for missing authority, refuse the change |
| Root MIT and conflicting file terms of uncertain origin | Preserve both sources and hold the affected file |

## hmmm

For each unresolved question name the affected artifact, missing evidence,
who can supply it and which decision waits. State explicitly when none remain.
