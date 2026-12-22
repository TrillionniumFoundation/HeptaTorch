# Rank-N strided public AD: bounded source increment

This package applies exactly five whole native function replacements, six whole-function placements, and one Python dispatch literal to the fixed physical-metadata query6 source. It is a source increment with a deliberately incomplete numerical qualification.

## Recorded actual result

The original 32 frozen Torch cases are unchanged. On candidate v6, **10/32 cases match every observed field, all 32 lifecycle checks pass, and all 64 native/replay sessions reproduce the complete saved request and response bytes**. The qualification process exits 2 and records `DIFFERENCES_PRESERVED`. All 22 remaining differences are included verbatim. The same differences file is byte-identical to v5; only the lifecycle failures were repaired in v6.

The ten fully matching cases are tracked F32 rank5/rank64 identity, dense, transpose, offset/gapped, and overlap views. Empty-gradient version behavior, no-grad-created high-rank views, tracked F64 high-rank construction/AD, and untracked backward error semantics remain outside a passing full32 gate. No full-PyTorch compatibility or production-oracle qualification is claimed.

## Fixed predecessor and candidate

| Product | Exact SHA256 |
|---|---|
| Parent runtime, 13001343 bytes | 5fd64d922afe5b6b44b89f807c0db58775a10636cf070e5d14561385d660906f |
| Parent manifest, 9207 bytes | 0070dad703913841736e095b6b7c7143443fa8e435f41f87b6b893184861e505 |
| Candidate runtime, 13004229 bytes | e4ac96af7eebe3052b99bddb9ea3597cd41d44e23ebcae190dbc637878ca639e |
| Candidate manifest, 7793 bytes | 0ba652323f68334742da0fb7b6f6b6eb21154d18c3c45621438b9157b0981532 |
| Actual cold image, 14929920 bytes | 00b1459fb911d98827fca199d63f4ab7be906ca9e712122c15a2e9bd1de65a74 |

The machine-readable CONTRACT.json is authoritative for exact pins. The candidate retains 3941 core functions, 41 units, the original 14 capacity limits, and two unchanged support units. The recorded actual ELF census is 32766 external calls, leaving 2 under the fixed 32768 limit. The package does not inherit later Node12 or sum changes. Integrating it onto those layers requires a separate exact merge and real qualification.

## Native changes

- `backward_command`, `gradient_get_public`, `retained_enable`, and `retained_query` connect the existing fully validated strided-retain AD implementation to the ordinary public API.
- `scanad3845_previous_ranknmmad3128_audit_shape` recognizes validated rank-N strided geometry before using the existing rank-N gradient and shape checks. It keeps the complete global dtype/object audit, defined-gradient checks, reference counting, and old fallback. It does not mutate audit scratch counters or bypass lifecycle validation.
- The public gradient getter uses its established owned-reference contract. No global publisher, wrapper cache, or release policy changes.

The six placement moves are listed with complete source/target ownership and unchanged body hashes in CONTRACT.json. Full before/after function text is in functions.json. Unit import prefixes and ordered whole bodies reconstruct every source byte, including the original unused imports. Both support units are copied only when their complete original and target hashes agree.

## Apply and reverse

Use an absolute, new output directory and the fixed predecessor source tree:

```sh
python3 -I -S -B apply.py --basis /absolute/query6-source --output /absolute/rankn-public-ad-source
python3 -I -S -B apply.py --basis /absolute/rankn-public-ad-source --output /absolute/restored-query6-source --reverse
python3 -I -S -B apply.py --basis /absolute/query6-client/heptatorch --output /absolute/rankn-client/heptatorch --frontend
```

The source-only apply runs the pinned existing source checker. It does not compile native code or execute Torch. Actual package validation applies and reverses all 45 source files and all 13 frontend modules, then exercises four real rejection cases: optimized Python, an existing output path, a wrong predecessor, and a corrupted whole-function carrier. All accepted input/output bytes and nine physical file fields are rechecked at the terminal boundary.

The only frontend change routes tracked F32 high-rank as_strided to existing opcode60025. The complete one-literal inverse and 13 before/after pins are included. Values and gradients remain native HIA computations.

## Preserved evidence

The frozen32 plan, observer, common module, capture wrapper, and index are exact originals. The two independently captured Torch case-result files are byte-identical; one complete copy and both capture reports are included. They use the recorded Torch2.15.0+cpu / d0f2af8b66b20da4baa50644c0cd3f887a2eae2e environment with full installed-file guards, one thread, and the existing exclusive finite-oracle lock. The historical pip receipt was not admitted, so `production_oracle_qualified` remains false.

Compressed evidence is lossless gzip/base64, with encoded and decoded pins in EVIDENCE_INPUTS.json. Restore it into a new directory with `python3 -I -S -B restore_evidence.py --output /absolute/new-evidence`. It includes the complete actual32 rows and differences, full lifecycle/wire qualification report, source proof, actual cold report, raw retained process requests/status/log responses, and actual portable positive/rejection receipts. No new numerical result is created by restoring or applying this package.
