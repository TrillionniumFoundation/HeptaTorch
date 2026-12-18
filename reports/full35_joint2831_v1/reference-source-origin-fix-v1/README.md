# Fixed reference source origin after joint 50222049191

The completed hosted attempt `50222049191` passed all 33 original source gates and the complete public192 context. It failed before reference installation because `reference_source()` tried to read `compatibility/pytorch-reference-requirements.txt` from the materialized candidate. That file is an existing fixed driver input, already present in the unchanged 71-file lock and sparse checkout.

The candidate controller changes exactly two text spans within `reference_source()`: requirements is removed from the candidate-source tuple and added to the existing driver-source tuple. The driver branch uses the existing complete expected bytes, SHA256, mode and Git blob check. The other five candidate files and two driver files retain their original sources. Reversing both edits recovers the complete 35,328-byte old controller.

No file is added to the source-gated candidate. The original source gate, reference installer, independent snapshot preparer, numerical readers, hardware observer, fixed references, resource floor and all timeouts remain byte-exact. The 71-file lock and workflow are unchanged.

## Actual source verification

Desktop job `1a2879f1e82-774e-4556` completed with authoritative exit 0, 437 stdout bytes, zero stderr bytes and both EOFs. Eight real fixed original files were restored with their complete Git identities, SHA256, lengths and modes into independent candidate and driver source projections. Five files belong to the candidate; three belong to the driver. These are fresh physical inputs. This test does not claim to reconstruct the full 3,483-file candidate or transfer historical physical qualification.

Two positive checks invoked the actual production function and compared all eight output files, modes, independent inodes and complete source identities. One check also prebound the driver inputs as the preceding source-input stage does. Eleven required refusals passed: the original missing candidate requirement, mutated driver bytes, mode or Git identity, missing driver with a candidate decoy, missing lock entry, symlink, hard link, missing original candidate anchor, existing output, and a later driver mutation detected by the unchanged complete input reread.

The entire production module was parsed. Only `reference_source` changed; every other function and class AST is identical. The 34 complete `Inputs.bind` call sites are retained in a census and explicit source-origin audit. Later input reads refer to declared outputs of successful preceding stages or rereads of the same frozen files.

This is source and file-custody evidence. No Python installation, Torch import, HIA application execution, F64 acceptance, or original35 numerical qualification was performed by these controls.

## Original failure

The complete log of job `154891665293` is 68,356 bytes, SHA256 `1557258ceac78ec765bf2577ec25cbfa160c6b7027bb122d9c191d72ca03f026`. Its stack names the absent candidate requirements path immediately after the successful public192 context.

The original complete failure artifact is `17197956495`, 2,248,323,444 bytes, SHA256 `59a654a109bb3fb6e4c1998281a3798d9166d375e5483b6511dc09c8ff16fb1e`. The original input artifact is `17197311362`, 3,393,695 bytes, SHA256 `6ccefb5986d3f691e2a36d4d78542bb2e4f001d4afa337733b118eb78a34fdae`.

Those identifiers refer to the original failed attempt. They do not record successful F64 or full35 acceptance. The source correction itself does not trigger a new hosted run; the separately recorded execution marker owns any later attempt.
