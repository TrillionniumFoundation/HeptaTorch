# F64 CopyBackward native source component

This component adds F64 CopyBackward for an initially untracked destination and a tracked F64 source to the fixed CopyBackwards public-client baseline. The implementation is HIA, with eight existing functions changed and no new native functions. It also reuses the already published SGD self-multiplication dispatch correction.

## Native behavior

The typed graph validates the complete Copy node, including both operand slots, rank and broadcast geometry, history order, all reserved descriptor words, owner references, and the existing DAG bound. The source VJP uses eight-byte F64 loads and stores. Broadcasted copies reduce the incoming gradient into an independent tensor with the original source geometry. CopyBackwards has its public class and name.

The supported source and destination have dtype float64, rank at most four, and at most 256 elements under the original guards. Existing tracked destination history and self-copy history remain open and are not admitted by this component. The current 16-node F64 graph bound remains unchanged. The default runtime is not promoted by this scoped component.

The source has 3984 functions in 42 units and 32608 external calls. All 14 original compiler and linker limits are preserved. A cold build executes 42 compiler processes and one linker, with no reused objects.

## Exact parent

Restore the complete 60-file source candidate from commit `99aed118a1836597469db0cbd404c15e1df25646`, scope `tools/current_runtime/copy_gradfn_r43_v1`. `BASE.json` binds every file, including the embedded client. The explicit 13-module public client in this component is independently pinned in `EXPECTED.json`. Parent membership, complete file bytes, function ABI, owner order, unit imports and exports, and the inverse of every changed function are checked by `apply.py`.

## Reproduce

Use the pinned compiler and linker in `EXPECTED.json`. Choose fresh output directories outside the parent and this package.

```sh
python3 -I -B -S build.py --parent /path/to/copy-gradfn/source/candidate --compiler /path/to/stack-module-compiler --linker /path/to/stack-linker-session --output /path/to/f64-copy-build --inputs-sha256 b25e0da6dd3907798ce1a37d6f9b63c2f8da150268cb72749b64f154c8f36543
python3 -I -B -S tests/run.py --build /path/to/f64-copy-build --output /path/to/f64-copy-tests --inputs-sha256 QUALIFICATION_INPUTS_SHA256
```

Replace `QUALIFICATION_INPUTS_SHA256` with the SHA-256 of the published `QUALIFICATION_INPUTS.json`. The test input index also binds the source input index.

The public runner executes the original 52 Copy compatibility cases, the original 22 F32 Copy backward cases, and the 14 F64 initially-untracked-destination cases derived from those backward cases. The recorded references are complete results of actual PyTorch 2.15.0 executions. The F64 cases cover scalar, rank four, row/scalar broadcasting, noncontiguous and expanded source, empty tensors, clone and multiply sources, released sources, repeated backward, and negative-zero seeds.

The original gradient, metadata, error, owner and lifetime comparisons, all 84 descriptor words and eight owner-table words, released-handle checks, and full wire/raw-owner replay remain in the bundled probes. The public controller derivation changes only the exact cold-report status binding, with its original body and complete inverse supplied alongside it.

Earlier failures remain part of the development evidence: the first F64 candidate passed 13 of 14 extended cases, with self-multiplication failing before copy; the published self-multiply dispatch correction closes that setup failure. The extended 14-case suite is finite qualification, not full PyTorch coverage.
