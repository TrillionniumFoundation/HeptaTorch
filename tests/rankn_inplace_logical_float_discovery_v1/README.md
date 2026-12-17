# Actual floating `logical_not_` discovery

The fixed Torch 2.15.0+cpu oracle completed all **226 recipes, 238 operator rows and 476 in-place calls**. The complete capture contains 436 successful calls and 40 refusals. Its actual process finished in 30.654082 seconds with both stream EOFs, empty stderr, no descendants and no resource violation. The outer process took 30.773344 seconds. The original eight input files were identical before and after execution.

The population covers F32 (HIA dtype 0), F64 (4), F16 (5) and BF16 (6). It includes signed zero, infinities, quiet and signaling NaNs, subnormals, scalar inputs, vector boundaries, rank 16 and 64, transposes, holes, nonzero overlap, zero strides, empty tensors, shared storage and alias survival after parent release. Both F16 and BF16 include every one of their 65,536 raw input words. There are 194 noAD recipes and 32 separately recorded graph-boundary recipes.

An independent reader checked every original row and every complete physical/logical snapshot. It also interpreted the complete 1,069-byte `rankn_inplace_logical_float_value` HIA scalar body, with all 21 instructions accounted for, over 265,944 logical stores. All 476 observations and 2,605,664 compared physical bytes agreed. The model preserves zero/nonzero-stride admission, sequential overlap, the original storage shape/strides/offset, exact output zero/one encodings, and one shared Version increment per successful call, including empty inputs. The reader performed no Torch or native execution.

The actual floating `bitwise_not_` calls all rejected, including empty tensors: 24 calls across four dtypes and three input geometries. Expanded and all-zero-stride nonempty `logical_not_` inputs accounted for the remaining 16 refusals. Every refusal retained the complete input and alias snapshot.

## Graph boundary that remains outside the proposed noAD native contract

All 64 `logical_not_` calls in the 32 graph-boundary recipes succeeded in Torch. The 24 recipes whose actual input required gradients retained their `requires_grad` flag and prior `grad_fn`; the eight detached inputs retained the original leaf's shared storage and Version. This capture observes forward state only. It does not establish a backward rule, a saved-tensor version policy, or native autograd compatibility. The proposed HIA branch's explicit status-5 refusal for `requires_grad=True` remains an unsupported domain and is not a corresponding Torch refusal.

## Exact producers and resource profile

The Python files here preserve the actual executed source bytes and their literal execution paths. The complete original 11,133-byte observation helper is pinned by SHA256 `1f47c0bcb5ca71db1a33e71e4d0d82ed2b39fd2a28bb687bda87b9eb3a3f66fd`. The new resource wrapper differs from the original small-discovery wrapper only in its explicit repository path and the new schema/scope strings; a complete reverse transformation restores every original byte. Limits remain 640 MiB startup disk, 1 GiB startup memory, 512 MiB running reserves, 64 MiB output cap, 56 MiB early stop, 0.25-second sampling and 300-second timeout. The measured peak owned RSS was 443,215,872 bytes; output used 2,625,536 allocated bytes.

The preparation-only v1 source check rejected one extra terminal line feed in the new resource wrapper. The original files and failed stdout/stderr remain in the checkpoint; v2 removes exactly that line feed before the first Torch execution. An auxiliary archive reader initially rejected the archive's valid 512-byte tar padding. Its failure remains recorded, and an independent v2 validator checked every member plus the bounded zero padding, gzip CRC and EOF without changing the archive or any observation.

## Complete custody and scope

The private checkpoint `HeptaTorch_Inplace_Floating_Not_226_476_Actual_Discovery_20261216.tar.gz` is 963,488 bytes with SHA256 `0338718d2b334ced05829d0fc4349c3879fa523b658e41f4ff8ade91b052db49`. Its 47 PAX members preserve 46 original files, including all actual observations, cases, producers, process/resource streams, failed preparation records and independent-model results. Four saved files were independently materialized and checked in full, including every original member's SHA, mode and unchanged source identity; the final custody proof was also saved and independently read back.

This package grants actual-reference and independent-model evidence only. It does not grant HIA native qualification or claim full PyTorch coverage. Production source changes and subsequent backward experiments are separate work.
