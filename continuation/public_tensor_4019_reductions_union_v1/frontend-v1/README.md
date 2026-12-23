# One public4019 package for mean, sum and arg reductions

This candidate composes the complete public4019 Runtime with the two original arg164 insertion blocks. One Tensor/Runtime module exposes the retained public11 interfaces, F32 sum and mean, global F64 mean, and Tensor.argmin/argmax. The seven existing opcode60017 provider units are whole-byte identical to their base units in the unchanged64-unit4019 source. No second image or new kernel is introduced.

The installed canonical training package and registry remain unchanged. This batch has not executed CPython, HIA, native tensor operations or Torch. Actual qualification of the combined package is pending.

## Exact package and strict loading

Runtime: continuation/public_tensor_4019_reductions_union_v1/frontend-v1/candidate-tensors.py
Git blob d550ee333d3bd1d5ce040bbc74aea17b4c93149a; 146633 bytes; SHA256 120e18494170d6641ba35e327d19073e7187bef88c3c63e594414019001e35b6.

Canonical SOURCE fixture: continuation/public_tensor_4019_reductions_union_v1/frontend-v1/fixture-input.json
Git blob 3ff4a6eb768999aa16c6e5f2722aeb957b6f427a; SHA256 603825e9612f46c8593c632ebafe067b65f5890d8d57bb53945bcecdd42373e5.

Profile: profiles/public4019-reductions-union-runtime.json.
Installed qualifier/verifier: _public4019_reductions_union_qualifier.py, _public4019_reductions_union_verifier.py.
Underlying source: 13396449 bytes, SHA256 14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897.

Runtime._load always invokes the new complete strict qualifier. Its original training-source-spec is retained only as the fixed helper/spec ancestry. There is no3997/4005/4012 execution fallback. The9,748-byte SOURCE/build/two-cold64-object/ELF/stack/130-process/Owner readback body is unchanged. Numerical application flags stay false until an actual suite completes.

The two arg insertion blocks are384 and3,821 bytes. Every existing public4019 method except the explicitly rebound loader is whole-byte unchanged. Original F32 sum methods are exact. The full original F32 mean body retains its already-present F64 and tuple/list dispatch. The complete original initializer, nn imports and optimizer imports are unchanged.

## Explicit finite-suite migration

The original arg164 suite and plan remain whole immutable inputs:164 paired cases and four native lifetime controls per cold side.

All100 original F32 sum/mean paired cases and every numerical/gradient comparator function are retained. The differently named versioned suite executes four applicable lifetime controls. Three old rejection controls conflict with the wider4019 domain:

- mean-f64-unsupported
- mean-tuple-unsupported
- mean-list-unsupported

Their full original code and plan remain immutable inputs. They are explicitly versioned boundary migrations and are not counted as passes. This candidate never claims the complete original seven-control suite passed unchanged. Its43,142-byte paired-case JSON span is identical; no tolerance or expected numerical value changes.

The known later-bool _mean_dimensions parser issue remains unchanged and explicitly pending the separate Mean161 actual SOURCE closure. The peer-owned scalar Tensor.__index__ extension is not included.

## Executable SOURCE entry

The new workflow .github/workflows/hia-public4019-reductions-union-source.yml checks out415 declared physical inputs, compiles its three complete embedded Python programs, then runs:

    python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/frontend-v1/source_controls.py \
      --repository "$PWD" \
      --fixture "$PWD/continuation/public_tensor_4019_reductions_union_v1/frontend-v1/fixture-input.json" \
      --fixture-sha256 603825e9612f46c8593c632ebafe067b65f5890d8d57bb53945bcecdd42373e5 \
      --output .public4019-reductions-source-proof/controls

The program requires all169 declared Python files to compile. It calls the original five full-package import controls unchanged and checks40 actual function/descriptor/signature/source bindings across two successful real package imports. Nine rejection controls cover the real staging helper's canonical fixture path, old-profile refusal, shifted/missing arg insertion proofs, malformed qualifier syntax and false claims about the deferred parser repair. No Tensor or Runtime instance is created.

The30-minute job and25-minute SOURCE step retain complete stdout/stderr and the report. The post-execution emitter enforces a2MiB actual rendered-byte budget. It retains every complete original file, emits full payloads when they fit and otherwise emits complete identity indexes, and requires two real-file emitter controls. Whole payloads use24,576-byte base64 parts. Hidden artifacts are included. The result guard checks every count, scope flag, final input census, cleanup and retention result.

## Real staging and importer

stage_public_package.py preserves the original complete dtype qualification,26-role package copy, two public-file substitutions, three qualifier/verifier/profile additions, physical readback and actual importer. Eleven original support functions remain unchanged. The two staging/loading functions have eight exact reversible binding changes.

Its CLI stages an already-built same-execution4019 image with the original qualified dtype package:

    python3.12 -I -S -B continuation/public_tensor_4019_reductions_union_v1/frontend-v1/stage_public_package.py \
      --repository PRODUCER --fixture-sha256 603825e9612f46c8593c632ebafe067b65f5890d8d57bb53945bcecdd42373e5 \
      --output FRESH_OUTPUT --dtype-package ORIGINAL_DTYPE_PACKAGE \
      --dtype-installation ORIGINAL_DTYPE_INSTALLATION \
      --dtype-qualification ORIGINAL_DTYPE_QUALIFICATION \
      --native-repository ACTIVE_NATIVE_CHECKOUT --build SAME_EXECUTION_4019_BUILD \
      --source SAME_EXECUTION_4019_SOURCE --base-source SAME_EXECUTION_BASE_SOURCE \
      --original-native ORIGINAL_NATIVE_CONTRACT \
      --active-native-sha256 ACTIVE_NATIVE_CONTRACT_SHA256

The CLI only stages. Exported load_candidate and execute_public_package provide the complete real importer for a supervised collector; Runtime admission remains mandatory. Full native collector bindings for this new package are a separate pending step. Historical collector successes or failures are not reclassified.

runtime-loading-component.json holds complete arg insertions, strict-loader and qualifier edits, core provider pins and parent routes. source-derivation.json holds whole forward/inverse descriptions for the runtime, qualifier, SOURCE program, versioned suite, workflow and fixture, plus complete original staging/helper identities. Every output has been created and fully read back as an immutable Git blob. Those are source construction checks only.
