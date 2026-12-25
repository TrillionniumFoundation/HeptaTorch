# Fixed Pool dominators scoped reuse

This package adds one helper module. It does not replace the original Pool producer, its fixed transform, or any HIA source. The original verify_hia comprehension still invokes G.dominators once for each of its 45 blocks. Repeated calls with the same complete, ordered graph and entry may reuse one successful mapping; all original callers, errors, source reads and verification gates remain in place.

## Runtime API and ownership

Construct PoolDominators(), then attach(G, complete_raw, lexical_context=the_actual_returned_context). The module must have been created by the fixed original A.module from the complete pinned Pool transform. The helper owns only G.dominators. It never installs A.module. Activation owns the unique loader and first installs the lexical wrapper; its supplied loader plan skips Pool attachment when lexical attach returns None. Final Batch source and binding are reviewed separately.

The complete key preserves dict versus OrderedDict, entry, block order, every header/params/lines field and field order, parameter pairs, and all lines. Original function and named dependency identities must still match. Fixed private all/zip references protect the guard itself. Unknown types or contexts and admission-limit overflow delegate to the original. Only successful results are retained. Hits allocate a new dict and every list in the original dict[str,list[str]] shape.

Register weak restoration handles before installing the wrapper. On cleanup deactivate first, restore only attributes still holding this helper's wrapper, attempt every live restoration and always clear the cache. The owner restores A.module first and clears Pool, lexical and unit helpers with nested finally blocks. Weak handles and character admission caps are not Python heap bounds; live wrappers, lexical guards and the one cached function can retain a module until clear.

## Exact source history

The package retains fb44, then 3299 (registration before assignment), fd6d (real builtins/no shadowing and conditional restoration), and final a187 (private guard references). complete-derivation.json contains every complete forward/inverse endpoint and the original verify_hia, dominators, children, term, edge and loader definitions. The earlier one-literal hoist remains source evidence, not an edited runtime producer.

## Validation boundary

137 static source assertions cover 11 small whole inputs totaling 176,020 bytes. No Python code, original graph algorithm, fixture, large SOURCE, old closed entry, Actions log or artifact was executed/read by this review. The 600-second deadline and all original toolchain limits and case populations are unchanged. Final single-loader integration, actual output equivalence, duration, memory and native qualification remain pending.
