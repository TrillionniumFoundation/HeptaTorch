# Half channels-last direct cast: source increment

This package applies one fixed source increment to an already reconstructed combined source and the published unified half clients. It changes three complete native functions and the complete `Tensor.to` method in each client. It is a source reconstruction and verification entry; it does not compile or execute the native runtime.

## Run

Use a complete checkout containing this package and the two fixed public dependencies named in `ENTRY_CONTRACT.json`. The base assembly must come from the published unified-half client materializer, with or without the subsequent BF16 no-grad fill increment.

```bash
python3 -I -S -B /absolute/checkout/tools/current_runtime/half_channels_last_direct_cast_source_r47_v1/APPLY_SOURCE.py \
  --repository /absolute/checkout \
  --base-assembly /absolute/previous-stage/candidate \
  --base-index /absolute/previous-stage/STATIC_SOURCE_INDEX.json \
  --output /absolute/fresh-format-output
```

All four arguments are required. Optimization flags are rejected. The output must not exist and must be outside the checkout, base assembly and input index. Symlink paths and changing input files are rejected. Invoke the copy of the script inside the declared checkout. The package checks its own manifest, lock and exact membership, so copying only the script is insufficient.

The accepted input index schemas are:

- `r47.combined-source-unified-half-clients.v1`
- `r47.bf16-cast-nograd-fill-source.v1`

The entry preserves either input's other source changes. It does not materialize ancestors, alter repository files, discover replacement inputs, or choose a different parent when an exact preimage fails.

## Fixed source and client changes

| Native function | Complete before | Complete after | Owner |
| --- | ---: | ---: | --- |
| `cast_public_to_copy_r48_v1` | 4,799 bytes | 9,002 bytes | `normalization_cast_forward_r46_v1` |
| `to_tensor` | 2,351 bytes | 3,184 bytes | `f32_f64_fill_joint_partition_r40_v1_extra_1` |
| `normalization_cast_layout_valid_r46_v1` | 3,665 bytes | 5,956 bytes | `normalization_cast_low_r46_v1` |

The complete fixed bodies add nine blocks and 117 instructions, with no new function. The public copy operation retains its existing allocation, copy and single ToCopy record. It admits the fixed half/BFloat16 channels-last route and includes the corresponding exact layout validator. The default modes and other dtype domain remain those of the complete specification.

Only five source members may change: the aggregate runtime, its manifest, and those three owning units. Any missing import is generated from the unchanged aggregate function's full declaration, preserving parameter, result and effect types. The original complete source gate checks the resulting signatures, module dependencies, 64-unit population and all 14 limits. The entry rejects a new dependency into `scan3920v1_19`; it does not add a call to the channels-last helper from that unit. The whole helper, scan19 unit, and original global/local word-reader bodies are checked and remain unchanged.

Both complete `_tensor.py` inputs must be the published half-client files from commit `4b793dc815462478c1f22fd5e82b61195be98d39`: matching 187,312 bytes and canonical 135,148 bytes. Each exact 5,021-byte `.to` method is replaced by the fixed 6,230-byte body. The final files are respectively 188,521 and 136,357 bytes, with hashes in `PATCH_SPEC.json`. The other 26 client files must equal the original unified public endpoint. Every input and output client is AST parsed; no client module is imported.

The 9,174-byte complex-native sibling and the complex target tuple are retained as specification evidence only. Neither is applied. A complex-enabled public-function predecessor is rejected. Qualification from other native images or earlier tests is not transferred.

## Complete checks and output

The entry first reads the exact 82 source and 28 client members identified by the supplied index. It binds the fixed 18,797-byte builder and runs its original source checks before mutation. It then checks all complete function preimages, replays each exact edit in both directions, applies the three whole bodies, inserts only missing known-ABI imports, and derives the manifest from the resulting bytes.

It checks the complete native definition and ABI sets, actual owners, exact changed-member set, every existing import, module-edge changes, and the unchanged scan19 dependency. It reverses the actual import insertions and function replacements to recover all 82 original source files. A separate whole-file proof reconstructs all 82 source and 28 client members in both directions.

The output contains:

- `candidate/source82/`, `candidate/client14/` and `candidate/canonical-client14/` with exactly 82, 14 and 14 members.
- `PRE_GATE_UNIT_METRICS.json`, including each complete unit's source bytes, signatures, blocks and instructions.
- `COMPLETE_SOURCE82_CLIENT28_FORWARD_INVERSE.json.zlib`, containing every endpoint pin, full changed source/client files, all complete function edits, import operations, dependency edges, input index and fixed specification.
- `INVERSE_IDENTITY.json`, binding both compressed and decoded bytes. The entry validates a single complete zlib stream and the exact decoded content before recording success.
- `STATIC_SOURCE_INDEX.json` using schema `r47.half-channels-last-direct-cast-source.v1`, followed by `REPORT.json` and `HANDOFF.json`.

After writing the candidate, the original builder's complete 64-unit/14-limit source gate runs again. Its definition, block, instruction and external-call counts must match the complete edit deltas. The entry fully rereads the candidate, original 110 input members, input index, fixed dependencies, package manifest, lock and all package members before it writes terminal index/report files.

A failure retains prior output and writes `FAILURE.json` with the original exception and traceback before re-raising. The script never removes evidence, relaxes limits, substitutes a parent, or treats a partial candidate as a successful terminal result.

## Dependencies and execution boundary

`COMPOSE_RESTORED_SOURCE.py` is read at its fixed 28,272-byte identity and used for source parsing/binding helpers. Loading it does not run its main composition entry or require its eight composition-stage data inputs. The unified endpoint file is read at its fixed 13,728-byte identity. The actual 18,797-byte original builder comes from the already verified source82 assembly. Exact pins are in `ENTRY_CONTRACT.json`; the complete format specification is the fixed 127,482-byte `PATCH_SPEC.json`.

`CONSTRUCTION_CHECK.json` records JavaScript byte/hash/edit checks performed while preparing this package. Those checks are not Python execution, HIA parser/compiler execution, a cold build, or native test results. The materializer itself was not executed during package preparation. A successful future invocation proves its Python AST and original source-builder checks only. Compiled image size, original case 2819, the full 3043 matrix, cold/native qualification and full SOURCE admission remain unclaimed until separately executed and recorded.

No existing Git ref, native file, source assembly, historical job or original comparator is modified by this entry.

## Reviewable source snapshots

The three exact resulting native function bodies are included under `snapshots/native/`; the two complete resulting `_tensor.py` files are under `snapshots/matching/` and `snapshots/canonical/`. Their complete identities are bound by the package manifest and `ENTRY_CONTRACT.json` and were independently compared to the fixed specification before publication. The native files are whole function fragments: the original builder requires the aggregate or owning-unit envelope supplied by `APPLY_SOURCE.py`. The entry and fixed specification are unchanged by this packaging addition. The snapshots expose the product code for review and carry no execution qualification.
