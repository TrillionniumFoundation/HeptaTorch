# Relocatable final1300 build and independent second cold build

This increment adds production `build_portable.py` and `partition_portable.py`, with usage in [BUILD.md](../../tools/current_runtime/integrated_retaintrue_math1300_v1/BUILD.md). Reversing only declared repository-local discovery changes recovers both complete original modules. The HIA aggregate remains `3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79`.

| Actual run | Observed result |
| --- | --- |
| Second independent cold, job 1a2674cd62e-10ced-af15 | Exit 0; 26 fresh objects, manifest/source/link request and complete ELF equal the first cold build. Distinct output identities; no object reuse. |
| Relocated partition and native build, job 1a2675b9b18-10ced-afba | Exit 0; two CLI invocations and 27 compiler/linker children passed. All 26 objects and the ELF exactly reproduced the original build. |
| Initial relocated controller, job 1a2675936a6-10ced-afa0 | Exit 1 before partition/native compilation because an embedded Python string was not raw. Original source, stderr, failure and authority are retained. The successor changes only its output directory and raw-string prefix. |

The image has 5,623,808 bytes, SHA256 `1d2a9172b5e34fb17ad5eda50fb290443ff9623cbd77cdbf92c9ea5b1055883a`. Fixed compiler/linker identities and original object, stack, 120-second child and 3,600-second outer-build limits remain unchanged. Two source-access refusal controls passed. The audit covers Python file opens and declared build inputs; it does not claim native syscall tracing.

This packet contains selected complete source programs, all JSON/stdout/stderr records from the three evidence directories except copied checkout/toolchain contents, and full input identities. Compiled object/image bytes and compiler/linker binaries are not included. The actual controllers read and compare complete object/image bytes; resulting evidence and hashes are preserved. The aggregate and original builder are directly tracked by the preceding source increment.

These are actual build/reproduction results. No Tensor/autograd runtime executes here. The fixed target remains 2,590 native declarations, 688 derivative declarations and 17 complete systems, with zero full declaration/system closures. The canonical 800-function application is unchanged.
