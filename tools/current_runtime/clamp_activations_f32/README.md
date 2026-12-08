# Native F32 Hardtanh and ReLU6

This component extends the exact complete 909-function Half-log/LeakyReLU
runtime with native F32 Hardtanh at its default bounds (-1, 1), ReLU6 at
(0, 6), and their first reverse derivatives. The final candidate contains
**919 HIA functions and 17 independently compiled application objects**.
Allocation, strided loads, comparisons, output layout, graph recording,
gradient masking and owner updates run in HIA. Python coordinates builds and
a separately executed, locked PyTorch observer.

The standalone native gate passed **852 cases, 622 first backwards,
38 runtime controls and 74 source-admission controls** on 2026-12-08.
Two cold candidate builds produced identical objects and ELF bytes.
An additional independent audit passed **176 cases, including 96 retained
view-gradient comparisons**, on the same final source and ELF. These are
finite component results; this component does not close the full-PyTorch ledger.

## Wire contract

| Unary command 3 operation word | Operation | Graph operation |
| --- | --- | --- |
| 65538 (0x00010002) | Hardtanh, min=-1 and max=1 | 59 |
| 65539 (0x00010003) | ReLU6, min=0 and max=6 | 60 |

These are exact 64-bit operation words. Nonzero high bits do not alias either
new selector; the full word goes to the preserved dispatcher. Parameterized
LeakyReLU selector 65537 and round selector 27 keep their original behavior.

The domain is F32, ranks 0–4 and existing native strided views, including
permutations, offsets, gaps, overlap, broadcast strides and empty tensors.
Results have fresh storage and version owners. Unsupported dtypes return
status 7; invalid/stale handles return 1. Saved-input mutation rejects backward
with status 6. Real allocation refusal returns status 3 with transaction rollback.

Only the two stated bound pairs are implemented. Arbitrary Hardtanh bounds,
in-place variants, other dtypes, higher derivatives, a Python nn.Module facade
and accelerator execution remain outside this component.

## Source references and executable oracle

Two distinct repository locks are involved:

- The upstream **source reference** is PyTorch commit
  31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457, recorded by
  compatibility/upstream-lock.json. The source links below refer to that commit.
- The **executable numerical oracle** is the separately pinned CPU wheel
  torch 2.15.0+cpu, whose reported torch.version.git_version is
  d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. Its distribution, archive and
  build identity are admitted by compatibility/pytorch-oracle-lock.json.

These are different commits. This qualification does not claim that the wheel
was built from the source-reference commit or that the two complete source
trees are equivalent. The cited source establishes the implementation rules
being investigated; the expected bytes and observed behavior in every
numerical case come from the locked executable wheel. The reported finite
cases establish behavioral agreement with that wheel under the recorded CPU
configuration. All 11 oracle-provenance checks passed. The observer forces
AVX2 and one thread; this report does not transfer vector-specific results to
another CPU dispatch mode.

Relevant source references:

- [Hardtanh/ReLU6 construction and operand order](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/Activation.cpp).
- [Scalar/vector backward](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/cpu/Activation.cpp).
- [Forward clamp](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/cpu/TensorCompareKernel.cpp).
- [AVX2 clamp bits](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/cpu/vec/vec256/vec256_float.h).
- [empty_like preserve-format rules](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/TensorFactories.cpp).
- [Dense-stride inference](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/ExpandUtils.cpp).
- [Saved-input derivative](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/tools/autograd/derivatives.yaml).

## Exact CPU semantics

Forward uses strict lower/upper comparisons and otherwise returns the original
input word, preserving both zero signs and NaN signs/payloads, including sNaNs.
For an ordered input, backward returns the incoming word only in the open
interval; endpoints and exterior return positive zero. Active gradients pass
through without multiplying by one, preserving their signaling NaNs and zeros.

For NaN input, the observed scalar backward returns the incoming word while
the AVX2 expression masks the contribution to positive zero. The native lane
helper reproduces the 16-element vector prefix and scalar tail using actual
saved-input and incoming-gradient strides. Hardtanh's TensorIterator orders
incoming gradient before saved input, the reverse of LeakyReLU. The new helper
has its own operand order; the predecessor helper is unchanged.

Hardtanh constructs its result through empty_like before clamp_out; ReLU6
uses Hardtanh. Consequently, output layout requires empty_like semantics.
For non-overlapping dense input, including empty and all-singleton tensors,
the implementation copies every input stride, including arbitrary singleton
strides. Otherwise it reproduces infer_dense_strides with stable insertion
order, ambiguous zero strides, size-based tie handling and max(size, 1)
stride products. Sorting compares raw element strides, avoiding byte-stride
overflow on legal huge singleton strides.

Input storage version is saved. Mutating it rejects backward; mutating only
the final public output remains valid. Contributions are owned so fan-out and
repeated backward do not borrow or overwrite incoming seeds.

## Reproducible source and build

The projector reconstructs exact complete909 from the fixed858 source and
validates its full transitive input inventory. It changes only unary,
partial_apply_node, record_body, gradient_direct and
to_original_incoming_describe. The other 904 parent bodies are byte-identical.
Both old dispatchers are retained, and a whole-source inverse recovers every
byte of complete909 in its original function order.

