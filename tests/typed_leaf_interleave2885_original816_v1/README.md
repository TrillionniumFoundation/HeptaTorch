# Original 816 populations on actual 2885

This adapter executes all eight original populations against source
`68dbaa4ec0e2c7aefdf76dd6997feff61c288c7fafd2a1533da401a2f45ed071`
and ELF `42c89d47d9e7f75226b8bd3825b7ddb23454cba4c10ff3d08a790c5969977e02`.

The immutable input basis is `HeptaTorch_Overlap2848_Original816_CompleteInputs_v2.zip`,
854,508 bytes, SHA256 `39a2cb281d72af2a1d795ae9914b3894e70498329a7a86942ec6429e75eed738`.
Its full 189-entry manifest, 158 files, 61,620,374 original bytes and all modes were
read back before adaptation. This is a direct 2848-basis-to-2885 adapter. It does
not reconstruct the later desktop 2849 wrapper or restart the unresolved desktop
2876 execution.

`prepare-inputs.py` preserves 154 files byte for byte. It changes only the complete
build binding, four fields of the population manifest and explicit profile labels
in the two outer wrappers. Every changed wrapper has a complete reverse transform;
the old complete binding remains in the preserved basis. The eight original
population supervisors, fixture assertions, reference files, process reader and
Owner reader are unchanged.

The population is special48 + strided72 + rankn96 + zero_rank72 + zero_axis120 +
inline_view216 + outer_nan96 + multiplezero96 = 816. Each group keeps the original
values, Version, retained gradients, physical Storage, canaries, Owner tables,
release and cleanup checks. Every unique Owner capsule is fully decompressed and
checked for SHA256, exact length, GZIP CRC and EOF after that group completes.

`run.py` rechecks the entire source inverse and complete actual 2885 build before
and after execution: 55 native objects, 56 native processes, 15 original inputs
and all three outer build processes. It uses the original exact-PID/start-time
process supervisor, requires clean exit, both stream EOF, empty stderr and complete
descendant cleanup. The immutable reference files are reused under their original
identities; this execution does not claim a new Torch reference collection.

At the source-preparation publication, the unique cloud execution is in progress.
No numerical qualification is granted by this README or source admission alone.
Its actual terminal and result will be published separately. This finite gate does
not establish a full PyTorch rewrite.
