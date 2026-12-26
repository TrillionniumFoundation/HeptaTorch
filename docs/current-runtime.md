# Build and qualify HIA runtime candidates

## R46 revision58 current implementation status

[Seven published increments and remaining gates](r46-seven-increment-progress.md) records the current work at `e949865a`: 25 static packages / 3,905 physical files, and a 4,415-function static composition across 64 units / 82 sources / 14 clients. All seven static CI cases passed; both newly added cases reproduce their exact original report hashes in complete hosted logs. Complete source admission, cold construction, same-image native behavior and all 17 full contracts remain open. The entries below retain their historical observations; the linked status supersedes their earlier running or queued states.

## Current complex rank-N source, native build and paired client

Run the [complete complex entry](../tools/current_runtime/complex_rankn_entry_r40_v1/README.md) from the repository root:

```sh
make native3941-complex-reproduce \
  HT3941_COMPLEX_COMPILER=/absolute/toolchain/stack-module-compiler \
  HT3941_COMPLEX_LINKER=/absolute/toolchain/stack-linker-session
```

The target restores all 43 HIA source files, thirteen matching Python modules and two build helpers, executes 41 fresh compilations and one link, checks all 41 object bytes and the final image, then runs the unchanged complex32 qualification. It also executes two public-API examples through the output's paired-client launcher and retains complete wire and process records.

The tools are the 729,088-byte module compiler with SHA-256 `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` and the 450,560-byte session linker with SHA-256 `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. The entry validates both whole files and all 86 package resources before creating the selected output. The resulting image is 14,934,016 bytes with SHA-256 `90b6121074ad3fa688ff45764299b67eecb16d8b33a12dfad85bf6303474d6de`; all fourteen original build limits remain active.

`HT3941_COMPLEX_OUTPUT` selects an absent directory, defaulting to `build/complex3941-r40`. Its parent must exist; the Make target creates the default `build` parent. `HT3941_COMPLEX_PYTHON` selects Python. The entry requires isolated, unoptimized `-I -S -B` operation and uses the complete frozen actual Torch capture without starting Torch.

Use the freshly built pair with:

```sh
python3 -I -S -B build/complex3941-r40/python.py \
  build/complex3941-r40/example.py \
  --output "$PWD/build/complex3941-example-again"
```

User scripts can import `heptatorch` and `heptatorch_runtime.open_session` through the same launcher. It checks the fixed image and complete thirteen-module client and resolves both relative to its output directory. The [actual results and controls](../tools/current_runtime/complex_rankn_entry_r40_v1/RESULTS.md) bind the public recipe to its fresh build and complete 32-case native run.

The default Make source remains the separately qualified canonical800 baseline. This explicit candidate has its own source/client/image identity; full source33/original35/F64-view promotion and all seventeen subsystem gates retain their independent acceptance requirements.

## Earlier 41-unit sum source build and native qualification

The [sum source-to-native entry](../tools/current_runtime/sum_end_to_end_r40_v1/README.md) now has a complete offline [3,935-function basis packet](../tools/current_runtime/source_basis3935_r40_v1/README.md). The Make target restores every basis source file before rebuilding the 3,941-function candidate and qualifying the new image.

```sh
make native3941-sum-reproduce \
  HT3941_SUM_COMPILER=/absolute/toolchain/stack-module-compiler \
  HT3941_SUM_LINKER=/absolute/toolchain/stack-linker-session
