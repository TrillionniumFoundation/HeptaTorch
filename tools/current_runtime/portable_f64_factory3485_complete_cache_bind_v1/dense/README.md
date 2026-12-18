# Explicit dense-parser loader capability

This is an independent source-only package. It changes no file in the existing
8-file reader or the 48-file package at 95f6053da5b032291a477ef52a132abff278112f.
It does not start a complete reader, bind, pair, compiler, native application,
candidate numerical test, or Torch operation. The initial publication is an
offline, unexecuted draft; any later finite execution evidence is published in
separate reports with the exact input lock and original terminal.

## Fixed scope

The target is the entire 18,770-byte dense build_portable.py with SHA-256
46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71.
This differs from the historical repository copy only in its complete Owner
support SHA literal. Both full function populations, including parse_source,
are identical. No other same-named parser or same-bytecode object is admitted.

The recorded 6178 profile attributed 992 calls to 13 module/code objects at this
logical path: 899 through ten imports inside the admitted b828 partition, and
93 through three direct parser loads. These are attribution counts, not a
prediction or measurement of saved time. The explicit image16 application
reader and other low-frequency parser paths are outside this package.

Nine paths are obtained from the original top-level build record:

| Role | Original source |
| --- | --- |
| cold-custody | consumer_package/custody.py |
| parent-custody | parent_consumer_package/custody.py |
| parent-common | source_package/common.py |
| support-original | prepared_source_root/source/repository/tools/current_runtime/typed_overlap_training3476_v1/support-admission.py |
| support-e891 | e891_source_root/support-producer/support-admission.py |
| support-factory | successor_source_root/factory-original/support-producer/support-admission.py |
| support-noalias | successor_source_root/support-producer/support-admission.py |
| dense-partition | prepared_source_root/source/dense-support/tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py |
| dense-parser | the sibling build_portable.py |

The top cold custody also loads the final support reader after the source
verification layer. That route accounts for two additional support binds in
the old trace. Optimizing only the nested parent custody would omit it.

## Source interfaces

`derive.py::derive(raw, role)` accepts complete original bytes for eight loader
roles. It returns the candidate and a whole-source inverse. For the two custody
roles, it first reproduces the already published one-pin read optimization:
parent 6,173 bytes / d3ff56122591244a89c4e0e6d7c0e06858fba209087d38eb7d6da891a96cb98c;
cold 10,090 bytes / 1e6e5011ad94bb2df986ecf8f7dfe27ced397c303d35d31a3b2c4a595b680803.
It then changes one loader line. Supplying the intermediate as if it were the
original fails the full original pin. The original pin/same/read body scope is
the published ordinary-JSON, deterministic-hash domain.

All new loader substitutions preserve physical line counts and every complete
function location relative to that retained intermediate. Both custody load()
reads remain. Both support load() reads remain. Parent common.module() retains
its original single read. Every original surrounding census, support body,
Owner inverse, signature check, limit, count, gate, and result comparison remains
in the fixed original source.

The three dense collection expressions are delegated to the complete fixed
derive.py and bounded FindallCache copied from d0a8f1c4b2a96dc5abe6f35ae8ceb805c32ef65d.
Only immutable regex results are cached, keyed by the entire input bytes and
the fixed expression identity. Every list and every complete parse-result
graph remains fresh. Input reads, input hashes, gate results, modules, and
complete parse graphs are not cached.

## Explicit runtime capability

Construct `capability.Capability(paths, bases, deriver, dense_deriver, cache,
fallback_execute=...)` after the outer caller has fully read and fixed every
input. `bases` contains all nine complete original sources. `role_paths(top)`
returns the additional path registry; it does not read or qualify a build.

`execute(raw, path, namespace, role=None, compile_defaults=False)` derives only
those exact paths. Unknown paths go to the explicitly supplied outer executor,
or to the original compile/exec form. It is called after an original physical
read; it does not replace that read. Original compile filenames are retained.
The original common.module compile defaults are passed separately.

The existing 48-file parent custody already dispatches to its Context.execute.
An outer composition can route the six new support/partition/parser roles to
this capability while retaining the old parent/cold interfaces where needed.
It must preserve the old context's own observation counts and proofs. This
package does not silently alter, monkeypatch, or replace that context.

For the top cold custody, an outer source derivation must explicitly inject
`_explicit_dense_loader` into the custody module before executing the returned
candidate. The caller must bind that extra executable layer and its input
proofs. It must not apply the retained read-once layer twice.

`wrap_outputs(original)` can wrap the existing 48-file OutputForwarder. It
adds exactly the support-original and dense-partition routes through a private
derived copy of the complete original common.module loader. All other routes,
saved outputs, and count objects are forwarded to the previous object. The
old three join/composer routes remain handled by the old forwarder.

## Partition import and code installation

The fixed b828 top-level statement remains an actual
`spec.loader.exec_module(build)` call. A same-line capability call follows it.
Consequently the original SourceFileLoader read and pyc behavior executes
before this layer. No global import loader is patched.

On that newly created private module, the added call verifies the complete
physical source twice around installation. It checks the original specification,
loader type, logical filename, all eleven complete function code objects, all
constants, arguments, flags, free/cell variables, bytecode, line/position tables,
exception tables and filenames. It then assigns only parse_source.__code__
from the explicitly derived whole-source compilation. Original globals,
function objects, default unit argument, annotations and other attributes
remain. The ten other complete function codes remain unchanged. A second
installation on the same live module is rejected.

The sidecar records the complete code trees, whole source inverse, both extra
physical reads, attempted/normal-return fields, and each execution count.
It never describes this as executing an unchanged parse_source body.

The declared domain is fixed single-threaded CPython 3.12, unoptimized with
bytecode writes disabled, ordinary fresh modules, unchanged regex globals,
and normal cache operations. __code__ inspection/assignment introduces explicit
audit events. Arbitrary audit handlers, foreign globals, external mutation,
object-identity observers of regex byte values, resource exceptions, and
arbitrary loader/IO exception contexts are outside the equivalence claim.
No full-reader, performance, or numerical qualification follows from this code.

## Finite verification commands

Run each in a fresh ordinary Python process using the exact package lock:

    python3.12 -I -S -B source.py --expected-inputs-sha256 LOCK --output FRESH_SOURCE_OUTPUT
    python3.12 -I -S -B controls.py --expected-inputs-sha256 LOCK --output FRESH_CONTROLS_OUTPUT

The source command executes only the fixed literal producers, source inverses,
AST checks and compilation of Python source. The controls use the 563 original
finite parser fixtures, including 32 original rejection traces. They compare
full typed values, insertion order, all original require decisions, cache
miss/hit results, and complete uninstrumented parser tracebacks.

Additional controls exercise real SourceFileLoader imports, fresh module
objects, both retained custody readers, all four support readers, the
single-read common loader, the unchanged old output-forwarder class,
original second-read rejection traces, full-code mutations beyond co_code,
and failed post-install identity observations. A failed run writes its
complete failure report before propagating the exception. None of these
controls invokes a whole HIA source gate or a complete reader.
