# Owned CPU F32 AMSGrad implementation

This component composes real HIA functions onto the fixed 3410-function source
`b1374c5f5a8f46588e9cbcc7e49e26a5e9f7ac24cb927cf776574b2024758b60`.
The generated source has 3424 functions and SHA256
`2346dc3e40eb6950d04635d062d047082b1754cf11ff9a6b8619bbf4273486b2`.

The source stage has executed successfully. Native compilation, fixed PyTorch
comparison, and numerical qualification are pending in this initial change.
The included source report does not claim those stages passed. This component
does not claim completion of the PyTorch rewrite.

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