```

Run from the repository root with Python 3 and the two pinned native tools. Their identities are:

| Tool | Bytes | SHA-256 |
| --- | ---: | --- |
| Native module compiler | 729088 | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Native session linker | 450560 | `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68` |

`HT3941_SUM_PYTHON` selects the Python executable. The source restoration and sum runner use isolated mode, disabled site imports and disabled bytecode writes. No network or Torch execution is required. The target restores the complete source carrier, verifies all 169 repository resources and both entry packets, then performs 41 new module compilations and one link.

The basis output defaults to `build/source3935-r40`; the native qualification output defaults to `build/sum3941-r40`. Set `HT3935_SOURCE_OUTPUT` and `HT3941_SUM_OUTPUT` to choose different locations. Both directories must be absent, and custom output parents must already exist. An existing directory is preserved and refused. `make native3935-source` performs source restoration alone.

The [recorded Make run](../tools/current_runtime/source_basis3935_r40_v1/RESULTS.md) passes source restoration and all thirteen sum-entry phases. Its [entry report](../tools/current_runtime/source_basis3935_r40_v1/evidence/make-entry-report.json) records 97 passing decoder controls, 12/12 original arithmetic-node cases and 32/32 frozen sum cases. Both native populations retain their complete observations, lifetime checks and saved-wire comparison. The new image has SHA-256 `695cfdacfecc845aa6abf46b0284ac89bc9efd48d6ff066d5de6c0aca13811c3`; all 45 expected cold products match the fixed contract.

The restored basis contains 42 source files: the complete runtime, manifest and 40 units, totalling 26,319,217 bytes. The [source restoration report](../tools/current_runtime/source_basis3935_r40_v1/evidence/restore-report.json) records all file identities. An independent byte comparison checks every restored file against the published parent contract. The [refusal controls](../tools/current_runtime/source_basis3935_r40_v1/evidence/controls-report.json) preserve an existing output and reject a corrupted carrier and a symlinked carrier before restoring any source.

The candidate remains subject to the original fourteen compiler/linker limits and has 32,768 external relocations with no remaining slots. The original [2,130 numerical cases and fourteen protocol controls](../tools/current_runtime/sum_original2130_qualification_r40_v1/README.md) have a separate explicit qualification; this Make target executes the twelve arithmetic-node and 32 sum cases described above. All seventeen full-rewrite gates retain their own acceptance requirements.

## Earlier Merged35 with the status 12/13 frontend

The [current Merged35 entry](../tools/current_runtime/merged_peer_source_r39_v1/status12_13_cold_v1/README.md) reconstructs the full 3,889-function source and its inverse, cold-compiles 35 HIA units, links a new native image and executes the original 2,130 numerical cases plus 14 protocol controls with the fixed status 12/13 frontend. Its [actual execution record](../tools/current_runtime/merged_peer_source_r39_v1/status12_13_cold_v1/qualification_v1/qualification.json) binds source, process completion and complete product identities.

```sh
python3 -I -S -B tools/current_runtime/merged_peer_source_r39_v1/status12_13_cold_v1/check.py --archive /absolute/path/scientific-atoms.tar.xz --output /absolute/absent/heptatorch-merged35
```

Use an existing output parent and an absent output directory. `--packet` accepts the same verified unpacked source packet as the [original fresh checker](../tools/current_runtime/merged_peer_source_r39_v1/CHECK.md). The transport's complete contents and digest are checked before compilation. The wrapper preserves the original checker and references, constructs a separate 124-file staged repository, and changes exactly the Tensor source, its contract and the checker's fixed Tensor pin, with the three matching input-index rows. The new frontend contains 13 modules; twelve are byte-identical to the original fresh qualification.

The recorded run requires 36 actual compiler/linker processes, 358,756 semantic fields, 2,134 native sessions, 145,518 complete frames and 2,114 saved-wire replays. The original 14 compiler limits remain fixed. The native source digest is `73e0bcbfb5dc6e284f9091f319f6932e5e02d884ea6b8426a42fb3f8cb271586`, and the linked image digest is `35d6005cf0163347e53801c0dbc48d45385846707aaae297c79f50c3c3ed558e`. This entry selects an explicit candidate and retains all 17 full rewrite gates as HOLD. Later F64 view, alpha-gradient and grad-enabled fill changes require their own source and execution records.

## Earlier fixed runtime entries

For the independently reproducible 3811 optimizer runtime, use the [portable entry](../tools/current_runtime/optimizer_scalar66_powcompat3811_v1/README.md):

```sh
make native3811-reproduce HT3811_OUTPUT=/tmp/heptatorch3811-fresh HT3811_BETA27=1
```

The [current implementation record](runtime-progress.md) binds 3811 and the 3815 F64 leaf-view integration to their exact source, native images and executed matrices. That entry restores its own committed toolchain and references, builds two complete images, and runs its frozen optimizer regressions. The procedure below retains the canonical800 full-gate baseline and its original qualification scope.

## Canonical800 full-gate baseline

This page gives the canonical800 build and full qualification procedure. Its recorded complete run is retained in the [current audit](current-audit.md). Later component qualifications keep their own exact source/ELF scope: [actual2831 original Generator131](../reports/common2831_generator131_hosted_actual_v1/README.md), [actual2849 original Saved4/17/10](../tests/saved_owner2849_v1/README.md), and [actual2849 expanded96](../reports/typed_leaf_capacity2849_actual96_v1/qualification.json). The [original816 regression adapter](../tests/original816_native2849_v1/README.md) preserves its complete populations. These records do not replace the full35 or F64-view successor gates below.

## Source and tools

The canonical application is [`tools/current_runtime/source/runtime.hepta`](../tools/current_runtime/source/runtime.hepta). Its [manifest](../tools/current_runtime/source/manifest.json) fixes complete functions, ordered units and native object/image identities. The canonical800 full-gate baseline has **800 core functions in 15 units (13 core, RNG and owner support)**. HIA machine code performs all tensor numerical work, allocation, ownership, AD, RNG and command execution in a static Linux x86-64 ELF.

Use Hepta source commit `f33d8da316de8fdf27b504371f1a5310997ff548`. The exact bootstrap sequence in [Current HIA Runtime CI](../.github/workflows/current-runtime.yml) reproduces the initial compiler, expanded profile, borrowed modules, owned ABI2, interactive sessions, ABI3 stack tools and entropy linker. Its initial bootstrap uses Python and GNU ld.

| Native tool | SHA-256 |
| --- | --- |
| ABI3 module compiler | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Four-argument entropy session linker | `761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e` |

Build the entropy tool with a fresh actual receipt:

```sh
python3 -I -S -B tools/current_runtime/entropy_linker/build_tool.py \
  --upstream /absolute/path/to/fixed-hepta-source \
  --stack-build /absolute/path/to/stack-budget-tools \
  --output /new/current-entropy-tools
