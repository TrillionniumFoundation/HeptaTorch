# Nested autograd: SSA and typed population repair

The nested native qualification jobs were blocked before candidate compilation. In the retained original Binary81 and Retained150 runs, `prepare.py` reached the unchanged whole-function structural checker and failed with `ValueError: unique SSA definitions: f64ad_chain_check`. The candidate compiler, native runner and Torch comparison stages were not reached. These failures do not establish a numerical result.

This change repairs the complete candidate source and the inputs used to construct it, then binds the same candidate through each qualification workflow.

## Source changes

The new nested blocks reused function-wide SSA identifiers. The repair gives only the local definition and its corresponding use a fresh name:

| Function | Block | Previous local name | Repaired local name |
| --- | --- | --- | --- |
| `f64binaryad_node_valid` | `nested_dispatch` | `one` | `nested_dispatch_one` |
| `f64binaryad_backward` | `nested_select` | `one` | `nested_select_one` |
| `f64ad_chain_check` | `nested_preflight` | `checked` | `nested_preflight_checked` |
| `f64binaryad_depth2_node_valid_v1` (depth-three composition only) | `nested_dispatch` | `one` | `nested_dispatch_one` |

Sub and Binary each change three definition/use pairs; depth three changes four. The complete component records retain their forward and inverse source transformations. Units 48 and 49 change; unit 52 remains byte-identical. The arithmetic, branch destinations, call targets, interfaces, ownership rules and original queue bodies retain their existing source.

## Whole-call population

The original type checker ended with a fixed total of 4033 scoped functions. The nested candidates have additional aggregate functions. Isolated candidate copies update the terminal count and its explanatory label while preserving the complete call, argument, result, import and DAG predicates:

| Source population | Aggregate | Support | Required scoped total |
| --- | ---: | ---: | ---: |
| Original baseline | 4005 | 18 + 10 | 4033 |
| Sub / Binary / Retained candidates | 4007 | 18 + 10 | 4035 |
| Depth-three candidate | 4009 | 18 + 10 | 4037 |

The canonical baseline type checker keeps its original bytes. Each updated prepare program requires the original and candidate identities, the explicit `candidate_typed_calls` fixture dependency, the exact count/label substitution and the full inverse before loading the candidate checker. The allocator qualification uses the Sub prepare program.

## Integration requirements

The three original complete-source constructors are replayed against the repaired components and units. Their fixed inputs and complete returns are retained. Five fixture/workflow pairs must bind the corresponding repaired source construction, prepare program and candidate type checker together: Sub, Binary, Retained, allocator and depth three. Publishing a prepare update without its fixture dependency would create a new preparation failure.

The source derivations and independent reviews are under [source-fix-v1](source-fix-v1/). The HIA generation return is retained in ordered complete parts with a whole-content identity. The type-checker generation return contains the complete files and their inverses. The root review reconstructs the full HIA return and verifies every output against the independently retrieved bytes.

## Validation scope

Hosted JavaScript replays and whole-source checks establish the recorded finite source transformations and input bindings. The HIA alpha derivation has 266 checks and the typed-population derivation has 36 checks. Those results do not execute CPython, the HIA compiler, native tensor operations or Torch.

The repaired workflows must still pass their original source admission, compiler, fresh-image execution, ownership and numerical comparison stages. Existing case counts, private probes, rejection rules and final verdicts remain requirements. Keep actual run outcomes separate from source review results, and retain failed stage output when a later blocker is encountered.

Original failures retained with this repair:

- [Binary81 run 51069815628](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51069815628)
- [Retained150 run 51071415984](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51071415984)

This repair does not expand the declared candidate graph depths or tensor limits and does not mark the complete PyTorch rewrite as finished.
