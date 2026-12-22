# Tracked F32 expansion through native views

The Python `Tensor.expand` entry now uses native `as_strided` for tracked F32
inputs of rank zero through four when the output rank is at most four. The
native view graph performs the broadcast-gradient reduction. Python computes
shape and stride metadata only.

This repairs the previous native-status-7 refusal for a tracked row expanded
from `(1, 3)` to `(4, 3)`. The existing native expansion command 225 remains
the route for untracked inputs and other profiles. Its zero-dimensional
request now carries an empty payload with a valid in-frame offset, repairing
the former native-status-100 refusal for scalar `expand(())`.

## Actual reference execution

The complete comparison passes **110/110 observations**, across **50 clean
native sessions and 824 complete frames**. It checks scalar and identity
expansion, new leading dimensions, `-1` preservation, empty outputs, rows,
columns, multiple singleton axes, offset inputs, noncontiguous strides and
overlapping views. Both leaf and computed F32 parents have exact gradients,
including a second accumulating backward traversal. Untracked geometry and
invalid-argument cases are included.

The executed image is
`ca20155014c0d2001d93ee39c044925262618a7049c27691c1251ad6029acea7`.
The reference is the repository-pinned `torch 2.15.0+cpu` wheel, build commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. Shape and stride derivation follows
the fixed inventory's
[ExpandUtils.cpp](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/ExpandUtils.cpp).

```sh
python3 -I -S -B tests/python_expand_tracked_f32_v1/run.py \
  --binary /absolute/path/to/heptatorch \
  --torch-path /absolute/path/to/pinned/site-packages \
  --output /tmp/tracked-f32-expand
```

The output directory must be new. The runner checks the exact reference
version/build, verifies the executable identity, records complete requests
and responses, and verifies that the Tensor source remains unchanged during
execution. The full recorded comparison is in
`evidence/native-reference-records.tar.gz`; the compact result and terminal
census are beside it. The initial diagnostic archive retains the old scalar
framing failure and the original reference-fixture failure. The fixture now
copies singleton zero-stride tensors to a contiguous-format allocation before
reading their bytes.

This change reuses the admitted native F32 view/autograd domain. Other dtypes'
tracked expansion, higher-rank tracked expansion and the complete PyTorch
compatibility contracts remain separate native-runtime work.
