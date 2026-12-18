# Retained gradients for the fixed historical 3204 runtime

This component constructs one exact source successor. It accepts the complete historical 3204 aggregate, adds nonleaf retained gradients within that parent's existing rank-N matmul domain, and produces the fixed 3215 aggregate below. The default runtime is not changed. Public and native admission remains **HOLD**.

| Source | Bytes | SHA-256 |
|---|---:|---|
| Required complete parent | 10443083 | `95ccc5bd6c428d155d4e8034ecb0a670a896078c14a435dc9d75ce1fde586188` |
| Emitted complete candidate | 10471982 | `71059bb8d003162bfce9c71fd801442f3c2082b778ef575cad60838f1e97d8f5` |

## Behavior implemented in HIA

The existing public retain operation 93 can enable retention on admitted matmul nodes. Operation 94 reports retention; operation 91 obtains the retained gradient; operation 92 with a zero gradient clears the binding. Leaf behavior and other inherited routes remain in their original functions. This component does not add arbitrary nonleaf gradient assignment, unary retention, new dtypes, or deeper graph admission.

Each captured nonleaf gradient is an independent contiguous copy of the incoming gradient. On another backward call, the implementation writes `old gradient + incoming gradient` into a fresh object, replaces only the private binding, and leaves an externally held prior gradient's data and Version unchanged. The existing leaf gradient accumulator keeps its original behavior. The floating-point operand order is preserved, including the original F32 helper's handling of NaN payloads.

The retained gradient has its own Tensor, Storage, Version and geometry. Its binding uses the original private reference and incarnation checks. Replacing or clearing a binding releases only that private reference. Original command cleanup drains the collection queue after temporary seeds have been consumed; the capture helper does not initiate global collection. The existing publish wrapper preserves the retain flag, and original row release unbinds the gradient before releasing ownership.

The global gradient audit validates every binding before starting its temporary reference census. It then counts references, compares the original private counts, and clears temporary counters. The original strict validators, shape checks, count comparison and cleanup remain in place.

## Constructor

Provide an independently received complete parent file and a new output directory:

```text
python3 -I -S -B tools/current_runtime/rankn_retain3204_v1/compose.py --parent /absolute/received/actual3204.hepta --output /absolute/fresh/retained3215
```

The output contains `aggregate.hepta` and `source-admission.json`. The constructor accepts no alternate profile or parent identity. It does not download inputs, compile native objects, or execute the emitted runtime.

The package has an exact file inventory and full file pins in `manifest.json`. The emitter independently checks the complete parent identity, so importing it cannot substitute a partial map or a future donor overlay. The original parser consumes every source byte. Ten whole parent functions are replaced and eleven complete helpers are appended without extra separators. The other 3194 original bodies, original function order, and all original parameter/result/effect signatures are checked unchanged.

`derivation.json` contains exact edits and positions for all ten replacements and all six cloned helpers. The six clones use fifteen reversible stages; five authored helper bodies are explicit in `helpers.hepta`. Every derived body must equal the corresponding complete literal in `replacements.hepta` or `helpers.hepta`. Every stage has global and coordinate inverses. Both complete-source inverses must recover the exact 3204 parent.

The unchanged original parser, block/SSA-structure checker, call-arity/DAG checker, and 2047-slot checker run over all 3215 functions. External call names and arities must remain exactly those of the parent. Native per-unit, object, link and stack budgets retain their original values. This source constructor does not partition or build the native target, and does not claim that a new native build has passed.

## Evidence scope

The complete implementation is frozen in source packet `21270072f3935bda63cd3af16a7bbc8aa5902b84`. Root's full-source binding is `4add56b69a31748c10aeca0b4a9afcb996390960`; the final independent peer is `62b7fad6a1dffbed517506c433c3e177147f7f82`. The peer binds the exact candidate to three finite direct HIA controls: preservation of an unheld temporary seed, ordered F32 NaN addition with the old held gradient unchanged, and replacement of a privately held old gradient followed by normal queue cleanup.

Those controls reconstruct an archived complete historical state and explicitly declare their synthetic mutations. They are not new public graph runs, native execution, or an external PyTorch comparison. The prior in-place accumulator and eager-collection predecessor are superseded; their earlier successes are not inherited. Complete public trajectories and native/reference evidence are separate acceptance work and are not embedded in the production package.

The object-replacement design was checked against `torch/csrc/autograd/variable.cpp` at PyTorch commit `1e01386daf1889e5085e557c070fb5afd93f8da2`. This establishes the intended dense retained-gradient object behavior; it is not a claim of complete PyTorch parity.

## Future current-runtime research

The separate research record at `reports/rankn_retain3204_v1/future3379-scope.json` lists the seventeen proposed donor-based replacements. It has no complete current3368/3379 aggregate and is not an input accepted by this constructor. Integration with the separate current3368 F32 three-predicate component, whole-current execution, native compilation, and reference qualification remain independent work.
