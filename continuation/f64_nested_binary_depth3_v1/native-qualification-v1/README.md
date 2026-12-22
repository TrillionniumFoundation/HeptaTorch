# Three-layer F64 binary autograd candidate

This increment admits three binary layers for the existing exact-shape, both-tracked F64 add/sub/mul route. A name-only copy of the previous node validator freezes the two-layer parent domain; a new operand helper selects that frozen validator. The current node validator and forward dispatcher change only their four parent-helper call sites. The queue, Saved checks, accumulation and rollback implementations remain byte-identical.

## Complete source construction

The independent root replay completed 14,172 candidate-generation assertions, reconstructed the complete 2,051,121-byte generation return and compared all four output artifacts byte for byte. It separately replayed one positive and twelve rehashed negative source-boundary cases.

The whole 64-unit construction completed 212,227 assertions. It contains 4,009 Core functions, 4,037 native definitions, 4,020 exports, 45,502 calls and 31,794 external calls. With the unchanged Owner probe it contains 45,510 calls and 31,801 external calls, below the existing 32,768 limit. The construction checks all earlier-provider ABIs, the complete acyclic call graph, packing limits, local dependency order and complete source inverses. It preserves 3,997 original function bodies; eight original functions change, four helpers are added, and the pre-existing backward-function move is preserved.

`construct-source.js` consumes the exact input in `source-construction-input.json`; the complete result is `complete-source-construction-return.json`. `root-source-replay.json` records all 78 distinct whole-file inputs. `complete-source-constructor-forward-inverse.json` preserves the parent constructor and the exact ten edits.

## Execution state

These are actual hosted JavaScript source checks. CPython preparation, HIA compilation, native execution and PyTorch comparison have not yet run for this candidate. The next qualification increment will add two cold builds and a 153-case native runner, including three-layer chain/shared-parent/diamond graphs, Saved rollback and an actual four-layer refusal. The existing depth-two 81-case and retained-gradient 150-case families retain their own fixed inputs and results.

The default runtime and full PyTorch closure status remain governed by their existing qualification gates. No full-rewrite completion is claimed by this source increment.
