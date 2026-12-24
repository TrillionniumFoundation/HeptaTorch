# Dtype metadata Owner preservation successor

This package changes the successful `step_impl` Owner classifier. It preserves the exact canonical Bool runtime `91b7f6b1e1ea7b0954983ea5cb8d7efcd5fddc7a`; it does not change any of the 4,211 aggregate runtime functions. The starting support Owner is the strict I64 query/read candidate `d25fde68d8d5c01fb1019b4b9042060949205eb0`.

## Finite protocol scope

| Request | Accepted descriptor |
| --- | --- |
| HTORCH03, reserved 0, opcode 147, version 1, action 2, actual Tensor handle at word 3, four zero tail words | dtype 0/1/2/4, requires_grad 0, history 0 |
| HTORCH03, opcode 147, version 1, action 3 | Original I64-only domain remains unchanged |
| HTINSP01, reserved 1, exactly one 96-byte frame, opcode 96, handle at word 1, mode 6, words 3–7 zero | dtype 0/1/2/4, requires_grad 0, history 0 |

Dtype 0 is F32, 1 is Bool, 2 is signed I64, and 4 is F64. Other inspection modes, half/bfloat/complex descriptors, tracked or nonleaf descriptors, malformed fields and unsupported protocol combinations retain the original commit fallback. Original 13/96-query0/98 classifications are unchanged.

The original complete ENTRY executes first. The original `finish_command` and `graph_collect_since` may change global state even when the selected operation is a query. This patch therefore retains the whole original/trial size comparison and the complete byte-by-byte comparison. Only a successful, exactly classified request whose complete trial state is unchanged returns the original Owner and drops the trial. Every original failure, rollback, scalar-error, retry, commit and loan block is retained.

## Exact source change

Three literal edits change `readonly_query_fields`, `readonly_query_record`, and `readonly_query_descriptor`. All 82 support blocks and all ten support definitions remain; the nine other definitions are byte-identical. The support instruction count changes from 427 to 461. The only two additional call sites read the request magic and request action through the already imported `getr`. All other calls and ABIs are retained. The complete composed external relocation expectation changes explicitly from 22,177 to 22,179.

The builder and manifest change only their Owner SHA binding. All 14 original compiler/linker limits are unchanged. Relative to the earlier wrong raw-Bool four-repair baseline, the complete final source changes exactly five files: canonical aggregate, canonical scan08, Owner support, builder, and manifest. Relative to the already corrected canonical source70, only Owner support, builder and manifest change. All existing I64, geometry, and canonical Bool corrections remain.

The canonical helper is a two-literal successor of the original canonical wrapper: its independent namespace and the exact integrated lazy joint input change. The original joint apply program `2abed1903a0b09a8a26fc2d48de468f98ddcaa59` is unchanged. The aggregate still has 4,211 functions, 43,199 blocks and 198,505 instructions.

## SOURCE execution

`apply_repair.py` retains the complete original shift, divrem, geometry, 304 canonical Bool observations and five Bool mutants, and 396 current client observations. It adds the exact Owner controls through `source_controls.py`.

The predecessor controls are called with their original strict `after == d25` identity; that guard is not relaxed. They execute their original 400 controls, before-153, after-153, and eleven mutations. The successor then executes all original 254 decisions, all 153 predecessor cases with exactly three declared migrations (query2 dtype0/1/4), 293 new finite cases (60 preserve and 233 commit), and 21 targeted mutations. This is 1,438 classifier executions. The original 20,000,000-instruction per-case bound is unchanged.

Every new descriptor fixture is a real JSON integer, including uint64 extrema. Command-word strings follow the original model's explicit integer decoding. The original classifier interpreter is reused unchanged. Its fixtures are not actual native Owner state or execution of ENTRY.

The source invocation is:

```text
python3.12 -I -S -B continuation/dtype_metadata_readonly_owner_v1/apply_repair.py
  --repository CHECKOUT
  --input CHECKOUT/continuation/dtype_metadata_readonly_owner_v1/input.json
  --input-sha256 689d7b3be6f38b3f9a39e68228435654786f842fcdadb2013f9f6ca1b1ae5f91
  --source COMPLETE_RECOVERED_SOURCE70
  --client COMPLETE_RECOVERED_HARDSIGMOID_CLIENT14
  --output FRESH_OUTPUT
```

The program emits complete `prior-composed`, `candidate`, `client14`, and `REPORT.json`. The fixed `calculate`, `verify_calculation`, and `verify_candidate` interfaces remain available to the cold/native caller. The report records all original and successor control results. Source checks run only when the actual isolated CPython entry executes.

## Frozen dtype gate successor

`native-v1/native_public_to.py` changes only its independent PREFIX and exact source-admission dependency pins. Every function body is byte-identical to the frozen dtype168 worker. The thin direct helper changes only its namespace, the two source dependency pins and an explanatory message.

All 168 cases, 42 same-dtype identities, 126 conversions, 166 portable comparisons and two explicitly unqualified float-to-I64 observations are unchanged. Each image still requires 925 declared calls, 926 complete frames and 1,851 complete Owner observations. The finite same-dtype Owner equality gate, complete dispatch boundary evidence, full byte snapshots and pure stopped-process replay are retained. F32/F64/Bool value-read action3 is not granted a new Owner preservation domain. Observation calls and actual `.to` dispatch remain separately recorded.

The original reference168 program, input, cases, all private cache/process guards and deadlines remain unchanged. The actual same-job three-cold caller is a separate successor; the original frozen workflow remains intact. Its later READY must bind these source/native inputs, retain both candidate runs even if A fails, and compile the entire fixed Python closure before loading its runner or support modules.

## Evidence boundary

Whole literal forward/reverse checks and hosted BigInt source-model checks have been performed. They are not actual CPython, HIA compilation, HIA execution, Torch execution, or native Owner observations. The full new SOURCE controls and dtype168 runs remain pending actual CI. No earlier raw-Bool hypothesis or finite diagnostic qualification is transferred. No claim of complete PyTorch equivalence is made.

## Declared literal-count successor

The original parent SOURCE run failed while replaying the complete lazy-model derivation: its three declared replacement counts are 4, 1 and 1, while the parent helper required 1 for every edit. The root-owned successor retains nonempty distinct strings, exact edit shape, an exact positive integer count, matching forward and inverse multiplicities, and complete before/after byte equality. It does not skip the original model derivation or any classifier case.

The fixed parent is 75e48f5890c1aaef305bcc7066ee110908b02023; its complete four-literal derivation is 0e088ad09a53cf60ba019d317c1a268e86a980a4. All metadata controls, core, direct helper and dtype worker function bodies are unchanged; only their exact dependency identities are propagated. The core now whole-reads 140 fixed dependencies, including that complete parent derivation. This supersedes the unpublished 73daf9e0ae1f38afa01665a74846d4138b639ed8 READY for execution. That historical candidate and the real parent failure remain identified in the complete entry derivation.

The corrected parent and this metadata successor still await actual CPython/HIA execution. The original 1,438 SOURCE classifier calls, 168 dtype cases, numerical/Owner assertions, canonical Bool aggregate, and every original deadline and builder limit remain unchanged.
