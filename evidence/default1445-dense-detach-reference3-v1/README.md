# Three exact original dense detach inputs

Two Half47 inputs and one F64_48 input completed new fixed-PyTorch observations. They reproduce the original dense `[2]`, stride `[1]`, offset-zero factories without an intermediate view.

| Input | Original raw bytes | Actual calls |
| --- | --- | --- |
| F16 | `003c0080` | detach; input fill(1); detached fill(2) |
| BF16 | `803f0080` | detach; input fill(1); detached fill(2) |
| F64 | `000000000000f03f0000000000000080` | detach; input fill(1); detached fill(2) |

Every output is a distinct Tensor sharing Storage and Version with its input. Version advances 0→1→2 and all participants observe both writes. Weak references confirm source Tensor collection; root and input are two Python bindings to that same object. The detached output remains valid. All 36 snapshots retain the original 14 fields: 504 fields checked in total.

Both SOURCE runs admitted five complete files and passed 12 identity controls each. Each reference independently passed the original 11 provenance checks and all 12,567 installed records before/after execution. These new runs use the original35 private pool. Earlier parallel-v3 original21 results remain history and are not transferred as qualification.

`root-closure.json` records full original-H, byte identity, snapshot, alias and release checks. Complete SOURCE and reference reports, observations and original H envelopes are retained alongside it. Original Half47/F64_48 failures and old refusal predicates remain in history; native Owner successors must still qualify. Default800 and acceptance counts remain unchanged: 0/2,590 declarations, 0/688 derivatives, 0/17 system contracts.
