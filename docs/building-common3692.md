# Build the integrated MSE and common HIA source

The current combined3692 source includes the leading-axis rank correction in the dedicated MSE gradient path. Its direct-gradient shortcut requires equal parent and incoming ranks as well as the original element-count and non-overlap conditions. Relative to combined3692 v5, only `gradient_direct` changes; 3,691 function bodies are unchanged and the total remains 3,692 functions.

The common source retains the corrected spatial class-index loss, NaN handling, cumsum and Adagrad/RMSprop paths. The original integration of the dedicated MSE graph replaced `command`, `gradient_direct`, `record_body`, `incoming_describe` and `partial_apply_node` and added 17 functions. Complete previous implementations remain available through full source inverses.

## Reconstruct the complete source

From a checkout with fresh output directories:

```sh
make -j4 combined-core3692-source
```

This uses the existing `weighted-rmsprop-saved3595-source` dependency, described in [the weighted-loss/RMSprop guide](building-weighted-rmsprop3595.md). The output defaults to `build/combined-core3692-source`; override `COMBINED_CORE3692_SOURCE_OUTPUT` to choose another fresh destination.

If the complete Saved3595 aggregate is already available, invoke the same composer directly:

```sh
python3 -I -S -B tools/current_runtime/combined_core3692_v6/source-package/compose.py \
  --parent /absolute/path/to/saved3595/aggregate.hepta \
  --output /absolute/path/to/fresh/common3692
```

The parent must be exactly 11,610,531 bytes with SHA256 `44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15`. The complete 353-file source package retains 349 donor files, executes both full previous composers, verifies seventeen whole-source inverses and all original parser, call ABI, DAG, SSA and block-argument checks, then writes `aggregate.hepta` and `source-admission.json`. Existing destinations fail the create-only checks; use a fresh destination for each run.

The ceilings remain 2,047 SSA slots and 16 block arguments. The source gate preserves all 40 Adagrad bodies, all 16 RMSprop mathematical bodies, corrected ND arithmetic, both common NaN corrections, cumsum, public metadata, MSE contribution contracts, scalar data capacity and explicit edge slots 0 and 1.

## Recorded source execution

The complete dual source execution is retained in [the original actual report](../tools/current_runtime/combined_core3692_v6/evidence/actual-Mac-dual-source-v1/original/report.json). Mac job `1a28b752642-774e-67ce` exited zero. Its two complete source proofs, byte identities and whole-source inverses are preserved with the report.

The current combined source is 11,877,133 bytes with SHA256 `24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3`. Its full source proof is 691,935 bytes with SHA256 `4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870`. Seventeen whole-source inverses, 3,691 unchanged function bodies and four new rejection controls passed. The original 418,244-byte combined proof and 82,538-byte standalone MSE proof were reproduced exactly.

## Qualification and execution platform

The [frozen current source package](../tools/current_runtime/combined_core3692_v6/source-package) has completed its fresh Linux paired build. Job `1a28bba9a50-774e-69d7` succeeded with complete durable stdout and stderr. The [36 complete original reports](../tools/current_runtime/combined_core3692_v6/evidence/actual-complete-H-paired-v1/README.md) include both build receipts, both full product inventories, all four phase records, the actual complete source proof and sampled resource report.

Both builds produce 32 units and 103 matching products. All 66 compilation/link receipts exited zero. The native ELF is 13,447,168 bytes with SHA256 `57d0ac5576d3826a56d928a10256dffa767d20473d5e534531c4663c04532ac5`; 125 resource samples pass under the original limits. The current partition uses 32,326 external call sites against the original 32,768 capacity. These counts come from this image's actual build.

Each unchanged public numerical matrix still needs its own execution on this image. The original MSE192 factory has passed a complete Mac source check and an independent full-file review; its exact Linux request is frozen in [the execution package](../tests/mse_common3692_public192_v1/evidence/H-native-request-v1/request.json). Mac performs portable source checks, while Linux runs the ELF and the original process supervisor.

The rank-corrected standalone MSE3619 image has now completed its own paired build, original 192-case observer and strict fixed-reference replay: 288 backward cycles, 1,680 snapshots, 20,160 fields and all 6,146 floating-point words match exactly, with zero differences and zero tolerated words. See the [complete original reports and source inverses](../tests/mse_native_node3619_public192_v2/evidence/complete-strict-pass-v1/README.md). The previous six signed-zero differences and [the earlier combined source evidence](../tools/current_runtime/combined_core3692_v5/evidence/actual-Mac-source-v1/README.md) remain retained. The combined3692 image is undergoing its own execution of these original cases on the completed fresh paired build. Original signs, versions and comparison policy are unchanged.
