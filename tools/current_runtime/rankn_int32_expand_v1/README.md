# Native retained Int32 expand views

This source package adds five private HIA functions to the complete 2400-function
training, nested AD, logical, factory, unary, binary, triangle and reduction image.
The resulting source has 2405 functions. Only the two lookup/tensor callees in the
existing opcode-225 command change. The other 2399 receiving functions remain
byte-for-byte identical.

## Concrete gap and implementation

The old expand source and expand_as target lookup reject dtype 7. The old view
finish also invokes the legacy descriptor constructor, which deliberately rejects
Int32. These are separate admission and construction gaps. The root-retain
implementation already contains the required Tensor, Storage, Version,
incarnation, snapshot, and release checks.

The new finish is the entire original rankn_index_views_finish with its declaration
renamed and its descriptor constructor redirected to the existing private
rankn_triidx32_make_descriptor. It still calls the entire to_view_root_retain
before rankn_descriptor_valid. The descriptor, make, and tensor functions are
likewise complete original copies with only declared function-name substitutions.
The existing geometry fill, broadcast validation, storage bounds, zero strides,
empty shapes, rank limits, result publication, response opcode, and error paths
remain unchanged.

The private dispatcher selects the copied tensor when the source is Int32.
For expand_as with an old source dtype, it first validates the target handle
through the complete existing rankn_previous_public_node. An Int32 target selects
the copied tensor; a non-Int32 target calls the untouched original tensor.
Old-source direct expand also calls the untouched original tensor. An invalid
target returns the same zero result after the same complete public-handle
admission has recorded its error. The selected tensor still performs full target
view admission and descriptor validation.

This explicitly covers both mixed directions: Int32 source with an old target,
and old source with an Int32 target. It does not install a session dtype or
autograd-family selector.

## A real view

The existing private constructor binds the actual Storage and Version. The copied
finish then retains the ultimate root Tensor through the unchanged
7927-byte to_view_root_retain. The output receives the original root node,
incarnation, Version snapshot and view flags. Root references and root hold
counts use the existing bounded counters. Nested views retain the ultimate root.

The complete current to_view_base_node and to_view_base_release are reconstructed
from their whole old functions by the already-established common private-base
callee substitution. rankn_views_base_private, the complete common-base wrapper,
the existing Int32 geometry extension, bind_alias, node_retain, tversion,
to_view_audit, and both private/public node readers are all checked as entire
functions before the new patch can be applied. Thirteen complete policy bodies
are retained. No opcode-147 storage alias substitutes for opcode 225.

The current private-base policy includes the already-integrated momentum gateway
and the existing dual-engine per-node admission. Source admission reconstructs its
entire 1492-to-1364-byte change from the original dual-training ledger and checks
the complete current body against the original changes source. It also retains
and verifies every byte of the original 3117-byte root reader under its existing
3124-byte tmv_previous_views_base_private alias. Neither the session-family guard
nor the older reader replaces the current policy. The initial complete2405 cold
attempt stopped because admission compared the current wrapper with the original
reader under the same name; this source-admission correction changes no HIA body.

The extension inherits the existing no-gradient admission for these expand
operations. It adds no Int32 backward, differentiable expand, optimizer, device,
dtype-conversion or general PyTorch coverage claim.

## Complete source admission

`patch.py::static_sources()` checks the exact frozen ledger, all ten original
expand functions, five complete function inverses, thirteen complete current
root/public/release policy bodies, and the entire previously published Int32
triangle/unary/admission/constructor dependency.

`patch.py::check_sources()` additionally rejects fourteen actual altered-source
controls. They cover truncation, duplicate definitions, unparsed suffixes,
SSA and block arity, both dtype selectors, the mixed target route, target handle
validation, the original tensor fallback, constructor selection, true root
retention, source admission and the root reference policy. The prior triangle
and unary source controls also execute.

`patch.py::apply(parent_bytes, 2400)` admits every byte of the complete receiving
source, checks all existing functions and helper identities used by this patch,
applies one whole command replacement and five whole additions, validates all
2405 function signatures/SSA/call dependencies, and reverses the complete candidate
back to the exact supplied 2400-function source.

The caller must first reproduce and admit the full 2400 source using
`nested_options_int32_triangle_reduction_v1/compose.py` and all its ancestors.
This local patch does not claim to reconstruct that ancestry by itself. It does
not accept a parent wildcard or another function count.

## Execution status and next qualification

At authoring, the native source and exact whole-function inverses have been
reviewed in hosted JavaScript. No local Python, HIA compiler, executable, or Torch
process has run. The dedicated source workflow executes Python/SSA/source controls
after publication; its success is source admission only.

The complete cold builder and same-image numerical package must bind the new
2405-function source and two independently rebuilt executables. Required
qualification includes the complete original six-dtype triangle 4944 population
and its unchanged twelve resource sessions, plus the new Int32 804 population
(660 geometry, 126 rank cases, 18 rank errors). The original 120 Bool raw-word
cases belong to the 4944 population and must not be counted as new Int32 cases.

The expanded view gate must also exercise both source/target dtype directions
for expand_as, true root retention after public-root release, nested-view release
orders, Storage/Version identity, mutation visibility, stale and foreign handles,
and complete late-error Owner rollback. Neither an old image's result nor a
source-only report qualifies those new executions. Original resource limits and
numerical/Owner predicates remain required.
