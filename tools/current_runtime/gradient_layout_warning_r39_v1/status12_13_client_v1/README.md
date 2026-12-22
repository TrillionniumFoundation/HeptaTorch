# Status 12/13 Python error mapping on merged35

This is an explicit 13-module client candidate and a bounded evidence bundle. It adds two error translations to the callback-safe client: native status 13 from requires_grad_ and native status 12 from backward become the frozen PyTorch RuntimeError class/message. The complete previous _tensor.py and the exact two literal edits are included; the other twelve modules are unchanged. The warning callback locks, once flag, query ordering, and partial-error paths are preserved.

## Actual observations

| Population | Client | Native source/product qualification | Actual result |
| --- | --- | --- | --- |
| Original F32 controls24 + view32 | 44b9 | merged35 cold-v2 | 16/24 F32 controls, 8/16 F32 views, 0/16 F64 views; original failure retained |
| Same frozen 56 cases | bc480 | same image bytes, cold-v3 identities | 24/24 F32 controls and 16/16 F32 views; 0/16 F64 views; overall FAIL_COMPATIBILITY_PRESERVED |
| Six callback/error-filter controls | bc480, paired with historical 87efe client | merged35 cold-v3 | 6/6 accepted, including one expected bounded historical deadlock, five completed processes, full exception/caller comparisons |
| Original F64 binary 976 + zero-axis16 | 44b9 | merged35 cold-v2 | 992/992 PASS, 992 sessions, 123122 frames, 177088 commands |

The 992 result belongs to the 44b9 client and is not transferred to bc480. The remaining sixteen F64 no_grad/view failures are native gaps and are not repaired by these Python mappings. Every original observer, comparator, reference population and numeric policy remains unchanged. No PyTorch oracle was executed for these runs.

## Source and evidence boundary

The module table fixes complete bytes, SHA-256 and immutable Git blob IDs for all thirteen modules. The source report proves the two-edit full inverse. The original view/reference archive and all three original F64 binary archives were read and every member verified in new physical namespaces. This compact publication includes the source, exact path-only binary driver inverse, complete aggregate reports, actual tool requests, authoritative terminal states, both complete stream tails, and the captured tool SDK objects. Per-case observations and full wire captures remain at the absolute paths and pins in those reports; this is not a new self-contained scientific wire archive. Existing complete public source archives remain authoritative. Physical identifiers are recorded as strings where originally captured; these records do not claim reuse of a vanished historical file identity.

All new files are isolated. This package does not select a default frontend/runtime or move any Git reference. All 17 full-rewrite gates remain HOLD.
