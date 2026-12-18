# Owned CPU F32 AMSGrad implementation

This component composes real HIA functions onto the fixed 3410-function source
`b1374c5f5a8f46588e9cbcc7e49e26a5e9f7ac24cb927cf776574b2024758b60`.
The generated source has 3424 functions and SHA256
`2346dc3e40eb6950d04635d062d047082b1754cf11ff9a6b8619bbf4273486b2`.

The source stage and two complete independent native builds have passed. Both
builds contain 30 units and 97 complete products, with identical bytes and modes.
The new native image is 12,599,296 bytes with SHA256
`29fe0981d7fc34033c68c2cc3195e5fa6eb83b512fc56c3030a1f67118889e31`.
Five executed native lifecycle and dyadic-control cases passed: 229 interaction
frames and 60 exact F32 checks. Both outer jobs have authoritative exit code 0
and complete stdout/stderr. General fixed-PyTorch numerical comparison remains
pending in this change. This component does not claim completion of the
PyTorch rewrite.

## Implemented behavior

Adam and AdamW accept the existing configuration field 5 as a boolean AMSGrad
flag. The constructor and per-group override retain all other validation.
A participating parameter owns an additional, independent no-grad F32 Tensor
named `max_exp_avg_sq`. Initialization uses the existing moment allocator and
therefore preserves the parameter's supported moment layout. State creation
remains lazy: a None gradient creates no state and advances no versions.

The numerical kernel retains the inherited first/second moment operations,
coupled/decoupled decay, maximize ordering, epsilon and bias correction. After
updating the second moment it writes the elementwise historical maximum and
uses that value under the square root. Ordinary Adam calls the complete,
unchanged original element kernel.

Private occurrence records grow from 80 to 96 bytes. Header byte 24 carries the
value 96 to distinguish the private layout. The existing three state pairs
remain at offsets 32 through 72; the fourth node/incarnation pair occupies
80/88. State masks are 0, 14 and 30. Allocation, add-group copying, private
reference auditing, duplicate rows, version capacity, disposal, public state
access and public-handle reset cover the fourth Tensor.

Opcode 77 field 4 publishes the actual maximum Tensor for AMSGrad groups.
Ordinary groups continue to reject field 4. Opcode 76 returns the original
64-byte inventory for absent and ordinary state and an 80-byte inventory for
initialized AMSGrad state. Existing opcodes and other configuration fields
retain their meaning.

## Source reproduction

```sh
python3 -I -S -B compose.py --parent /absolute/aggregate.hepta --output /absolute/new-source
```

`overlay.hepta` is the emitted HIA delta, not a Python optimizer.
`helpers.hepta` contains the hand-authored HIA helpers. `patches.json` applies
34 exact, invertible edits to existing current bodies. The composer also
derives four HIA bodies from complete existing functions and checks every
changed/new call signature and block edge. It preserves 3395 original
functions byte for byte and reconstructs every byte of the parent.

The native test file at `tests/owned_amsgrad3410_v1/test_native.py` executes the
native image and covers falling gradients, zero versus None, AdamW, strided and
empty state, mixed modes, add-group preservation, shared duplicate state,
public reset/drop lifetime, invalid flags, ordinary-mode preservation,
maximize ordering and mutation of the actual maximum Tensor. Its fixed dyadic
controls are supplemented by a separate fixed-PyTorch multi-step comparison
before general numerical qualification.

## Native build and executed evidence

`build.py` uses the byte-pinned existing Image16 partition/compiler/linker path
listed by `builder-lock.json`. It retains the original object, instruction,
function, image, stack and process limits. Both output directories are created
from scratch. The checker compares every complete product byte and mode and
rereads every full input after both builds. `evidence/native-paired.json` records
all original phase receipts and input identities. No old numerical qualification
is transferred to this new image.

`evidence/native-controls.json` records all five successful executed native
cases. The `evidence/execution/` files retain the complete H launch requests,
authoritative terminal states and full output for native build job
`1a28835e044-774e-4ae4` and controls job `1a2883d1cf3-774e-4b42`.
The fixed analytical checks qualify their specific lifecycle and dyadic cases;
standard nonbinary hyperparameters require the separate completed fixed-Torch
trajectory comparison before numerical qualification can be widened.
