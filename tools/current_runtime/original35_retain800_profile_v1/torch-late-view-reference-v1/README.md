# Actual CPU Torch late-view reference

Two new jobs execute the existing Torch 2.15.0+cpu environment at commit
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. No installation or environment
modification occurs. This does not qualify the distinct pinned 31a77...
source revision or upgrade any original Generator131 classification.

## Base construction is significant

The first job uses
torch.tensor([2.,3.,4.,5.,6.,7.], dtype=torch.float64).reshape(2,3).
The intermediate tensor and subsequent views share the original disabled 1D root.
Enabling the intermediate tensor leaves each later view with requires_grad=False.
Its 2 sum and 6 weighted backward calls actually raise; its 6 retain_grad calls
also raise. All original exception traces remain intact. This first report
records gradients before the errors, not an additional post-error snapshot.

The second job directly creates a true 2D root using torch.tensor, with _base=None.
Both [[1,2,3],[4,5,6]] and [[2,3,4],[5,6,7]] are tested. Each population has
14 cases: two slice-sum cases, plus three geometries with/without mutation
and weighted backward/retained double backward. The geometries are
as_strided((2,),(2,),1), transpose(0,1), and as_strided((3,2),(1,3),0).
Every direct-root case also records gradients after completion or exceptions.

Without mutation, late enabling the root makes the view report requires_grad=True,
is_leaf=True, grad_fn=None and version0. Backward returns normally, but root.grad
and view.grad remain None, including retain_grad and two backward calls.

With root.fill_(8) after view creation and before enabling the root, the observed
version is1; the view is not a leaf and has AsStridedBackward0. Slice sum yields
root grad [[0,16,0],[16,0,0]]. Weighted backward with seed[1,2] yields
[[0,16,0],[32,0,0]]. Retained double backward accumulates root
[[0,32,0],[64,0,0]] and view[32,64]. Transpose and equivalent strided layout
agree: one weighted backward yields root[[16,48,80],[32,64,96]].

All28 true-root cases actually complete. The complete reports retain every
state, value, shape, stride, offset, version, gradient, warning and exception.

## Complete actual evidence

- v1 job: 1a292010793-774e-b66d, exit0, outer stdout618B, stderr0B.
  Report143917B /518ecd6d638a0728fb2d99072ac83f37c235251e8704d34791d7472ee04aae94.
- v2 job: 1a292035d83-774e-b698, exit0, outer stdout654B, stderr0B.
  Report371162B /2ebfc091bc6d8b02326bc0427e605684861dedcbd072155363164e297c0d04c1.

The archive preserves both entire reports, actual probe/launcher sources,
dispatch requests, child stdout/stderr, complete start/status/stream SDKs,
fixed-version binary-read SDKs and every retained failed read. Interpreter,
Torch module, loaded native extension, installed metadata and PEP610 identities
are embedded in the full reports. Transport failures remain transport failures.

Run python3 -B verify.py --output /new/unused/readback-directory to verify every
publication and archive byte, the full process evidence and recorded semantics.
The verifier does not rerun Torch or transfer old physical custody to restored files.
