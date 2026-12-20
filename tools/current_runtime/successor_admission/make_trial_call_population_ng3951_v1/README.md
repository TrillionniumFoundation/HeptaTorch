# Complete NG3951 make_trial call population

This package binds every direct call in the complete fixed 31-unit native source
input. The actual source checker found 3,775 definitions, 41,663 calls and
206,416 instructions. It resolves unit-local definitions before external
exports, validates complete import/export and call signatures, and checks
all actual CFG call/return arguments. Private rng03 functions remain distinct
from identically named functions in the other units.

There is exactly one actual make_trial call: owners::step_impl, block attempt.
The unique reverse-reachable public exported root is owners::step. The source
path is step -> tensor_step -> step_impl -> make_trial. The complete proof
contains all 41,663 call records and the full manifest identity, not only counts.
The noncall opcode whitelist is explicit; it is not a proof of each opcode's
arithmetic semantics or whole-runtime safety.

## Actual checks and complete originals

The original checker finished with exit 0, both output EOF markers and empty
stderr. Its complete proof is 24,157,621 bytes, SHA256
eba6a6f180f158594dee47639c9db03cf4cd09168b3167d3cf474b37b0da4e9a.
The original archive contains 101 regular files and 64,532,579 bytes, including
the 31 source units, full projected and full aggregate source, input physical
ledgers, all executed checker modules, request, stdout, stderr and terminal.
The whole XZ is 2,273,232 bytes, SHA256
acc7bcf64e5976cc8c7cfbb259d6e65943f14ab27b821f87e4ece0b1acca5664.

A new independent reader restored every original byte and mode, executed the
checker again in a fresh physical identity, and compared the entire proof:
the 24,157,621 bytes are exactly identical. Its full 40-member, 24,456,955-byte
evidence archive is included separately under reader-evidence-v1. Old physical
ledgers are retained as evidence and never adopted as the identity of a new copy.

## Reproduce

Run with assertions and isolated Python, using new nonexistent output roots:

```sh
python3 -I -S -B recover.py --output /tmp/trial-census-new-inputs --evidence-output /tmp/trial-census-new-evidence --replay
```

The reader checks all Base64 chunks, whole XZ and raw tar, exact manifest members,
complete bytes and modes before executing the original checker. To read the
separate archived independent execution, invoke reader-evidence-v1/recover.py
with separate fresh output and evidence roots and omit --replay.

## Scope and remaining obligations

This is a call-population theorem, not a capacity or transaction theorem.
Request S/P origins, retry max monotonicity, capacity-hint sources, reachable
capacity sets, make_trial failure ownership, entry commit/discard paths and
semantic-error commits require their own complete source derivations.
No whole-owner invariant, descriptor-lifetime invariant, original source33
admission, new native execution, default-runtime promotion or historical
qualification transfer is claimed. In particular, not every error result
rolls back: the frozen step_impl has an explicit selected semantic-error commit
path which must remain visible in the separate transaction proof.

The frozen NG source is unchanged. This namespace is independent of all prior
runtime entry points and publications.
