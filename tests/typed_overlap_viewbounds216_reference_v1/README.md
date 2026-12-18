# Fixed Torch reference for altered views of overlapping leaves

This is a new **reference-only population**, with 216 cases and 648 planned backward calls. It does not replace the original overlap108 population and does not qualify candidate 2954.

The ordinary Python producer has been generated and syntax checked. A real source-only job completed with exit 0 and complete stdout/stderr EOF. **Torch and HIA numerical execution remain pending.** The root coordinator owns the later unique reference launch.

## Population

Six unchanged original leaf layouts are used: pair collision, row broadcast, holey four-way collision, rank-six binomial counts, rank-six collision with tail holes, and rank-six all-zero broadcast. Every leaf retains exactly its original physical capacity and one-element storage offset.

Each leaf is tested with six direct views:

| View | Shape / strides | Storage offset |
| --- | --- | --- |
| Full physical span | `[extent] / [1]` | Original base offset |
| Last visible address | Scalar `[] / []` | Base + extent - 1 |
| Before the base | Scalar `[] / []` | 0, in original leading padding |
| After the base span | Scalar `[] / []` | Base + extent, in original trailing padding |
| Another-rank broadcast | `[2,3,1] / [0,0,0]` | Original base offset |
| Another-rank empty view | `[2,0,3] / [3,3,1]` | Original base offset |

All requested physical addresses fit the original Storage. Some are holes or padding outside the leaf's logical address set. Such addresses are deliberately retained; no extra padding is inserted and no result is assumed.

Each geometry has Half/BF16 and positive-integer, mixed-special, and signed-zero patterns. Two preserve-format clones retain gradients. All three backward calls and the clear after the second call are preserved, with complete current/held tensors, Versions, physical Storage, and unchanged inputs.

The original Storage data-pointer matrix is preserved. A separate `same_storage_cdata_identity` matrix records StorageImpl identity, because distinct empty storages can share a zero data pointer.

## Exact source ancestry and reference custody

The basis is the complete executed 13,166-byte overlap108 producer, SHA256 `31f029b2d0c478fe75b9147afab692b89b551547c11a1276f2463df85dc98c5b`. Nineteen exact transformations reverse to the entire basis. The source checker independently reproduces the full forward bytes.

The original whole official wheel identity, all seven complete loaded core-file checks before and after, AVX2/single-thread settings, source immutability, tensor observers and error capture remain. This is selected-file reference custody, not a claim that all files in the reference environment have been qualified here.

The recorded prefix and wheel paths are the existing fixed desktop inputs. The producer writes to one new `/tmp/heptatorch-typed-overlap-viewbounds216-reference-c10d-v1` directory and rejects an existing output. Do not run it automatically as part of source checks.

The exact executed derivation helper can be rerun with an absent `--output` path when the sibling basis file is present. Its output is source material and metadata only; it does not import Torch.

Complete population, transformation ledger, original job request/launch/terminal/streams, and whole-file readback evidence are in `reports/typed_overlap_viewbounds216_reference_v1`.
