# Native complex-scalar arithmetic

The live Python package encodes complex scalar literals and reads complex values. The HIA image performs add, subtract, multiply, and divide with a real F32/F64 Tensor and a matching-precision complex scalar, in either operand order. The supported path is untracked rank 0 through 4 real tensors, including the frozen dense, scalar, transposed, offset and empty cases. Complex literals are scalar-only. General complex Tensor broadcasting and complex autograd remain open.

## Run the frozen 64-case matrix

From the repository root, use an isolated standard-library Python:

```sh
python3 -I -S -B tests/python_complex_scalar_v1/run.py --image /absolute/path/to/heptatorch --output /absolute/path/to/new-results
```

The entry requires the exact reviewed image: 13,946,880 bytes, SHA256 `2150572e4ce3d3daeb1cba162a2156373e93edba5e12889580b35672d4c056bc`. Its whole HIA source is `35fce1ae3495b512a0315de1bb6aaeb727244bff967f48aa5867063238905f88`. A baseline 3844 image is rejected before this matrix runs. The default runtime remains 3844 / HTOPT067.

Both frozen runners are retained byte-for-byte. The 32 forward and 32 reverse cases compare values with analytic fractions and frozen PyTorch 2.15.0+cpu observations. F32 absolute and relative tolerances are 3e-6; F64 tolerances are 1e-13. Input words and public geometry are checked exactly. Finite-case agreement does not qualify all signed-zero, infinity, NaN, overflow, underflow, or general complex-division semantics.

The independent reader checks all 64 process terminals and 3,120 recorded frames, binds 320 Tensor observations to public metadata and value responses, and checks the ten live binding files against the recorded inputs. It starts no native or Torch process. For an existing complete run:

```sh
python3 -I -S -B tests/python_complex_scalar_v1/verify.py --matrix /absolute/path/to/results --bindings /absolute/path/to/repository/bindings/python --output /absolute/path/to/new-verification
```

The four original complex-rejection controls remain unchanged in the earlier binary fixture. Their retained raw successor report is FAIL because these four calls now succeed; separate positive cases cover the new behavior. The original 32 real/AD cases and eight other rejection controls still pass. This increment does not qualify source33, original35, all declarations, or any full-subsystem gate.
