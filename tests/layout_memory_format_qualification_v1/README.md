# Layout and memory-format scalar ABI qualification

This route builds two independent stock-HIA native libraries containing all 37
functions and 11 SysV exports from
`tools/current_runtime/layout_memory_format_value_v1`. It executes the complete
existing dtype, public-argument, property, metadata and Python-object lifetime
population against each receiving image, then adds layout and memory-format
value metadata. The shared library is produced by the HIA compiler and HIA
shared linker. C/C++ are used for foreign callers; the existing documented
CPython adapters remain host infrastructure.

## Current source scope

The new exports are `heptatorch_layout_value(operation,value,index)` and
`heptatorch_memory_format_value(operation,value,index)`, each taking three
full-width unsigned 64-bit arguments. They expose primary/alias/C++ stream/repr
lengths and bytes, reducer-route metadata, registration position and family
count. They allocate no Tensor, Python object, buffer or Owner state.

The complete original nine-export fixture constructor is imported by its exact
source identity. Its 96,669 calls per load remain a byte-identical ordered wire
prefix: 773,352 foreign scalar calls over two cold chains, two languages and two
load/unload phases. The old dtype frontend continues to use its exact seven
symbols inside the independently inspected eleven-export image.

## Independent observed values

`tests/layout_memory_format_reference_v1/readback.py::read(directory,inputs)`
admits the complete independent reference before native execution and again
after it. The reference contains 24 C++ records, 7,043 Python primary requests
and 13 public binding observations. It retains exceptions, warnings,
serialization failures, copy/deepcopy outcomes, complete namespace insertion
order and object-identity relationships.

`actual.py` joins C++ enumerator input names to Python binding input names and
uses the actual C++ enum values as ABI values. It reconstructs metadata from
complete actual text, actual own-method membership, actual namespace order and
actual family identity counts. It imports no HIA/spec/result table. A difference
between actual registration order and the HIA implementation remains a real
native comparison failure.

For the frozen source population, the expected observation census is 48 lengths,
463 bytes and 36 scalar facts, or 547 semantic calls per load. Runtime counts
come from the actual records. Separate raw ABI controls add 9,916 requests per
load, covering operation-before-enum-before-index precedence, invalid enum
values, empty aliases, nonzero scalar indices and uint64 boundaries. Those
invalid ABI words are never sent to PyTorch. With the expected actual census,
the complete foreign population is 857,056 calls; this is a planned count until
the corresponding actual run and independent pure readback succeed.

## Entire inherited execution and evidence

The workflow retains all 23 original execution steps, including both original
cold compiler chains, scalar/shared/property gates, actual dtype-object
reference, old nine-export runtime and its complete pure reader. New steps add
the independent layout/format reference and this eleven-export native/pure
route. The 360-minute job bound and all original process, workspace, output and
compiler limits are retained.

Each receiving library preserves all 41 original malformed-object controls,
six insufficient output/workspace cases, exact-capacity behavior and standalone
invalid-object refusal. Both complete C11 and C++17 callers verify all 11 actual
symbol origins, unload/reload mappings and full result words. Their eight load
phases require 88 export lookups. The original Python-object frontend retains
its separate 84 actual export lookups and complete argument/property/partial
construction/surviving-owner traces. Every original before/after reference gate
remains mandatory.

The whole source ledger retains every immediate parent source and every literal
edit, with forward, recorded-position inverse and global inverse checks. Whole
unchanged helper bodies are pinned separately. The workflow ledger retains the
complete original workflow, every edit, unchanged original steps and all
checkout/archive source identities. The pure reader independently rereads
complete native bytes, receipts, maps, reference outcomes, request prefixes,
raw results and source identities.

## Qualification boundary

Source admission and JavaScript source-model checks do not qualify machine
code. This route can qualify only the actual scalar value ABI and preservation
of the existing dtype behavior after the current two cold builds and full pure
readback succeed. It does not materialize layout/memory-format Python objects
and grants no Tensor layout/backend, autograd, accelerator or full-PyTorch
acceptance credit. The public acceptance ledger remains HOLD.
