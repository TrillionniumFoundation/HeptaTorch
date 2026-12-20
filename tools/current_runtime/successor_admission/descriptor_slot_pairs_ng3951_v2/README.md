# Descriptor and slot pairing: repaired source proof and complete history

This package repairs two defects in the Python source checker for selected
descriptor/slot pairing paths. The HIA runtime and its 31 compiled source units
are unchanged. It contains all original PAIR development attempts, the complete
independent v5 review that discovered the defects, and the new v2 executions.
It does **not** establish source33 admission, global owner invariants, or a new
native numerical qualification.

## Repairs

The former checker admitted a whole 672-byte descriptor `memory_fill` into its
write inventory, but `alias_update` and `retained` subsequently examined only
word stores. Two fully typed, fully linked source mutations demonstrated that a
clear after the paired stores was incorrectly accepted. The v2 checker rejects
such unmodeled fills on every selected update/publication path.

The former retained-publisher classification also claimed that the new row's
pair fields preceded descriptor-handle publication without checking that order.
A third fully linked mutation moved publication before the pair stores and was
accepted. The v2 checker explicitly verifies that row fields 16, 24, and 48 are
written before descriptor field 192 publishes the new handle.

The new checks enumerate all direct writes and constrain their destinations:

| Selected implementation | Descriptor word offsets | Slot family and offsets |
| --- | --- | --- |
| `bind_alias` | 216, 224, 232, 576 | Family 1: 16, 24, 32, 40 |
| `shape_fresh_alias_version` | 224 | Family 1: 24; fresh family 3: 24 |
| `scalar_previous_data_alias` | 224, on the actual returned detach descriptor | Family 1: 24; fresh family 3: 24 |
| Seven retained publishers | 192, 200 | Family 1: 16, 24, 32, 40, 48 |

Alias paths forbid direct slot retirement. All their tensor-row writes select
the updated descriptor's captured handle. Version-reference writes target the
actual fresh family-3 row and initialize its reference word to one. Retained
paths allow only the one modeled old family-1 retirement followed by a new
family-1 birth. On completed new-publication paths, all five row stores target
that same fresh row. Existing-handle success paths have no slot mutation.

The byte-overlap checks remain in force for descriptor fields 192, 216, 224,
240 and slot fields 16, 24, 48. Constructor success may retire a family-6 hold;
its separation from descriptor storage and family-1/family-3 rows remains an
explicit premise. Normal failure paths are preserved and do not acquire a
live-pair or rollback postcondition.

## Actual results and identities

The first full v2 process completed in 197.517 seconds, exit 0, with empty
stderr. It preserved the complete bytes, modes, and physical identities of all
64 registered inputs throughout the run. It checked 13 selected functions,
including all five rank projections for each of the three selected constructors,
the imported eight slot partitions, and 524,288 low-word handle cases with
symbolic generation.

The complete v2 pairing proof is **45,570,795 bytes**, SHA-256
`b57a39af9d8870b261695cdf1ccef5f6730f6964b46c269e0c5c6cd0558d0062`.
The unchanged original 24 mutation inputs all remain rejected. The three frozen
discovered counterexamples and five new effect-guard controls also all reject,
for **32 controls in three explicitly separate populations: 24 + 3 + 5**.

The additional five controls exercise direct alias retirement, an unexpected
descriptor field, a wrong descriptor target for a non-pair field, an extra
retained retirement, and a back-reference write moved after handle publication.
Each of the eight linked controls contains its complete old/new function,
old/new compilation unit, changed manifest, complete 31-unit call linkage,
whole function type proof, and actual rejection record.

Two path-independent semantic reports preserve all control result fields except
the process traceback, which remains complete in the accompanying original raw
report:

* Original 24: 14,644 bytes,
  `dabca996281d4404730d98a538f96921998f021c586c0f41ce3ef47e43636f80`.
* Discovered 3 plus new 5: 5,989 bytes,
  `ded57864eecc4df3bfbed249ac1c566d5a05e775f2662f04c18db3dbd6860c70`.

An independent execution uses a new complete physical copy of the 64 inputs.
Its complete main proof and both complete semantic control reports are compared
byte for byte. Both original raw control reports are retained; differences in
their traceback paths are checked using an explicit fixed-prefix mapping.
Different raw reports are never labeled byte-identical. Its exact terminal,
physical ledgers, comparisons, and results are in `evidence/v2-independent.json`
and the complete archive.

The native source identities remain:

* Projected runtime, 3,747 functions:
  `0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3`.
* Full aggregate, 3,951 functions:
  `7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235`.
* All 31 linked units contain 3,775 local definitions, with private symbols
  resolved by their compilation unit. No target native process or Torch oracle
  is executed by these source checks.

## Preserved history

The archive has three complete work trees, without pruning failures:

* `history-v1`: the initial discovery, four failed proof iterations, frozen v5
  source and successful original run, all controllers and streams, all complete
  source inputs, proofs, and 24 original controls. v5 is superseded by the repair.
* `peer-v5`: the independently copied 47 inputs, exact main-proof replay, all
  original control records, the three incorrectly accepted whole-source
  mutations and complete linkage inputs, the direct byte-effect witness, and
  the independent review. The actual pinned alias/publisher bodies contain no
  fill and have the correct publication order; the discovery is a checker
  defect, not a newly observed numerical failure of the native image.
* `successor-v2`: the copied baseline, exact old/new checker source provenance,
  all frozen mutation inputs, the repaired proof, all 32 controls, and the
  independent complete replay and its physical ledgers.

Every `inputs-before.json` entry is resolved to complete archived bytes and the
same mode. Earlier source versions overwritten at their original development
path are resolved to their preserved executed-source snapshot. The archive
does not claim that an old inode or execution identity has been recreated.
The earliest 44-entry discovery ledger records `st_mode` in its complete
physical tuple instead of a separate `mode` field; restoration follows that
archived producer's explicit tuple layout. The initial packager rejection of
this older schema, its complete source, and its collected terminal are retained.
`container.json` gives the complete member population, byte counts, input
registration count, CRC64 XZ identity, and every encoded part identity.

## Restore and reproduce

From the repository checkout:

```sh
python3 -I -B -S tools/current_runtime/successor_admission/descriptor_slot_pairs_ng3951_v2/verify.py \
  --output /absolute/new/pair-v2-review \
  --replay
```

The verifier reads every encoded piece, checks complete bytes and identities,
requires one CRC64 XZ stream with a single EOF, restores every complete original
with its mode, and verifies all input registrations. It checks the public source
against the complete archived source before replay. `--replay` starts the exact
restored source driver with its existing 1,200-second process budget, retains
all output and streams, and compares the complete main proof and both semantic
control reports. It also validates the full raw control-report path mappings.
Omit `--replay` to perform only complete custody restoration and verification.

The source proof retains the existing independent projection limits. The
original source33 GuardVM limits of 4,096 steps and depth 128 are not modified.
The imported capacity/slot proofs retain their prior loop reasoning and bounds.

## Conditions that remain open

The result is limited to the enumerated completed normal source paths, under
their explicit input-pair and callee-effect conditions. It does not discharge
global owner layout, nonwrapping addresses, descriptor/slot/error-header
separation, opaque allocation or retain/release/detach frames, or eligibility
stability across intervening calls. It does not compose all 3,216 writer sites,
prove intermediate liveness, or establish rejection/trap rollback. In
particular, exceptional error-commit paths must be analyzed separately. These
conditions remain visible in the complete proof and all public summaries.
