# Scoped low-precision retained-view root access

This increment repairs two view-root lookups reached by ordinary high-rank Half/BFloat16 Adam state rebinding. It is based on the exact d42 source package and preserves the original shared root predicate, the third scanad caller, all gradient auditors, and every subsequent view identity and release check.

## Actual defect and source change

The recorded d42 layout case 00 successfully created its second optimizer handle. Its original frame 250 is public Adam mode 5, which binds the previously published step and moment tensors. The complete original VM reproduced the native status 9: the binding function returned success, but the following `to_view_sync_requires` called `to_view_base_node`, whose original common root predicate rejected the ordinary low-precision retained moment.

The new source changes one callee in each of `to_view_base_node` and `to_view_base_release`. Both now use `adam_rankn_lowp_view_private_base_v1`. This helper first calls the complete original predicate and returns its successful result immediately. Only an original zero result with state status still zero reaches the existing complete low-precision plain-root predicate, followed by the original generation-aware private-tensor check. The old failure result remains zero. The original shared predicate and its scanad caller are unchanged. The downstream base generation, dtype, storage, version, held-reference, root/view identity checks and the release write order are unchanged.

The package has 4,634 core functions, 45,030 blocks, 213,070 instructions, 64 source units and 113 complete members. Only unit01 and unit04 change. All other 62 units and 4,631 unmodified old function bodies are byte-identical. Unit04 and unit18 remain within their original 256-declaration limits. All original 14 limits remain exact.

## Frozen identity

| Role | Bytes | SHA256 |
|---|---:|---|
| Parent runtime | 16,105,630 | d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395 |
| New runtime | 16,107,085 | e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719 |
| New PROFILE | 38,681 | 7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8 |
| New ENTRY | 11,421 | 63cd81bd40c44fb05d85e4c8957b1ef59f4f660e3334dc606892ccf5a2006bda |
| Complete encoded source relation | 403,905 | 00e8a8464cff79596eacff762e81b3ec6e0d0684753ccc9c1fb869c192ebf2ad |
| Complete decoded source relation | 2,461,883 | e7857a0b5987e6b6e7e0239bd5361518faacac98a707963225c919c80b4ef6a4 |

`CONSTRUCT_SCOPED_VIEW_ROOT113.v1.py` accepts `--package`, `--entry`, `--patch` and `--output`. The complete source run passed the original 113-member and 64-unit checks in 8.750128 CPU seconds and 8.819770 wall seconds under the original 60 CPU / 90 wall / 2 GiB limits. Its original report, request, streams and terminal remain unchanged.

For exact portable reconstruction, use:

```sh
python3 RESTORE_SCOPED_VIEW_ROOT113.v2.py \
  --parent /absolute/path/to/exact-d42-package \
  --frozen /absolute/path/to/complete-source-carrier-v1 \
  --output /absolute/path/to/new-output
```

The seven complete carrier parts contain the complete source relation. The restorer verifies their hashes and complete zlib EOF, verifies every original package member, applies the two full-body changes and new helper, checks the complete reverse transformation, restores both whole units, the exact manifest, PROFILE and ENTRY, and runs the original 64-unit source checker. The first restorer attempt is retained: it expected per-body pin field names absent from this relation format. Version 2 binds the two complete before/after bodies explicitly; the original relation, source and execution reports are unchanged.

## Lawful diagnostic observations and retained failure

The native prefix capture replayed all 250 original requests and responses, saved the complete lawful Owner, confirmed the original native error rollback, and closed the original process. The original VM independently reproduced the first status 9.

On the new source, the same unmodified mode 5 request succeeded on that lawful Owner. The next diagnostic request was an **additional public53 inserted inside the client step**, before opcode 72 and optimizer release. That additional request failed. The diagnostic therefore remains `FAIL`; the later close and audit operations were not executed. It is not the original cohort sequence and is not a completed native application pass.

The subsequent independent pure reader compared every byte of the complete 436,880-byte Owner and all fourteen 672-byte descriptors. Exactly 19 bytes changed: the expected total/private reference increments and the optimizer binding record. Node6 was unchanged in its entirety; all shape, dtype, requires-grad, storage, version, generation and view fields remained unchanged. These observations do not widen any gradient auditor and do not establish arbitrary-Owner equivalence. The raw before/after snapshots and traces remain separately preserved; the core delivery includes the exact raw report pins and complete comparison result, while full diagnostic byte transport is an additive custody delivery.

## Qualification boundary

This delivery establishes the complete source transformation and the explicitly named finite diagnostic observations. The new native65, MACHINE64 and original public application cohorts have separate execution identities. This source delivery does not inherit those results, does not claim all high-rank cases pass, and does not grant cgroup, full SOURCE, arbitrary Owner, global first-trap or full PyTorch compatibility qualification. The original d42 layout failure, inserted-mid-step public53 failure, and first portable-restorer failure are retained without relabeling.
