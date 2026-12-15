# Combined expand and repeat comparison

The `hia-layout-extensions.yml` workflow reconstructs the original HIA2019 source,
adds opcode 225 expand/expand_as, and then adds opcode 226 repeat/tile. It performs
the complete composition and native compilation twice, with separate source and
object directories and one freshly bootstrapped pinned HIA compiler and linker.
The function population comes from each current source admission; no historical
combined image hash or function count is accepted as the current result.

`cold_pair.py` checks every original source, object, compiler/linker process
stream, link request and final ELF byte using the fixed complete artifact reader
from `tests/native_extensions_v3/cold_pair.py`. Its only adaptation substitutes
the actual native unit population into six explicit literal contexts. Reversing
those substitutions must recover the complete original reader bytes. Shared
artifact inodes are rejected, and external native build inputs, source
admissions and candidate receipts remain bound to the selected build.

The reference environment uses CPython 3.12 and the exact official CPU Torch
wheel in `compatibility/pytorch-oracle-lock.json`. `oracle.py` verifies the full
original wheel, every one of its 12,567 immutable installed members, the actual
loaded Torch extension and CPU library, CPU capability, version, build commit,
private interpreter and pip installation receipt. It runs before and after the
reference collection and native comparisons. The independent expand collector
also performs its own complete wheel-member custody checks and emits raw actual
Torch observations for the separate geometry reviewer.

Both reference collectors run with their private interpreter's `-I -B` flags.
They must not use `-S`, which would hide the installed Torch package. Native
tests, builders and pure artifact reviewers use `-I -S -B`. The workflow never
uses the repeat collector's model-only option for a differential result.

The selected second combined ELF must pass all supplied actual expand and
repeat/tile observations, fixed expand cases, repeat protocol and allocation
controls, and the 36-case expand-to-repeat integration population. Integration
checks cover six dtypes, ranks 2, 5 and 64, both repeat/tile operations, source
root release, zero-stride/gapped views, independent result storage and final
ownership reclamation.

`final.py` requires the complete declared populations and exact selected ELF,
rechecks the cold pair after testing, and requires unchanged oracle identities.
Its success status is `PASS_LAYOUT_EXTENSIONS_FINITE_TORCH_DIFFERENTIAL`. This
is finite coverage for these two extensions. Full predecessor regression,
whole-PyTorch qualification and complete rewrite are explicitly false.

The archive step preserves actual raw frames, owner observations, process
streams, bootstrap outputs, generated source, native artifacts and partial
failure evidence inside a PAX tar with a complete member manifest and hashes.
It excludes the private installed environment and original 200 MB wheel from
upload; their complete immutable identities remain in the evidence. Archiving
or uploading a failed run does not make any qualification step successful.

Local syntax checks and cold-pair execution do not establish that the GitHub
workflow or actual Torch comparison has run. Use the matching commit's real
Actions conclusion, logs and evidence for that result.
