# Native SGD maximization, exact arithmetic and reference lifetime

This suite compares public native SGD with the independently installed
Torch 2.15 CPU reference, and separately checks native rejection,
transaction rollback, public-reference cleanup and closure execution.
Tensor computation in the client uses HIA commands only.

## Case inventory

| Matrix | Cases | What is checked |
| --- | ---: | --- |
| Finite values | 156 | F32/F64, both update directions, three rates and 13 layouts, including ranks 0–4, empty tensors, offset views, transposes and stride-two views |
| Special IEEE values | 60 | Signed zero, subnormals, normal extremes, infinities, quiet/signaling NaN signs and payloads, five rates and three layouts |
| Random finite bit patterns | 24 | Deterministically sampled finite bit patterns, 257 elements, contiguous and strided layouts, three rates and both directions |
| Gradient behavior | 16 | Leaf gradients that track AD, gradient graphs, parameter aliases, shared gradients, released/re-published handles, both zero modes, training closures and repeated empty updates |
| Groups, state and rollback | 10 | Mixed dtypes, state restoration, added groups, missing gradients, a disabled F64 leaf, invalid later-group options and four native fault-injection positions |
| Native controls | 20 | Invalid rates/handles/dtypes, large-view ownership at 255/256/257/513 elements, overlap rejection with full rollback, retained F32 guards, gradient mismatch and concurrent steps |
| Original optimizer regressions | 25 | Twenty-two original cases unchanged, plus three explicit successors for newly supported F64/maximize behavior and read-only dtype admission |
| Reference and callback lifecycle | 12 | Public references disappear after release on success/failure, shared groups and cached getters; callbacks may wait for another thread using the same session |

The 266 differential cases require exact parameter and gradient bytes,
version changes, aliases, gradient identities, shapes, strides, offsets,
leaf flags and optimizer state. NaNs are compared by their raw bit patterns,
not by a tolerance or a blanket NaN equality rule. The reference process
and native processes run separately.

## Stored qualification stages

The initial arithmetic image is
`e854c00c855ce6136ebbd031c7e3119e864d55b76b3839b12978eea4272008a0`.
Its source and reproducible cold build are in
`tools/current_runtime/sgd_f32_exact_v1`.

| Stage | Result | Complete native frames |
| --- | --- | ---: |
| Initial exact-byte differential | 266/266 | 28,717 |
| Initial native controls | 20/20 | 976 |
| Initial mapped original regressions | 25/25 | 760 |
| Uniform-owned getter lifecycle on advertised peer image | 12/12 | 1,046 |

The owned-getter lifecycle result uses image
`5f0d7dd71865a00f8854ab1b694ae972ce8c8fc0ad207a89c76016817fc6e064`,
which advertises the `owned_gradient_results` capability. That diagnostic
image was produced by one fresh unit compile and one fresh link using 34
verified existing objects; it is **not a cold build**. This stage establishes
the optimizer lease cleanup and closure behavior on the uniform-owned
protocol. It is separate from the arithmetic image and its cold-build
qualification.

The predecessor has mixed getter ownership: some native gradient getters
acquire a public reference while another path reuses one. Audit alone can
accept a session that still owns leaked references. The stricter lifecycle
suite detected this in 10 of 12 cases on the unadvertised legacy image.
The diagnostic is retained in `evidence/legacy-lifecycle-diagnostic.json`;
the suite does not relabel that legacy behavior as qualified.

Successful optimizer frames on an advertised owned-getter runtime release
every acquired query result in the same frame as the updates. A failed
preflight or rejected mutation frame releases the remaining query leases
before returning the error. The original gradient aliases and bindings
remain intact. Closures execute once outside the session gate; the optimizer
then validates the callback's resulting configuration before updating.

## Evidence

`evidence/initial-execution-records.tar.gz` retains the complete independent
reference, all 266 native observations, the 20 protocol controls, the 25
regression records, raw request and response frames, transport termination
records, the 15-module initial client and exact runner sources. Every archive
member was verified by length and SHA-256 after writing. The adjacent
`initial-records.json` records the archive identity and inventory.

