# r48: native public cast autograd and high-rank no_grad copy

The public F32/F64 `Tensor.to` path now uses the existing HIA cast graph and
adjoint implementation. The previous ordinary command path rejected tracked
F32/F64 inputs before constructing the graph. A second admission fix allows
tracked rank-5..64 inputs to be copied while native gradient recording is
disabled.

The reproducible increment is
[`current96_public_cast_autograd_r48_v1`](../tools/current_runtime/current96_public_cast_autograd_r48_v1/README.md).
It starts from exact image `2604a90d…` and cold-builds
`38d0806b575a2c8ac197b5e385a4f29125ef356a7ce55210e61b70c528c78267`
from 4,433 HIA functions in the unchanged 64-unit partition. Its 16,613,376-byte
image remains within the original 16 MiB limit; all fourteen limits are unchanged.

## Closed measured gaps

The native public cast route preserves dense layouts, handles contiguous
requests and singleton strides, constructs `ToCopyBackward0` for same-dtype
copies, traverses the F32 permutation node, and converts gradients back to the
input dtype. Retained gradients and repeated backward accumulate natively.

A separately reviewed fix validates graph-owned F32 view descriptors after
their public Tensor rows are retired. It retains the existing exact reference
census and geometry checks and requires a retired Tensor token, cleared public
binding fields, one enabled earlier parent, and matching parent identities.
Source/view releases and two independent cast branches then remain valid.

For every rank from 5 through 64, native no_grad copies of tracked F32/F64
leaves and dense strided views preserve their requested layout and create an
untracked result with independent Storage and VersionCounter objects. This
change does not add active-gradient high-rank casting.

## Evidence

On the same cold-reproduced native image, both the matching and canonical
clients pass 272 cast/adjoint cases, 280 high-rank no_grad cases, four IEEE and
copy-contract cases, and 48 independent mode/version/lifetime cases: **604 per
client, 1,208 total**. The base image fails all 16 published small reproductions.
Results and complete compressed native wire traces are included in the package.

The matching client is unchanged. The canonical client only learns the native
tag-25 `ToCopyBackward0` name. All numerical and lifetime operations execute
in HIA. Reference calculations use elementary index arithmetic and scalar IEEE
packing; PyTorch is not executed in these measurements.

The original 3,043-case cast-autograd matrix remains unavailable. Its gate,
active-gradient rank-5..64 casts, other differentiable dtype pairs, arbitrary
mixed operator graphs, and the full PyTorch acceptance gates remain open.
