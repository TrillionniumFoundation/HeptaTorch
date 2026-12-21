# Local eager Module forward hooks

The Python frontend now supports local `Module.register_forward_pre_hook` and
`Module.register_forward_hook`, including ordered/prepended callbacks, keyword
arguments, argument/output replacement, removable/context-managed handles and
`always_call` exception behavior. Hooks pass their values to the existing Module
and Tensor APIs; numerical work continues in HIA.

The implementation derives the registration methods and `RemovableHandle` from
the complete PyTorch sources at `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`.
The ordinary local eager path of `Module._call_impl` is an explicit AST
projection: tracing/compilation shortcuts, backward-hook setup and global-hook
registries are absent. The retained pre/forward loops and local always-call
exception loop preserve their upstream ordering and callback behavior.
The complete original source and license are in `upstream/`.

`materialize.py` checks the exact upstream and previous-client bytes,
regenerates the two production files, verifies a whole-file inverse and checks
that all unrelated existing Module methods and the other ten modules are
unchanged. `probe.py` contains 27 frozen ordinary behavior cases, including
callback registration/removal during dispatch, shared/nested modules, falsey
output replacement, exact exception identity, secondary warning behavior and
weak handle ownership. Its process audit forbids native or other child-process
creation. These are explicit API behavior checks, not an installed-Torch
differential capture.

Run from a checkout with Python standard library only:

```sh
python3 -I -S -B tools/current_runtime/module_forward_hooks_v1/run.py --output /tmp/heptatorch-forward-hooks-review
```

The output directory must not already exist. The entry validates every source
file, rebuilds the client, reproduces all 27 original observations and retains
complete subprocess requests, streams and terminals. The sole normalized report
field is the relocated probe source path. No new native, compiler or Torch
execution is claimed.

The frontend base is main `8b3ff96e30983653d47f43fddf72fa11df891aff`, with
F64 Linear, shape modules and existing Module containers retained. Global hooks,
backward hooks, tracing/compilation hooks, full serialization and complete
frontend parity remain open. All broad acceptance gates remain HOLD.
