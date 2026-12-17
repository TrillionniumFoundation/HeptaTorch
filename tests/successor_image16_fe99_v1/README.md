# Actual FE99 source admission on the 2831 image

This adapter checks the complete source path for the original two 228-byte
Half/BFloat16 plus F32 FE requests. It does not execute tensor arithmetic,
replace a native expected value, or transfer a historical numeric qualification.
The original 40 plus 2 runner and its complete allocation, Owner, and tombstone
assertions must still execute on the actual bound image.

## Complete original and actual source checks

`fe_routes_basis.py` is the original 10,401-byte reader, unchanged. Its
`prove_bodies` runs against the separately identified complete canonical800
source, and its result is explicitly named `historical800_only_complete_original_proof`.
The actual 2,831-function image is checked separately, including its entire
9,255,978-byte source SHA256, both complete original contracts, and the complete
18-function linked rounding unit. The original selected population remains
99: 88 unchanged aggregate bodies, nine changed aggregate wrappers, and two
unchanged external rounding leaves. Only those two leaves are added to the
aggregate call graph; support-local functions never shadow aggregate definitions.

Ten whole-body alias inverses establish the original canonical terminals.
Four complete body inverses cover the extra F64 wire guard, publication protocol,
view-release private-base call, and family220 gradient-binding private call.
Every original pure subtree is walked completely. Its only additional reachable
name is the fully inverted `rankn_previous_valid` alias; no constructor is added.

## Actual wrapper partitions

The original descriptor and all-eight-Owner contracts supply rank 1, shape [2],
requires_grad 0, no gradient/parent/view edges, and the complete 84-word field
derivation. Factory dtypes 5 and 6 and promotion/result dtype 0 are all checked.
Families 0, 217, and 220 are each checked, independently of a fresh-state assumption.
Live and owned states are conservatively crossed over 0 and 1, and publication
markers 0, 1, and 2 retain their original meanings.

Node indices, original tokens, incarnation, row addresses, descriptor addresses,
and legacy return values remain opaque symbols. Descriptor addresses range
from 1 through U64_MAX-672
and Tensor row addresses from 1 through U64_MAX-64. These bounds preserve bit63
pool tags and follow the original complete 672-byte descriptor and 64-byte row
invariants. Every field read, including its final byte, fits without unsigned
wrap; physical Owner length is never used as a tagged logical-address bound.
`fe_partition.py` loads a private copy of the fixed `bounded_guard.py`.
A comparison already decided by the original
reader retains its result. An unresolved opaque comparison is explored in both
directions using its operation and both complete operands as its identity. All
terminal branches must pass; a failed, infeasible, unfinished, or over-budget
branch is never discarded. Unknown calls, writes, and unsupported operations
still fail closed. The shared reader file is not changed.

The geometry validator's entire 20-function read-only subtree is also identified.
Each original consumer uses its result solely as `result == 1`, so both return
classes are checked. This is a source-domain proof for ordinary successful FE
constructor/Owner states; it does not admit corrupt Owners or substitute for
execution of the original geometry reads on the bound ELF. No arithmetic kernel
or Owner mutation is interpreted. All actual cleanup paths must delegate exactly
once to the whole original release body with unchanged arguments and return
identity. The gradient and view-release paths prove the original zero-edge result.

Proof-only cuts expose unchanged continuations in the three modified in-place
regions. Every cut is reversible back to the entire actual function. Publication
retains the same state, address, and value-1 write; all original allocation and
retirement code stays byte exact. The production HIA source is never modified.

## Integration

Place these files beside the already frozen `bounded_guard.py`:

- `fe_domain.py`
- `fe_partition.py`
- `fe_routes_basis.py`

Call `fe_domain.prove_bodies(source, canonical, support, contract, tombstone, names)`
with the same six arguments as the original reader. `source_paths()` returns all
four complete Python producer dependencies for the enclosing capture. The caller
must retain the complete actual cold-build, rounding object, and linker proof.

The standalone command takes `--source`, `--canonical`, `--support`, `--contract`,
`--tombstone`, and a fresh `--output`. The complete report contains every actual
body identity, every completed guard trace, every field-read origin, every legacy
delegation, and all before/after full input identities.

The actual source run checks 380 guard-domain combinations and 500 completed
partition leaves, with zero omitted or unfinished branches. The accompanying
source-control runner checks four positive controls and 13 fail-closed negative
controls, including a changed whole canonical alias, a changed publication value,
one failed opaque branch, an unfinished partition budget, unknown calls and writes,
restoration of the private comparison after failures, and retention of both
bit63 address classes with every last-byte read in bounds. These counts describe
source checks only. Numeric qualification remains the original three allocations,
two live results, one retired promotion, all eight complete Owner tables, and every
word of the 84-word promotion tombstone on the new image.
