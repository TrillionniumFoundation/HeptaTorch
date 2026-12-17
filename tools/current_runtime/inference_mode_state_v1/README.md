# Bounded InferenceMode state and restoration

This independent successor keeps every byte of all five original Boolean-state
HIA functions and their external C declarations. Four additional scalar exports
operate on an explicit state of six Boolean flags, one logical included-keyset
word and one logical excluded-keyset word. Every argument and result uses the
ordinary unsigned 64-bit scalar ABI. There is no unproven structure or multiword
return ABI.

The complete source is constructed from the frozen Boolean parent and four
whole added functions. The constructor checks both full sources, all five
unchanged bodies, the original complete C header, all14 upstream source bodies,
all44 CFG blocks and38 edges, and complete positioned/global inverses. The old
source, old five-export runtime and original qualification files remain frozen.

## Operation and invalid-input contract

The header and source contract define nine declarations. The new validate call
admits flags below64, enabled0/1 and a selector0/1/2. The word call selects flags,
included or excluded state; it validates enabled and selector before the flags
range. Both full keyset words accept every uint64 bit, including the high bit.
Restore returns the full saved selected word after validating the selector and
flags domain. Constant selectors0..3 expose the two logical masks and the two
entered flags words. Every other selector is refused. No integer is truncated
or saturated, and no reference wrapper refusal is labeled a C10 return value.

All invalid scalar calls return UINT64_MAX. That same bit pattern is a legal
keyset result. The explicit three-word transaction therefore performs a separate
native validate call before calculating and committing all three next words.
Invalid transactions preserve every original word. Saved words are ordinary
values, not opaque or unforgeable handles.

The fixed source resets all six flags on entry: enabled gives34, disabled45.
These values and both source-derived masks must agree with actual C10 runtime
observations; the reference generator does not import the HIA source or its
expected values. Full normal and exception restoration compares all saved flags
and both logical dispatch keysets. It does not restore only the flags field.

## Exact scope of the independent reference

The reference calls the fixed official wheel's actual c10::InferenceMode and
C10 flag/keyset APIs. The whole constructor, destructor, RAW constructor and
force setter contain no state-precondition assertions in the pinned source.
The source's documented normal dispatch invariants remain meaningful: arbitrary
RAW keysets here test only the state API and scalar engine. No Tensor operation,
dispatch consumer, Python context manager, SafePyObject semantic behavior or
production TLS integration is qualified by this route. Both actual before/after
keysets use LocalDispatchKeySet.raw_repr(), not the XOR-encoded internal POD bits.
The reference restores its entire actual baseline after each new request.

The full original272389 requests/364549 output words/346117 native calls form an
exact four-word prefix inverse inside the new eight-word input stream. The new
stream has477339 requests,2055627 output words and1531359 candidate export calls
per load. Its33792 normal and33792 exception cases each retain all six complete
state snapshots. Real inner and outer C++ exceptions invoke the actual C10
RAII destructors. No failure or returned word is removed according to its value.

The reference's118811 old and85753 new actual C10 requests are distinct from
272337 raw-wrapper refusals and438 successful wrapper validations. The latter
never masquerade as upstream calls. All original inputs, manifests, answers and
reports are retained separately and re-read by the entire unchanged Boolean
reader through an explicit four-path data projection.

## Qualification boundary

The JavaScript interpreter and independent result-free binary census provide
source-only checks. They have not compiled or executed HIA, C++, Python or Torch.
A fresh official C10 collection, independent pure readback, two native cold
libraries, real C11/C++17 callers, two loads per caller, all original41 malformed
object controls per cold, six capacity refusals per cold and both raw-answer
corruption controls remain required. The original native/compiler/reference
budgets and complete private source/header/wheel/process/map custody remain.

All old shared-linker gates remain independent required ancestors. Their actual
calls must not be counted again when a pure reader repeats them. A successful
scalar state gate does not promote general PyTorch acceptance.
