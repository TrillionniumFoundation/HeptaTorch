# R47 Owner capture and query cost profile

This package measures the unchanged source-v5 / native `83e04701…` endpoint.
It supplies diagnostic evidence, not a runtime change or acceptance of the
original 3,043-case population. The native page-cache experiments remain
separate, and no query cache is present in this endpoint.

## Result

The common transaction path has a measurable page-population cost. In the
counter-enabled run, each 1,000-query block incurred 556,000 native minor
faults, with one action-2 block recording 556,001. Both query actions have the
same fault count. There were zero major faults. All six blocks retained the
complete 2,271,888-byte Owner value, and the native process exited cleanly.

Source and object inspection explain this pattern: `make_trial` allocates a
fresh anonymous mapping for each tensor transaction, and `clone_state` copies
the complete existing Owner with `rep movsb`. The copy is already a native
bulk-copy instruction. Repeated mapping population is a supported causal
hypothesis; these records do not measure the exact time spent inside the
allocator or copy instruction.

The corrected timing run used six alternating blocks of 1,000 queries after
3,000 construction/release operations:

| Query | Native CPU per query | Median block wall time per query |
| --- | ---: | ---: |
| Mode 7, action 2: external ownership | 1.383333 ms | 1.445033 ms |
| Mode 7, action 3: public graph type | 0.933333 ms | 0.977774 ms |

Action 3 avoids the external-owner scan but still traverses the common entry
and transaction path. These timings do not isolate allocation from view
synchronization or other common work. Counter-enabled measurements are a
separate run; their wall times were noisier, and no performance improvement is
claimed from either run.

The unchanged complete Owner observer also has a historical-extent cost:

| Synthetic churn | Owner bytes | Next descriptor | Fresh capture | Cached capture | Original compression alone |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 436,880 | 5 | 2.196402 ms | 0.880758 ms | 1.115480 ms |
| 256 | 699,024 | 264 | 3.579242 ms | 1.173058 ms | 1.965170 ms |
| 3,000 | 2,271,888 | 3,011 | 14.222671 ms | 4.615315 ms | 7.279610 ms |

These three cases run successively in one session. Each contains four live
descriptors and 64 slots per table. All eight tables, every historical
descriptor, complete raw Owner bytes, compression readback, and the final
descriptor-only release contract remain checked. At high water, the profiled
cached capture made 3,014 `indexed_node` calls and 6,546 `Memory.q` calls.
Instrumentation adds overhead, so the unprofiled wall times above are the
timing measurements. Native CPU did not advance during the captures.

## Write and rollback scope

`analyze_query_closure.py` resolves local functions and imported exports by
module, verifies all 64 unit pins and the runtime pin, and inventories the
390-function external-owner helper closure. It accounts for 7,065 static call
occurrences. The sole low-level store primitive belongs to `putw`.

Both optional collectors receive a literal zero output argument at their
only callsite in this closure. Conservative constant propagation shows that
their store block is unreachable; an output-one negative control reaches all
four stores. An independent review additionally checked propagation over all
31 relevant edges of each collector. The five remaining write callsites
target byte offsets 0 and 4016. The helper therefore is not read-only.

This helper inventory does not cover the complete public request entry.
The unchanged `publicinspect_ua_entry_v1` also uses temporary word 8192 and
prefix status fields, calls `to_view_sync_requires`, and reaches
`finish_command` / `graph_collect_since`. View synchronization can write a
descriptor's `requires_grad` word. Pending collection can release graph
objects. A prefix-only rollback without additional guards is not justified.
No transaction bypass, trap-free execution, or shared-pointer change is
qualified by this package.

The original builder pins the owners support source. Any later owners
optimization must explicitly bind its new reviewed source in a separately
reviewed builder, retain all 14 limits, and obtain fresh source, machine,
native, and rollback qualification. The fixed source and original builder
remain unchanged in these measurements.

## Reproduce and inspect

Run the exported offline checks from any directory:

```sh
python -B tools/current_runtime/owner_query_cost_profile_r47_v1/verify.py
```

The verifier decompresses all five distinct raw snapshots, rebuilds all 11
complete eight-table/84-word censuses, checks the final release contract,
checks the three action runs and their exact harness identities, and validates
the independent source review and machine snippet identities.

The full helper inventory is losslessly stored as
`records/QUERY_WRITE_INVENTORY.json.zlib`. To regenerate it from the pinned
source-v5 tree:

```sh
python -B tools/current_runtime/owner_query_cost_profile_r47_v1/analyze_query_closure.py \
  --source-root /absolute/path/to/candidate/source82/tools/current_runtime/source \
  --output /fresh/path/QUERY_WRITE_INVENTORY.json
```

`inspect_clone_machine.py` repeats the original inspector's local call-matrix
and machine-frame checks for `owners.o` and `scan3920v1_28.o`, then extracts
the clone, allocation caller, and allocator bytes. Its arguments are
`--source-root`, `--cold`, `--inspector`, and a fresh `--output` directory.
All addresses in its records are object-relative; no final ELF PC map is
claimed.

The exact executed native harnesses retain their source-v5 host paths and
pin all 110 source/client files. `profile_owner_capture.py` records complete
Owner captures; `compare_query_actions_v2.py` is the corrected timing run;
`compare_query_actions_v3.py` adds native process counters. Each applies and
records a 4 GiB POSIX address-space limit, and records the child's observed
`/proc` limits. The remote diagnostic launcher uses a 240-second harness
timeout and each native request retains its 30-second timeout. These are
diagnostic runs, not original-population gate receipts or cgroup claims.

Exact request/response traces remain in each recorded remote run's `wire`
directory and are pinned in its report. The exported package contains the
complete capture snapshots/censuses, pstats, action reports, launch/status/log
receipts, and machine snippets. It does not export the multi-megabyte wire
files or the 16 MiB native image; those identities are explicit in the reports.

## Preserved failed attempt

The first action harness completed all six timed blocks but used an incorrect
cleanup assertion: after releasing the public result, a retained Python graph
node still owns its lease, so action 3 remains true while action 2 becomes
false. That attempt is retained as `records/action-v1` with status `FAIL` and
its original script and exception log. The corrected run explicitly verifies
`{action2: false, action3: true}` before dropping the retained node. No runtime
source, query meaning, population, or resource limit was changed to repair
that assertion.

## Scope flags

`original3043_qualified = false`, `full_SOURCE_qualified = false`,
`transaction_optimization_qualified = false`, and
`full_pytorch_rewrite_complete = false`.
