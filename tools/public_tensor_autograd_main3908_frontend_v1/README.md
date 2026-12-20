# Native public Tensor Square on current3908

Tensor.square() sends the existing native request (3, 16, handle) through Runtime._square. The admitted domain remains live F32 Tensor objects of ranks zero through four in the same Runtime. Production performs no Python arithmetic or gradient calculation.

## Native behavior and ownership

The original dispatcher reaches opt_in_square_f32 and records graph kind51. Finite forward uses mulf(x, x). Backward preserves mulf(upstream, mulf(0x40000000, saved_input)) and both binary32 rounding points. Shape and layout remain native.

Saved storage and version references, graph node references, the persistent Owner, Session.finish, public release, gradient clear and canonical public91 publication remain unchanged. Square results gain no matmul-operand or retain_grad eligibility. Metadata failure releases a newly adopted result while preserving the primary exception.

The source binds the original nonfinite branches and payload-priority logic. This integration provides no new nonfinite runtime or Torch qualification. Finite observations compare full raw binary32 bytes and signed zeros without normalization.

## Complete population

All64 original Div cases and separate baseline8 remain byte exact. Eight Square cases add86 actions,44 captures and13 gradient accesses. Three host refusals cover a closed Tensor, an extra positional argument and an out keyword; each requires no native request. All eight native refusal statuses remain [5, 2, 5, 2, 2, 10, 2, 2].

The full fixture has72 cases,945 actions,512 captures,176 grad accesses and35 host refusals. Captures comprise510 case observations and the original two lifetime observations. Both cold images must run this complete fixture and the unchanged numeric, Owner and lifecycle predicates.

All77 original direct class methods remain whole. Tensor.square and Runtime._square produce79 direct ClassDef.body methods: Tensor35, Runtime43 and NativeError1. The top-level _decode and its local pairs function remain separately bound.

## Source and reference gates

square_source.py binds the complete current64-unit plan,234 typed HIA bodies from38 original modules,289 explicit direct edges and the original Owner26483. It supplies exact Div API/profile/fixture beforeimages to the Div, Sub, Abs, Neg and historical guards. The326 getw sites and11 controls remain mandatory.

The pinned Torch observer uses Tensor.square(). The warning policy, three warning functions, complete14030-byte control source and strict empty-stderr custody remain exact. Original numeric tolerances, raw-word checks, exceptions and resource budgets remain mandatory.

The main workflow retains52 actual steps:46 inline name entries and six split sequence/name entries. The shared warning workflow retains3. Only source pin dictionaries change; native, baseline, reference, resource and archive commands stay whole.

## Source status and lexical accounting

The parent is published Div27 commit1352eeebb347f6c07702da5f58e6b6779ceb57b9. The three frozen Square component candidates are unchanged and published at a5277c425740af1b66712a4816ec4bc76693f4e3. Hosted composition executes no Python, native process or Torch and does not establish actual runtime qualification.

The Div fixture has90 numeric JSON negative-zero tokens and Square has102. Raw "-0.0" substring counts are95 and107 because both also contain five nonzero -0.03125 tokens. The old Div documentation's descriptive-string explanation is preserved in its beforeimage and corrected here. No actual observation is normalized.
