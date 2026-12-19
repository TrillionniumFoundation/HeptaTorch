# Tensor objects: complete actual native execution

The public Tensor objects and example were executed from immutable source commit `9e092647f7712a3c0a67fde4d3f136386d3b4f4e` against the admitted 3838 native image. Durable job `1a28f63169e-774e-9417` terminated successfully with exit 0, complete 4,123-byte stdout and empty stderr. All 21 declared cases pass. They contain 341 main-case frames and two additional frames in the cross-session peer; the example contributes 15 frames. All 23 native processes closed cleanly.

The native phase took 5.396997448988259 seconds; the public example took 0.6040756898000836 seconds. These are observed execution durations. They are not performance comparisons.

The examples and cases exercise:

- F32/F64 literal construction, exact F64 IEEE payloads, int64 values beyond 2^53 and bool data.
- Actual shape, stride, Storage, Version, leaf and gradient metadata through native commands.
- F32 and F64 arithmetic, scalar temporaries, broadcasting, reductions and matrix products.
- Native backward, explicit cotangents, gradient accumulation, default Saved release, retained graphs, gradient binding and None.
- Strided views, cloned storage, detached aliases and refusal of a noncontiguous view.
- Linear, MSE and their native derivatives, plus explicit F32 SGD.
- Logical reads across the 1 MiB response boundary and concurrent Python callers.
- Pre-wire rejection of invalid caller data, cross-session operands and unsupported higher-order graphs.
- Public Tensor release, including a gradient Tensor that outlives its leaf.

The [complete original archive](complete-originals-v1/) preserves all 172 declared files and 1,360,119 original bytes: all 358 exact request/response frame pairs, frame indexes, 23 native transport terminals, every case report, both direct phase control directories and the original source payload. Collector job 1a28f6548e5-774e-942d completed successfully and independently parsed every owned frame. The Primary restoration verified the complete gzip CRC/EOF, envelope, and every original byte and file mode.

Restore all original records into a new directory:

```sh
python3 tests/native_python_tensor_v1/evidence/H-actual-v1/complete-originals-v1/restore.py \
  --output /tmp/heptatorch-native-tensor-records
```

Collection and restoration execute no further native numerical work. The original image remains pinned by the actual execution and complete physical admission.

The scope is the public native Tensor interface and these 21 executed cases. Original84, original35 and full Python/C++ PyTorch compatibility retain their own required qualification.
