# HIA paired gradients, live leaves and grad-mode composition

This package applies eight complete HIA function repairs directly to the published V27v4 source. It fixes live leaf/view propagation, ownership-sensitive gradient accumulation, unset retained-gradient queries and native grad-mode behavior while preserving the original low-rank F64 arithmetic route. The image passes the frozen 62-case high-rank population, the original 2,130-case numerical regression with 14 protocol controls, and the listed tests against the current public client.

## Native changes

| Area | Complete functions changed | Behavior |
| --- | --- | --- |
| Queries and high-rank grad mode | `retained_query`, `r41_selfmul_forward`, `r41_mul_forward` | Unset gradients return None. Disabled grad mode computes the result without recording a backward graph. |
| Live leaf/view propagation | `r41_selfmul_parent`, `r41_selfmul_backward` | Live leaves preserve their complete owner/layout validation and use the established strided accumulation path. Specialized parent dispatch remains restricted to ranks above four. |
| Shared-parent accumulation | `r41_mul_pair_propagate` | Original owned incoming buffers and view-derived scratch contributions use their appropriate accumulation paths, with checked Version updates and complete scratch retirement. |
| Low-rank F64 grad mode | `f64binary_broadcast_forward_v1`, `ranknf64legacy3_previous_unary` | Existing low-rank implementations honor native grad mode after validating and computing the result. |

Shared-parent propagation tracks both original owned VJP-buffer identities. It can reuse a qualifying unconsumed owned buffer; view-derived contributions retain fresh-sum accumulation. Selection follows actual ownership, layout and alias conditions, without case-specific constant Version writes.

The transformation changes eight existing bodies and adds no functions. The other 3,960 complete bodies, all 3,968 signatures and owners, and all fourteen compiler/linker limits remain unchanged. Forward and reverse application each reproduce all 47 source/tool files byte for byte. [FUNCTION_DERIVATION.json](FUNCTION_DERIVATION.json), [CONTRACT.json](CONTRACT.json) and [static-roundtrip.json](evidence/static-roundtrip.json) contain the complete bodies, inverses and source checks.

## Fixed products

| Product | Bytes | SHA-256 |
| --- | ---: | --- |
| V27v4 basis runtime | 13,141,406 | `876a5596e3c3116680f49afcc75ad32372ea4778d921a92626669d9a6c6660aa` |
| Composed runtime | 13,151,876 | `372fbff2a251633be2d34751c8011e9485ceb75e794ef503aeae8060a4337751` |
| Composed manifest | 8,174 | `a1633595113748a36ca6c01e901681d16276660fc4f6bb1006c6d8fcf61aed00` |
| Native executable | 15,077,376 | `374b538aa4835839943a6599375f07a4d7a00c739e87e84562cb60efa197ee93` |

The target contains 3,968 functions, 40,877 blocks and 183,814 instructions in 43 units. External calls increase from 32,173 to 32,189, leaving 579 under the unchanged 32,768 limit.

A fresh build executed 43 compiler processes and one linker process without object reuse. An independent audit parsed the complete source, counted calls and rebound every source/object and all 44 actual process streams to their bytes and physical identities. The checked maximum stack path is 404,544 bytes; adding the 4,096-byte reserve gives 408,640 bytes. See [cold-build.json](evidence/cold-build.json) and [cold-products.json](evidence/cold-products.json).

## Same-image qualification

Every row uses the exact executable above. Protocol replay is listed separately from its numerical oracle.

| Population | Actual result | Checked contract |
| --- | ---: | --- |
| Frozen high-rank layout | 16/16 | Unchanged actual-Torch values, layouts, aliases, repeated backward, retained gradients and Versions. |
| Frozen shared graph | 20/20 | Includes leaf/own-view and live sibling propagation at ranks 5 and 64. |
| Frozen backward errors | 16/16 | Original error, mutation, lifetime and wire-replay expectations. |
| Original distinct-operand transition | 4/4 | Original requests and complete successful observations. |
| Independent gradient adoption | 2/2 | Identity siblings and leaf/permuted-own-view accumulation. |
| Existing view/leaf seeds | 2/2 and 2/2 | Original numerical, lifetime and protocol observations. |
| Current public14 layout/graph | 16/16 and 20/20 | The same frozen observations and assertions, with complete life/wire checks. |
| Original numerical/protocol regression | 2,130 + 14 | 358,756 numerical fields and 194,354 raw frames; original tolerances and cleanup. |
| Current low-rank F64 arithmetic | 100/100 | Exact rational values/first derivatives, ten operations, ranks 0–4, both grad modes. |
| Low-rank replay | 100 sessions / 7,010 frames | Byte-identical requests and responses. |
| Native negative controls | 12/12 | Exact status, rollback, surviving state and allocation behavior. |
| Gradient state / high-rank no-grad | 16/16 and 20/20 | Original semantic, native lifecycle and wire-replay predicates. |
| Current tracked views/siblings | 32/32 | F32/F64, ranks 5/64, modes, release and SavedVersion. |
| Current gradient-reference lifetime | 14/14 | F32/F64, ranks 0/1/2/3/4/5/64, 32 cached reads, revocation/re-publication and stale status 1. |
| Current interface suites | 38/38, 34/34, 3/3 | Assignment, grad mode and the original F64 diagnostic; includes mocks/control tests. |

