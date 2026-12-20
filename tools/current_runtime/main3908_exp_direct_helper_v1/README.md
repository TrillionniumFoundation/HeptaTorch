# Same-image private helper test: SOURCE candidate

This package prepares a separate test of the original exported
native_softmin_protocol_nograd_softmax function in the complete, newly built
Exp image. The source contract is disabled. No Python controls, ELF read,
image mapping, native call, Torch run or actual helper result is claimed here.

## Why this test is separate

The full current source facts contain 3,908 core definitions, 28 support
definitions and 17 expf call occurrences in 16 callers. There is exactly one
incoming source call to the target helper: native_softmin_protocol_mode passes
the constant operation 20. The helper's scalar expf call is only in operation
21. The production operation is unchanged. A direct operation21 unit test
does not count as a production-entry hit.

The target is exported in the real unit32 object. The final image has no ELF
symbol table. The adapter therefore checks every current object, complete
typed import/export ABI, original machine-stack record and PLT32/-4 relocation,
reconstructs every placed text byte plus the complete startup prefix and
padding, and compares that reconstruction with the unchanged image. It keeps
the original 64-object, 32,729 relocation / strict <32,768, 16 MiB image,
1 MiB object and 8 MiB stack limits.

The original seven-phase same-workspace admission and both independent cold
images must pass first. The current native and application contracts also
remain disabled and have no actual image. Activation must bind those actual
reports and update all changed contract pins explicitly.

## Native calling interface

The private HIA interface is not the SysV scalar-argument interface:
RDI addresses 16-byte argument slots and RSI addresses 16-byte result slots.
A descriptor occupies pointer and length; a scalar occupies its first word.
The separate bridge preserves the six SysV callee-saved registers, switches
to an independently guarded 8 MiB stack, and restores the original stack
after the balanced private call. It is not inserted into the HIA image.

The image is mapped at its exact original 0x400000 address with
MAP_FIXED_NOREPLACE and read/execute permission. Occupied addresses or an
unsupported mapping operation cause refusal. There is no MAP_FIXED fallback,
relocation-to-another-base claim, source patch or image patch.

A real original Owner.step call creates the native state. The test borrows
that state, calls public_node, records the original getw(8) boundary, invokes
the helper, publishes the result and calls the original finish_command.
The original close consumes each Owner once. Failed or ambiguous calls
prevent further calls. Whole per-call START and return records are written
before and after native entry.

## Bounded finite scope

There are 14 explicit finite F32 input words, two accepted scalar dimensions
and operations21/20: 56 cases, 28 expected expf-site calls and 28 operation20
controls. The input snapshots must remain entirely equal; all normal public
metadata and exact output words are checked. The expected scalar results are
+0 for log-softmax and 1 for softmax. For these scalar cases the expf argument
is x-x, hence zero. This tests that particular callsite; it is not broad
numerical-domain coverage of expf. The original public-wire constructor and
tensor reader are inherited unchanged and still reject nonfinite tensors.

## Executable source controls, pending actual CPython

    python3.12 -I -S -B tools/current_runtime/main3908_exp_direct_helper_v1/check_source.py \
      --producer-root "$PRODUCER" --output "$SOURCE_OUTPUT"

This future command compiles the complete local Python sources, uses the
original byte-valued HIA parser signatures, checks every word of a clearly
synthetic ABI row with 40 word mutations, and exercises six Python fake-call
cases. It does not map or execute an image, start a subprocess or run Torch.
It has not been executed as part of this SOURCE delivery.

## Future actual entry, disabled

    python3.12 -I -S -B tools/current_runtime/main3908_exp_direct_helper_v1/observe.py \
      --producer-root "$PRODUCER" --gate-root "$CURRENT_NATIVE_GATE" \
      --base "$FIXED_BASE" --upstream "$FIXED_UPSTREAM" \
      --context "$ORIGINAL_CONTEXT" --output "$NEW_HELPER_OUTPUT" \
      --side a --execute-unchanged-image-private-helper

This command must run under the original outer process supervisor with a new
output directory, after reviewed activation and current source/native
qualification. Passing the CLI flag alone cannot activate the frozen source
contract. Hardware termination leaves the last saved per-call START for the
outer supervisor; no automatic native retry or synthesized terminal occurs.

## Reproducible SOURCE evidence

review-source.js reads 38 complete fixed source objects and performs 8,350
SOURCE / symbolic ABI checks. It reads eight whole current units and binds
their complete definitions to the full facts and plan. The full startup
prefix is rebuilt using exact integer constants. The symbolic bridge model
is explicitly NON_NATIVE. replay-source.js rereads the immutable sources and
compares the entire 858,271-byte inner result. Its complete outer result is
saved with compact JSON serialization; no fields are omitted.

The original frozen 22,115-byte direct adapter and contract are retained.
Seven exact source edits repair its byte-signature/string lookup error,
extend mapping cleanup coverage and preserve exact call outcomes when a
START journal fails. The complete before/after and inverses are saved.

A hosted-runtime replacement interrupted an earlier source-history/input
publication. That write outcome remains UNKNOWN and was not retried. The
unfrozen first draft and its edit array were lost; they are not represented
as recovered. The verified frozen before/after bodies and all current
candidates were recovered through complete immutable reads. The recovery
record explicitly preserves these limits.

All17 production callsite coverage, actual helper56, native image
qualification and overall qualification remain HOLD.
