# Module path replacement and registration dispatch

`Module` now provides `set_submodule(target, module, strict=False)` and `_get_name()`. A strict replacement requires the final attribute to exist. A non-strict replacement can add a child when its parent exists. Both use the existing Module registration machinery, retaining child order and shared child identities. `register_module` now delegates to `self.add_module`, so a subclass override participates in registration. The previous static alias is removed.

The three method definitions equal the retained installed-Torch method ASTs after removing docstrings/type annotations and binding `torch.nn.Module` references to the native-client `Module`. This directory contains the complete upstream file, extracted methods, exact before/after binding, original source producer and change record. All existing method bodies, other Module class-body nodes, other top-level AST nodes and the other ten binding modules are unchanged. The producer records its original input paths; the complete inputs are retained here for inspection.

An ordinary API smoke check verifies strict replacement, non-strict creation, registration order, replacement of one shared-child alias, `None` registration, subclass registration dispatch, class-name lookup and five failure paths. It uses the new client and refuses process creation. `smoke.json` contains the complete observed results. No new native execution or Torch capture is attributed to this addition. It inherits the existing acyclic Module registration and `get_submodule` behavior; complete frontend/module parity remains open.

The binding is based on the independently verified shape-module client; `Flatten`, `Unflatten` and numerical dispatch are unchanged. Numerical work continues through HIA.
