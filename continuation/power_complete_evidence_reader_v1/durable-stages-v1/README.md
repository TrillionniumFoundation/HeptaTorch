# Durable finite stages for the fixed original Power evidence

This is a new reader implementation for the same already recovered original evidence. It does not invoke the closed C55 entry or the old c9f reader factory. C55 remains **CLOSED_RESULT_LOST_RUNTIME_REPLACED, one invocation**. Authoring and the independent review are static; no new actual stage has been executed.

The implementation keeps the original37 recipes,111 public calls,222 before/actual files, all original Owner bytes/gzip checks, exact I64 comparisons, process/transport gates and the external-admission pending boundary. The original four helpers are unchanged. The complete-source derivation carries19 complete original code regions and all272 occurrences of original predicate/core-call text (271 distinct texts), with no lost multiplicity. Text carry is a source-review aid, not an actual execution claim.

## One-stage API

After root has reviewed and approved this new implementation, load the fixed `read_next.js` whole source and verify its three identities. Invoke exactly one stage in one exec:

```js
const receipt = await Function("return (" + entryRaw + "\n)")()(
  tools, H, previousCheckpointPin, notify
);
text(receipt);
```

- For the first stage only, `previousCheckpointPin = null`.
- For a later stage, pass the complete `checkpoint` pin from the previous successful receipt, including its exact path and three identities.
- The fourth argument must be a synchronous small-pin notification callback, normally the hosted `notify`. It must not retain original bodies.
- Only `H` is reused from the verified bootstrap. **Do not pass the old R163 IO.** The entry constructs its own direct, zero-cache Git IO.
- There is no batch loop, automatic next-stage invocation, automatic retry, original program execution, Actions call, or log/artifact GET.
- Keep the prior successful checkpoint durable before running another exec. A failure or lost result is a stop for root investigation; it is not permission to replay a CLOSED stage.

The entry also protects against the existing core helper's leading newline by loading expression factories through `return ( ... \n )`. It never calls the old coordinator.

## Durable ordering and publication

Each execution reads the fixed authority/manifest metadata and the prior checkpoint chain. It derives the only permitted next phase. Before reading that phase's original numerical bodies it creates and whole-reads a small `intent.json`, then emits `POWER_STAGE_INTENT_SEALED`.

After the phase's predicates pass, it:

1. Serializes only the phase's derived result metadata with the original lossless integer encoder.
2. Publishes complete UTF8 parts of at most400000 bytes; UTF8 code-point boundaries are preserved.
3. Whole-reads each immutable part, then recombines and whole-verifies the complete derived result from those remote parts.
4. Creates and whole-reads the small checkpoint, binding the previous checkpoint, exact program/input/helpers, original packet and full original manifest.
5. Emits `POWER_STAGE_CHECKPOINT_SEALED` and returns only a small receipt with pins.

No next phase executes within that call. The root remains the only tree/commit/ref writer.

For each successful stage, collect these actual physical payloads:

- The intent pin from the event, receipt/checkpoint's `intent`.
- Every `checkpoint.result.parts[].pin`.
- The checkpoint pin itself.

The returned receipt also contains `result`, so its part pins can be collected without reading original evidence again. If a return is lost after the checkpoint event, the exact emitted checkpoint pin is enough to recover that small metadata and its complete result-parts list. Root should add these physical paths/pins to its durable tree, rejecting path/SHA conflicts, before the next stage. A logical result identity is not a claim that its unpartitioned logical file is a separate Git blob. Publish only the actual physical part pins plus intent/checkpoint.

Failure records use `POWER_STAGE_FAILURE_SEALED`, are complete:false, and do not authorize a next stage. No partial result is promoted to the original complete-evidence status.

## Finite phase order

| Phase | Complete original checks |
| --- | --- |
| profile | Fixed packet/receipt/programs/FI/recipes/manifest/roles/three output rosters, reference import-origin domain, native/report/source identities, and the entire PROFILE report predicates |
| case0 through case36 | One entire original reference row and its three before+actual pairs, then the same case's three native records and complete Owner Tensor/Storage/Version/witness/release checks |
| owner-audit, if needed | At most8 previously unaudited original carriers, each full compressed+independently published raw identity, exact gzip decoding and full Memory construction |
| owners | Original final released-table values, original final flags, and complete original Owner coverage |
| transport | All original transport files and the unchanged complete frame/stream replay calculation; full equality to the stored native transport result |
| functional | Complete historical functional/oracle/profile/context bindings, original installation/readback/origin reports and both exact stopped child receipts/streams/argv |
| external | Original external binary/import/client/toolchain/tree descriptors; unavailable original entities remain pending, with no qualification upgrade |
| members, as needed | Every remaining original logical member, at most16 files or8MiB per batch; an individual original up to the unchanged32MiB bound is handled alone |
| api | All four retained original API metadata bodies and their full identities |
| final | Ordered37/111/222 case/form sets, all Owner/member/API source sets, all prior stage results, logical byte totals and original full transport converge before complete status |

