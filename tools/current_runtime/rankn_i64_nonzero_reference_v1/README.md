# Fixed CPU I64 nonzero(as_tuple=False) observations

This independent finite reference records torch.nonzero(input, as_tuple=False) on the locked CPU I64 wheel. It retains all 1,666 geometry records from the already published cumprod reference and adds five physical zero-density variants per distinct shape/stride/offset/storage-size combination. These are new measurements; no cumprod, count_nonzero, native, HIA-model, or compiler result is transferred.

Ranks 0 through 64, C/transpose/gap/offset/broadcast/overlap layouts, empty and singleton dimensions, padded storage and nonzero offsets are retained. First/last reachable storage-word variants are deliberately named in terms of storage: one nonzero physical word can appear at multiple logical positions in a broadcast or overlapping view. The exact finite matrix and case digest are generated and sealed by the source-only preparer before Torch is launched.

The whole existing 17-field snapshot is unchanged. Output shape, stride, storage offset, physical bytes, logical coordinates, initial Version, view/base identity and Storage relationship are measured from actual Torch. No C-contiguous output or version-zero assumption is used, including scalar and nnz-zero/one outputs. Input metadata and all physical storage bytes must remain exactly unchanged.

Only as_tuple=False is measured. as_tuple=True, out=, non-I64 dtypes, AD, device execution, allocation-point OOM and the complete upstream API are outside this finite reference. The legacy dimensions() function remains only as reconstructable historical source and is not used by the new rows(). No output expectations are computed by the case generator.

All 31 physical predecessor source files are copied under origins/cumprod-inputs and verified byte for byte. The full cases, observer and preparation-controller transformations each preserve a literal complete reverse derivation. The original fixed wheel/inventory lock, 11 source and 12,567 installed-file custody checks, runtime environment and actual exception recording are preserved. This source preparation executes no Torch, candidate ELF, or HIA interpreter.
