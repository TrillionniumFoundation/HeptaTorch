# Registered ModuleList containers

This increment adds `heptatorch.nn.ModuleList` to the Python object interface of the HIA runtime. It provides ordered child registration, integer and slice access, replacement and deletion, append/extend/insert/pop, concatenation, iteration, repeated-representation compression, and the existing Module traversal and training-state behavior. Slices and concatenations share the child objects. Deletion renumbers the remaining registrations.

The implementation retains the existing acyclic Module registration contract. In particular, `insert` validates the child before changing registration; the existing cycle and child-type checks also apply to append and assignment. This retains HeptaTorch's registration domain. It does not assert compatibility with every malformed PyTorch container mutation. Error observations in the finite comparison cover exception classes; arbitrary exception text is outside that comparison.

The change adds one class, imports `Iterable`, and exports `ModuleList`. Every pre-existing class body remains AST-identical, and the complete changed `nn.py` reverses to its 16,504-byte parent. The new file is 19,755 bytes with SHA256 `bf93f928c5a4228991470bde86e9145423a1395918525eae79e5863706317fc9`. The numerical operations, parameter handles, buffers, gradients, and ownership behavior continue to execute through HIA. This is a Python object-interface increment and does not add or emulate a numerical kernel in Python.

## Executed results

A single fixed Torch 2.15.0+cpu execution at revision `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e` captured 50 API cases and six tensor-backed cases. Its job `1a2979cb053-d253-2d85` exited zero with complete stdout/stderr EOF and zero stderr. The complete producer, all reference originals, source/interpreter/module identities before and after execution, lock release, and original tool responses are retained.

All **50 API cases match**. Five of six tensor-backed cases match exact values and the selected metadata: F32/F64 parameter and buffer traversal, tied child identities, state-dictionary aliases and deletion renumbering, gradient-enable transitions, and F32 forward/backward/zero-grad behavior.

The sixth case exposes an existing F64 native graph limitation. The second multiply in a two-layer chain rejects the previous nonleaf output with native status 5 before any reduction or backward command is submitted. Torch completes that case. The original failed case, all observations, and the strict comparator's exit 1 remain intact. This package does not close that numerical graph blocker or the complete neural-network subsystem.

The actual native capture uses the unchanged `617691f0970840ea249982bb3289cc8dd2877e2c337380bcdc4d7bbb5762cbaf` image: **six sessions and 313 complete frames**, all cleanly terminated. Three separate registration controls reject cycles without changing the container. There is no new native-image qualification in this package; the complete image and source belong to the [complex-neg increment](../../tools/current_runtime/complex_neg_v1/).

The source and recorded traffic are also replayed with the separately verified alpha/int64 Tensor files. All 313 requests remain byte-identical with those files, while the same F64 failure remains visible. This verifies the frontend composition on this population without relabeling replay as a new native execution.

## Reproduce the complete finite record

```sh
python3 -I -S -B tests/python_module_list_v1/run.py \
  --output /absolute/new/module-list-review
```

The portable entry restores all **125 originals / 1,238,091 bytes**, rebuilds all eleven modules, checks the whole source inverse, replays the six recorded native sessions with both client compositions, and compares against the original fixed Torch observations. It starts no native or Torch process. The two offline replays account for 12 sessions and 626 frames; they represent the same six actual sessions.

The strict Torch comparator exits 1 for the retained F64 failure. The public entry verifies that precise outcome and reports `PASS_MODULE_LIST_API_AND_RETAINED_OPEN_F64_CHAIN_RECORD`, with five of six tensor-backed comparisons. It never reports a complete 56-case pass. The public default image and all full subsystem gates retain their separate status.