The original reference loop used to finish all37 reference cases before the native loop. The new reader pairs the original reference and native blocks at the same fixed ordinal. Every source is immutable and whole-identity bound; no original experiment is executed. The new per-case starting record index is exactly3*ordinal, and final convergence still requires111 native records. Earlier successful case checkpoints cannot make a later missing or failed case pass.

The Owner cache remains local and at most2 entries. A case never constructs a Memory or witness from an earlier checkpoint/hash. It must decode and compare the full original raw bytes for each snapshot it uses. Previous checkpoints only carry the same complete-audit identity ledger that the original coordinator kept across its loops.

The final stage whole-reads every persisted result, including the small member/Owner audit results. It checks exact stage order, exact member names and identities, all37 IDs/forms,222 distinct before/actual paths, all Owner paths and all manifest member paths. The combined derived result byte declarations must fit16MiB before each final metadata read; this is a new recovery-bookkeeping bound, not a changed original evidence/execution limit.

## Exact integers, original and derived identities

All original JSON is parsed with the unchanged Exact codec. Every original integer remains a lexical BigInt value. Every `.json` member still receives complete Exact parsing even if it is only encountered in the exhaustive file audit. Logical counts and total bytes are computed by original logical path, not by deduplicated Git blobs.

The original decoder still verifies every physical part, encoded whole and original whole identity. Owner raw remains separately verified and compared byte-for-byte against the unchanged level1/mtime0/CRC/ISIZE/EOF gzip decoder.

New checkpoints/results are explicitly **derived metadata**, with their own identities. They never masquerade as the bytes or identity of an original file. The original packet, manifest, source report pins and Owner identities remain distinct.

## Memory and resource boundary

The new actual IO has **zero raw-cache bytes and zero cache entries**, no `load/store` calls, and no `R4Fix:Body` retention. The local logical JSON cache is removed; `json()` releases its raw reference once the unchanged parser returns the complete value. The current stage's parsed objects and Memory values remain local and are released when the call finishes; the finalizer clears the local maps even on failure.

Only metadata was read during authoring. Its fixed manifest declares641 restored original members and222 unique Owner raws, each436880 bytes. The four primary reports total3742594 lexical bytes. The largest selected original is15198398 bytes; PROFILE is13751363 bytes and the portable initial readback is10670181 bytes. These figures are sizes of declared originals, not a measurement of parsed heap memory.

Other explicit bookkeeping bounds are128 checkpoints,8MiB of complete checkpoint JSON,400000 bytes per checkpoint/physical result part and16MiB for each derived result and their combined final loading. Unmatched Owner batches are at most8.

The unchanged decoder still has transient arrays, strings, hash work and whole raw buffers; Exact also creates a complete parsed object and transient integer-lexeme metadata. Engine object overhead, garbage-collection timing and tool-layer buffering have not been measured. The separate memory contract describes these data-domain bounds and exclusions. It does **not** claim an RSS upper limit or prove that the platform replacement was caused by memory pressure.

## Scope and current state

The fixed evidence belongs to Power run51796478080/job160129559641, head925abe07557abfe4e9829b0860a51eafcccce428, artifact17857324446. It remains the4230-function/53-unit profile with runtime86c827b0aca6be4d5d16339d5561e58e693a7b3c and source31a authority.

The reader does not rerun any numerical, protocol, memory, SOURCE, Torch or HIA workload. It does not fetch old logs or an artifact. It only reads already recovered immutable Git originals and writes new immutable verification metadata.

The final original result keeps native_numeric_qualification:false, full_PyTorch_qualification:false, CPU_source_installation_qualification:false and qualification_transferred_to_4397:false. Complete byte/case/Owner verification cannot replace missing original external physical admission entities or transfer an earlier qualification.

**Actual new stage invocations at publication:0.** Root review and a separately authorized first new stage remain required.
