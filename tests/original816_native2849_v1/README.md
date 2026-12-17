# Original 816 finite regressions on actual native2849

The source preparation retains all eight original populations: special48, strided72, rankn96, zero_rank72, zero_axis120, inline_view216, outer_nan96 and multiplezero96. Their total is 816 cases. Every original numerical fixture, whole Torch reference, supervisor and Owner predicate is byte-identical.

The original complete 158-file input tree contains 61,620,374 bytes. Its Library ZIP is `HeptaTorch_Overlap2848_Original816_CompleteInputs_v2.zip`, 854,508 bytes, SHA256 `39a2cb281d72af2a1d795ae9914b3894e70498329a7a86942ec6429e75eed738`, Library ID `libfile_fde3_f-f90e719e481c8191b6191d752592610b_8da960a3c0b48191a74898256d846263`.

`prepare.py` reads that complete restored tree and creates a fresh tree. Exactly four paths change: two explicit runtime-target wrappers, the target manifest and the complete independent current-image binder. The remaining 154 files and all original per-population rows are unchanged. All 102 Python units compile with assertions. Each wrapper and the manifest has a complete byte inverse. The current binder is the full separately reviewed `tests/typed_leaf_capacity2849_v1/binding.py`.

The three files beside this README are exact copies of the generated execution profile. The full input directory is produced by running:
```sh
python3 -I -S -B tests/original816_native2849_v1/prepare.py \
  --original /path/to/complete/restored/original816/tree \
  --binding tests/typed_leaf_capacity2849_v1/binding.py \
  --output /path/to/new-inputs
python3 -I -S -B /path/to/new-inputs/tree/run-all.py \
  --build /path/to/complete/actual2849/cold-build \
  --output /path/to/new-results
```

Each group retains the original numerical supervisor and complete native source/artifact reader, adds the independent current-image binder before and after, and reads every unique complete Owner capsule through SHA256, GZIP CRC and EOF. The original process timeouts, clean exits, empty stderr and descendant checks are retained.

The unique actual run is `1a2838b5448-774e-1810`, key `root-original816-actual2849-complete-regressions-v1`. Source admission is complete; numerical execution was still running when these source records were written. No all816 PASS is granted by source preparation, the separate96 result, or any historical result.
