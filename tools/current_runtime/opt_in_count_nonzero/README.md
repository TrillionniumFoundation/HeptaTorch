# Recovered native count_nonzero sources

Status: **SOURCE_RECOVERED_NATIVE_NOT_RERUN**.

This branch preserves ten source files recovered from the authoring session
after the original execution host became inaccessible. It starts from commit
`da17cd0a8e28b4286039cfd3f150326326cdd5b9` and does not change the canonical runtime
or either frozen oracle lock. The new public operation is command138; its
wire and checked native composition are declared in source-contract.json.

Eight recovered files have SHA-256 digests that exactly match values observed
before the connection loss. resources.py and dispatch.py were recovered from
their complete authoring calls, but their original on-disk SHA-256 values had
not been observed. Their recovery digests identify these strings only.

## Recovered file inventory

| Repository-relative file | SHA-256 | Recovery basis |
| --- | --- | --- |
| `tools/current_runtime/opt_in_count_nonzero/command.hepta` | `c9649aa28262be78b0283e450d8f42752f734ff998ef18b07d3e8c7089e5ded0` | Matches previously observed digest |
| `tools/current_runtime/opt_in_count_nonzero/count.hepta` | `28412f0fdf1a4a7f65748b97d30fff5cef4a06017ed6ed9267b4def5ddda58e7` | Matches previously observed digest |
| `tools/current_runtime/opt_in_count_nonzero/dispatch.py` | `af7033a611e44600451a4d5500af8ef00a9824cd566548f37aad9ad26236c8b5` | Original disk digest unavailable |
| `tools/current_runtime/opt_in_count_nonzero/lifecycle.py` | `651a647df22f60576993488ffa4269f2b6beac23d92f5a19b7403516c3897ab8` | Matches previously observed digest |
| `tools/current_runtime/opt_in_count_nonzero/parser-transition.json` | `94a2c91ee6a39c1349320d22efb4ff13aad4ff4a23788df4f807619f5e051fa3` | Matches previously observed digest |
| `tools/current_runtime/opt_in_count_nonzero/project.py` | `cd5e79b691fe1b7e1cf6f6098c56096dbb604580ca65c88308bcab86b31ed3c6` | Matches previously observed digest |
| `tools/current_runtime/opt_in_count_nonzero/qualify.py` | `06429cf85a2f813657443ed785e728fa99379b9125058282c62576980663c3d2` | Matches previously observed digest |
| `tools/current_runtime/opt_in_count_nonzero/resources.py` | `67208b350b007c92a53f89f11562a13c4b011e515c1982b972460a50d87932da` | Original disk digest unavailable |
| `tools/current_runtime/opt_in_count_nonzero/source-contract.json` | `93b3247c9aef27f2af4bdb9f5ef8f0174df3bd78278e80de6e4c7a35a64be122` | Matches previously observed digest |
| `tools/current_runtime/verify_existing_logical/qualify.py` | `0d8a5ccc94cc9f7a6c6897247d091e9c7e1f1566c76e4acce1484f75d0469917` | Matches previously observed digest |

## Previous observation and current execution status

The disconnected host was observed completing a native 848-function build
and a 1,064-case count_nonzero qualification with exit code0. That observation
included six ordinary dtypes, 152 F32 requires_grad cases, 112 empty outputs,
24 invalid-input or transaction controls, three same-frame result references
and 11,268 request/response frames. All eleven original locked Torch provenance
checks reported true. Those are observations of the previous run.

The old ELF, full report, owner snapshots and raw transport are currently
inaccessible. They are not supplied or recreated by this commit. The restored
files have not been built or executed on the recovery host. Seven OOM controls,
an 18-case unknown-opcode regression and the 3,648-case logical replay on the
old 848-function image were started before the loss of access; their final
states remain unknown. No successful outcome is assigned to those runs.

The native kernel calls the existing private logical_reduce with an empty
axis tuple to construct Bool truth, then si_sum_integral with the requested
axes to produce detached I64 output. None and an empty tuple both reduce all
axes for count_nonzero. The parser and dispatcher are pinned and checked;
the intermediate Bool is never published. lifecycle.py measures all eight
native object kinds and every valid internal descriptor. Its page accounting
verifies each 172,032-byte descriptor arena Storage and kind6 handle instead
of ignoring additional native allocations.

## Required reconstruction before fresh validation

The base tree lacks the command132 and command136 components that preceded
this count_nonzero projector. It also lacks
`tools/current_runtime/verify_existing_logical/source-contract.json`.
The recovered projector deliberately retains its exact predecessor pins and
will reject an incompatible source. Reconstruct those prerequisites, preserve
the original source provenance, and perform a fresh cold native build and
qualification before publishing a new native-pass claim. Missing original
files must be identified as newly implemented when exact recovery is impossible.

The existing public interfaces also retain two explicit boundaries: direct
Half command111 views are unsupported, and the raw typed factory rejects
F64/F16/BF16 requires_grad inputs before count_nonzero is reached. Half layout
fixtures compare the actual layout after F32 view conversion; materialized
overlap, holes or zero strides do not count as direct Half-view coverage.
