# Pure + Shrink: exact five-function composition

Status: **PASS_COMPLETE_FUNCTION_COMPOSITION_SOURCE_ONLY_PARENT_PENDING**.

This package prepares five complete F32 function replacements and a callable Python composition component. It does not bind a final Gather/Concat parent, materialize a complete SOURCE tree, build an image, or transfer any historical numerical or capacity qualification.

## Exact changes

| Function | Owner | Before bytes | After bytes | Before blocks | After blocks | Before instructions | After instructions |
|---|---|---:|---:|---:|---:|---:|---:|
| capacity_f32_elu_celu_gelu_forward_r46_v1 | scan3920v1_16 | 7868 | 12138 | 14 | 19 | 45 | 64 |
| native_f32_shrink | scan3920v1_16 | 4666 | 1773 | 11 | 4 | 53 | 14 |
| native_gelu_onednn_forward | scan3920v1_16 | 2117 | 2053 | 1 | 1 | 48 | 46 |
| native_gelu_onednn_minimax_coefficient | scan3920v1_16 | 12126 | 11474 | 1 | 1 | 181 | 167 |
| native_rrelu_rng_refresh | scan3920v1_20 | 3243 | 3109 | 6 | 6 | 60 | 56 |

The combined five bodies add **527 source bytes** and remove **2 blocks, 40 instructions and 12 call instructions**. These source counts do not predict native image size. The original capsules' historical image observations are retained as source material but are neither added nor transferred.

The shared helper begins at the identical 7,868-byte before body in both capsules. Shrink extends it to 12,210 bytes by adding its guarded 67/68 layout and math paths. The original pure transform changes exactly the complete `cap_gelu_convert` block: it removes the identity `bit.or(raw, zero)` and passes `raw` directly to the unchanged continuation. That original block is still byte-identical in the Shrink extension. Applying the exact block change produces the 12,138-byte combined helper:

- Git blob identity: `0f8b97707e16efaf2c162b09e732991e1ea20190`
- SHA-256: `e2846c22caef59e19200fce046d0d1ff9dcdb0e1ead9e0711f2c025ca87b9d35`

The independent reverse composition order gives the identical whole helper. The Shrink entry and the other three pure functions are the complete original after bodies, without further edits.

## Existing proof work preserved

The hosted JavaScript review reads and checks every declared body, module, proof, scope file and selected physical carrier. It replays the original pure transformation and its complete effects for four functions (22 original blocks); the original Shrink proof for three existing private kinds at 42 block checkpoints; and both original Shrink kinds at 18 checkpoints. It then checks the complete 19-block pure effect on the extended helper and the combined Shrink proof. The latter reproduces every original proof field after replacing only the explicitly changed complete helper body in the proof record.

The proof reader retains large JSON integers as exact BigInt values and serializes them as exact integer tokens. It does not round u64 values through JavaScript Number. This is hosted SOURCE analysis; the original Python modules have not been executed here.

The same review checks all five complete function ABIs, local SSA uses, branch/return argument types, complete call signatures and effects against the two actual unit signature tables. It verifies the whole inverses of two local unit projections, keeping every other definition, import, signature and export in those selected units byte-identical. No aggregate or final manifest is constructed.

## Scope and parent boundary

The original 34 scope function bodies and the three actual dtype/rank guards are fully read and matched. Four guarded dispatcher routes and three helper-kind routes reproduce the original complete scope traces. Five whole unit carriers supply these bodies; their reverse caller sets match the historical scope records within those carriers.

This bounded check does not establish the absence of additional callers in an unbound final parent. The final parent must be the separately sealed Gather/Concat successor at `continuation/main_f32_current86_gather_concat_v1/`. Its final producer/input/READY identities remain explicitly null in this component. The complete current 64-unit caller graph and all original source gates must be checked against that final parent before materialization. Dropout/IndexedAdd and Gather/Concat are not silently treated as already checked.

The fixed capsule snapshot is main `b5cb0adeef348ecc49dff14d4d7528124be7fdc0`. The finite carriers are the independently recovered source units and the already sealed fourteen-forward Silu unit; they are not a replacement for the future Gather/Concat parent identity.

## Python interface

```python
bodies, proof = compose_functions(
    builder, old, owners,
    shrink_namespace, shrink_index, shrink_rebuild, shrink_transform, symbolic,
    pure_namespace, pure_index, pure_rebuild, pure_transform,
)
```

The caller must provide completely verified original modules and capsule roots, the complete parsed current parent, and its complete ownership map. Both original `verify_scope` functions inspect the same complete `old` pre-state. The component requires all 14 original builder limits, invokes the original transforms and exact effect proofs, checks both composition orders, and derives the complete caller-edge change from the supplied whole parent. It returns exactly five byte bodies and proof records.

The module does not call either original hardcoded 4374 `parent`, `prepare_variant`, `cold` or `main` pipeline. It writes no files and creates no processes. The future producer must first run the complete Gather/Concat parent reader, then use the unchanged original builder on both physical source trees, preserve all clients and old ABIs, and verify whole aggregate/unit/manifest inverses. The 64-object and 16 MiB limits remain unchanged.

## Replay

Load the complete immutable `replay_review.js` text, then call:

```javascript
await Function(entryRaw)()(IO, H)
```

`IO.read(pin)` must return the entire UTF-8 string named by its path/Git blob/byte-count/SHA-256 pin. `H.identity(raw)` returns those three content identities. The entry loads all needed model/program bodies from explicit immutable pins and compares the entire newly produced finding byte-for-byte with `findings.json`; it does not require prior agent-local cached model or source state.

The sealed replay is **30948 checks / 65 complete reviewer inputs / 3906320 bytes**. The entry also reads the sealed finding for its final complete comparison. No CPython, compiler, linker, native image or Torch execution is claimed.

## Publication placement

The exact placement observation is against continuation commit `ea57b395412e3368c4c775636e830fbec33a5513`, tree `46ac473802e9be4271302f0eb7bacc493206482d`. Thirteen original inputs already have the exact path/content/mode there; 34 original capsule files are absent and must be published at their declared paths, with their complete original bytes and mode 100644. A blob being retrievable does not make its repository path present. The READY lists all 34 required original payloads, all component payloads and the 13 existing inputs. Root must perform its normal fresh path lease before publication.

This package does not modify refs, workflows, existing profiles, toolchain versions, limits, or test populations. There are no added protocol, memory, high-rank, F64, pressure or native cases.
