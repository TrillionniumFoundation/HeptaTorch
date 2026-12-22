# SGD protocol behavior

This capsule introduces no opcode or request-schema change.

## F32 command 9

The ordinary `HTORCH03` command remains:

```text
(9, public_parameter_handle, binary32_learning_rate_bits)
```

The learning-rate field must contain a finite, nonnegative binary32 word.
Negative zero remains accepted. NaNs, infinities, negative nonzero values and
set bits above bit 31 are rejected with status 7. Existing invalid-handle,
dtype, leaf, gradient-layout and `requires_grad` guards are unchanged.
A defined gradient updates each parameter value using the existing native
IEEE FMA helper with operands `(gradient, -lr, parameter)`. Missing gradients
retain the existing skip behavior. Existing version increments, including
defined empty gradients, remain unchanged.

In particular, this delta preserves the historical F32 command's rejection
of a disabled leaf that still has a gradient. It does not claim that guard
matches every PyTorch optimizer input.

## F64 command 60130

The scalar64 command retains the schema established by the parent:

```text
(60130, 1, public_parameter_handle, binary64_learning_rate_bits, 0, 0, 0, 0)
```

The new entry validator additionally accepts a fully validated F64 leaf view
whose logical element count exceeds the backward graph's 256-element
budget. SGD streams its element updates and does not build that graph.
The existing nonoverlap/layout guard remains in force. For example, a
257-element zero-stride parameter and a positive-stride overlapping 17×17
parameter remain rejected with status 7. A prior F32 update in the same
rejected frame is rolled back along with its version increment.

The rate keeps its complete binary64 representation. All finite
nonnegative rates, signed zero, shape/dtype checks, missing-gradient and
retained-gradient behavior are inherited from the qualified scalar64
command. Reserved-field and schema checks are unchanged.

## Maximization and ownership

The frontend composes detached-gradient creation, native negation, temporary
gradient binding, update, original-binding restoration and both temporary
releases into one atomic mutation frame. It preserves original gradient
aliases, bytes and autograd history.

On a runtime advertising uniform owned gradient results, each preflight
command 91 result carries one public reference. Successful mutation frames
release those references in the same frame. If preflight fails or the frame
is rejected, a cleanup frame releases the remaining preflight references.
A transport failure closes the entire native process. A capability-absent
legacy image is not thereby certified to have uniform getter ownership;
the historical mixed-getter limitation is documented in the README.
