# Unified in-place, typed gradients, matmul and partial backward

This source joins the complete typed-training2990 program with the registered
typed-training2971 matmul and partial-backward implementation. All arithmetic,
graph state, allocations and ownership transitions remain native HIA code.
Python composes and checks the complete source and invokes the existing native
compiler and image16 linker.

## Exact source

The joined program has 3,056 functions and 9,998,305 bytes. Its SHA-256 is
`7103ec39d86ad66a9ec271491e272d0b25b9dfdbdd4cfee385a4a546aaeb5397`.
The complete parent2990 is 9,757,295 bytes,
`48078592e676b9673b46dbb5f773282c3fd9733ff055933245b3ddfda840f462`.
The complete canonical2971 donor is 9,709,380 bytes,
`e5678a0dce4cf6c7d7db67fc0b369532eab7b779233ff9f4208365e573a540fa`.
Both share the complete2914 ancestor,
`78fcc927f4f2cd40cf4244fc085511f8648797c6a3386a8459b68bb47b46539e`.

All 57 added canonical helpers retain their complete original bytes. Ten
existing targets change; 2,980 other parent functions remain byte identical.
Seven new complete aliases retain changed2990 implementations, three existing
canonical aliases are proven to be exact whole-parent equivalents, and two
complete canonical entry bodies are retained under new names. Reversing the
whole-function changes and added suffix recovers every parent2990 byte. The
complete donor is independently pinned and reversed to its exact2914 base.

## Joined behavior

The existing60028 in-place path, Half/BFloat16 scalar multiplication, computed
gradient Version correction, and F64 elementary Saved handling remain present.
The canonical matmul path dispatches operation25 at every backward loop edge.
The combined chain validator likewise dispatches each encountered matmul
through the complete original preflight.

F64 node classification first executes the full geometry validator, then
selects explicit operation25 and17 routes. Existing pure clone-to-leaf chains
keep their original complete Version and gradient-layout implementation.
A canonical clone fallback is reached only inside the already-selected
operation17 step and after the complete original clone validator succeeds.
All private canonical leaf walkers and all original Half/view helpers retain
their complete bodies.

The canonical inner row-release implementation retains live no-grad constants.
Its supported owned-gradient kinds additionally include the existing3/6/51
elementary operations. The full incoming-edge census and full node validation
remain mandatory. The outer typed row-release implementation is unchanged.

Command58 and matmul dispatch retain their complete canonical implementations.
Their historical numerical results remain attached to their original image;
this source join requires fresh validation on its own executable.

## Reproduction and admission

`compose.py` and `build.py` accept the exact complete2990 parent,2914 base and
canonical2971 program. The original canonical source was reconstructed by all
registered source producers on H from213 pinned inputs. The exact local donor
was independently reassembled from the complete base, complete function delta,
and original added-function order; its entire source hash matches.

Example with existing immutable inputs:

```sh
python3 -I -S -B tools/current_runtime/typed_training_unified_inplace_v1/build.py \
  --repository /absolute/HeptaTorch \
  --parent /absolute/typed2990/aggregate.hepta \
  --base /absolute/typed2914/aggregate.hepta \
  --canonical /absolute/typed2971/aggregate.hepta \
  --compiler /absolute/stack-module-compiler \
  --linker-image16 /absolute/generator-session-linker-image16 \
  --timeout 600 \
  --output /absolute/fresh/unified3056
```

The build adapter proves a complete inverse to the unchanged original image16
driver, including fresh-object, compiler/linker, partition, native process,
stack, ABI and unchanged-input predicates. Production files and original
structural dependencies are pinned by the source locks.

The actual source gate passed in5.474489744 seconds with exit0, complete streams,
empty stderr and no residual descendants. It checked the strict parser, SSA,
block and call arities, whole acyclic call graph, entire source inverses and
complete read-only node-validator closure. A subsequent actual execution of
the full builder in source-only mode reproduced the identical program.

This record qualifies the source integration. Native and numerical execution
results are recorded separately. Full PyTorch coverage and default-profile
promotion are not claimed by a source gate.
