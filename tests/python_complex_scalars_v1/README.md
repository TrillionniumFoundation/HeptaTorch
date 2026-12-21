# Complex Tensor arithmetic with Python scalars

This increment implements native CPU add, subtract, multiply and true division between a complex64/complex128 Tensor and Python integer, bool, float or complex scalars, in either Python operand order. Python formats scalar words and composes native commands; all Tensor arithmetic runs in HIA. It builds on the fixed complex Tensor-pair runtime, source 39915600f15a22da53554ac003fcef0dd2200e5fa976172ea0dc0d9f4817beaf and executable 0468134f6a0866760e8a155e1c727b567e9807fc1d0f89a4c00c3acf53f088a0.

## Executed contract

The frozen matrix has 576 cases: two complex dtypes, scalar/rank-two/empty shapes, twelve Python scalar categories, four operations and both operand orders. Its one fixed Torch capture has 516 successful outputs and 60 expected errors. The final HIA capture agrees in all 576 cases. The baseline and final native captures' 16,044 complete request/response frame pairs pass an independent byte reader, including literal conversion, same-frame references, handle liveness, metadata, output survival after input release, final releases and audit. Of 2,408 numerical components, 2,218 words match exactly. The original four-ULP finite policy, signed-zero and infinity signs are retained; NaN payload/sign equality is not claimed.

The original 704 scalar cases (640 IEEE cases, 32 forward and 32 reverse cases) also pass with the final binding on the same executable. Their original references and comparison functions are unchanged.

The original Python binding matched none of the 576 cases. The first candidate matched 562; all fourteen differences were reverse additions involving special values or signed zero. The exact failed records remain here. The corrected Python reverse-add route uses tensor-first addition, matching the fixed reference's operation order. Reverse division composes HIA reciprocal and multiplication. Complex64 scalar overflow narrows to signed infinity. Bool subtraction and integer-range errors retain the reference exception type and message.

The final binding is 38,809 bytes, SHA256 e0c0f968009f1a78e344d8a0a1f43ce4ed01a2f542a34eab9b5769d5cf2b8286. Only Tensor._binary changes from the 36,981-byte 0fdcea8cc392382be0a694ae1b6352223f94f2c52509f45f4496a2b4ad9777f3 binding. Complete old/new files, method inverses, source preparation and actual terminal records are preserved. The independently modified reader reproduces all five old result files byte-for-byte and still reports the original fourteen failures.

## Run the public replay

Use an isolated standard-library Python 3.12 or newer and a fresh output directory:

    python3 -I -S -B verify.py --output /absolute/new-replay

The command verifies every public file, restores every complete archived original with its original bytes and mode, checks recorded process authorities and source inverses, and executes the independent reader on both the failed and successful candidates. No Torch or native process is started by this default replay.

To additionally execute the 576 cases on the exact native executable:

    python3 -I -S -B verify.py --output /absolute/new-native-replay --native-image /absolute/046813/heptatorch

The executable's complete size and SHA256 must match the recorded image. This path uses the restored final bindings and frozen fixture, runs a new native capture, and compares it to the existing fixed reference. It does not recapture Torch. The executable is reconstructed by the companion complex Tensor-pair source/build workflow; this packet stores the complete observations and bindings, rather than another copy of the machine image.

The entry checks whole-frame contents and all retained failures. archive.json pins the complete XZ stream, complete tar stream, embedded exact inventory and each transport part. Every member has an independently checked full SHA256, byte extent and mode. The archive preserves original input-identity records and all twelve original process authorities, plus the independent source-review authority.

## Scope

The implementation uses the existing native rank-0..4, no-autograd complex domain and its nonempty 256-element bound. The frozen 576-case matrix covers shapes (), (2,3) and (0,3); other dimensions retain their separate runtime contracts. Complex autograd, real/imag views, lazy conjugation, default runtime promotion and complete PyTorch compatibility are separate open work. All seventeen full subsystem gates remain HOLD.
