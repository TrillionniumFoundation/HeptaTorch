# Native F64 SGD with binary64 learning rates

This source capsule adds native command `60130` for a full binary64 learning
rate. Public `heptatorch.optim.SGD` uses it for F64 parameters, preserving
scalar values such as `0.1`, `1e-3`, and finite rates outside the binary32
range. The parameter update, gradient lookup, strided Storage access, and
version mutation execute in HIA. The public F32 route keeps command `9`.

The earlier F64 command-9 route widened a binary32 learning-rate word before
the F64 update. This capsule gives F64 a separate versioned command and keeps
the original command-9 body unchanged. It also permits an existing gradient
to update a leaf after `requires_grad_(False)`.

## Build

From the repository root on Linux x86-64 with Python 3.12 or later:

```sh
python3 -I -S -B tools/current_runtime/sgd_f64_scalar64_v1/build.py \
  --output /absolute/new/sgd-scalar64
```

The default input is the original published scientific packet, selectively
restored by the [joint developer materializer](../joint3892_developer_v1/README.md).
An existing verified archive can be supplied with `--archive`, or the packet
directory with `--packet`. The entry first reconstructs the exact
[GELU/F64 joint parent](../gelu_f64_joint_v1/README.md), then composes this
source and cold-compiles all 31 units.

An already completed joint-parent build can provide its verified source and
native toolchain:

```sh
python3 -I -S -B tools/current_runtime/sgd_f64_scalar64_v1/build.py \
  --parent-build /absolute/path/to/completed-gelu-f64-joint \
  --output /absolute/new/sgd-scalar64
```

This still starts 31 native compiler processes and one native linker process.
All objects are freshly compiled. The complete image, all 31 object products,
source, manifest, compiler, linker, stack accounting, and actual external
relocations must match [expected-products.json](expected-products.json).
Each output directory must be new. Requests, stdout, stderr, and terminal
records remain available after a failed phase.

| Output | Contents |
| --- | --- |
| `candidate/basis/tools/current_runtime/source/` | Complete aggregate, manifest, and 31 compilation units |
| `candidate/source-report.json` | Full-body preservation and unchanged resource limits |
| `cold/` | Fresh object files, native executable, process records, and build report |
| `relocations/` | Census of actual ELF object external relocations |
| `report.json` | Overall build result and pinned product identities |

The build entry does not execute tensor numerical tests. The protocol and
independent Torch differential suites below provide separate evidence.

## Native source change

`apply.py` requires the exact 3,858-function joint-parent source, manifest,
and builder. It adds two functions and changes only the top-level command
dispatcher. All other 3,857 parent bodies remain byte-identical. The inverse
dispatcher check reconstructs its complete original body.

`f64sgd_scalar64_step_v1` derives from the original `f64sgd2971_step` through
five checked substitutions: its name, the finite-value bound, the signed-zero
word, leaf tracking-flag admission, and the direct binary64 scalar read. The
original gradient and layout admission, Storage writes, F64 arithmetic,
version capacity checks, and update loop are preserved.

`sgd_scalar64_command_v1` checks the schema and reserved words, resolves the
owned public handle, requires F64, and calls the new step. The command uses
the existing ordinary atomic frame. See [PROTOCOL.md](PROTOCOL.md).

| Function | Placement |
| --- | --- |
| `f64sgd_scalar64_step_v1` | `scan3920v1_22` |
| `sgd_scalar64_command_v1` | `scan3920v1_28` |

The existing module dependency order and all fourteen native limits remain
unchanged. Only these two units change; every other unit retains its exact
source bytes. The build verifies the complete source partition and dependency
DAG before launching the compiler.

| Product | Value |
| --- | --- |
| Core functions / compilation units | 3,860 / 31 |
| Blocks / instructions | 39,563 / 177,073 |
| Source SHA-256 | `727cb1b5bc0447a77dec3b7ac353779956ca76d21918a3113dd37530d79d97d5` |
| Manifest SHA-256 | `1e8fc8fb47057ac5947847a152c6d1f75b4fa9a615bf1f445d5dd6ee64e4860f` |
| Native SHA-256 | `828fbac5e34f94d353310a9852c1b50faed88418490418dd65405f2f46fbdb65` |
| Actual ELF external relocations | 32,519 of 32,768; 249 positions remain |
| Maximum stack path / required stack | 388,944 / 393,040 bytes |

## Validation

Two independent cold builds produced the same complete image and all 31
object products. The initial run completed in 51.755 seconds; the replay
through the frozen-product gate completed in 88.400 seconds. Their complete
build records, actual ELF census, and protocol wire capture are retained in
[execution-records.tar.gz](validation/execution-records.tar.gz). The readable
[evidence index](validation/index.json), [source report](validation/source-report.json),
[replay report](validation/build-replay.json), and
[25/25 protocol result](validation/protocol.json) bind those records to the
image above. Both builds used 31 fresh object compilations and one fresh link.

The raw protocol suite executes the native image directly through the public
transport:

```sh
python3 -I -S -B tools/current_runtime/sgd_f64_scalar64_v1/test_protocol.py \
  --binary /absolute/path/to/sgd-scalar64/cold/heptatorch \
  --output /absolute/new/sgd-protocol
```

Its 25 checks cover schema and reserved-word errors, wrong dtype, invalid and
stale handles, ordinary nonleaf rejection, NaN and infinity, negative rates,
both mixed F32/F64 and F64-only failed-frame rollback, session recovery,
binary64 precision, tiny and large rates, both signed zeros, disabled leaf
tracking with an existing gradient, absent gradients, and defined empty
gradients. It compares complete parameter bytes and metadata across failures,
then requires a clean native EOF and zero exit. The capture records the exact
runner, client files, image, and complete request/response frames.

The [public SGD differential suite](../../../tests/python_sgd_f64_v1/README.md)
compares 82 trajectories and API scenarios with an independently executed,
pinned Torch 2.15.0 CPU process. Its numerical policy requires exact complete
tensor and gradient bytes. It includes scalar through rank-four parameters,
transposed, offset, and stride-two leaves, empty gradients, mixed dtypes,
multiple groups, state restoration, closures, and forward/backward training.
On the exact image above, all 82 cases passed across 6,460 complete native
frames. The separate mapped original-SGD regression suite passed 25/25 across
734 frames, preserving 23 original cases and explicitly mapping the two
changed F64/rate-admission cases. These outcomes retain the original exact
comparison policy and the fixed Torch oracle.

The source retains the bounded F64 SGD domain of its parent. The public
optimizer exposes plain SGD on rank-zero-through-four leaf parameters.
Momentum, weight decay, other optimizer families, unrestricted layouts, and
the complete PyTorch contract remain separate work. This capsule does not
close the full rewrite gates.