```

Generator admission requires its actual `build.json`, all 40 inputs and both native process streams. A copied executable alone is insufficient. See the [entropy tool contract](../tools/current_runtime/entropy_linker/README.md).

## Independent reference environment

Use CPython 3.12 on Linux x86-64 and the exact official CPU wheel in [`pytorch-oracle-lock.json`](../compatibility/pytorch-oracle-lock.json). From the repository root:

```sh
/path/to/pinned-env/bin/python - <<'PY'
from pathlib import Path
import json
import subprocess
import sys

lock = json.loads(Path('compatibility/pytorch-oracle-lock.json').read_text())['oracle']
report = Path(lock['install_report'])
report.parent.mkdir(parents=True, exist_ok=True)
wheel = lock['wheel']['url'] + '#sha256=' + lock['wheel']['sha256']
subprocess.run([sys.executable, '-m', 'pip', 'install',
                '--disable-pip-version-check', '--force-reinstall',
                '--index-url', 'https://download.pytorch.org/whl/cpu',
                '--report', str(report),
                '-r', 'compatibility/pytorch-reference-requirements.txt', wheel], check=True)
result = subprocess.run([sys.executable, '-B', '-W', 'error', '-c',
                         'import numpy; import torch'], capture_output=True, timeout=60)
assert result.returncode == 0 and not result.stdout and not result.stderr
PY
```

Retain the real pip report at `build/pytorch-install.json`. Produce the independent support-install report and shared immutable installed snapshot with the same reference interpreter:

```sh
/path/to/pinned-env/bin/python -m pip install --disable-pip-version-check --force-reinstall \
  --report build/pytorch-reference-support-install.json \
  -r compatibility/pytorch-reference-requirements.txt
/path/to/pinned-env/bin/python -B tests/pinned_reference_custody.py \
  --prepare-installed --repository .
