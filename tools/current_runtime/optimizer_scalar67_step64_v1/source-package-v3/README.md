# HTOPT067 step-word source successor v3

This immutable packet preserves v2's actual compiler rejection and corrects only the new integral-exponent validator's missing `effects(trap)` declaration. Its checked shifts require that effect. The complete originally failing unit compiles with this single declaration change; original source, empty failed stdout, process receipts, successful object and all complete source bodies are preserved.

The original project and partition programs executed successfully on v3, producing 31 units. The independent two-build request retains the original 1200-second phase budget, 3600-second outer supervision, 32768 relocation bound, object bounds, 16 MiB image bound, and 66 whole-product comparison. This packet grants source/partition and focused compiler qualification only. No v3 full native image or optimizer numerical pass is asserted here. Prior HTOPT064/065/066 paths are preserved by exact original-body aliases; HTOPT067 is a new protocol.

The exponent uses the actual updated F32/F64 step word. Public floating addition can stall at 2**24 or 2**53 while version advances. The new fixed Torch F64 matrix is independently prepared elsewhere; no previous reference is resampled. Full PyTorch parity remains open.
