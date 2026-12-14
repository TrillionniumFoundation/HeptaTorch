# Empty-view and aliased-seed live typed VJP: opcode214

This candidate extends exact common1988 with five new functions and a replacement
outer dispatcher. All other 1,987 parent function bodies remain byte-identical.
The complete inverse restores every byte of the parent source. The six explicit
resulting HIA bodies, including the dispatcher, are tracked under `after/` and
must exactly match the declared source derivation before compilation.

The candidate source is 6,264,347 bytes, SHA256
`c00b1e6aeb95f23463a9130e66ee00711cd5d1d408ab3e85ce80b07214fa6ecc`,
containing 1,993 HIA functions. Source composition and all six SSA checks have
actually passed. Native cold builds and numerical qualification are separate.

## Added contract

Opcode214 uses the original live typed-view request layout with opcode214 as
the first word. Its base remains a live, nonempty, strict contiguous Half/BF16
leaf with rank5–64 and at most262144 elements. The actual view must retain the
base relationship and valid current AD/public state. The seed remains a valid
ordinary noAD descriptor of matching dtype and exact logical shape.

Two restrictions of opcode212 are lifted in this separate operation:

- An empty view returns a newly allocated, independent, positive-zero tensor
  with the complete base shape and canonical output geometry. After validating
  the actual objects and shapes, it skips span arithmetic and seed reads.
- A valid seed may share Storage and/or Version with the base. Nonempty reads
  retain the original injective geometry and visible-span checks. The output
  remains independent and no input bytes or AD metadata are temporarily changed.

Original opcode212 and every one of its functions remain unchanged. View
overlap, noncontiguous bases, mismatched shapes, automatic backward and graph
gradient accumulation are outside opcode214. Opcode213 is reserved for the
separately developed overlapping-view/noncontiguous-base bridge.

The native value algorithm remains in HIA: zero initialization and the original
raw16-bit scatter preserve the established numerical contract. Python composes
and validates source, invokes the fixed native compiler/linker and collects test
evidence; it does not implement a host numerical fallback.

## Build

Invoke `build.py` with the complete repository, actual common1988
`native/runtime.hepta`, fixed native compiler/linker, and a fresh output
directory. The optional `--parent-reader` names the complete fixed common1988
reader when the parent source bundle is stored separately. Every build binds
all actual1988/1972/1952 ancestors before and after, compiles all36 units without
object reuse and retains all114 native artifacts.

This publication is a source checkpoint. It does not claim numerical
qualification or full PyTorch completion. The original24 reference remains
unchanged; new empty/alias success expectations require a separately named
current gate and actual whole-Owner rollback/lifetime evidence.
