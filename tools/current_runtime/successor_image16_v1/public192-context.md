# Enter the complete public F64 source context

The original preflight calls `observer.frozen_reader(ROOT, inputs)` and passes its return value to the generic source-stage recorder. A `contextmanager` call returns a lazy context without executing its body. The reproduced original call bound zero input files. That return type therefore does not establish that the nine original source files or either full wrapper derivation were checked.

`public192_context.verify(repository, inputs, restore_observer=None)` explicitly enters that same reader, observes all nine complete source bindings and all six actual module loads, recomputes both complete `derive736` outputs, and verifies the original exit restores the six previous module objects, the entire search path and the bytecode setting. Its source-only execution guard rejects native-process and Torch work. Every observed module execution inside the checkout is compared against the compilation of its complete physical source.

The optional callback has the existing API `restore_observer(relative, actual_bytes, bind)`. Every changed observer or wrapper must restore the fixed complete original bytes. The context body must be either the whole original definition or exactly the two existing dependency-recipe changes. A declared whole-file inverse alone cannot authorize an arbitrary changed context body. The actual successor checkout and all other original source predicates remain required.

The standalone canonical run passed on the complete fixed 558-file resource7 seed. The control run reproduced the old lazy call, then passed a complete real context entry with pre-existing module objects. Five controls rejected a changed wrapper, a missing ninth source, an arbitrary changed context even with an exact whole-file inverse, preloaded synthetic Torch state, and a real injected input failure after two modules had loaded. The failure restored the caller state.

Run this as an additional required consumer of the original public192 source stage. Keep the original 33 source stages and all original numerical, reference, resource, Owner and process assertions. The published execution covers the canonical source and these controls; the actual2831 derived context still requires its own execution and the original 192 numerical cases remain unqualified by this source-only increment.

```python
proof = public192_context.verify(repository, inputs, runtime.restore_observer)
assert proof['status'] == 'PASS_ENTERED_COMPLETE_ORIGINAL_PUBLIC192_SOURCE_CONTEXT_ONLY'
assert proof['original_context_entered'] and proof['original_context_exited']
```