The small JSON reports next to the archive expose the results and their
complete-report hashes. `reference-summary.json` is a summary; use the full
`reference/reference.json` inside the archive as a replay reference.
The initial protocol runner is also archived because the current runner
adds explicit release of owned results in its snapshot helper.

The reference identity binds Torch's exact `2.15.0+cpu` distribution,
distribution metadata, build commit and actual loaded shared libraries
before and after execution. The inventory target and installed wheel build
identities are recorded separately. The reference run sets
`ATEN_CPU_CAPABILITY=avx2`. No claim is made for arbitrary Torch builds or
other CPU dispatch paths.

Every native run pins its executable, client modules and runner sources.
The transport verifier checks all raw frame hashes, response accounting,
clean EOF, empty unexpected stdout/stderr and native exit status zero.
Fault-injection cases require the exact native error and verify recovery.

## Reproduce

### Replay the frozen initial arithmetic qualification

The current public frontend has additional capability gates and uses the
canonical scalar64 opcode `61130` on advertised runtimes. It is a separate
client from the 15-module frontend that qualified the initial `e854c00c…`
arithmetic image. Reproduce that initial result with its archived client,
archived runners and unchanged original expectations:

```bash
python3 -I -S -B tests/python_sgd_maximize_v1/prepare_initial_replay.py \
  --output /absolute/path/to/initial-replay

python3 -I -S -B /absolute/path/to/initial-replay/tests/python_sgd_maximize_v1/run.py \
  --mode native \
  --reference /absolute/path/to/initial-replay/reference/reference.json \
  --binary /absolute/path/to/rebuilt-e854c00c-heptatorch \
  --expected-sha256 e854c00c855ce6136ebbd031c7e3119e864d55b76b3839b12978eea4272008a0 \
  --bindings /absolute/path/to/initial-replay/bindings/python \
  --output /absolute/path/to/new-initial-native-results
```

Run `protocol.py` and `regressions.py` from the same materialized
`initial-replay/tests/python_sgd_maximize_v1` directory, with the identical
binary, SHA and bindings arguments and separate new output directories.
The preparation script verifies the archive SHA, each frozen client module,
the original runner/reference pairing and oracle lock before writing the
new replay tree. It does not execute or certify a new native run.

### Qualify a new runtime and client pair

Create the reference using the independent fixed Torch installation:

```bash
PYTHONPATH=/absolute/path/to/isolated-reference-python \
ATEN_CPU_CAPABILITY=avx2 \
python3 -B tests/python_sgd_maximize_v1/run.py \
  --mode reference --output /absolute/path/to/new-reference
```

Freeze the intended `bindings/python/heptatorch` modules in a separate
directory, then run the numerical matrix:

```bash
python3 -I -S -B tests/python_sgd_maximize_v1/run.py \
  --mode native \
  --reference /absolute/path/to/new-reference/reference.json \
  --binary /absolute/path/to/heptatorch \
  --expected-sha256 FULL_NATIVE_SHA256 \
  --bindings /absolute/path/to/frozen-bindings \
  --output /absolute/path/to/new-native-results
```

`protocol.py` and `regressions.py` accept the same `--binary`,
`--expected-sha256`, `--bindings`, and new `--output` directory arguments.
Use the uniform-owned runtime for the stricter lifetime check:

```bash
python3 -I -S -B tests/python_sgd_maximize_v1/lifecycle.py \
  --binary /absolute/path/to/heptatorch \
  --expected-sha256 FULL_NATIVE_SHA256 \
  --bindings /absolute/path/to/frozen-bindings \
  --output /absolute/path/to/new-lifecycle-results \
  --require-owned
```

All output directories must be new. The finite matrices establish the
specified behavior and boundaries; they do not close the full optimizer
acceptance contract. Momentum, dampening, weight decay, Nesterov,
`foreach=True`, `fused=True`, and differentiable optimizer execution remain
unsupported by this plain-SGD frontend.
