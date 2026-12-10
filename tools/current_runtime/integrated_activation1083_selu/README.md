# SELU qualification on the final combined native image

This envelope runs the complete frozen `selu_f32` qualification against one
explicitly admitted combined source and its unique pair of independent cold
builds. The directory name is a grouping label: the actual source, function
count and ELF are recorded by the source contract and physical receipts.
No independent candidate's numerical qualification is transferred.

## Original inputs and predicates

The original corpus and oracle contract remain byte-for-byte identical:
**2,680 cases, 1,344 first backwards and 1,232 direct-leaf cases**. The original
**26 lifecycle cases**, actual forward allocation refusal/recovery, all **170
native children**, complete request/response/Owner captures, source snapshots,
both cold admissions, strict oracle provenance and complete pure replay remain
required. Finite tolerance, NaN/infinity/zero rules, metadata, Saved input,
Storage/Version, alias, release, error rollback and resource assertions are kept.

Two premeasurement driver errors are corrected explicitly. The original sealed
SELU HIA contract declares selector `65555` and graph `76`, but the matrix and
lifecycle drivers each expected Mish graph `74`. These two graph assertions now
require `76`. The original `selu_f32` files remain untouched and their source-only
state grants no native PASS. Each correction is recorded separately from numeric
predicates.

`derive.py` verifies every complete original input before constructing the
three derived drivers. `source-derivation.json` records each exact replacement
and reconstructs every original file byte-for-byte. Other replacements bind
the combined source's actual function count; all matrix and lifetime parameters
remain unchanged. `source_controls.py` exercises nine source tamper refusals
and four actual frozen-comparator refusals, verifies the complete corpus and
checks the entire original `compare`, `observe` and `check_result` function
bytes. This is source-only evidence.

## Binding and execution

`seal_candidate.py` requires externally supplied final candidate project,
contract and aggregate hashes and the actual function count. It verifies the
whole actual source inverse to original800 before exclusively creating a new
`source-contract.json`. A seal is never overwritten and grants no numeric PASS.

`run.py` requires both final physical builds, externally pinned pair report and
ELF, the qualification contract and runner hashes, and a fresh output path.
It verifies both receipt hashes and executable bytes, then executes source
controls, every original native gate and the complete pure reader. The reference
worker uses isolated CPython3.12 `-I -B`, AVX2, one CPU thread and its own existing
pool lock. Source/replay workers use `-I -S -B`. The dedicated pool is
`native-activation-oracle-v1`; its logical `oracle/bin/python` and sibling
`strict-oracle.lock` stay paired.

`pure_reader.py` externally pins the derived reader and source contract and adds
an audit hook refusing Torch import, subprocess/fork, resource-limit changes and
live `/proc` access. It executes the original complete physical, numerical,
lifecycle, resource and custody predicates, with only source identity rebound.
Every original numerical counter must replay exactly. The runner observes both
complete EOFs, records nonzero exits/timeouts as failures and performs no retries.

The bounded scope is CPU F32 forward and first input gradients under these
frozen cases. Other dtypes/devices, higher derivatives, unrelated APIs, the
separate mixed-graph case804 gate and the full rewrite remain separate. Until
the final candidate is bound and every native/replay stage actually finishes,
the status is **pending native qualification**.
