# HELD integration of the integer-axis mean parser

The currently composed public4019 Runtime still contains the earlier tuple/list mean parser. This candidate applies exactly the already implemented integer-axis parser replacement: an exact Python int is required in the first position, while subsequent exact bool values normalize to 0 or 1. It keeps scalar bool rejection, leading bool rejection, int-subclass rejection and the original locked native transaction.

Only one 139-byte span becomes 305 bytes. The resulting complete Runtime._mean_dimensions body is byte-identical to the historical 6f141daa1b309b3939400caf3ed457f0440c4fc9 candidate. Every other current Runtime byte, including current F64 mean dispatch, scalar-index behavior and loader, is unchanged. Full parent and candidate sources and the exact forward/inverse edit are retained in complete-single-method-derivation.json.

The historical integer161 workflow reported 322 finite comparisons on its own old candidate. That result is not transferred to this new composition. Root has read the bounded reports, not the full collection body.

This file is HELD and is not installed or registered. Its existing loader and canonical fixture still describe the published v2 Runtime. Before numerical use, the full SOURCE fixture, component, strict profile/qualifier and current collector inputs must be rebound and executed. The current v2 SOURCE jobs and the six-collector/seven-suite native plan are unchanged by this isolated candidate.
