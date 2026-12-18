# Original publication-domain proof for actual3485

This module proves a specific call substitution in the retained command body. For the original command domain, the actual call

`int64mm2962_publish(state, node, opcode)`

has the same terminal publication operation, arguments, return value, and error/write effects as

`publish_tensor(state, node)`.

The proof applies to original opcodes 0 through 119 except unary opcode 3, original dtypes 0 through 3, and original ranks 0 through 4. The rank condition also applies to every graph parent whose descriptor the matmul selector consults. The Owner must satisfy the original validated Owner and descriptor bounds: a low-rank target alone is not a substitute for the original graph/Owner premises.

This is a source proof. It executes only the fixed Python parser and bounded integer guard interpreter. It does not execute a tensor kernel, native image, Torch, allocation protocol, or the original35 numerical population.

## Frozen sources and consumers

The complete canonical800 input is 2,664,217 bytes with SHA256:

`aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c`.

Two complete3485 inputs are independently admitted and checked:

| Source | Bytes | SHA256 |
| --- | ---: | --- |
| Original actual3485 | 11,574,785 | `97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c` |
| FE readonly-GC candidate v3 | 11,579,606 | `8d8deb744adcafeb74247768a97aecd75a4ae78b295a12aee504f25bb53e1818` |

The source admission pins eighteen complete relevant bodies, including the seven publication functions, the selectors, original validation/error bodies, and the retained command. The two actual runs each bind all complete input files and physical identities before and after the proof. A previous source's successful result is not reused as the new source's result.

Four copied helpers remain byte-for-byte fixed:

- `command_routes_basis.py`: the original entry and command predicates.
- `bounded_guard.py`: the original fail-closed bounded guard interpreter.
- `basis-command_dispatch.py`: the complete original reader, including its actual b122 rejection.
- `binary_domain_basis.py`: the existing whole read-closure and original-validation contracts. Only these source functions are reused; its older numerical or whole-source qualification is not transferred.

## Complete publication path

| Actual function | Original-domain result |
| --- | --- |
| `int64mm2962_publish` | Only opcode3 can select its new graph path. Every admitted opcode forwards exactly the same three arguments. |
| `ranknf64legacy3_previous_int64mm2962_publish` | Its opcode19 candidate returns zero for all original ranks. It forwards the same state, node and opcode. |
| `rankndetach3227_previous_int64mm2962_publish` | Non32 opcodes delegate. Opcode32 preserves the first original validation result/effect, then performs read-only dtype selection. |
| `ranknmm_restore_v1_previous_publish` | For opcode32/dtype2 it delegates to the integer publisher. Other admitted alternatives call the original publisher with the same state/node. |
| `ranknmmad3128_matmul_publish` | Its selector is zero because both consulted original parents have rank at most4. It delegates to the restore publisher. |
| `int64mm_v2_publish` | The new path requires rank greater than4. Every admitted low-rank path calls the original publisher. |
| `ranknmm_restore_v1_publish` | The same rank guard excludes its new path. Every admitted low-rank path calls the original publisher. |

The dtype classifiers are interpreted from their entire actual bodies for each of the four original dtypes. Both select the floating restore branch only for dtype0 within this domain. The new dtype4/5/6 branches do not establish any claim here.

The interpreter retains opaque state/node identities and an arbitrary opaque publication return. It does not guess a typical node ID or a successful numeric result. Every admitted successful path reaches exactly one terminal `publish_tensor(state,node)` and propagates its entire return unchanged, including any failure returned by that terminal operation. No additional write/allocation/error call is admitted before or after the terminal operation.

There are 952 complete guard partitions: 119 admitted opcodes × four original dtypes × the two original-validation results. Rank values cover the complete symbolic interval [0,4], not five sampled tensor layouts.

## Validation and the error path

The complete original `valid` body is retained as `rankn_previous_valid`; its header-only inverse is checked. The complete original `terror` body is unchanged and every error exit returns zero.

A successful original validation is read-only. Its full successful ancestor set is checked against the complete unchanged read closure. Repeating that successful call on unchanged state cannot introduce a new error. In contrast, an unsuccessful original validation can write the first error. It is therefore registered as an effect-preserving delegate, never as a reader.

For opcode32, an unsuccessful first original validation returns zero immediately. The proof separately reads the original publisher's whole failure prefix: that publisher performs the same original validation once and returns zero, before publication writes or allocation. The added wrapper preserves this same error-producing operation.

