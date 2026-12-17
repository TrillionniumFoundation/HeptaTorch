# Exact 3204 parent and paired 3205 cold build

This isolated gate starts from the immutable main commit
efc7dff6c52bcc0021f2aaa618b54f226c55f02d. It calls the unchanged source-validation
package, reconstructs registered3128 and the exact main3204 aggregate, and then
constructs the bounded F32 rank-one, count-five-through-seven successor.

The gate uses the original fixed Hepta f33d8da316de8fdf27b504371f1a5310997ff548
bootstrap, input32 tool producer, image16 tool producer, partitioner, portable
builder, stack inspector, and process supervisor. All 625 baseline files
(26,597,518 bytes) are read and copied in full. The 16 current source producer and
source-validation files remain separately pinned. No historical continuation
checkout is overwritten.

The original 3204 manifest and all 187 recorded products are reproduced from the
actual complete parent. Its 60 original units and decoded stack record must
match the complete recorded build. The 3205 unit count, aggregate digest, native
digest, and product count are obtained from the actual original tools; no
unobserved candidate digest or unit count is inserted into the contract.

The two candidate builds use different fresh directories. Every source, object,
stderr, request, tool snapshot, manifest, and executable is read in full.
The complete product bytes must agree and each paired product must have a
different device/inode identity. All report fields except the independently
timed process observations must agree. Both entire native object sets are
checked again with the original stack inspector.

The original 600-second bootstrap phase limits, 120-second native tool children,
900-second source producers, and 1800-second application builds are retained.
The new outer bootstrap guard is 7200 seconds; each input32/image16 and partition
guard is 900 seconds. The job is bounded at 360 minutes. The image, object,
link-request, stack, parameter, and partition limits are unchanged.

Original three-field bootstrap inputs preserve their recorded mode and complete
physical identity. Only the explicitly selected host executables use the
original regular-file semantics, which allow legitimate hard links. All of their
bytes are retained as separate read-only snapshots. Repository and new output
files retain the source-validation helper's stricter single-link rule.

The original archive reader is copied with only documentation, schema, and
transport-status labels changed. Every ordinary output file is included and
reread through the complete TAR. A transport receipt does not infer build or
application success.

The only successful cold status is
PASS_FRESH_PARENT3204_AND_PAIRED3205_NATIVE_BUILD_ONLY.
It does not execute the resulting HeptaTorch application or Torch.
Application, numerical, and full-PyTorch qualification remain HOLD. The separate
native/Torch gate must bind the actual paired candidate image and the original
fixed official Torch wheel and AVX2 capability before making any numerical claim.