The original 62 cases use the frozen paired thirteen-module client. Public-client rows use the fourteen modules published at `a996a71691e96054673cde86f39b6114ffe58562`, including the separately published owned-gradient reference balance, tracked-view selection, binary rank designation and inspection-frame routing. This increment preserves those concurrent production changes.

The first current-client attempt passed eight phases and stopped at import in query/no-grad because the restored tree lacked the unchanged original helper. A fresh tree restored that exact Git blob, after which both populations passed. All fourteen client modules are byte-identical between runs. [current-public-qualification.json](evidence/current-public-qualification.json) retains both attempts and the explicit dependency restoration.

### Original failures retained

The seven original regression groups also ran unchanged. Original32/eight-controls, high-axis14, independent16, reduction6 and domain-transition pass. Historical self-multiply16 and leaf16 each retain **10 passes and six failures**: at ranks 5/64, their old no-grad, distinct-operand and strided-seed refusal assertions encounter newly supported operations. All sixteen lifetime and wire-replay checks in each group pass.

[original-populations-summary.json](evidence/original-populations-summary.json) retains these original failures alongside the separate positive populations. [legacy-postcheck.json](evidence/legacy-postcheck.json) rechecks 221 inputs, 13,031 products, 26 tree inventories and every recorded legacy frame. The original seven groups are not represented as all passing.

## Reproduce from public source

Obtain the exact V27v4 source through [its published entry](../rankn_mul_pair_r41_v4/README.md). Use absolute, disjoint paths and fresh output directories.

```sh
python3 -I -S -B tools/current_runtime/rankn_pair_semantics_joint_r43_v1/apply.py \
  --basis "$HT_V27_V4_SOURCE" --output "$HT_V30_SOURCE"
python3 -I -S -B tools/current_runtime/rankn_pair_semantics_joint_r43_v1/apply.py \
  --basis "$HT_V30_SOURCE" --output "$HT_V27_V4_RESTORED" --reverse
python3 -I -S -B "$HT_V30_SOURCE/tools/current_runtime/build.py" \
  --manifest "$HT_V30_SOURCE/tools/current_runtime/source/manifest.json" \
  --source-root "$HT_V30_SOURCE/tools/current_runtime/source" \
  --compiler "$HT_COMPILER" --linker "$HT_LINKER" \
  --output "$HT_V30_NATIVE"
```

Required tool SHA-256 values are `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` for the compiler and `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68` for the linker. Original limits remain enforced.

Run the portable public qualifier using a checkout containing the exact client/tests from `a996a71691e96054673cde86f39b6114ffe58562`:

```sh
python3 -I -S -B tools/current_runtime/rankn_pair_semantics_joint_r43_v1/qualify_public.py \
  --repo "$HT_V30_CLIENT_CHECKOUT" \
  --binary "$HT_V30_NATIVE/heptatorch" \
  --output "$HT_V30_PUBLIC_RESULTS"
```

[PUBLIC_CLIENT_INPUTS.json](PUBLIC_CLIENT_INPUTS.json) identifies all 34 Git source files and four count-binding files. The qualifier validates exact blobs, creates a fresh control tree, checks complete inverses to both original thirteen-module controllers and runs ten populations. Only the two module-count admissions change; numerical assertions, source and production modules are copied unchanged. These rational and invariant checks require only Python's standard library.

The portable entry itself completed all ten phases successfully in a fresh tree, with all 41 accepted inputs and 38 staged files retaining their bytes and nine physical identity fields. [portable-public-report.json](evidence/portable-public-report.json) records that execution. [PORTABLE_ARCHIVES.json](evidence/PORTABLE_ARCHIVES.json) binds its complete 2,249-payload compressed record and independent readback.

## Evidence and remaining work

[ROOT_ARCHIVES.json](evidence/ROOT_ARCHIVES.json) binds the cold and public-observation archives. All 180 and 6,290 original payloads were independently read back after transfer. The cold archive includes compiler objects, link request, executable, source streams and static records. The public archive retains failed clients, corrections, successful executions and available raw native records. Unittest runners remove temporary traces; their full subprocess output and assertions are retained, without claiming those deleted traces are present.

The legacy archive retains 14,673 payloads with complete member indexes. Archives remain compressed in the repository.

Mixed-tracking and both-untracked high-rank multiplication, general broadcasting and broader dtype/layout coverage remain active native work. Source33 still requires the outstanding current-source proofs. Default promotion also requires original35, Generator131 and the original public-F64 gate on the chosen successor. The project-wide acceptance gates remain open.

## Original F64 observations on this image

The [complete original F64 qualification](original_f64/README.md) now executes all 1,175 original sessions on this V30 image: 1,174 pass and the original Half/BF16 refusal remains a failure. All 1,175 result dictionaries independently replay exactly. The separate frozen 19-slot protocol migration passes with all numerical, ownership, mutation and release predicates preserved. This result retains the failed original assertion and leaves source33, original35 and default admission open.
