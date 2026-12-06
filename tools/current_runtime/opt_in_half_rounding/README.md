# Native F16/BF16 trunc, floor, ceil and frac

This extension implements four CPU Half operators through the existing
native binary interface:

| Command | Unary operation | PyTorch operation |
| --- | --- | --- |
| 3 | 19 | `torch.trunc` |
| 3 | 20 | `torch.floor` |
| 3 | 21 | `torch.ceil` |
| 3 | 22 | `torch.frac` |

The HIA dispatcher selects F16 and BF16, validates the input token, and
preserves every other dtype and operation route. The native body allocates
independent Storage and Version objects, computes the output layout with
the existing pointwise iterator, and accesses logical elements through
stride-aware native loads and stores. It accepts the runtime's rank 0–4
Tensor contract, including empty tensors and publicly constructible dense
permutations. Existing shape, storage, transaction and allocation bounds
remain enforced by the native primitives.

The arithmetic widens an input word with the existing HIA Half decoder,
executes the HIA F32 trunc/floor/ceil/frac primitive, and narrows the result
with HIA code. No Python, PyTorch, C/C++ library or host floating-point
operation executes in the generated runtime. Python drives compilation and
an independent pinned Torch reference.

## Exact CPU bit behavior

The locked comparison profile is PyTorch 2.15.0 CPU, AVX2, one thread.
F16 rounding quiets a signaling NaN while preserving its sign and payload.
BF16 trunc, floor and ceil produce `0xffff` for a NaN even on a scalar
input. BF16 frac uses `0xffff` for a complete 32-element vector group and
`0x7fc0` for scalar tails. The existing native inner-extent calculation and
physical output address select this path for dense permutations as well
as row-major tensors. Rounding preserves signed zero; frac returns
positive zero for either zero input, matching subtraction semantics.

The standalone source contract fixes all 15 reused native function bodies
and the new kernel. Projection preserves every old function except the
unary dispatcher and checks a whole-source inverse. `apply_extension`
supports composition with other extensions whose dependencies have these
same bytes. `qualify(..., source_admission=...)` accepts a stricter
composed-image admission callback so the numerical and ownership checks
can run unchanged on a common runtime.

## Validation

The complete driver passed on the recorded local execution. Two fresh
859-function, 16-object builds produced identical objects and ELF. The
independent observer passed **1,524 cases / 836,896 words**, all eleven
oracle checks, eight real allocation refusal/recovery controls, 48 exact
predecessor route comparisons and complete terminal object reclamation.
All sixteen source-admission rejection controls also passed. A preceding
standalone run reproduced the same complete numerical case records.

| Artifact | SHA-256 |
| --- | --- |
| Complete HIA source | `0f986dba68a9c80367bd308f5c0606c69c95693dc27f7a5b34a2b76e2a0b7076` |
| Native ELF | `14fea507e65292caf6c3c7a604486309c86cd47c9b5559ea49cf0140b298f041` |

[`evidence.json`](evidence.json) retains the result,
[`cases.json`](cases.json) the individual numerical records, and
[`execution.json`](execution.json) the original build, process, oracle and
wire-file bindings. The address-space controls failed on their first
limited request and recovered after the limit was restored; they establish
process resource refusal and recovery without assigning the failure to a
particular kernel allocation. Separate same-frame tests allocate a result
before a later invalid token and verify the complete transaction rolls back.

Run the complete two-cold-build driver with the prepared fixed858 parent
and locked reference installation:

```sh
python3 -I -S -B tools/current_runtime/opt_in_half_rounding/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/torch-env/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /absolute/path/to/new-half-rounding-run
```

The driver checks the fixed parent and tool hashes, rebuilds every native
object twice, requires identical objects and ELF, and executes:

- Every one of 65,536 input words for each dtype and each operator.
- Every NaN bit pattern again in scalar tails, plus rank-zero inputs,
  signed zeros, infinities, empty tensors and vector/tail boundaries.
- Dense rank-two, rank-three and rank-four permutations created through
  the actual public F32 view and preserve-format cast entry points.
- Independent physical output bytes, logical readback, Torch strides,
  fresh Storage/Version, unchanged inputs, retained results after input
  release and complete object reclamation.
- Original predecessor refusal of every new Half operator request,
  transactional rollback after an allocated result, and eight real
  process address-space allocation refusals followed by the identical
  request succeeding after its limit is restored.
- Exact original wire replies for 48 F32, Bool, I64 and F64 routes.

The inherited reference reader checks all eleven locked installation
conditions. The actual report records each check, source/image/object
identity, native process exit, and raw wire transcripts. Failed runs keep
their partial cases and failure traceback. A source projection or oracle
probe alone is not an executed numerical pass.

Half autograd and a direct Half `as_strided` constructor remain separate
implementation work. The extension retains their current entry behavior.
This finite CPU qualification does not close full PyTorch declarations,
derivative declarations, devices or subsystem contracts.
