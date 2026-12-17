# Conditional F64 clone argument admission

This successor keeps the entire original 2,724-function F64 CloneBackward
candidate and its failed first diagnostic. A real vector opcode18 request
returned status7 at command_argument before clone ran. The scalar
preserve-format request completed three backwards and the raw descriptor,
Storage, Version, graph and release checks.

Version2 corrects only that argument gate. After the original first-slot
bitmask, public handle lookup and pending-error predicates, the new control-flow
edge selects exactly F64 and opcode18. Only this selected edge calls the full
f64clone_leaf_valid predicate. Every other opcode/dtype path goes directly to
the original refusal value without calling the new predicate. This avoids
depending on readonly status to justify additional evaluation on unrelated
inputs.

The selected predicate still requires the bounded F64 direct-leaf domain.
The original command_argument function is preserved verbatim except for its
retained declaration name, f64clone_dispatch_previous_command_argument.
Removing that alias and reversing the exact block substitution reconstructs
all 2,724 original functions, separators and ordering byte for byte. The full
original u64 route partition, all command bodies, all original readonly
closures, the leaf predicate readonly closure, 94 complete dependency bodies,
block structure and each authored call ABI are checked.

The source is 2,725 functions and 8,974,063 bytes, SHA256
e3495440def4f7572ba1fbe78a29e482f69744f6b90a44eb8089d0194dcbc538.
Its exact parent is
cb57878da14f37444766117239eae46ac10da86df6b7b69d56c32af6f43cf6ee.
No ELF identity is predicted and this source record grants no numerical
qualification.

Both compose(parent_path, expected_parent_sha256=PARENT, repository=None)
and compose_bytes(parent_raw, repository=None) run the complete validation and
negative controls. The bytes interface is suitable for deterministic union
composition. The file interface also records and re-reads the actual parent
input. The image16 build entry preserves every original driver predicate through
a full source inverse.

Version1 and its actual cold image and two-case native/pure results are retained.
Its unconditional readonly predicate evaluation motivated this stricter CFG
revision; the limited successful two cases did not establish unchanged
evaluation for all other opcode and dtype paths. The original2724 status7
failure is never reclassified.

