# Typed owned SGD, algorithm kind 3

This independent HIA stage adds owned momentum state for Half and BFloat16 to the
locked 2210-function typed-training runtime. It reuses the existing optimizer
protocol, opcodes 71 through 79. No new opcode is allocated. Algorithm kind 3 is
an explicit new discriminator; kinds 0, 1 and 2 retain their old function bodies.

**Current status:** source inverse checks and a native cold build passed.
Six native-only lifetime smoke cases also passed. The independent fixed-Torch
oracle and complete regression gate are **PENDING**. This stage is not the
default runtime and does not claim complete PyTorch coverage.

## Build and exact inputs

```sh
python -I -S -B tools/current_runtime/typed_owned_sgd_v1/compose.py \
  --parent /absolute/path/to/typed-training-2210-runtime.hepta \
  --output /absolute/path/to/fresh-output
```

The composer emits `aggregate.hepta` and `source-admission.json`. It locks the
entire parent, verifies the complete parent inverse and the 29 derived complete
function inverses, and records every producer input in `input_files`.
The remaining 2205 parent functions are byte-for-byte unchanged.

| Object | SHA-256 |
| --- | --- |
| Parent, 2210 functions | `d7b20a8b3d5e8be8a624177733eb0f260b6ea24999b7838ded006b870c910d58` |
| Candidate, 2260 functions | `f2e8090e6bc1ca5fe3ef21f9bae708970acc9ea2a08a919f539f0742458394ae` |
| Observed native ELF | `b903642821d2fc0aad64cf15c07ef2e83b6abbe33a9f40701a9903d4cddcd02f` |

The cold build used 41 compilation units and the explicitly named
`linker_image16_v1` profile. The image is not represented as an older 8 MiB
linker result. `build-observation.json` records the limited local observation;
the source admission itself deliberately does not claim native execution.

## Wire contract and current domain

Opcode 71 uses word 1 equal to 3 and the existing defaults/group packet layout.
The six config words remain learning rate, momentum, dampening, weight decay,
Nesterov and maximize. The defaults and every group override are validated
before retained parameter references are installed.

| Opcode | Kind-3 operation |
| --- | --- |
| 71 | Create an owned typed SGD optimizer |
| 72 | Step using the leaf's actual bound gradient |
| 73 | Zero gradients, either to None or to actual typed zero values |
| 74 | Inspect parameter groups |
| 75 | Publish a retained parameter |
| 76 | Inspect momentum state |
| 77 | Publish a retained momentum buffer |
| 78 | Drop the optimizer and its owned references |
| 79 | Add a parameter group |

Parameters are dense, offset-zero Half/BFloat16 leaves of rank 5 through 64,
with 0 through 262144 elements. The inherited autograd family discriminator is
preserved. Family 0 is admitted for a leaf with no gradient; installed gradients
must use the existing 220/221 family and binding validators. A defined
zero-element gradient is a real Tensor/Storage/Version object and is not
substituted with None.

Learning rate and momentum use finite, nonnegative F32 wire values. Parameter
updates preserve opcode 229's typed-alpha admission and its 32-element vector
prefix/scalar-tail arithmetic. Current options require dampening and weight
decay zero and Nesterov/maximize false. The actual Torch oracle must explicitly
use `foreach=False, fused=False, differentiable=False`. These limits are
admission rules, not claims about all `torch.optim.SGD` configurations.

## Momentum arithmetic and versions

The first non-None gradient is copied as raw typed bytes into a genuine private
momentum tensor. This preserves clone payloads, including NaN bits, and starts
the buffer Version at zero. Subsequent steps perform two separate typed
operations: multiply by the original F32 momentum scalar and round to the
buffer dtype, then add the gradient and round again. Buffer Version increments
twice, including for a zero-element buffer. The parameter update uses the
unchanged 229 arithmetic and increments the shared parameter Version once.

The original F32 scalar is intentional. The fixed upstream CPU multiplication
kernel reads `original_scalar_value<opmath_t>` for Half/BFloat16 scalar
multiplication. The exact upstream source, license, commit and content hashes
are saved in `upstream/` and `upstream-source-lock.json`.
The multiply and add are not combined into one fused operation.

An all-None step returns without allocating scratch or changing any Owner byte.
After a buffer has been created, a None gradient leaves that buffer and its
Version unchanged. Setting gradients to actual zeros uses typed stores and a
gradient Version increment; it is distinct from unbinding a gradient.

## Ownership and transactional behavior

The implementation uses the original table-8 optimizer records, group layout,
planning, auditing and reclamation paths through explicitly named aliases.
Owned parameter reference count 312 participates in the original leaf
relationship as `208 = 88 + 600 + 312`. Private momentum state requires
`208 = 312`, no gradient-binding reference, exact parameter dtype/shape, and
independent parameter and state Storage/Version identities. Audit scratch 336
is bounded by 312 and remains subject to the inherited final audit and clear.

Publishing a buffer creates a normal public handle. Repeating opcode 77 is
idempotent: it returns the same token without an additional public reference.
Read and release it using rank-n opcode 147 actions 2, 3 and 5. Opcode 147 action
6 creates a distinct Tensor alias with shared Storage and Version. A published
buffer or such an alias may outlive its optimizer.
Releasing a parameter's public handle does not remove the optimizer's private
ownership; opcode 75 can publish it again. A stale public handle remains stale.
Every command frame retains the existing complete-Owner rollback boundary.

The five replaced parent entry points are `owned_optimizer_command`,
`optimizer_audit_record`, `u1542_rankn_adview_base_valid`,
`tb220_bound_base_layout` and `rankn_descriptor_valid`. Each old complete body
is retained under an explicit alias. No global private-tensor validator is
silently widened, and `ua_family` is unchanged.

## Observed scope and remaining gate

The six native-only smoke cases cover both dtypes and element counts 0, 1 and
33, with ranks 5 and 64. They verify three momentum updates, initial and later
None steps, buffer Versions 0/2/4, parameter release and private stepping,
republishing, stale-handle refusal, nonleaf and unsupported-option refusal,
late-frame rollback, and a retained buffer after optimizer drop.
Their exact-quarter expected arithmetic is a small native diagnostic, not a
Torch observation. The maintained actual-Torch gate lives independently under
`tests/typed_owned_sgd_v1` and is pending at this checkpoint.

The new kind is an explicit protocol-domain expansion. Any historical negative
fixture that relied solely on algorithm kind 3 being unknown requires a named
successor migration; the original fixture and assertion must remain intact.
No historical F32 qualification is claimed by this checkpoint.


A further six native-only cases exercise two optimizers sharing one parameter,
idempotent buffer publication, a distinct shared-storage buffer alias, private
updates after public parameter release, zero-valued gradients, sequential
optimizer drops and complete eight-table reclamation. Their 240 frames are
recorded separately in `ownership-observation.json`.

`kind3-migration.json` binds four actual native parent/candidate observations.
Algorithm kind 3 changes from refusal to success for the declared typed domain;
F32 parameters with kind 3 remain refused, unknown kind 4 remains refused, and
an old kind-0 F32 create/None-step/drop smoke still succeeds. The 19 locally
restored original F32 producer files contain one opcode-71 construction site,
explicitly using kind 0. This bounded audit does not claim to enumerate every
historical fixture or to rerun the complete original 16-plus-5 qualification.
