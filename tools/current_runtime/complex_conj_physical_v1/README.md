# Eager complex conjugation in HIA

This increment implements `Tensor.conj_physical()` and
`heptatorch.conj_physical(input)`. HIA performs the operation. Python validates
the Tensor argument and routes the request without calculating conjugate values.

The completed runtime is 12,060,288 bytes, SHA256
`cd465e1cf3eae5680eb112a898e30770c3140a56d5edffb10f52f6698cb95764`.
Its manifest is 5,967 bytes, SHA256
`77e25ea58c69e24ed3ea6ddad2e875d3c66a7051e21852bbfee0116065274a01`.
The separately observed cold executable is 13,983,744 bytes, SHA256
`4de6e917abca1e8b339dd472034342b2e2d6c18e12ebad04943dea745430057c`.

## Supported behavior

The ABI uses opcode 3 and kind 60122. Before adding it, the executed materializer
checks the complete baseline runtime and all 31 units for any existing use of
60122. Complex64 and complex128 inputs may have ranks 0 through 4, no autograd
tracking, and at most 256 logical elements. Empty tensors are allowed. Existing
legal complex layouts are read by logical element address, including the
strided, offset and overlapping layouts exercised through the existing
real-view and complex-scalar producers.

A complex result has independent storage. The implementation loads both
component words using the original integer-width accessors, toggles only the
imaginary sign bit, and stores both words in a new typed descriptor. There is
no floating-point calculation in the conjugation loop. The frozen cases cover
positive and negative zero, infinity, quiet and signaling NaN words, payloads,
subnormals and empty storage. The actual independent reader also compares the
untransformed input words directly with the frozen fixture.

For a live noncomplex Tensor the method returns the same Python object. The
single fixed Torch capture verifies this identity behavior, including repeated
calls. The original handle check still rejects a released Tensor. This does
not add lazy conjugate views, `real`/`imag` aliases, `resolve_conj`, complex
autograd, or an `out` overload.

## Source and ordinary command boundary

Two old functions change: `command` and `complex_command_refusal_v1`. Two
helpers are added: `complex_conj_physical_forward_v1` in unit 16 and
`complex_conj_physical_command_v1` in unit 28. The other 3,772 old runtime
bodies, the prior whole-function partition and both support units are unchanged.

The first candidate intercepted `command` only. Its cold build succeeded, but
seven existing UA entry functions called the common guard earlier and rejected
the new complex operation. Its actual result was 20/64 functional cases and
12/16 controls passing. The original failed captures remain in the H task root.

The final common guard adds an exact opcode-3/kind-60122 prefix. It performs two
request reads and returns zero only for that pair. Every other request enters
the old `pair_start` block. The complete original block suffix is byte-identical;
the seven UA bodies are unchanged. The command helper checks reserved fields,
uses the original public handle resolver including same-frame references, and
finishes through the original `shape_command_finish` publication/finish path.
Failure does not clear sticky error or add a special error commit.

The final source contains 3,776 runtime functions in 31 units and 31,764 external
call sites against the unchanged 32,768 limit. The original direct builder,
compiler, linker, stack inspector and all 14 resource limits are preserved.
The complete executed materializer is included unchanged. It checks every
baseline product, all definitions/imports/exports, the full module DAG, complete
runtime and unit inverses, unchanged old bodies, and each input's bytes and
physical identity before and after.

`basis/build.py` is the exact original selected builder, SHA256
`7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46`.
Its recovery record describes restoration of already selected bytes after a
temporary-filesystem reset. This is not a new builder or a limit change made
by this feature. It was also compared byte-for-byte with the independently
restored upstream candidate's original builder.

## Completed finite executions

| Observation | Recorded result |
| --- | --- |
| Fixed Torch 2.15.0+cpu reference | 64/64 passed, captured once |
| Original 0468 baseline | 20/64 functional and 12/16 control passes; 48 failures |
| First 97a0 candidate | 20/64 functional and 12/16 control passes; 48 failures |
| Final 4de6 candidate | 64/64 functional and 16/16 control passes |
| Full independent saved-record reader | 80 sessions, 1,964 frames, 2,720 field comparisons, zero differences |
| Original IEEE640 and forward32/reverse32 on final candidate | All 704 cases passed |
| Final cold build | 31 compiler processes and one linker completed under the original limits |
| New Primary source restoration | Exact runtime, manifest and 31 units reproduced; complete original source report and two unit inverses matched |

The independent finite reader requires complete clean terminals, parses every
request/response byte, checks all three live complex storages pairwise, and
checks output readability after inputs and parents are released. Refusals
preserve the input and include a subsequent probe and audit. The fixture and
comparison policy are included unchanged. The reference is the existing Torch
2.15.0+cpu at revision `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`.
Installed-distribution qualification and the older original35 lock are not claimed.

The first 704 controller attempt failed an input-inventory assertion: the
eleventh Python module made the complete registered population 16 while three
old statements still required 15. The final adapter changes those three counts
to 16 and explicitly binds the new image/source/Python files. Complete
controllers, inverse records and original failure stderr are included. The
numerical fixtures, references, four-ULP policy and comparison functions are unchanged.

## Packet and custody boundary

This compact packet includes complete implementation source, original reports
of the source check and finite-reader result, full Python inverses, fixed
fixture/policy, complete producer/controller sources, launch records, preserved
704 failure stderr, and a fresh complete source reconstruction receipt.

The complete cold build record, ELF/objects, final 80-session capture, sole Torch
capture and all 704 per-session streams were last observed complete on H. They
are not contained in this compact packet; their full raw archive is a separate
additive publication. `evidence/observed-executions.json` is a retained
observation summary, not a reconstructed original terminal. Launch records
alone are never used to infer successful exits. The packet reader does not
claim to replay absent streams.

An earlier peer static report at its old Primary temporary path was lost after
a reset. Its known hash and prior observed result are recorded as incomplete
custody. The two helper bodies were recovered from complete earlier tool-output
text and matched their original lengths and hashes exactly. Fresh copies use
new physical identities. No lost physical ledger was reconstructed.

## Verify and reconstruct

Use Python 3.11 or newer. Packet validation starts neither native code nor Torch:

```sh
python3 -I -S -B verify.py --output /absolute/new-packet-review
```

To rebuild all 33 exact source/manifest products, supply the fixed 399156 pair
candidate and original compiler/linker directory:

```sh
python3 -I -S -B verify.py \
  --basis /absolute/399156/candidate \
  --toolchain /absolute/original-toolchain \
  --output /absolute/new-source-review
```

The baseline is reproducible from
`tools/current_runtime/complex_tensor_pair_source_v1` at commit
`0933d2cf94d10cef1f8b53084e625c6891bddc95`, namespace tree
`d5596389f061ea3fdb5b99c195681a326e1ddec4`. Its full source command requires the
fixed 902d construction candidate; its default command validates the packet
only. The dependency record states these inputs explicitly. The repository's
default runtime is never substituted for the required basis.

The full command compares the reproduced source report with the original,
checks all 31 unit products plus runtime/manifest, and checks the exact two unit
inverse report. It does not start a compiler, Tensor process, or Torch process.
A later native build has its own physical identity and needs actual testing.

Source33, original35, strict paired admission, global owner induction, default
promotion, and full PyTorch-rewrite qualification remain false. The default
runtime is unchanged.
