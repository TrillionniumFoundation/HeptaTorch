# Ordinary dense CPU Adagrad on the fixed 3595 production source

This additive component implements optimizer kind 5 through the existing public operations 71–79. It supports finite dense CPU F32 and F64 parameters, normal parameter groups, state reads, zero_grad, and ordinary close. It preserves every existing optimizer mathematical body. The complete original dispatcher and optimizer audit bodies survive under new fallback names, and the entire 11,610,531-byte production parent is reconstructed by an exact inverse.

## Fixed semantics

The complete official PyTorch Adagrad implementation is preserved from build commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e in official/. The distinct inventory commit is recorded separately. Initial parameters receive step and sum eagerly during construction, even with no gradient. Parameters subsequently added by add_param_group initialize those states on their first defined gradient. Both paths use the constructor/default initial_accumulator_value; a group override remains visible in group configuration but does not replace the initializer used by this fixed official implementation.

The step tensor uses the default scalar dtype at state creation: F64 when that default is F64, otherwise F32. Parameter and sum dtype are independent. Existing states keep their dtype through later default changes. This component adds only Adagrad state-step consumers to the existing scoped default-dtype mechanism; it does not establish complete torch.set_default_dtype behavior for every tensor factory or optimizer.

A defined gradient increments step, applies maximize followed by coupled weight decay, computes the effective learning rate with separate F64 scalar subtraction, multiplication, addition and division, accumulates the square, takes sqrt and then adds eps, and finally applies addcdiv. Scalars are converted at the parameter arithmetic boundary. sum, step and parameter each receive one version increment. A None gradient skips the full update; a defined zero gradient performs it.

The fixed CPU addcmul/addcdiv source is included whole. Arithmetic uses the existing qualified HIA F32/F64 primitives and the same existing F64 sqrt profile as the public tensor sqrt/RMSprop route. This choice is an implementation dependency, not a transfer of numerical qualification to the new image. New paired compilation and independent fixed-reference public tests must establish actual Adagrad results.

## Public interface

The eight option words are lr, lr_decay, weight_decay, initial_accumulator_value, eps, maximize, zero and zero. Numeric options retain their original F64 bits. Group override bits 0–5 select the six supported options. State field 1 publishes step and field 2 publishes sum. The established 80-byte four-slot inventory keeps fields 3 and 4 absent and the active mask equal to 6; requesting either absent reserved state as a tensor is rejected by the ordinary API validation.

The original single-link stable input checks, complete source parser, all-function SSA checks, 2,047-slot ceiling, 16-argument limit, typed new-function CFG check, complete call ABI and DAG checks, and four independent source rejection controls remain in place. Both optimizer wrappers and all cloned interface bodies have complete reversible derivation records. The other 3,593 original function bodies are unchanged.

## Scope and reproduction

This source package does not qualify sparse, complex, foreach, fused, differentiable, or AMP Adagrad. It does not inherit previous RMSprop, weighted-loss or Adam numerical acceptance. Normal public testing observes 12 exposed tensor fields and every saved wire frame; the separate original 14-field/Owner qualification remains open.

Run the source composer against the exact complete parent:

```sh
python3 -I -S -B compose.py --parent /absolute/path/to/aggregate.hepta --output /fresh/output
```

Source admission, paired production compilation, and public numerical qualification are separate reports. No reference Torch or new native image is executed by source emission or composition. Opcode 60120 and the l1loss3595_ namespace remain reserved for the independent root component.
