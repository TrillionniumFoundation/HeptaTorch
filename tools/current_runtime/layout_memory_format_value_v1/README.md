# Layout and memory-format scalar value core

This is an independent source-only extension of the complete public dtype-object
program. The entire30-function parent and all9 existing scalar export ABIs remain
byte-identical. Seven new pure functions implement two three-uint64 exports,
producing37 functions and11 exports in total. No Owner, Tensor, allocation,
storage, native deadline, resource policy or public acceptance record changes.

## Interface

Both declarations are in heptatorch_layout_memory_format_value.h and retain the
complete original dtype-object header chain:

    uint64_t heptatorch_layout_value(uint64_t operation, uint64_t value, uint64_t index);
    uint64_t heptatorch_memory_format_value(uint64_t operation, uint64_t value, uint64_t index);

The result is status in high32 and value in low32. Success has status0. Every
error has a zero low word. Inputs remain full unsigned64-bit words. Error priority
is operation>=11 -> status2, invalid enum -> status1, invalid index -> status3.

| Operation | Result | Index |
| --- | --- | --- |
| 0 /1 | primary-name length /ASCII byte | 0 /less than exact byte length |
| 2 /3 | optional-alias length /ASCII byte | 0 /less than exact byte length |
| 4 /5 | C++ enum stream-name length /ASCII byte | 0 /less than exact byte length |
| 6 /7 | fully-qualified repr length /ASCII byte | 0 /less than exact byte length |
| 8 | reducer kind: Layout0, MemoryFormat1 | 0 |
| 9 | initializer registration position | 0 |
| 10 | number of values in this family | 0 |

Every operation, including10, requires a valid family enum value. Empty aliases
return length0; every alias byte request then fails with status3. The longest
primary name is17 bytes, longest alias24 bytes, and longest qualified repr23 bytes.
All names in this core are verified ASCII; the future Python reference preserves
actual Unicode strings and their separate UTF-8 bytes.

## Enum values and initializer order

| Family | Value | C++ enum | Primary binding | Registration position |
| --- | ---: | --- | --- | ---: |
| Layout | 0 | Strided | strided | 0 |
| Layout | 1 | Sparse | sparse_coo | 1 |
| Layout | 2 | SparseCsr | sparse_csr | 2 |
| Layout | 3 | Mkldnn | _mkldnn | 6 |
| Layout | 4 | SparseCsc | sparse_csc | 3 |
| Layout | 5 | SparseBsr | sparse_bsr | 4 |
| Layout | 6 | SparseBsc | sparse_bsc | 5 |
| Layout | 7 | Jagged | jagged | 7 |
| MemoryFormat | 0 | Contiguous | contiguous_format | 1 |
| MemoryFormat | 1 | Preserve | preserve_format | 0 |
| MemoryFormat | 2 | ChannelsLast | channels_last | 2 |
| MemoryFormat | 3 | ChannelsLast3d | channels_last_3d | 3 |

MemoryFormat0 additionally has the exact24-byte binding
legacy_contiguous_format. This is one alias of the same value, so the complete
public namespace has13 spellings and12 canonical family/value pairs. Mkldnn keeps
its leading underscore. Enum order and initializer registration order are
independently recovered from the complete original sources.

## Reducer and object boundary

Layout has no native __reduce__ method. The original serialization module registers
copyreg with _get_layout(str(object)); its complete helper searches actual Layout
objects. MemoryFormat has a METH_NOARGS __reduce__ returning its stored
fully-qualified name such as torch.contiguous_format. Operation8 identifies these
distinct source contracts. It does not run copy/pickle, promise their success,
construct a Python object or reuse dtype's different name-reduction rule.

Public type declarations, exact type checks, names and reduction routes are
preserved as original source evidence. This scalar layer does not implement a
CPython singleton transport, global torch installation, tensor backend support,
new memory-format behavior or a public acceptance transition. Those require fresh
independent object and call observations. Copy/pickle exceptions must remain
complete observations rather than disappear from the future reference.

## Source construction and provenance

    python3.12 -I -S -B tools/current_runtime/layout_memory_format_value_v1/compose.py --output <fresh-directory>

compose() returns complete aggregate bytes and the full source proof. It reruns
the original dtype-object constructor, absorbs all of its complete input facts
and retains its original nested source, numerical-model and negative-control
proofs. It then checks every old body, all11 ABIs, actual typed SSA/CFG facts, the
new source model, both whole reverse transformations and all source inputs again.
The CLI writes aggregate.hepta and the complete source-admission.json, while
printing a compact summary instead of duplicating nested original text in logs.

upstream-source.json includes14 complete paired Git source files from
PyTorch31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 and official-wheel source
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, with exact bytes, SHA256, Git blobs and
URLs. Every pair is byte-identical. Installed wheel headers remain separate
physical inputs in the future reference; Git-pair equality does not claim their
bytes are equal. spec.py derives enum, registration, stream names, alias and
reducer routes from those full originals without importing Torch.

The source contract records the full original124495-byte parent and exactly two
whole-source edits: change only the complete export/program prefix, then append
the complete new metadata after the unchanged final parent function. Forward,
recorded-position reverse and global reverse all restore every original byte.

## Independent source checks

The independent JavaScript checker parses all37 whole functions, checks every
parameter, local SSA definition, typed call, control-flow edge and reachable
acyclic block/call graph, and interprets the actual integer instructions with
BigInt. It independently derives names and order from upstream source, checks
all48 lengths,463 name bytes,36 scalar leaves and27132 boundary-grid requests,
and rejects17 meaningful spelling, boundary, registration and reducer mutations.
All25 added blocks and20 edges are reached. Executed byte shifts are0..56.

The full uint64 claim uses the exact actual guard chain plus every finite valid
semantic leaf. The remaining unsigned regions are whole intervals rejected
before unsafe or narrowed arithmetic; it does not claim to enumerate2^192 input
triples. No bytes are interpreted through imprecise JavaScript Numbers.

source-model-audit.js exposes heptatorchLayoutMemoryFormatValueAudit(artifacts),
where artifacts maps the contract's complete repository-relative source paths to
their full text. It returns the reproducible source-only result. It requires no
filesystem, network, Node API, Python interpreter or archived/native execution.

The original dtype-object program has separate historical real qualifications.
This package does not transfer those passes. At this checkpoint HIA compilation,
native scalar execution, fresh PyTorch/C++ reference, copy/pickle behavior and
CPython object transport remain unexecuted for the new two exports.
