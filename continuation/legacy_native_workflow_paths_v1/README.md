# Legacy native workflow trigger closure

This candidate changes only the three `on.push.paths` lists. It keeps each original branch filter, manual dispatch, concurrency setting, complete job body, step, timeout, SOURCE/native/oracle population, Owner assertion and failure-retention path byte-for-byte.

## Current input domains

The standalone broadcast and view44 workflows use the current HeptaTorch checkout and the fixed Hepta toolchain checkout at `f33d8da316de8fdf27b504371f1a5310997ff548`.

The legacy3997-named combined workflow also uses the fixed HeptaTorch dtype checkout at `670904d2fa16aa29a18d986ae4f2b7d1a0842bf4`, plus separate current `.native-active` and `.frontend` checkouts. The fixed dtype paths and installed-package aliases are not treated as current repository-root files. The combined workflow still reads and archives current `.frontend/heptatorch`, so its `heptatorch/**` trigger is retained.

## Derived filters

| Workflow | Prior patterns | New patterns | Covered dependency paths |
| --- | ---: | ---: | ---: |
| Scalar broadcast | 10 | 62 | 519 |
| Scalar view44 | 17 | 85 | 595 |
| Combined reductions-loan/view44/public | 59 | 148 | 1020 |

The new lists use exact paths and finite component prefixes. None uses `tools/**`, `tests/**`, `compatibility/**`, `validation/**`, `continuation/**` or `reports/**`. Five existing exact historical metadata triggers remain conservatively retained; they are not described as executable reads.

Coverage includes the current frontend's 447 source files and 261 Python files, all 90 members of the five bootstrap manifests, and the 48 physical plan parts in seven SOURCE ancestor manifests (41 parts in the broadcast chain). The actual final native broadcast and view44 contracts and all fourteen local files for each were read in full. The 336 original cross-module path records are classified against all 346 matching full-source line contexts.

The remaining Python and workflow literals have explicit domains: fixed dtype checkout, fixed Hepta checkout, rebased parent-public packages, spec-relative package inputs, installed or generated files, or optional standalone entry points that the bound callers do not execute. In particular, the own-script state-copy predicate excludes the dormant signbit alternative. The layout oracle imports the expand custody helper but does not call its standalone `main` or `source_identities`.

## Reproduction

Load `review_entry.js` as a JavaScript module body and call:

```js
await runLegacyNativeWorkflowPathReview(IO, H);
```

`IO.read(pin)` must return the complete UTF-8 body identified by the fixed path, Git blob SHA, byte length and SHA256. `H.identity(raw)` must return `{blob_sha, bytes, sha256}` for the full UTF-8 bytes. The entry checks the complete review/input/finding identities, runs the full review and requires the resulting entire JSON encoding to equal the sealed finding.

The review explicitly reads and joins all four retained lineage parts, then verifies the complete 1,242,869-byte lineage identity. It does not depend on a previous agent-local aggregate cache. Parallel reads are recorded only after each batch settles and in fixed input order.

The author review passed 6188 checks with 691 complete path-version records and 641 distinct complete Git bodies (40,251,254 bytes). The complete source corpus contains multiple immutable historical versions of some paths; this is not a claim that those versions coexist in one checkout. HIA/data leaves covered by an unchanged complete manifest are not misreported as hosted whole-body reads.

## Publication boundary

The root publisher must compare all three current workflow blobs with the recorded before pins and preserve their real Git modes. This agent has not written a ref or performed a current-branch tree lease. The workflow's own source path remains a trigger, so publishing the workflow changes may schedule their ordinary runs once. Existing runs are neither cancelled nor modified.

This is static source and trigger derivation only. No CPython, HIA, native numerical qualification, Actions log or artifact retrieval, or qualification transfer is claimed. No independent peer review is claimed for this final closure.
