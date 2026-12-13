# Complete independent replay evidence for the combined 1457-function runtime

This increment retains both complete 20-file readers and the actual results of their full independent replays against their own native records for the same combined runtime.

| Scope | Native job | Independent replay job | Fixed cases | Frames | Owner observations | Result |
| --- | --- | --- | ---: | ---: | ---: | --- |
| CPU I64 count_nonzero, opcode158 | 1a26ccfa8ea-10ced-104ec | 1a26d1562db-10ced-10892 | 82,274 | 49,858 | 181,090 | Passed |
| CPU I64 nonzero(as_tuple=False), opcode159 | 1a26ccfbdbf-10ced-104ed | 1a26d2dfd7a-10ced-109bd | 6,756 | 27,104 | 101,501 | Passed |

Both replays preserve complete numerical counts, all 17 observable tensor fields, complete requests/responses and before/committed Owner records, original reference order, source input identities and physical modes. Opcode158 retains the 55,382 observed output mutation and alias-release checks. Opcode159 retains its measured output shape, strides, storage offset and initial Version observations; it does not add post-result mutation qualification. The protocol totals are 151 and 59 respectively, each including its eight late-failure transactions.

The same native image is SHA256 d04effe8f59f6cb36a02b4a285751cf375ff5f267a5fedfb653a862a557b0837; the complete 1457 source is b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5. Earlier1451 results are not transferred. The replays executed no native image, Torch, HIA interpreter or subprocess.

## SOURCE and history

Opcode158 SOURCE job1a26d021542-10ced-10787 passed283 new rejection controls. Opcode159 recovery SOURCE job1a26d157ae6-10ced-10894 passed259 new controls. Historical302 and188 control results remain historical and were not counted as new executions.

Original preparation job1a26cedfddd-10ced-1067e retains an unknown historical execution outcome. Its formal retirement fences future launches of that request and does not assert past nonexecution or current process quiescence. Recovery used a new isolated source/output namespace. The full original history, fence and explicit controller inverse remain included.

## Evidence boundary

This payload contains40 complete reader source files, the small actual SOURCE/preparation/replay reports, exact intents and complete original H authority text. Its ancestor source directories remain fixed external dependencies under the included complete contracts and full module derivations.

Full raw native frame/Owner/CAS trees and additional large source-proof, census and replay artifacts remain in their separately pinned original directories; this increment is not a complete offline archive. Original native record directories were not modified. The manifest separately records known physical modes and Git publication mode; unreturned physical metadata is explicitly unknown.

The finite cases do not establish OOM handling, every upstream overload, or complete-runtime conformance. Root alone performs Git tree, commit and ref operations.
