# Native F16 and BF16 exponential over direct views

Public unary operation `3/12` now computes `exp` for no-gradient F16 and BF16
tensors through their actual rank-zero through rank-four strides. The HIA
kernel widens each finite input exactly to F32, executes the existing native
`expf` arithmetic, and narrows to the original dtype. Tensor allocation,
layout selection, traversal, arithmetic and ownership remain inside the HIA
application. It does not call Torch, Python, libc or a host math library.

The complete standalone gate passed against the locked Torch 2.15.0 CPU
wheel with its AVX2 path. This is a bounded CPU implementation and its
standalone qualification. It does not promote the canonical runtime or
close the entire PyTorch declaration, Half differentiation, device support,
or any of the repository's complete system contracts.

## Numerical and layout behavior

Inputs can be scalar, contiguous, transposed, permuted, gapped, overlapping,
broadcast, singleton or empty aliases. The shared descriptor limits remain
262,144 elements per dimension and 16,777,216 elements for a nonempty tensor.
The gate executes a 262,144-element broadcast and preserves the constructor's
refusal for a 262,145-element dimension; there is no smaller exp-specific
capacity.

F16 input NaNs retain their sign and payload with the quiet bit set. BF16 NaNs
produce `0xffff` for both vector and scalar iteration, including complete
31-element row tails and broadcast aliases. Positive infinity returns
positive infinity, negative infinity returns positive zero, and both signed
zeros return one. All finite inputs use the same HIA arithmetic expression;
there are no finite-input lookup tables or result-word patches.

The result owns independent Tensor, Storage and Version objects. Input data
and versions remain unchanged, views survive root release, and results
survive release of all inputs. The actual tests also exercise shared-version
mutation, stale handles, rollback after a successful command prefix, real
allocation failures, and recovery of the identical failed request.

## Complete executed qualification

| Observation | Actual result |
| --- | ---: |
| Numerical and layout cases | 871 |
| Output elements | 969,201 |
| Native versus Torch bit differences | 0 |
| Actual protocol frames | 18,360 |
| Complete 65,536-word input censuses | 6 |
| Independent real-function checks | 947,851 |
| Original predecessor refusals | 72 |
| Mutation and successful-prefix rollback controls | 2 |
| Actual allocation failures and identical-request recoveries | 2 |
| Shared dimension refusal and rollback controls | 2 |
| Retained non-Half dispatch controls | 2 |
| Clean native transports | 7 |
| Native dependency rejection controls | 77 |
| Independent oracle provenance checks | 11 |

The six censuses count every encoding of each dtype exactly once in
contiguous vectors, gapped scalar traversal, and noncoalescible rows of
31 elements. Counts come from the actual serialized inputs. Other cases
include all rank-four dense and gapped axis permutations, both signs of
signaling and quiet NaNs, vector-boundary lengths, offsets, overlapping
storage, zero strides, and empty offsets through the signed 64-bit maximum.
The observer compares both complete physical output bytes and logical reads,
as well as the exact output shape and strides.

An independent 100-digit Decimal calculation chooses the sixteen finite
inputs nearest an output rounding midpoint for each dtype. Each is repeated
at lengths 1, 31, 32 and 33 with strides 0, 1 and 2. Other inputs surround
the independently derived normal, underflow and overflow boundaries.
Native/Torch comparisons remain exact for every case.

### Independently observed real-function differences

Two F16 inputs expose the upstream computation's intermediate F32 rounding:

| Input word | Observed Torch and HIA output | Directly rounded real exp |
| --- | --- | --- |
| `0x1f79` | `0x3c08` | `0x3c07` |
| `0x25cf` | `0x3c18` | `0x3c17` |

The complete run records 294 occurrences of each input, for 588 one-word
differences from the independently rounded real function. These records do
not relax the separate native-versus-Torch byte comparison and do not claim
correctly rounded real-function qualification.

## Source and build identity

The unchanged fixed858 source is extended with the existing empty-F32 and
direct-Half view constructors to form the actual 861-function predecessor.
That predecessor still refuses all 72 original Half exp requests. The new
projector validates 37 native dependencies, preserves the old unary
dispatcher under a separate name, and adds three functions. Removing that
suffix and restoring the dispatcher recovers the complete predecessor byte
for byte. Every unrelated native body is preserved.

The 864-function candidate was cold-built twice into sixteen application
objects. Every object and the resulting ELF matched; no application object
was reused between the two builds.

| Object | SHA-256 |
| --- | --- |
| Fixed858 source | `6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd` |
| Actual predecessor source | `9eb22be0b23ccd48b3c98a66982232111a5c2384182f870951b8fb1acd98f0ae` |
| Final source | `2222eae217c62aefce601c83332a841a30c07bfb162304b743695362df122dd5` |
| Final ELF | `61757cac4e2eab5bdb71c07c49498c5c329cfd8a021bdd775224b4dfe36f6cc8` |

`project.apply_extension(parent)` supports composition with other extensions
whose required dependencies are identical. `qualify.run(args,
source_admission=None)` accepts a separately proved common image while
retaining every numerical, lifetime, original-refusal and resource check.
The standalone result does not qualify a future combined image.

## Reproduce and inspect

```sh
python3 -I -S -B tools/current_runtime/half_exp/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/locked-torch/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /new/absolute/half-exp-run
```

The [execution receipt](execution.json) binds the source, two complete cold
builds and the independent comparison. The
[complete archive](evidence/qualified-20261207/manifest.json) retains all
318 files of the native execution, observer streams, tool inputs and source
snapshots, totaling 118,531,880 uncompressed bytes. Its three downloadable
parts total 4,615,408 bytes with SHA-256
`f8d275cddf1374a6e66eecf0f12b2d7a1e10c9587968625224deadc92d7c11ff`.

Every archive member was read back and checked for its complete byte hash,
size and mode. Repeat that check without extracting or executing contents:

```sh
python3 -I -S -B \
  tools/current_runtime/half_exp/evidence/qualified-20261207/verify_archive.py
```

The [readback receipt](evidence/qualified-20261207/readback.json) proves archive
integrity only. The separate [CI receipt](evidence/qualified-20261207/ci.json)
records the actual native execution and oracle result.