```

The preparation command locates the exact 209,530,490-byte official wheel in the pip cache and checks its full fixed SHA. If the cache is stored elsewhere, pass `--wheel /absolute/path/to/the/exact/official.whl`. Keep the original URL-based installation and actual PEP610/pip records. Preparation reads every immutable installed wheel member and retains one shared snapshot at `build/pytorch-reference-installed/`, plus the original wheel at `build/pytorch-reference-wheel.whl`. References and pure readers bind the full 12,567 files, 12 libraries and actual process mappings before and after numerical execution. This preparation grants no numerical qualification. All eleven original provenance checks remain required. The SHA-pinned NumPy wheel resolves the missing-dependency warning while preserving strict reference-stderr admission. Both libraries are test dependencies.

Use the **same CPython 3.12 interpreter** for the coordinator and live readers; original source inverses contain Python-version-sensitive AST identities. The BF16 exact-bit reference records and requires the actual AVX2/AVX512 path. The Half multiplication, negation, addition/subtraction, true-division, mixed public F64 and same public F64 arithmetic and typed ReLU references explicitly select AVX2 in their own processes and retain the original single-thread setting. Their scalar and vector NaN results are compared bit for bit. DEFAULT dispatch and other architectures remain separate full dtype/platform requirements.

## Validate and cold-build

Source-only validation:

```sh
python3 -I -S -B tools/current_runtime/build.py \
  --manifest tools/current_runtime/source/manifest.json \
  --source-root tools/current_runtime/source \
  --check-only --output /new/current-source-check
```

Cold-build every application object:

```sh
make HEPTA_SOURCE_ROOT=/absolute/path/to/fixed-hepta-source \
     HEPTA_STACK_BUILD=/absolute/path/to/stack-budget-tools \
     HEPTA_ENTROPY_BUILD=/absolute/path/to/current-entropy-tools
```

Equivalent standalone build:

```sh
python3 -I -S -B tools/current_runtime/build.py \
  --manifest tools/current_runtime/source/manifest.json \
  --source-root tools/current_runtime/source \
  --compiler /absolute/path/to/stack-budget-tools/native/stack-module-compiler \
  --linker /absolute/path/to/current-entropy-tools/generator-session-linker \
  --output /new/current-runtime-build
```

The compiler retains its original limits: 1 MiB source/object, 256 functions including imports, 2,560 blocks, 256 blocks per function, 8,192 instructions and 16 parameters per unit. The linker admits 64 objects and 8 MiB input/output. Native stack admission remains 8,384,512 bytes inside the guarded 8 MiB stack. The independent inspector checks object metadata, decoded frames and the actual call graph.

The build receipt binds all source/tool/object/image bytes, modes, real exits and both stream EOFs. `PASS_NATIVE_BUILD_ONLY` describes compilation and linking. Runtime qualification is separate.

## Required F64 view gate, then all 35 groups

```sh
make test HEPTA_SOURCE_ROOT=/absolute/path/to/fixed-hepta-source \
          HEPTA_STACK_BUILD=/absolute/path/to/stack-budget-tools \
          HEPTA_ENTROPY_BUILD=/absolute/path/to/current-entropy-tools \
          HEPTA_TORCH_PYTHON=/absolute/path/to/pinned-env/bin/python
```

Or consume an explicit new cold build in this order. The view producer and pure reader must receive the **same actual build-receipt SHA**. The coordinator recomputes that receipt identity from the same build directory and independently replays the supplied view directory before any old successor uses its reference.

```sh
view_build=/absolute/path/to/current-runtime-build
view_review=/new/current-runtime-review
view_build_sha=$(sha256sum "$view_build/build.json" | cut -d ' ' -f 1)

/path/to/pinned-env/bin/python -I -S -B tests/f64_view/run.py \
  --build-directory "$view_build" --expected-build-sha256 "$view_build_sha" \
  --torch-python /absolute/path/to/pinned-env/bin/python \
  --output "$view_review/f64-view"
/path/to/pinned-env/bin/python -I -S -B tests/f64_view/qualify.py \
  --build-directory "$view_build" --expected-build-sha256 "$view_build_sha" \
  --directory "$view_review/f64-view" \
  --output "$view_review/f64-view/physical-qualification.json"
/path/to/pinned-env/bin/python -I -S -B tests/qualify_current_runtime.py \
  --build-directory "$view_build" \
  --tool-build /absolute/path/to/current-entropy-tools \
  --stack-build /absolute/path/to/stack-budget-tools \
  --torch-python /absolute/path/to/pinned-env/bin/python \
  --f64-view-directory "$view_review/f64-view" \
  --output "$view_review/results"
