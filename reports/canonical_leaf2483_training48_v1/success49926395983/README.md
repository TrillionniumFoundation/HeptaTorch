# Canonical-leaf2483: actual training48 and public-step48 success

Official run [49926395983](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49926395983), job `153878273132`, completed successfully at exact head `9f8d34fb0ae4257f2244cac69787576369f4ceb3`. The actual final verdict is `PASS_COMPLETE_CANONICAL2483_TRAINING48_AND_PUBLIC48`.

## Exact population and image

The independent private PyTorch reference contains **48 unique recipes**. Those same recipes execute once through the owned route and once through the public owned-step route, in **12 native sessions**. This is 96 route-case executions of 48 unique recipes. Pure replay and final reporting do not create additional native cases.

| Actual route | Cases | Frames | Complete Owner observations | Rollback frames | Backward calls | Optimizer calls | Parameter updates | None-gradient steps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Owned | 48 | 7,494 | 4,560 | 480 | 192 | 432 | 192 | 240 |
| Public owned step | 48 | 7,494 | 4,560 | 480 | 192 | 432 | 192 | 240 |

Each route also checks 192 zero-grad calls, 192 step-prefix rollbacks, 192 zero-grad-prefix rollbacks, 48 stale-optimizer refusals and 48 stale-parameter refusals. The public route produces 432 actual `None` results. The complete owned and public pure readers consume 6,336 and 6,338 original files, respectively, and each reads 1,992,172,800 bytes of complete Owner evidence. Two altered gradient/count controls and one altered public-return control are refused by complete pure readers.

- Profile: `public-leaf-canonical-handle2483-v1`, 2,483 functions.
- Actual canonical source: 7,734,059 bytes; SHA256 `43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284`.
- Actual ELF: 9,396,224 bytes; SHA256 `acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd`.
- Fresh cold construction: two complete 44-object builds, 90 compiler/linker processes. Cold admission itself claims no numerical execution.
- The preceding 2,483-function source is 7,733,851 bytes with SHA256 `d745b998427b33386b01593388d62e1063370975f150283bf915ff4e4cc85cb0`; its numerical qualification is not transferred.

## Complete evidence retained

`official-run.json`, `official-jobs.json` and `official-artifacts.json` are complete, unfiltered official responses. The whole job log is **169,236 bytes**, SHA256 `6979333644f05617b2c06f2df6cd5118194d299319b889c30dba09707f338366`. All **59** syntactically complete original one-line JSON records are retained in `complete-original-json-records.json`, including raw text and exact original line numbers. Unsafe u64 values in the convenience parsed representation remain exact decimal strings; the original JSON text is never changed.

`executed-source-snapshot.json` preserves 31 complete critical source files, totaling 441,844 source bytes, fetched from the exact executing head. It includes the complete actual workflow and inline final join, current native/public/replay/control sources, reference custody, full canonical binding, cold builder and complete derivation inputs. `facts.json` contains the full final actual verdict, full report identities, all relevant raw-record references, exact artifact metadata and the bounded source audit. Independent hosted JavaScript replays all six training receiving whole-file derivations, seven edits and 38 complete protected definitions.

The source, build and private-installation summary objects before and after execution are exactly equal. The private reference preserves all 17,467 installation files, including 12,567 wheel members and 4,899 copied Python/dependency files. The actual oracle is PyTorch `2.15.0+cpu`, build commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with one thread and one interop thread.

## Official retained artifact

Artifact `17061098158`, node `MDg6QXJ0aWZhY3QxNzA2MTA5ODE1OA==`, is named `hia-canonical-leaf2483-training48-49926395983-1`. It is 1,848,726,317 bytes with official digest `sha256:ee7690bf427619e856595ff5468e48d7584e7f26299164d530e6721f4b984094`. The actual archive reports 94,013 members, no missing inputs and archive SHA256 `1ca96586ccce591c91849be95651f3438690a409d20efc150f690781923c0bd1`.

The archive output is explicitly transport-only. This review fetched the complete official logs, metadata and executing source; it did not download or open the multi-gigabyte artifact and did not execute archived code, Python, Torch or the native application.

## Qualification boundary

The result covers the finite F32 nonoverlapping training48 population and public owned-step route. The actual final report keeps `public_acceptance=HOLD`, `native_schema_promoted=false` and `full_pytorch_rewrite_complete=false`. It does not establish general optimizer, autograd, dtype, layout or PyTorch compatibility. Earlier failures and old image qualifications remain unchanged.
