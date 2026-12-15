# Corrected roll228 protocol

The wire ABI is unchanged from `rankn_roll_v1/PROTOCOL.md`:

```text
(228, 1, 1, source_handle, payload_offset, number_of_shifts, number_of_dims, 0)
payload = signed_i64_le[shifts...] followed by signed_i64_le[dims...]
```

The payload must be aligned, wholly within the input frame, and after its command
records. Counts are bounded by 64. The common transaction machinery binds reply
references, validates live public Tensor handles, and rolls back the complete
Owner on any failed command in a frame.

## Corrected behavior

The signed-SymInt scan follows structural wire admission and source no-AD lookup.
It precedes ordinary roll argument admission and every allocation. A shift in
`[-9223372036854775808, -4611686018427387905]` produces status 7. All supplied
shifts are scanned, including a later shift in a multi-axis operation. The
inclusive value `-4611686018427387904` is accepted by this scan. Empty tensors do
not bypass it. This follows the pinned CPU wrapper's actual exception behavior,
not an arithmetic-overflow prediction.

After this scan, the original cardinality and dimension checks apply. One shift
with an empty dimension list flattens, rolls and restores the original shape.
Equal nonzero shift/dimension counts execute axis rolls in order, including
repeated axes. Existing empty explicit-axis semantics and native geometry/work
limits are unchanged.

Every successful result is a fresh independent public root Tensor, with
`is_view=0`, base handle 0, initial Version 0 and independent Storage/Version from
the original source. For flatten the copied temporary rank-one Tensor has already
been reclaimed when the command succeeds. The final result holds the copy's
Storage and Version directly; it does not retain a hidden Tensor root. Empty
rank-one stride preservation, final contiguous reshape geometry, raw Bool
behavior and nonempty explicit-axis memory-format rules remain the original
native copy implementation.

The public query/read/release commands remain opcode 147 actions 2, 3 and 5.
The original input may be released immediately after success. Mutation through
the existing fill command advances only the mutated independent Version. There
is no new public representation for a temporary copy or an internal view.

## Failures and evidence

Status 1 denotes invalid, stale or wrong-kind handles under the common handle
rules. Status 3 denotes allocation/resource failure. Status 7 covers invalid
protocol/arguments, unsupported native geometry/work, and explicit no-AD refusal.
Status 9 remains an invariant failure and is not an accepted ordinary refusal.
All failures preserve the committed Owner bytes and Owner pointer exactly.

The actual-reference reader retains the original collector's 648 profile tags
while separately recording their now-observed CPU-wrapper parameter errors.
The full frozen population has 2,820 actual/native successes and 1,782
actual/native argument refusals. Native status 7 is compared with an actual
exception outcome; Python exception type and message are preserved in the
reference but are not asserted to be wire fields. Resource and native-profile
controls have their own counters.

The exact whole2122 parent is reversible from this whole2130 source. Only the
outer command dispatcher changes; a renamed complete parent dispatcher and
seven complete new HIA functions are appended. The original roll functions and
source files remain unchanged, and no source-only or parent runtime receipt is
treated as execution of this corrected image.
