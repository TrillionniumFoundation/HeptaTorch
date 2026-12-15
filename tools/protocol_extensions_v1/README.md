# Registered wire extensions 225–229

This is a partial, explicit allocation table for the five extensions inspected
here. It does not reconstruct or allocate opcodes 0–224, and it makes no claim
about unrelated historical protocols.

| Opcode | Owner | Operation | State |
| --- | --- | --- | --- |
| 225 | `rankn_expand_v1` | `expand` / `expand_as` | Published source |
| 226 | `rankn_repeat_v1` | `repeat` / `tile` | Published source |
| 227 | `rankn_unfold_v1` | `unfold` | Published source |
| 228 | `rankn_roll_v1` | `roll` | Published source |
| 229 | `typed_sgd229_v1` | Typed functional plain SGD | Candidate source; the number is allocated |

All five use protocol version 1. Their individual source modules define the
arguments, actions, dtype/layout domains and failure behavior. Registration
does not promote a candidate runtime, transfer old tests or establish PyTorch
compatibility.

## Resolved source conflict

The retained `typed_sgd_v1` source also used 228. It cannot be composed with the
published roll dispatcher. It is listed separately as a retired conflicting
claim, not as another owner of 228. New SGD uses 229 and the `tsgd229_` namespace;
it has no 228 compatibility alias. Existing historical files remain available
for exact source inverses and diagnostics.

The allocation inspection used main commit
`b675254fe38cdec3072c2676d194136f7325d3c1`. At that snapshot no 229 allocation
was found in the inspected current-runtime code and protocol documentation.
`allocation-audit.json` records the exact tree boundary, changed subtree reads,
search limitations and complete aggregate identities. The new SGD candidate
has source SHA-256
`9dc36c233e1b10a5775e94b2226223469756e2159bf48687c36954d5c96289da`.

## Executable consistency check

Run from a complete checkout:

```sh
python3 -I -S -B tools/protocol_extensions_v1/check.py
python3 -I -S -B tools/protocol_extensions_v1/check.py \
  --runtime /path/to/complete/aggregate.hepta --require 225,226,227,229
```

The source-only check reads each complete registered dispatcher and response
emitter, checks their fixed body identities and verifies both the actual
word-zero selector and response opcode. Python router constants are read with
`ast.literal_eval`; source producers are not executed. Allocation must be unique.

With `--runtime`, the checker parses the complete HIA extent and admits only the
registered whole dispatcher bodies, including their declaration-only aliases.
For every present registered handler it requires a matching dispatcher and the
complete correct response emitter. It rejects the retired `tsgd228_command`,
unknown direct dispatchers claiming these numbers, mismatched response bodies
and missing required extensions. A runtime may implement a subset of the table;
`--require` makes the caller's intended subset explicit.

The optional `--output FILE` saves a new receipt containing complete input hashes
and the checked source identity. This check runs no native process and supplies
no numerical or ownership qualification. Indirect/dynamically computed opcode
dispatch is outside this deliberately small recognizer and is not automatically
admitted as a new extension. A new extension must be registered with its explicit
router before it can be required by this check.

During development the check accepted the complete guarded 2191 source
(`e2b12e49…`), the 229 SGD candidate (`9dc36c23…`) and the existing roll2174 source
(`4594dce4…`). It rejected the old conflicting SGD228 source (`8f069e32…`). Those
are source-consistency observations, not passes for those runtimes' behavior.
