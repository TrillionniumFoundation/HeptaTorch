# R47: half integer conversion and backward error routing

Two whole HIA function changes extend the fixed public half15 candidate. `half_cast_admit` admits the preserved detached integer conversion route; `dtype_backward_admit` selects the existing missing-gradient error for a valid untracked integer/bool leaf with an explicit same-shape, same-dtype seed. The new branch performs no gradient or descriptor writes. All 28 matching and canonical client modules remain byte-identical to the parent.

## Actual results

The unchanged original 318-case observer completed with **94 matches and 224 mismatches**, up from 82 matches. All twelve selected float16/bfloat16-to-bool/uint8/int8/int16/int32/int64 cases match every original field. The remaining 306 observations are byte-identical and no previously matching case regressed. The native observer retains its original exit 1 because 224 cases still differ.

The original 64 module compilations and link all exited 0. Native image `f10b22d7e6b5111e2efc210eacd5d74e830564e48927bc1f2701b874b94680c2` is 16,736,256 bytes and remains below the original 16 MiB image limit. Full collection checked 105,175 protocol frames, 1,891 complete Owner records and six clean native/replay child exits. The original reference, comparer, all population cases and resource limits are retained.

The package contains 43 files (3,043,774 bytes). Its 32 lossless record members preserve 172,121,185 logical bytes, including prior partial failures, original observations and process records. Large raw Owner and wire files remain indexed at their original host paths; they are not represented as uploaded files.

## Reconstruct from a repository checkout

Use fresh output directories:

```sh
python3 -I -S -B tools/current_runtime/lowrank_permute_saved_metadata_r47_v1/materialize.py --output build/half-integer-parent380a
python3 -I -S -B tools/current_runtime/lowrank_half_real_cast_candidate_r47_v1/apply.py --base-assembly build/half-integer-parent380a/candidate --output build/half-integer-parent15
python3 -I -S -B tools/current_runtime/lowrank_half_integer_backward_r47_v1/apply.py --base-assembly build/half-integer-parent15/candidate/assembly --output build/half-integer-verified
```

The final command was executed with the original 300-second / 2-GiB bound and completed with exit 0, no stdin, complete stdout and empty stderr. It reconstructs all 82 source files and both 14-file clients, verifies both whole-function inverses and all 14 build limits, and recomputes the original strict comparisons from the complete recorded observations. It runs no compiler, native binary or Torch. GitHub Actions success is not asserted by this host execution.

The complete source-only inverse is independently checked against every final content identity. Root review read all 43 published blobs, checked each SHA256 and Git blob SHA1, recomputed the namespace and data trees, and checked the exact manifest lock and actual CLI request, witness and full API streams.

## Remaining scope

224 cases in this independent 318-case population remain unmatched. This increment has not been combined with the separate high-rank graph, None-offset or F64 row-release candidates. Full SOURCE admission and full PyTorch qualification remain open. Details are in [publication metadata](r47-lowrank-half-integer-backward.json), [actual CLI records](r47-lowrank-half-integer-backward-cli.json) and [exact upload ledger](r47-lowrank-half-integer-backward-upload-ledger.json).
