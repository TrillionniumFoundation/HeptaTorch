# Dropout and IndexedAdd CFG projection after the fixed Pool parent

This package derives a SOURCE-only successor from the complete MODE → POST → Pool rank-four parent. It changes exactly two complete HIA functions: `indexed_add` in unit15 and `view_previous_native_dropout` in unit27. All 4,394 other runtime functions, all original headers and typed ABIs, all function owners, 62 other units, and the 14 current public client files remain byte-identical. The complete unit19, including `indexed_add_command`, the Conv parameter projection, and Pool, is unchanged.

## Fixed endpoints

| Property | Pool parent | This successor |
| --- | ---: | ---: |
| Runtime functions | 4,396 | 4,396 |
| Blocks | 44,792 | 44,776 |
| Instructions | 208,963 | 208,948 |
| Units | 64 | 64 |
| Physical external calls, including support units | 24,239 | 24,238 |
| Aggregate bytes | 15,383,901 | 15,381,647 |
| Source files | 82 | 82 |
| Separate current public client files | 14 | 14 |

The exact current-source delta is 2,254 bytes, 16 blocks, 15 instructions, and one external callsite. The removed callsite is a duplicate terminal body folded by the original complete CFG transformation; both target functions retain their original call target sets. These source counts do not establish an executable image size or a native capacity gain.

The parent program is b900406b0847ab4f51cd2900111c79051903d7d3; its input is c69aa8b9d53cd3925867ffa8ce5bb47ec3d063f3; its frozen READY is 495ffad52bbd6201bbc77d133fc14e1f95f11e7b. The parent source was published at commit 5644be613ab5974d246759bd6fe4991edbc94879. This package does not replace that parent or any default runtime path.

## Original transformation and scope

The original capsule is `tools/current_runtime/ordinary_f32_capacity_dropout_indexedadd_cfg_r46_v1/` at main commit b5cb0adeef348ecc49dff14d4d7528124be7fdc0 and capsule tree fabbb85fbdecaf47056f1fd9aadece3eb28e1ebc. Its historical standalone population of 4,374 functions remains a separate source domain.

The producer calls the unchanged original `full_local_cfg_projection` for each exact before body. It preserves all six stages: transparent CFG forwarding, constant block-parameter projection, nontrapping pure-value cleanup, parameter liveness, complete terminal-block alpha folding, and a second liveness pass. Every complete stage is checked forward and backward. The entire generated effect JSON must equal the original effect file, including exact 64-bit integer values.

The unchanged original scope verifier runs on the complete before-unit set. It checks all 64 units for callers, all nine complete scope bodies, the original dtype/rank guards, and the same 14 abstract zero/nonzero and protocol partitions. The successor caller roster is independently compared with that complete original roster. No additional numerical, protocol, memory, rank, or F64 population is introduced.

The original generic `parse/typed/dominators` helper is separately fixed. The producer checks all local SSA edges, entry/result types, dominators, and complete call argument/result/effect contracts before and after. It retains the original nine historical records and original public preparation-failure stderr. It does not claim to have retrieved any historical private streams.

The old capsule's hardcoded `parent`, `prepare_variant`, and cold-build entrypoints are not called. The new producer first performs the complete actual Pool read, then applies only the two exact local transformations to the current source.

## Production API

`bind(repository, input_path, input_sha256)` returns six slots:

`root, P, R, pool_binding, I, input_fact`

Both `run_source` and `read_source` take exactly 16 positional arguments:

`root, P, R, pool_binding, I, input_fact, recovery_output, source_output, client_output, adamw_output, fourteen_output, conv_output, remaining_output, parameters_output, pool_output, output`

The first operation is the unchanged Pool `read_source` with all 15 of its arguments. The returned report embeds the complete value under `parent_Pool_rank4_source_readback`. The new stopped status is:

`PASS_COMPLETE_STOPPED_DROPOUT_INDEXEDADD_CFG_PUBLIC_SOURCE_READBACK`

A real CPython caller must preserve the inherited CPython 3.12 isolated SOURCE requirements. The explicit CLI is:

```text
python3.12 -I -S -B continuation/main_f32_current86_dropout_indexedadd_cfg_v1/apply_source.py
  --mode run
  --repository ROOT
  --input ROOT/continuation/main_f32_current86_dropout_indexedadd_cfg_v1/input.json
  --input-sha256 cabff6472327ab775cbfcdc36fc1df7bb351eb28a14fc3f44234f1cbca5694e7
  --recovery-output RECOVERY_OUTPUT
  --source-output SOURCE_OUTPUT
  --client-output CLIENT_OUTPUT
  --adamw-output ADAMW_OUTPUT
  --fourteen-output FOURTEEN_OUTPUT
  --conv-output CONV_OUTPUT
  --remaining-output REMAINING_CFG_OUTPUT
  --parameters-output PARAMETERS_OUTPUT
  --pool-output POOL_OUTPUT
  --output FRESH_OUTPUT
```

The line breaks above are for readability. Every preceding output must be a genuine complete output from its fixed producer. The fresh output must be outside the repository and all verified predecessor output trees. `--mode read` repeats the complete parent, source, client, and report checks. It compares both report bytes and the whole decoded value.

Production materializes 82 source files, 14 separate client files, and REPORT.json. It calls the unchanged physical source checker on both the parent and candidate trees, preserves all 14 original limits, compiles/imports the unchanged current14 under the existing SOURCE path, and requires those import facts to equal the parent report. No linked HIA, native tensor computation, or Torch computation is performed by this layer.

## Complete closure and publication

The runtime input fixes 568 files, 74 Python files, and 81,627,464 bytes. It preserves every original 533 Pool runtime descriptor and adds 35 explicit dependencies. The 27 consumed capsule files are listed with complete identities and original Git path evidence in original-capsule-paths.json. Large standalone provenance or cold qualification files that are not consumed are explicitly excluded from that claim.

The complete aggregate is also published as 22 bounded UTF-8 parts. Those parts and their manifest are publication and hosted-review carriers. They are not substituted for the production derivation and are not additional production runtime dependencies. The independent reviewer joins every part and requires complete bytes and all three identities to equal the aggregate derived from the parent.

The complete production derivation records 11 reversible whole-program groups and 14 reversible top-level input changes. Four original helper functions remain byte-identical. All 82 source files reverse exactly to the Pool parent. No refs, existing execution paths, workflows, or selections are written by this package.

## Verification boundary

The hosted JavaScript review recomputes the original six-stage algorithm, the complete effect JSON, the original 14 prefix partitions, the full 64-unit caller roster, all source identities, the module DAG, selected typed/dominator facts, the complete program/input inverse, and the 22-part aggregate. Its first complete result is 69,506 checks across 597 whole files and 98,470,931 bytes. The sealed entry reproduces the entire finding; final READY records that replay result.

The original Python transformation remains the production authority. Neither CPython nor a compiler, linker, native image, Torch, or a new Actions job was executed while preparing this package. SOURCE proof does not transfer standalone capsule build results, native image savings, numerical qualification, or any prior wheel qualification. The original limits and every existing test population are unchanged.
