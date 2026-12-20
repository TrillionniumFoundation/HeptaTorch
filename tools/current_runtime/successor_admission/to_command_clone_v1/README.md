# Actual to_command routes on the clone-release candidate

This independent local source check binds the complete **36e91ef9** clone-release HIA source and traces its actual 4,599-byte `to_command` function. It proves preservation of the original dtype 0–3 dispatch domain: **192 command/dtype/token/target combinations**, identical request reads, the same terminal delegation and all six original arguments.

The complete function is reconstructed in both directions against the 3,914-byte **0613c882** predecessor. The only extension is the tracked F64 reshape branch. The exact selector is checked on all unsigned64 comparison intervals induced by opcode 113 and both dtype predicates, using 10 representatives. Both F64-only blocks are unreachable in the original dtype 0–3 domain.

The unchanged original NG module separately rechecks its own 192 routes and the historical 192-route proof. Its original source-identity rejection is retained. Eight controls cover both whole-source identities, a change outside the declared function extension, a wrong selector opcode, an incorrect boolean selector, entry into the F64 block from an old dtype, reordered terminal arguments and an extra writer before delegation.

## Actual execution

The original execution completed in **23.695 seconds**, exit 0, empty stderr and complete stdout/stderr EOF. All **80 complete inputs** were captured and read again with unchanged bytes, modes and physical identities. The complete report is 649,611 bytes, SHA256 `f51b84d62ec8a83e3f2df03624fc023b9902ab2eae4ddad36aa0b605e54061a6`.

The independent review checks the complete function inverse, all route records, selectors, controls, complete inputs and stored copies. It also records the unchanged original API and source-admission wrapper. That review executes no native program or Torch.

The immutable source subjects are:

| Subject | Complete source SHA256 |
| --- | --- |
| Actual clone-release source | `36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5` |
| Original NG source | `0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3` |
| Previous source | `8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2` |
| Historical canonical800 source | `aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c` |

## Verify and reproduce

The package includes all original source files, the locked original route evaluator and its dependencies, the complete four HIA sources, original process streams, all route records, all eight controls and the independent review.

A read-only check validates every public payload part, the complete single gzip stream, raw tar, every original member and mode, all recorded input copies and the full original result:

```sh
python3 -I -S -B verify.py
```

To restore into a new directory and rerun the unchanged source-proof controller:

```sh
python3 -I -S -B verify.py \
  --output /absolute/path/to/new-originals \
  --replay-output /absolute/path/to/new-replay
```

The replay makes only four recorded source-path substitutions in a separate input specification and verifies their complete byte inverse. It leaves the original specification and controller unchanged. The whole proof result must equal the archived result. All restored files and public package files are read again afterward. The replay uses the caller's Python interpreter; historical physical identities are observations and are not transferred to restored files.

When the exact original proof directory still exists with its recorded physical identities, `--existing ORIGINAL_DIRECTORY --replay-output NEW_DIRECTORY` verifies that complete directory and reuses it for the same replay without a second full restoration.

## Scope and source33 integration

This is a standalone local source check. It changes no existing source33 API, registry or callback.

The read-only dispatch-prefix result depends on the explicit abstract token and dtype return facts supplied to the original evaluator. Identical immediate helper bodies do not discharge the transitive lookup, memory-frame or lifetime contracts. Constructor population, same-frame temporary nodes, NONSCAN provenance, actual argument/prefix/publication/entry/core/predicate/logical composition, and resource binary/audit/owner/R4 conditions remain separate work.

The original source33 stage wrapper marks any normally returning callback as passed; it does not infer a refusal from false fields in a returned dictionary. A future integration must keep the full API refusing while any required premise remains unresolved. This local result must not replace that complete callback.

Source33, the full asstrided16/resource7 gates, original35, default-image promotion and full PyTorch replacement remain unqualified by this package. Native computation and Torch are not executed here. The clone-release native implementation and numerical tests retain their separate execution records.