For opcode19, the private readonly validator is derived by replacing exactly the two original `terror` calls with the literal zero that those calls return. The entire two-edit forward/inverse is checked. It changes no descriptor decision. If this preliminary readonly check returns zero, the eventual ordinary publisher still performs the original error-producing validation; the error is not discarded.

On successful opcode32 paths, the witness's `added_original_validity_calls` counts explicit calls in the interpreted publication spine. Dtype0 additionally enters the separately proved selector, which performs one more successful same-node validation. Thus dtype0 has two explicit spine calls plus one selector-internal call; dtype2 has three spine calls; dtypes1 and3 have two spine calls. These are all before the common terminal operation and have no state effects under the proved success premise.

## Parent-rank selector

The entire five-block selector is parsed. Its complete control-flow graph is acyclic and all blocks are accounted for. The only return sites are:

1. The literal-zero short-circuit return.
2. The expression `left_rank > 4 OR right_rank > 4`, converted to zero/one.

The final block is interpreted with both parent ranks ranging over [0,4], so it returns zero throughout the complete original rank rectangle. All prefix calls other than its first validator are whole-proven readers or the complete pure dtype classifier. The caller has already validated exactly the same node successfully, and no preceding wrapper has written state. The extra selector validator is therefore read-only in this context.

This reasoning is not a declaration that the selector is read-only on arbitrary invalid nodes. It is also not a declaration that a rank≤4 result with a rank>4 parent belongs to the original domain.

## Composition with the unchanged command checker

The proof first calls the complete original retained-body reader on the unmodified actual source. Its original rejection at command block b122 is retained in each report.

After the complete publication certificate succeeds, `retained_bodies(actual, old, basis)` performs exactly one publication-line inverse:

```text
v1940 = int64mm2962_publish(v1916, v1924, v1920)
    → publish_tensor(v1916, v1924)
```

The exact typed HIA line and every remaining command byte are checked in both directions. The pre-existing excluded-unary target normalization is retained separately and unchanged.

Only then does the module invoke the unchanged original `basis.command_guard`. The original `basis.entry_guard` is also unchanged. The actual root is proved before this normalization; a historical alias is not presented as an actual root.

The complete `publish_tensor` entry body is identical to canonical800. Its terminal execution remains the same operation in the actual image, with its internal writes/errors/return opaque. This module does not independently prove every changed transitive callee of that common terminal operation against canonical800. Other original-domain/cold/Owner gates must continue to cover those independent obligations. No full original35 or numerical qualification is issued here.

## API and reproduction

The module provides:

- `prove(source_bytes, canonical_bytes)`: complete frozen-source admission and proof.
- `retained_bodies(actual_body_map, old_body_map, basis)`: strict pinned publication certificate followed by the unchanged retained entry/command predicates. The caller-supplied basis is not altered or trusted; the exact fixed helper bytes are loaded.
- `prove_bodies(..., enforce_body_pins=False)`: used only by semantic negative controls to test the proof logic after deliberately bypassing outer source/body pins. The production API and CLI do not disable those pins.

Run the CLI with isolated CPython3.12 and assertions:

```sh
python -I -S -B publication_domain.py \
  --source /absolute/path/to/aggregate3485.hepta \
  --canonical /absolute/path/to/canonical800.hepta \
  --expected-source-sha256 97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c \
  --output /absolute/new/report.json
```

Use the explicit 8d8deb… expected SHA for the FE candidate. The output path must be new. All original files, helper bodies, modes and physical identities are read before and after; no source input is edited.

## Actual controls and preserved history

Both frozen actual sources passed independently with 952 partitions and the original retained predicates. Their complete reports, subprocess request/terminal/stdout/stderr, complete body extracts and before/after source identities are preserved.

The controls actually passed one positive semantic proof without the body-pin shortcut, then rejected seventeen semantic mutations and two complete-source drifts. The mutations include opcode/rank boundary leakage, dtype/parent selector changes, a readonly predicate replaced by an error writer, changed publication node, discarded arbitrary return, an extra state write, changed first-failure validation, altered original error return, and edits to the retained command outside the permitted single line. Symbolic intervals that no longer determine a path are rejected, not replaced with sampled assumptions.

These are deterministic Python source controls, not original numerical cases. They do not execute the modified HIA.

The first draft had a Python duplicate-keyword syntax error in a report dictionary. That draft and its observed compile failure are preserved. The unique `after` metadata key was renamed to `normalized_body`; no HIA, source predicate, original expected value, test count or resource budget changed.

