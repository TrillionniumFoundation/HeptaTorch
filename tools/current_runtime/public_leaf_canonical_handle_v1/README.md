# Canonical public leaf handle

This source-only package changes the successful return value of
`u1524_rankn_leaf_enable`. It returns the canonical Tensor handle already
validated in the descriptor, including when the input is a request-local
reference. Public qualification remains **HOLD**.

## Exact change

The existing enabled-leaf branch and the fresh-leaf branch now pass the live
state and validated descriptor node into their shared return block. That block
reads the descriptor's canonical handle at offset 192. These are three local
edits in one complete function. The function signature, command 202/version 1,
all leaf admission checks, the original requires-grad write, error statuses,
Owner layout, transaction commit/rollback and post-command synchronization are
unchanged.

The original helper first calls `rankn_previous_public_node`. That function
resolves the input, checks the live public Tensor and descriptor, and checks
that the descriptor's canonical handle equals the resolved handle. Returning
that validated value preserves a literal Tensor token and gives request-local
references the same successful public return contract.

The original emitter stores the result without converting it. The original
request-local resolver follows one reference level. A sequence containing
creation, enable(reference(1)), and enable(reference(2)) therefore tests the
returned value as an actual input to the following native command. This package
does not modify the resolver or substitute values in a host response.

## Complete source inputs and outputs

| Parent | Original bytes | Original SHA-256 | Candidate bytes | Candidate SHA-256 |
| --- | ---: | --- | ---: | --- |
| 2440 | 7567571 | c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e | 7567779 | 56eb22d233e4d5da359a7fc218612d0d2d5c78284f4026f5c62b6185897c497e |
| 2469 | 7642280 | c05114cd1435e82c330ec6dd4e074aa40c3953c8fd82096cedbda2133f4db817 | 7642488 | ae0eb2b7751b95801566767b70a838091b351d7c826a48c19ebf98083de21988 |
| 2483 | 7733851 | d745b998427b33386b01593388d62e1063370975f150283bf915ff4e4cc85cb0 | 7734059 | 43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284 |

The complete candidates are in
`reports/public_leaf_canonical_handle_v1/candidate{2440,2469,2483}.hepta`.
The complete original 2440 source is
`reports/f32_factory_explicit_modes_v1/original2440.hepta`.
The complete original 2469 and 2483 sources are respectively
`reports/nested_options_f32_modes_union_v1/original2469.hepta` and
`reports/nested_options_f32_modes_union_v1/complete-candidate2483.hepta`.

`source-edits.json` retains the entire original and current leaf function,
all three local edits, the complete aggregate edit, fixed whole-parent and
whole-candidate identities, positional and global inverse facts, and all
protected supporting bodies' identities. Every other complete function remains
byte-identical: 2439, 2468 and 2482 bodies for the respective parents.

## Source constructor

Run with the exact selected parent:

```sh
python3.12 -I -S -B tools/current_runtime/public_leaf_canonical_handle_v1/compose.py \
  --parent 2440 \
  --source reports/f32_factory_explicit_modes_v1/original2440.hepta \
  --output /absolute/fresh/leaf-source
```

The pure interface is `compose(source: bytes, parent: str)`. It returns the
complete candidate and a full proof object. The CLI writes the complete
`parent.hepta`, complete `aggregate.hepta`, `source-admission.json`, and
all three actual constructor inputs under `producer/`. It rereads every
source and output. It accepts only the three fixed complete parent identities.

The admission schema is
`heptatorch.public-leaf-canonical-handle.source-admission.v1`;
its status is `SOURCE_ONLY_CANONICAL_LEAF_HANDLE_DERIVED`.
These fields describe source derivation, not a compiled or executed result.

## Static build compatibility

The existing partitioner's complete grouping algorithm was independently
replayed in JavaScript over every function of every original and candidate.
All six sources use 44 units. The function order and group membership are
unchanged. Only group 19 gains four assignments. The maximum candidate unit
instruction/block/function counts are 3598/991/65 for 2440, 3599/996/65 for
2469 and 3599/995/65 for 2483. The original limits and support modules remain
unchanged. The external function arity remains two and the maximum block
arity remains three.

This is a source calculation. Python, the compiler, the linker, the runtime
and Torch were not executed during preparation of these files.

## Paired native qualification

`tests/public_leaf_canonical_handle_v1/test-plan.json` specifies a separate
actual paired route. Its first target is fresh original2440 versus fresh
candidate2440, with two complete cold builds for each side. Both sides must
receive the same wire contract, with original raw responses and complete Owner
snapshots retained. The candidate must return the canonical token; any parent
counterexample remains a counterexample, never a transferred numerical PASS.

The planned matrix covers direct tokens, same-frame reference(1), repeated
enable, reference(2) chaining, later request ordinals, and rollback followed by
successful recovery. It spans F32/F64/F16/BF16 and five nonempty geometries,
including rank 5 and rank 64. Separate controls keep missing/stale handles,
unsupported version, reserved-word, dtype and nonleaf-view admission strict.
The pure reader must reconstruct every request and replay every complete
response and Owner witness.

The actual paired driver and workflow are a separate deliverable in progress.
This source package does not claim that those tests have run. It does not
change the existing typed3104 setup equality or claim its saved failure has
been reproduced. The original run49804650246 remains failed. The saved-artifact
diagnostic must independently establish its actual reply before associating
that historical failure with this source defect. Any future 2469 or 2483
qualification must admit its own complete candidate, cold products and native
execution; the three source inverses do not transfer runtime qualification.
