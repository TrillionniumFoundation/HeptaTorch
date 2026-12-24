# Preserve raw Bool bytes in the existing rank-N clone kernel

## Concrete change

This independent source candidate repairs one complete HIA function, rankn_clone_common_store, in original scan3920v1_08. The existing rank-N clone copies each input element through typed_load and this store helper. For dtype 1, the old helper replaces every nonzero byte with 1. The candidate passes the unchanged input word to the existing typed_store.

The patch removes six instructions and 296 source bytes. It retains all four blocks, all eleven ordered call sites, the function signature, every address and availability guard, status 9 failures, allocation and geometry functions, descriptor validation, output layout selection, Storage/Version ownership, and all other 4210 HIA bodies. No function or external call is added. The complete unit, aggregate runtime and manifest each have an exact inverse. All fourteen original compiler/linker limits stay fixed.

The affected existing wire command is exactly (185, 1, 1, handle, 0, 0, 0, 0). The complete scalar_i64_decimal_previous_command body is the unique caller of rankn_clone_common_command in the original 4211-function population. Both complete functions are retained in the root-supplied source packets.

## Public scope is separate

This package leaves all fourteen client files unchanged. Current Tensor.clone() uses opcode 143 for its selected low-rank memory-format path and opcode 18 for the remaining default path. The complete original dispatch chain inspected here does not route these calls to rankn_clone_common_store. Consequently this kernel candidate does not claim a repaired public clone() call.

The original rank <= 4 typed literal constructor rejects noncanonical Bool bytes. The rank-N constructor uses the raw-byte geometry/data protocol. None of those admission rules is changed. The actual native regression must establish its accepted input bytes before comparing the clone output; synthetic SOURCE imports do not establish native admission.

The fixed upstream source target remains 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457. Its TensorFactories.cpp clone implementation calls copy_, and CopyKernel.cpp routes same-dtype copies to the direct identity kernel. The complete original files, their original copyright/license and whole identities are retained under upstream/. Their source inspection is distinct from observing the installed d0f2af8b66b20da4baa50644c0cd3f887a2eae2e wheel. The later fixed-build reference must determine complete byte/layout observations; this source candidate does not infer that result.

## Executable SOURCE gate

apply_repair.py is a complete literal derivation of the already-published current4211 source applier. Its original complete program identity, all eighteen substitutions, and full inverse are retained. It reads the entire original source70 and original client14 from the unchanged current4211 contract, verifies all 4211 function owners and all original source counters, applies the one complete body to its unit and aggregate, and rechecks the emitted complete source.

Run in a fresh output directory using the complete restored source, without changing any frozen I64 input:

~~~sh
python3.12 -I -S -B continuation/bool_clone_raw_preservation_v1/apply_repair.py \
  --repository REPOSITORY \
  --input REPOSITORY/continuation/bool_clone_raw_preservation_v1/input.json \
  --input-sha256 733fd52faa65b15c49fe4858b3220c4cad20dc884da741ef68971e7123ac5d8b \
  --source RESTORED/source70 \
  --client RESTORED/hardsigmoid-client14 \
  --output FRESH_SOURCE_OUTPUT
~~~

The program emits the complete candidate70, unchanged client14 and REPORT.json. It requires the original 4211 functions, 52 units, 22154 external calls and 14 limits; the source summary changes from 198436 to 198430 instructions and retains 43186 blocks. Old expected image/object hashes are retained as historical evidence and are not assigned to the changed image.

source_controls.py parses and evaluates both complete store bodies with explicitly synthetic, checked imports. Its 304 observations are all 256 Bool byte inputs, 45 unchanged non-Bool word/dtype paths, and the three original unavailable/invalid-offset/store-result paths. Exactly 254 noncanonical Bool bytes change; canonical 0/1 remains identical. It rejects five complete source mutations, including restoration of the old normalization and bypasses of each address guard. It records every observed import call, output store and block path.

This is executable CPython SOURCE evaluation, not HIA execution. At publication, actual CPython execution is still pending. The immutable hosted checks establish complete file identities and forward/inverse text equality only.

## Native handoff

The independent native regression must bind new baseline and candidate cold-build evidence, the fixed-build Torch copy observations, exact opcode 185 requests, complete response payloads, physical Owner snapshots and process/EOF streams. It must prove output Storage/Version independence, unchanged input bytes, preserved canonical Bool and other scalar dtype copies, full rollback for malformed requests, and immediate valid recovery. An existing image or an older matrix result cannot supply these new observations.

The new kernel may later be composed by complete function identity with other independently qualified changes. This package changes none of the frozen five I64 functions or their inputs and transfers no former image qualification. Public frontend routing, actual native/Torch execution, and full PyTorch acceptance remain separately unqualified.
