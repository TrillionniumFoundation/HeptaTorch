# Original fill44 and complete physical replay on common1972

Status: **PASS_COMMON1972_ORIGINAL_FILL44_AND_COMPLETE_PHYSICAL_REPLAY**.

This result comes from a new actual native execution and full wire/Owner replay against common1972. The 48-case Torch reference was freshly collected from the fixed private installation before this gate. All 1,661,133 fresh observation bytes equal the original frozen reference bytes (SHA256 `2e318b8d6eaeb97315f0ff73f664b7d85480966cf01cd939190d426a3499299a`).

## Executed original denominators

| Original gate observation | Actual count |
| --- | ---: |
| Reference cases | 48 |
| Native cases implemented in this original gate | 44 |
| Native cases held by the original gate | 36, 37, 38, 39 |
| Fill calls | 108 |
| Full 17-field snapshots | 1,480 |
| Native sessions, including parser/control | 45 |
| Wire frames | 1,516 |
| Owner observations | 2,302 |
| Owner manifests | 404 |
| Owner blocks | 565 |
| Decimal scalar fill calls | 19 |

The retained original parser/control gate also passed all 13,206 valid integer calls, 272 invalid integer refusals, and 12 format refusals. Its late-overflow rollback, stale-handle refusal, dtype refusal, unchanged valid Owner bytes, complete refusal rollback, and complete control Owner reclamation predicates all passed.

The original matrix `main`, `original42`, all numeric checks, and all Owner/replay functions were preserved. No original Python source was edited. The complete saved wire streams and Owner blocks were replayed through those functions. No Torch module was imported by the native gate or replay.

## Explicit dependency replacement

The independent wrapper in `tests/common_runtime_regressions_v1/fill.py` replaces exactly two admissions:

1. The original build admission now invokes the pinned complete common1972 reader `tests/rankn_adview_common_v1/build_binding.py`, SHA256 `d877a17477bd8f268bfcdb31e03127f327934d6cbf537e2c11c2bce54bc336fd`.
2. The original historical reference-custody wrapper is replaced with complete fresh48 custody admission and equality of every original observation byte. The original frozen capsule input pins are still rechecked.

**The old historical custody wrapper was not executed.** No old native PASS receipt was inherited or substituted. The unchanged inner original report states that the original matrix itself did not collect a new Torch reference; the new outer report separately records the actual fresh collection and its full custody. Both reports are retained verbatim.

The new reference collected all 48 cases and 112 fills (107 successful fills and 5 refusals), under the actual private Torch 2.15.0+cpu installation. Both complete installation scans passed and agreed: 12,567 immutable wheel members and 17,472 installed files. The full reference output directory is included in this archive.

## Exact current execution

- Actual repository checkout: `9417890f015a84467737e4565abf0b009487eeeb`.
- Source SHA256: `958c40ceb7b00375969383b07f8d493b83082687b0a1926989bd3376f91f834a`.
- Native ELF SHA256: `e14f453f038d1eefac99f7f2f0ed2260a622b1ae782400106e6a5943743e5ae9`.
- Functions: 1,972.
- Fresh48 collection job: `1a274d75ab0-10ced-19652`.
- Actual original fill44 and replay job: `1a274e1985f-10ced-19780`.
- Durable outer native process: exit 0, complete stdout/stderr EOF, empty stderr, no truncation.

The exact argv, current build binding, original function identities, full source inventories, fresh custody, all actual native cases, and all physical replay results are retained in the complete reports.

## Complete evidence

`complete-record.tar.gz` contains all 1,419 original evidence files (20,529,788 uncompressed bytes), plus the complete file manifest. It includes the entire fresh48 reference directory, all original fill44 native/replay output and staged producer sources, whole wire/Owner records, and actual outer runtime SDK receipts. Each retained file's byte count and SHA256 appears in `complete-evidence-files.json`.

- Archive bytes: 3,768,104.
- Archive SHA256: `b7b2bd9814ad4e511d3abac2bd4f3e188b1dd2750cc3e7b9bdd52992f62e7fac`.
- Archive Git blob: `8e9fbbb14d6e5bbdd49caea2e0ad3773fce25f5a`.

The archive was made from stable complete file reads. Its Git blob identity was independently computed on the execution host and matched the object accepted by GitHub after transport. Separate complete outer, original, native, and reference reports are provided for review.

Reproduction:

```sh
python3.12 -I -S -B tests/common_runtime_regressions_v1/fill.py \
  --repository /path/to/HeptaTorch \
  --binary /path/to/common1972-a/native/heptatorch \
  --build-report /path/to/common1972-a/native/build.json \
  --reference /path/to/fresh-original48-reference \
  --output /path/to/new-fill44-output
```

The reference argument must be a new collection admitted by the unchanged current reference reader. The output directory must not already exist.

## Remaining scope

The original four held AD-view cases are outside this gate's 44-case denominator; their separate qualification is not silently counted here. This report does not claim full original48 native qualification or full PyTorch rewrite completion.
