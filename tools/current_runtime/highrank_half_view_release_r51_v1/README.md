# High-rank half named-view row retention

The integrated full35 native image completed the original 408 and 409 forward,
graph and backward observations without recorded field differences. The second
case then failed while releasing its tracked Float16 permute Tensor. The exact
request was opcode 147, mode 1, action 5; the native response was status 9.

An independent native replay reproduced the first 3,246 original frames with
identical responses. Immediately before the failing release, physical dtype
metadata, the complete rank-N descriptor, the owned-graph probe and the live
ownership audit all succeeded. The release was rejected, and the following
ownership audit still succeeded. This isolates an atomic row-release rejection
on an otherwise admitted graph state.

This package extends one complete HIA function:
`unifiedhalf2876_previous_tensor_row_release`. Its existing typed-view selector
and private-reference guard remain unchanged. If its legacy typed-view
validator rejects a rank greater than four, the new branch calls the existing
complete `stridedretain60025_chain_depth` validator. Only a valid chain can
retain the row while other owners still reference it. That validator checks
geometry, the saved axes and root relationship, generation ordering and the
complete incoming-reference census. Low-rank rejection behavior is unchanged.

The change adds seven instructions and two blocks, without new functions,
imports, client changes, arithmetic changes or altered reference accounting.
It is based on the exact `full35-v1` source, independently of the separate
seven-helper leaf-gradient development candidate.

The actual SOURCE run in `full35-view-release-v1` exited 0. All 64 original
units, all 14 limits, native SSA capacity, declaration uniqueness and the
complete 110-file forward/inverse checks passed. Its report has 52,995 bytes
and SHA-256 `60fdae98433405762182166fede1e830b6ffee84ce040388849d799a69ea2565`.

```sh
python3 -I -S -B tools/current_runtime/highrank_half_view_release_r51_v1/SOURCE.py \
  --base-assembly /absolute/full35/candidate \
  --base-index /absolute/full35/STATIC_SOURCE_INDEX.json \
  --output /fresh/absolute/highrank-view-release
```

## Actual native regression result

The fresh original 64-compiler-plus-link build passed in 64.9869 seconds with
all original limits, no reused objects and unchanged indexed inputs. The
16,756,736-byte image has SHA-256
`78a88c04995f0e5a84887599a9d8457eacbb27b5a0537173b139636367c1fc50`.
The final source contains 4,456 functions, 44,299 blocks and 211,425
instructions.

The unchanged original observer completed case 409, including its previously
failing release, with zero strict field differences. Both clients then
completed all 12 original representative cases 408–413 and 606–611: dense,
strided and empty Float16/BFloat16 sources at ranks 5 and 6 converting to
Float32. Each run retained complete forward and backward observations,
successful wrapper releases, the final ownership audit and byte-identical
whole request/response replay in a fresh native process. No observation or
release was skipped.

The independent leaf-gradient pressure probe also passed all 12 cases per
client: both half dtypes, ranks 5, 6 and 64, and dense/empty tensors. All 72
backward calls, exact gradient bytes, versions 1/2/3, repeated queries,
release/republication checks, live-gradient audits and clean final audits
passed on this image.

The fixed image additionally replayed all 3,246 requests preceding the old
release failure with identical responses. It then received the same six
diagnostic queries. Only one of the 3,252 complete response frames changed:
the original release returned status 0 instead of status 9. Metadata and
owned-graph queries remained identical, and the post-release audit passed.

`NATIVE_EVIDENCE.json` and `NATIVE_EVIDENCE.zlib.b64` preserve all 300 whole
record files. The 3,532,785-byte encoded archive decodes to 53,941,694 bytes.
It includes source/index/recipe records, the actual fresh cold-build records,
the original and pressure runs, their complete wire streams and replay,
the failing parent diagnosis, and the retained cleanup receipt for already
verified cold-build temporary files. It does not claim to retain the deleted
object files or duplicate source snapshots.

```sh
python3 -I -S -B tools/current_runtime/highrank_half_view_release_r51_v1/verify_native_evidence.py
```

The verifier checks every complete archive member, source/image/client
binding, 64 compiler and one linker completion, original resource limits,
clean native terminals and exact wire replay. It independently reloads the
frozen original3043 reference and original strict comparison function and
recomputes the 12-case comparison for each client. It also verifies that the
fixed diagnostic replay differs from its parent in exactly the formerly
failing response frame. Its actual result is `PASS_VIEW_RELEASE_NATIVE_RECORDS`.
The verifier itself executes no native image or numerical fallback.

The complete original196 comparison is tracked separately. This package's
bounded regression evidence does not claim original196 or full PyTorch
qualification.
