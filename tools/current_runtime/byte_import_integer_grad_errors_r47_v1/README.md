# Byte-import integer/bool gradient errors

This is one matching-client method correction on the unchanged HIA image from the low-rank permutation package. It changes Session.from_bytes, which is the byte-import path used by the frozen cast/autograd comparison.

For valid byte extents, requesting gradients on bool, uint8, int8, int16, int32 or int64 now raises RuntimeError with the exact frozen reference message: "only Tensors of floating point dtype can require gradients". Invalid byte extents retain their original validation path. Supported numerical construction and native request encoding remain unchanged; unsupported floating/complex gradient paths retain their previous admission behavior. This increment does not claim the separate tensor-constructor exception contract.

## Reconstruct

From a checkout containing this package, lowrank_permute_saved_metadata_r47_v1 and owned_cast_graph_saved_metadata_r47_v1:

    python3 -I -S -B tools/current_runtime/byte_import_integer_grad_errors_r47_v1/materialize.py --output /tmp/heptatorch-byte-import-errors

The output must be new. --parent-package selects an alternate lowrank_permute_saved_metadata_r47_v1 directory. --cast-graph-parent selects an alternate owned_cast_graph_saved_metadata_r47_v1 directory. The reader verifies all frozen parent files, reconstructs all 82 source files and both 14-module clients, applies and reverses the exact whole-method change, and checks recorded actual execution metadata. It does not run the compiler, native binary or PyTorch.

## Actual qualification

The unchanged original 3043 cases, 24 batches, 48 native/replay processes and original 1200-second budget completed with actual exit 1: 128 matched, 2915 mismatched, 5508 field differences. Cases 3025 through 3042 are the only changed observations and all 18 now match. All other observations are identical; zero regressions. Values/errors remain 370/2673 because matching rejection cases are still errors, as required by the reference.

The independent readback consumed all 16,757 recorded artifacts (489,352,918 bytes) and all 2,799 watched inputs. All 96 native/replay request/response files are byte-identical to the parent execution. The 198,038 frames and 12,783 Owner reads are unchanged. Full 18-case before/after observations, raw terminal files, original control forward/inverse records and the initial readback schema failure are preserved here. The full large trace tree remains pinned in the operator workspace; it is not embedded in this source increment.

Native SHA-256 remains 380aacfbe2082456de28d0a60d65a5f870c5f2a9185a4b19fbce3ec45dfaedd3 (16,728,064 bytes). No HIA source or cold object changes. The default runtime profile is not promoted. Full SOURCE admission and full PyTorch qualification remain open.
