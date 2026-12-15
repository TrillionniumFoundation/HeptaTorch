# Empty-gradient lifecycle regression

```sh
python3 -I -S -B tests/typed_empty_backward_v1/run.py \
  --binary /path/to/current/native/heptatorch --output /new/output/empty-lifecycles
```

The four opcode220 cases cover Half/BF16 at ranks 5 and 64, independent seeds
whose empty logical region starts at the end of their storage, exact shape
refusal, root-leaf refusal, retained-graph refusal, late rollback, first binding,
repeated accumulation into the same gradient, clear/rebind with old public
gradients retained, backward after the public leaf is released, and final
reclamation. Every published empty gradient has a nonzero real handle; its
zero-byte read payload is checked independently of None.

The twelve opcode221 cases cover ranks 5, 17 and 64 for both dtypes, with sibling
branches and an additional shared intermediate. The independent new empty
model has an empty contribution array. It reuses the unchanged original
branching transport, public metadata, graph/Hold, reference-count, eight-table
ownership, private-parent and rollback predicates. The old nonempty branching
inputs and its numerical model are not relabeled as new empty qualification.

Finally, the gate executes the pinned original finite-regression controller
for original leaf indices 123 and 131. Those recipes have an empty view of a
nonempty leaf. They must still return the original refusal, leave the complete
Owner unchanged, create no gradient and reclaim all objects. No fixture,
expected result or predicate is edited. This two-case diagnostic does not
claim a complete284 replay.

A full pass requires all 16 new cases, 100 backwards and both original negative
cases. Complete request/response streams and compressed full Owner snapshots
are retained. This gate performs no Torch execution and makes no actual-Torch
numerical-comparison claim. The separate unchanged `tests/typed_sgd_v1/run.py`
gate compares the four original empty training cases (and the complete120
population when requested) with the pinned actual-Torch reference.