The source contract pins parent/candidate identities, five HIA kernel files,
native helper bodies, build inputs, oracle files and protocol decoders. The
10 added functions include three output-layout helpers. The 74 source controls
reject altered or missing inputs, altered candidates, double projection,
duplicate dispatchers, wrong kernel pins, traversal paths and symlink inputs.
These controls establish source admission.

~~~sh
python3 -I -S -B tools/current_runtime/clamp_activations_f32/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/oracle/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /absolute/path/to/new-clamp-run \
  --oracle-lock /absolute/path/to/oracle.lock
~~~

Output must be new and outside the checkout. The gate builds complete909 and
two complete919 candidates, compares all 17 objects and ELF identities, then
runs the independent Torch observer. Native execution never calls Torch or
host mathematics. The project interface also exposes apply_extension with
complete909 input, project with fixed858 input, and verify for source admission.

| Identity | SHA256 |
| --- | --- |
| Fixed858 parent source | 6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd |
| Complete909 predecessor source | 84a61713f7fe03af421f021f53941ec0e910e89b370acc1e4a73cdb50725462e |
| Final complete919 source | 04fbb49dc6502aa1ff217c8e91d48fdefb293b7b5330e1975045f1ca1058a9bb |
| Final complete919 native ELF | d7ef73c6150ede03d70831d449b1cc63a38f87bd7ce437166d891c8ec376fd9b |

## Qualification matrix

The mandatory finite matrix has **852 cases and 622 first backwards**:

| Matrix | Cases | Backwards |
| --- | ---: | ---: |
| Original 97 strided geometries, both operators and grad modes | 388 | 194 |
| Four appended huge/singleton/empty-stride regression geometries | 16 | 8 |
| 14 direct shapes, including vector boundaries and empty tensors | 56 | 28 |
| 32 exact boundary/special words with four scalar seed words | 256 | 256 |
| All-NaN direct inputs at vector prefix/tail boundaries | 56 | 56 |
| Independently strided input/seed pairs and conflicting permutations | 80 | 80 |
| **Total** | **852** | **622** |

There are 101 strided geometries in the final matrix. All original 836 cases
remain present; the layout repair added 16 regression cases without changing
the oracle's expectations. The new cases include shape (1, 2, 17), strides
(2^61, 32, 1), offset 1, as well as dense, middle-singleton and empty variants.

Each case compares physical/logical bytes, shape, strides, storage/version
ownership, input preservation and terminal owner counts. Every backward
compares all gradient bytes. Direct leaves prevent view scatter from hiding
sNaN or zero differences. Independent retained-view-gradient witnesses provide
an additional check before root-gradient scattering.

The 38 additional runtime controls comprise round4, LeakyReLU2,
saved-version2, retained-input/strided-seed2, fan-out1,
composition/output-mutation2, dtype-refusal10, noncanonical-word4,
stale-handle2, actual-allocation-recovery4, predecessor-refusal4 and
predecessor-terminal1. Resource controls cover both operators and both grad
modes using the original 8,192-element gapped view. A native child receives
an actual RLIMIT_AS limit: refusal must leave owners intact, the identical
request must recover after restoring the limit, and AD recovery must
backpropagate.

## Observed failures and final result

The development record preserves both implementation failures and the first
independent audit harness error:

| Run | Observed outcome |
| --- | --- |
| Component v1, 916 functions | Numerical FAIL: shape (2, 1, 3) returned strides (3, 3, 1) where Torch returned (3, 1, 1). |
| Component v2, first 919 source | Native compiler refusal: duplicate SSA name stride_offset. No numerical qualification was performed. |
| Component v3, final 919 source | PASS: two identical cold builds, 852 cases, 622 backwards, 38 runtime controls, 74 source controls. |
| Independent audit v1 | Harness FAIL after 40 completed cases: a leaf-only getter was used for a retained view gradient. |
| Independent audit v2 | Numerical FAIL after 56 completed cases: huge-singleton output strides. |
| Independent audit v3 | PASS: 176 cases and 96 retained-view-gradient comparisons on the final source/ELF. |

The layout defect was repaired in HIA, and the duplicate SSA name was corrected
before the successful final cold builds. The failed outputs are retained as
failures. The independent 176-case audit supplements the required 852-case
matrix.

## Evidence and boundary

The complete component run directories, independent audit runs and scripts,
source inputs, original watched README bytes, compiler/linker, object files,
native ELF, wire streams, expected-byte files and provenance are being
published under evidence/native-execution-20261208. Its manifest and split xz
archive preserve the original bytes. The accompanying verify_archive.py
checks the full archive, every member's size and SHA256, source/input pins,
cold-build identities, required counts and preserved failure outcomes using
only Python's standard library. That readback check does not rerun Torch
or native qualification.

The standalone component CI records inherited29_reexecuted=false. The
separate clamp_activation_integration gate owns execution of the inherited
29 suites and this component matrix on the same complete919 images; its
actual report determines that shared-image result.

This projection does not replace canonical800 or close the full-PyTorch
ledger. Arbitrary ranks/dtypes, frontends, accelerators, distributed execution
and other full-system contracts remain outside this finite component.
