# Rank-N ownership and legacy dispatch review

Reviewed source:
`085c515adebe208413a331fff5a2324ecfaed8253391acdfa0228a8f0ea6d16e`.
The full source is reconstructed by `compose.py`; the complete original bodies
are under `original/`. The review below concerns the opcode 147 implementation
and its isolation from the existing inline-rank runtime. It does not establish
general rank-N operation or autograd support.

## Construction and allocation

`rankn_create_from_wire` validates the entire wire range, exact geometry length,
dtype, rank, sizes, nonnegative signed strides, bounded offset, bounded storage
and reachable physical span before copying geometry or tensor bytes. Empty
geometry is detected before multiplying dimensions; nonempty products and
strided spans use division checks before multiplication. Data aliases enter
through `rankn_lookup`, match the source dtype and actual data-storage length,
and reject gradient-bearing sources.

`rankn_make_descriptor` first creates a zeroed inline-rank shell. It either binds
a newly allocated data Storage and Version or calls the existing `bind_alias`,
which retains the source Storage and Version once. New data allocation transfers
the temporary allocation hold to the Tensor owner. Publishing occurs while the
shell is still inline rank, before installing the extended representation; the
completed descriptor is validated before the request commits. The complete
request transaction contains those intermediate states.

Ranks 0–4 copy geometry into the original inline slots and release the temporary
geometry hold. Higher ranks retain that private hold and bind its exact byte
length, descriptor index and creation incarnation in both the descriptor union
and the geometry header. The hold has its own data Storage. It is never shared
with the Tensor data Storage or with an alias's geometry.

The geometry Storage has one strong reference and one **implicit** weak
reference while live. This is the existing Storage ABI: `alloc` writes both
counts as one, `so_storage_live` requires both to be positive, and
`rankn_descriptor_valid` requires both to equal one for private geometry.
An implicit weak reference is not an additional public weak owner.

## Element addressing and empty offsets

Both `rankn_read_values` and `rankn_copy_contiguous` operate only after
`rankn_lookup` validates the descriptor and its storage relationships. They
subtract the actual byte offset from the actual live Storage capacity, divide
by the verified dtype width, and pass that available element count to
`rankn_checked_linear_offset`. The returned offset is admitted only when
nonzero. Empty tensors return before element addressing.

The new same-buffer byte helper changes only the mutable capability signature
and the two copy call sites. Its source and destination ranges belong to
separate, live allocations: fresh geometry during shape copying and fresh data
Storage during contiguous copying. Resolving both tagged addresses and copying
bytes performs no intervening allocation. This is a forward byte copy with the
original loop semantics.

Opcode 147 keeps ordinary byte offsets at or below 1 GiB. The ordinary empty
case in `so_tensor_live` permits an offset beyond storage only for zero numel
and zero owner span. It does not consume inline dimensions. The older encoded
and larger-empty-offset helpers remain unchanged and are outside this opcode's
admission range.

## Release and reverse ownership

`rankn_drop_tensor` removes one public reference. On the last reference, the
existing collector reaches `retained_row_release_original`. The wrapper first
validates an extended live descriptor and saves its geometry hold. It then runs
the complete original data-owner release. Only after that release succeeds and
clears the descriptor's owner-live field does it release geometry and clear the
64-byte union. Failures are reported through the existing transaction.

The collector's traversal and parent-release decisions use fields outside the
geometry union. The no-gradient extended descriptor has no graph, gradient,
retained, saved, mask or view edges. A data alias can therefore outlive its
source without retaining the source descriptor or source geometry.

`so_audit_records` recognizes only the new kind-6/tag-4 geometry hold case. That
case must pass `rankn_geometry_hold_valid`, which verifies its reverse link to a
live extended descriptor and then the descriptor's complete forward binding.
The wrapper around `so_audit` also scans live descriptors and verifies their
representation. It rejects the geometry tag on an inline descriptor.

## Legacy consumers and global scans

| Consumer route | Checked boundary before extended geometry could be interpreted inline |
| --- | --- |
| `tensor_join` | `concat_shape` obtains every input through `wire_node` → `public_node`, then branches on `valid_f32` before consuming dimensions. |
| `to_view_base_node` | The saved base index and incarnation go through `private_tensor`; zero is rejected before the parent descriptor is used. Extended descriptors have no view/base edges. |
| `typed_command` | A rejected `scalar_peek_public` falls through to the previous typed dispatcher, whose tensor commands use `public_node`; rank rejection is retained. |
| `to_command` and `sd_previous_to_command` | The scalar-peek fallback routes conversion through `to_view_public`, reshape/view through `shape_transform` → `to_view_public`, and wrapped multiply through `to_view_public` plus `valid_f32`. |
| F64 dtype audit | It checks no-gradient and view-state fields, without reading inline geometry. |
| F16/BF16 dtype audit | Rank greater than four branches to `rankn_descriptor_valid` before the original inline span loop. |
| History/view audits | Extended descriptors have zero history/view fields. The inactive branches inspect those fields without reading inline geometry. |
| Global graph reset | Prefix checks use owner/public/operation fields; reclamation calls the collector and extended release wrapper. |

Only the intended rank-N lookup and the corresponding guarded gateway wrapper
call the copied original public gateway. The copied original private, valid and
scalar-peek gateways are each called only by their guarded wrapper. No existing
legacy consumer was redirected to an unguarded copied gateway.

## Native confirmation

`scope_native.py` completed **36 native sessions and 314 protocol frames** on
the complete 1,347-function image. It binds the exact source reconstruction,
all 26 fresh native objects, tool identities and linked executable.

- Fourteen valid legacy operation configurations each succeed for an inline
  tensor and refuse a rank-5 and rank-64 tensor with status 7. They cover cat,
  stack, dropout, fill, in-place detach, boolean in-place inversion, conversion,
  copy, as-strided, view, reshape, wrapped multiplication, `all` and `any`.
- Every refusal preserves the complete committed Owner, including unrelated
  tensors and geometry. Unrelated successful legacy operations leave the
  separately owned rank-N tensor unchanged.
- Both extended-to-inline and inline-to-extended aliases preserve shared data
  and Version after releasing the source. Empty cases include an ordinary
  1 GiB byte offset and zero data storage. Copying the surviving alias produces
  independent Storage and Version.
- F32 and F16 graph resets retain either zero or one descriptor, reclaim exactly
  the transient geometry owners, and leave retained tensors readable. Final
  release leaves no public Tensor or private geometry hold.

The gate compared **29,359,008 Owner bytes for rollback** and **43,339,488 bytes
for read-only operations**. The deterministic evidence archive retains all
requests, responses, compressed Owner observations and exact executed Python
inputs. The initial scope-test failure is also retained: its expected state
incorrectly held the shared Storage reference count fixed across source
release. The corrected check requires exactly one reference to be removed and
all other observed alias fields to remain equal. No HIA source change was made
for this test correction.

These native checks support the reviewed dispatch and ownership scope. The
separate rank-N numerical oracle and complete original-runtime regressions
remain independent gates; these scope results do not replace them.