```

The [public F64 view gate](native-public-f64-views.md) separately requires **1,124 tensor cases / 1,175 sessions**, with 852 accepted geometries, 272 observed errors, 55,530 frames, 391,786 assertions and 30,180 complete Owner reads. The original188 cases remain intact, including an explicit accepted successor for case187. All added observations are produced in the same original reference process; every reader requires all eleven original provenance expressions and complete wheel/install/process/mapping custody. There is no local-provenance override for this gate. The physical qualifier starts neither native nor Torch processes.

The exact canonical800 source and ELF passed the original 35 groups / 16,365 cases and this separate 1,124-case / 1,175-session F64 view gate in [the original run and independent whole-artifact review](../validation/current-runtime800/native-execution-20261208/README.md). That completed qualification belongs to the recorded800 identities. Every successor must execute the complete gates on its own actual image. The separate view gate does not change the following35-group /16,365-case denominator.

| Group | Cases | Preserved contract |
| --- | ---: | --- |
| `bool27` | 27 | Bool sum, full owner/RNG and allocation recovery |
| `original76` | 76 | Original view26/scalar32/view14/input4; 82,503 frames and 481,580 assertions |
| `integral24` | 24 | Full-width integer sums, overflow, layouts and lifetime |
| `sum_f32_17` | 17 | Per-element cast before sum and both allocation-failure stages |
| `current35` | 35 | Original lifecycle, complete owner equations and observer controls |
| `base270` | 270 | Original operators, NN, optimizers, training and prefix/refusal pairs |
| `sum32` | 32 | Original F32 sum rounding and accumulation order |
| `live32` | 32 | Actual Tensor/RNG/backward reference and full replay |
| `logical147` | 147 | Logical reductions across original dtypes, views and gradients |
| `resource7` | 7 | Original budgets, actual allocation refusals and recovery |
| `asstrided16` | 16 | Original copy/reduction/lanes/branches and complete owner/stream checks |
| `cat4` | 4 | Original raw packets and explicit capacity control |
| `metadata10` | 10 | Actual cat metadata, Version and gradient presence |
| `generator131` | 131 | Original24/native11/entry59/dispatch37 plus separate current-object probes |
| `public_f64_logical192` | 192 | All original dense F64 results, two scope controls,18 packet controls andtwo OOM controls; the original no-AD view request has an explicit same-build success, while its AD refusal remains |
| `f64_48` | 48 | All original numeric/boundary/entry/OOM recipes;87 entry requests comprise61 retained refusals,24 retained numerical successors andtwo view successors; expected3,285 frames/18,069 assertions/631 Owner blobs, still requiring the full new run |
| `half47` | 47 | All original cases; 239 entry requests comprise 151 unchanged refusals, 22 multiplication, two negation, 42 exact add/sub and22 true-division successors, including two original same-frame FE packets; four original allocation recoveries;3,887 frames/20,133 assertions |
| `half_logical264` | 264 | Actual Half results/errors, exhaustive encodings and allocation recovery |
| `half_transactions12` | 12 | Direct successes and invalid-suffix rollbacks |
| `numeric_predicates` | 485 | Five classification operations and fresh actual Torch reference |
| `bf16_copy` | 280 | Exact BF16 words and metadata across scalar, strided, NaN and finite inputs |
| `half_mul` | 312 | Fresh actual Torch multiplication bits, metadata, promotion, errors, owner/input/RNG/lifetime, and all 22 former refusal recipes |
| `half_neg` | 371 | Exact negation bits and layouts, every Half word, scalar NaN payloads, all 24 rank-four dense permutations and two real OOM/recovery controls |
| `half_addsub` | 1006 | All public Half-containing add/sub pairs, fixed alpha=1, exact bytes, 40 historical single-command successes, two historical FE successes, Bool errors and four real OOM/recovery controls |
| `wide_neg` | 405 | Exact I64/F64 negation bytes, INT64_MIN, all F64 exponent classes, NaN payloads, layouts, independent owners,46 protocol controls and two actual OOM/recovery pairs |
| `half_div` | 1196 | True division with at least one Half operand; original RHS scalar precision, exact bytes and NaN payloads, all words, rank-aware promotion, layouts, 22 original division requests,32 packet controls and two real OOM/recovery pairs |
| `public_f64_arithmetic` | 2541 | Mixed public F64/F32/Bool/I64 arithmetic; direct I64 nearest-even conversion, exact bits, rank-aware promotion/layouts,23 original arithmetic successors,82 controls andfour real OOM/recovery pairs |
| `same_f64_arithmetic` | 5088 | Same public F64 pairs; exact bits including NaNs and signed zero, original3288 recipes plus1800 singleton rank/stride controls, independent ownership,88 protocol controls andfour real OOM/recovery pairs |
| `typed_relu` | 776 | Exact I64/F64/F16/BF16 ReLU bits, negative zero, all Half words, scalar/vector NaNs, rank0..4 layouts, 90 protocol controls and four actual OOM/recovery pairs |
| `signbit` | 97 | Seven dtype codes, exhaustive F16/BF16 sign bits, signed zero/NaN, thirteen protocol controls, six successful and six failed FE transactions, and two actual OOM/recovery pairs |
| `typed_index_select` | 866 | Six tensor dtypes, scalar/rank0–4, noncontiguous storage/offsets, exact copied bits, five actual AD cases, 78 protocol controls, two actual OOM/recoveries and the original Bool packet successor |
| `indexed_f32` | 331 | F32 gather/scatter_add/index_add with and without AD; explicit no-grad geometry, 193 actual gradients and full raw replay |
| `forward_nograd` | 462 | Matmul and softmax/log_softmax,243 actual backward cases,37 protocol controls,3 successful and12 failed FE transactions,3 real OOM recoveries |
| `join_forward` | 414 | Cat/stack exact bits and layouts,274 actual backward cases,194 absent gradients,58 protocol controls,2 successful and10 failed FE transactions,2 real OOM recoveries |
| `spatial_forward` | 344 | Conv/pool/reduce/norm/linear/cross-entropy,186 actual backward cases and258 gradients,28 protocol controls,3 successful and9 failed FE transactions,3 real OOM recoveries |
| **Total** | **16,365** | Every group and its original or explicitly mapped successor controls are mandatory |

Production cases use the same main image. Generator ABI/reordered probes are separate current-object images, each bound to its own actual execution. New source identities require a complete new run. The public-F64-view800→forward797→indexed781→index/signbit778→typed-ReLU775→same-F64773→mixed-F64773→771→767→765→761→758→742→740 whole-source inverse composes with unchanged predecessor proofs; source identity never substitutes for execution. The typed-ReLU successor changes only the old `unary` body, retains the other772 old bodies and adds `typed_relu_value` and `typed_relu_tensor`. Its [source review](../validation/current-runtime775/source-review.json) and [qualification plan](../validation/current-runtime800/qualification-plan.json) keep static identity, scoped numerical results and the full35-group execution distinct.

Original numerical assertions, tolerances, resource budgets and failure records remain. The complete 239-request Half entry now requires 151 original refusals and 88 explicitly mapped successes: 22 multiplication, two negation, 40 single-command additions/subtractions, two original 228-byte factory/FE-add frames and22 true divisions. The FE owner extension derives three allocations and one promotion retirement from the fixed HIA source. It checks every word of the three descriptors, all eight owner tables, allocator offsets and free extents, original Storage payloads and RNG; it constructs no observed intermediate state. The complete linked `rng03` unit and its two scalar rounding leaves are included in the source call graph.

Each actual reference (312 multiplication, 371 Half negation, 1006 addition/subtraction,405 I64/F64 negation 1196 Half true-division and2541 mixed public F64 arithmetic cases) is generated once. F6448 and wide_neg405 share the identical actual405 reference, process receipt and input bindings; the unchanged original87-request F64 recipe keeps61 refusals and requires the actual405 result for its original negation successor. It additionally shares one actual2541 reference with public_f64_arithmetic for22 single-command results andone original240-byte FE transaction, while both original Bool subtraction refusals remain. Two original view requests additionally consume the strict original188 reference and this same admitted build; public_f64_logical192 consumes its third companion. The full1,124-case view reader remains mandatory, and companion rows174/175/176 retain full alias, mutation, Version and lifetime observations. The F64 FE owner rule checks all84 words of three descriptors, all eight owner tables, first-fit extents and temporary-promotion reclamation. Half47 shares the multiplication, Half negation, add/sub and division references. The multiplication group also binds the same 1006 reference for four former add/sub refusal controls; those original requests and numerical checks are retained. The same actual1196 division reference also supplies exact numerical successors for the two original division controls in multiplication312 and four in addition/subtraction1006. Their original observer files are recovered byte for byte by a complete inverse before applying these explicit successors. Actual process argv, interpreters, input files, outputs and EOFs remain bound. The original BF16 group keeps its exact-bit comparisons. Missing inputs, skips, timeout, incomplete EOF, altered inputs or failed physical readback prevent combined PASS. The CI archive preserves raw frames, full owner/storage snapshots, reference inputs, actual process streams and native tool receipts. Historical reference-interpreter gaps remain explicitly recorded.

The typed_relu776, half_neg371 and wide_neg405 groups share one new actual776 ReLU reference and its exact process receipt. Four original command3/operation5 requests receive explicit numerical successors: Half cases369/370 map to ReLU774/775, and wide cases403/404 map to ReLU403/404. All original input words and request bytes remain; each old negation group retains46 control slots (typed_relu retains90), with two old slots now requiring exact result bytes, geometry, fresh Tensor/Storage/Version ownership, unchanged source/negation/RNG and complete release. Neither the original239 Half nor the87 F64 entry recipe contains ReLU requests. All original request bytes remain; the separately declared F64 view successors change only the two view outcomes described above. See [the ReLU contract](native-typed-relu.md).

The live32 cold-build adapter preserves its original predicates while mapping all seven unit/process inventory literals to the actual fifteen-unit, sixteen-process build. The preceding complete22 and old-head complete23 failures are retained. A focused corrected32 PASS does not substitute for the required complete execution on each new head.

The F6448 census update is derived from actual old797/new800 execution of the same two original requests with identical setup/teardown:15→41 frames,34→180 assertions and5→10 complete Owner blobs. Adding these differences to the previously qualified3,259/17,923/626 census gives the expected3,285/18,069/631. Its96 original native child EOFs andtwo original OOM controls remain required. This focused measurement and its full pure replay did not execute all87 entry requests, all48 cases or all35 groups; the final run must prove the expected census. See [the800 native summary](../validation/current-runtime800/native-review.json).

Current results are in [the audit](current-audit.md). The 16,365 finite cases remain distinct from the complete 2,590 native declarations, 688 derivative declarations and 17 system contracts.

## Changes and retirement

Edit the canonical source and regenerate ordered units with [`partition.py`](../tools/current_runtime/partition.py). Cold-build every object and run affected qualification. Before deleting a predecessor path, migrate its live consumers, preserve original outcomes at immutable Git identities and run their current replacements. See [the history index](history.md); licenses and active reference/bootstrap inputs remain in the current tree.

The signbit and typed_index_select development runners retain their explicit exploratory flags. The common coordinator never supplies them; strict qualification and sealing reject local reports without all original Torch installation provenance checks. The new F64 view gate has no such override. See [the native indexing/signbit scope](native-index-signbit.md).

The early source-admission step checks the actual cold build, complete source and observer inverses, current reader identities, generated owners and the exact group/case inventory. Source-admission refusal controls, owner guards, all four AsStrided and three resource preparations remain required. The sealer binds their actual preparation reports, the mandatory view report and its complete physical evidence before accepting the35-group result. The800 v4 preparation snapshot passed22 source checks,26 F64/Half owner guard controls,14 source-admission refusal controls and19 current-F64 sealer refusal controls; the actual800 builder stale-bytecode control and launch/syntax checks have separately identified scopes. These checks grant no runtime qualification and add no numerical cases. Every required step must run on the final tree; all35 numerical groups still execute. The independent [RNG packet consumer](../tools/current_rng_consumer/README.md) now links the current cold build’s RNG object and preserves all185 original tests, with strict new-tree CI still required.
