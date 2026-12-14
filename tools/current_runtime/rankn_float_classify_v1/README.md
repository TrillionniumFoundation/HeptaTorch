# Rank-N floating classifications (HIA)

This extension adds six elementwise classifications for F32 and F64: `isnan`, `isinf`, `isfinite`, `signbit`, `isposinf`, and `isneginf`. Commands 173 and 174 return independent Bool storage for ranks 0 through 64, including strided and zero-stride inputs. IEEE word tests preserve signed zero and signed NaN inputs. The `isinf` layout planner follows the reference operation's intermediate unary layout and scalar-comparison dimension ordering.

The complete source contains 1,593 HIA functions. It extends the complete 1,577-function comparison parent with 16 functions and changes only its command dispatcher; the composer verifies an exact inverse to the entire parent. CPU execution, F32/F64 inputs and Bool outputs are the implemented scope. This does not complete a PyTorch rewrite, add autograd, or qualify unrelated operators and devices.

## Source identity

- Complete source SHA256: `838562b2bba35ca8edb3121bf182f46fb45f2bb1cfb527f76d8febf3bce1c7be`.
- Parent source SHA256: `2dc59bf1f27539ee41df5dad7ac11f75fa9989a31fc12859d52249ec5e0de2ff`.
- Profile SHA256: `f0dd4622d071d6caece30537f1a55d592c5cc33c785eaa28e1a21c0fa3448e12`.
- Composer SHA256: `85ad8153e681a8842efb4d25ca577dc34afa32b663d2e19730aff85a811f1e35`.
- Derivation SHA256: `4f843639b0981143f4cf3d8e8918f7c7714137604fa47825331d40129b0045ca`.

Run `python3 -I -S -B tools/current_runtime/rankn_float_classify_v1/compose.py --output /absolute/fresh/output` to reconstruct the entire ancestry and validate the complete inverse.

## Recovery and verification status

The implementation, profile, all 18 HIA source files, and all six classification test programs were recovered byte-for-byte in the persistent ai395 checkout after the original execution environment disconnected. Their pre-disconnection hashes match exactly. Full ancestry reconstruction in the persistent checkout completed successfully and reproduced the complete source hash above.

The original local standalone run completed the 564-input, 3,384-call comparison against the fixed PyTorch reference, all 11 compared fields, physical replay, 106 rejection transactions, 60 retained-view calls, and 12 real allocation failures with 12 same-process smaller recoveries. Two fresh standalone builds also completed. The raw local files were lost when the transient environment reset. This directory does not recreate those lost reports or use them as retained qualification evidence.

Fresh reference collection and final-image reruns have completed in the persistent workspace. The final image combines this source with the empty-tensor repair. Its own 564-input / 3,384-call qualification, all eleven output fields, complete physical replay and original controls pass. The independent [final-image adapter and retained reports](../../../tests/rankn_float_complete_classify_v1/README.md) bind source `33b011029198fe8d4101315839be541b3e21343d5e3315472c4220249f5ce3cf` and ELF `80a620e5c8270e3d5577106617f619f1b82f5b62bce4c269c436e2833af5024c`; they do not inherit standalone results.
