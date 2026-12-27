# Original thirteen stages, complex leaf and four-rule capacity

This package runs a new source-only GitHub Actions experiment. It invokes the
unchanged thirteen-stage program from
`tools/ci/unified_cast_half_source_r47_v1/RUN_CI.py` in a separate
Python process, then runs the published complex-leaf and four-rule capacity
entries. It does not compile HIA, invoke the linker, execute a native image,
run Torch, or replace the frozen numerical populations.

## Invocation

```sh
/usr/bin/python3 -I -S -B \
  tools/ci/unified_cast_half_leaf_capacity_r47_v1/RUN_CI15.py \
  --repository /absolute/checkout \
  --output /absolute/fresh/output
```

The output must be fresh and outside the checkout. This entry requires an actual
GitHub run identity, a Linux cgroup-v2 runner, passwordless sudo for transient
systemd services, and the fixed source packages in the complete checkout.

## Preserved controls

The complete 15-file original CI package and its original workflow are fixed in
INPUTS.json. PRESERVED_ORIGINAL13.json contains the original RUN_CI.py, INPUTS.json
and workflow text, the complete old member identities, and an empty old-file edit
list. The original thirteen commands, dependency ordering and resource budgets
remain unchanged. Their total configured stage time is 2,640 seconds.

The new layers each use the original 13,607-byte run_bounded supervisor and
2,286-byte STAGE_ENTRY observer from that fixed parent package. Each has a real
180-second RuntimeMax and 2-GiB MemoryMax, checked before exec through systemd and
the stage's actual memory.max file. The new workflow has a 60-minute job ceiling
for the 3,000 seconds of stage budgets plus orchestration and artifact collection.
That job ceiling does not replace any per-stage resource limit; the original
50-minute workflow remains unchanged.

## Added stages

1. `complex-leaf-version` calls the published materialize.py on the new
   ci13/generic-fill output. It requires the complete frozen generic
   source82/client28 identity and produces the recorded leaf source content.
2. `leaf-four-rule-capacity` calls the published APPLY_SOURCE.py on that
   new leaf output. It requires the exact frozen leaf source content, applies the
   four independent transformations, and checks the original builder's complete
   64-unit and 14-limit contract.

The physical output roots are `ci13/`, `leaf/` and
`capacity/`. Both new source stages run in separate processes. A missing
or failed dependency records a skipped stage; it cannot be promoted to a pass.

## Complete output checks

The runner checks every original13 artifact and original stage receipt. It
checks all 110 files at both new endpoints against their frozen content
identities, with explicit relocation only for the indexed member paths and
parent-index locators. No original source index is rewritten.

The leaf's whole-source inverse is replayed in both directions. The capacity
check replays its complete 110-file inverse, its four ordered function
projections and inverse, its 4,453-function proof, all 64 module ABI/import/export
and ordered-call comparisons, and its eight recorded mutation rejections.
All 28 client files and all 14 original limits remain unchanged.

EXPECTED_CAPACITY_SOURCE_INDEX.json is the exact 37,694-byte source index
51ebf3923133a99beb026ce74218b25284c259bdfb54b13ce907c39019ea3a8d. It is a
fixed content template, not a transfer of the previous source execution, cold
build or native qualification.

FINAL_REPORT.json reports this new execution. ARTIFACT_INDEX.json covers every
output member except itself and FINAL_REPORT.json. The workflow always uploads
the complete output directory, including raw stdout/stderr, failed controls,
original13 artifacts, all source candidates and complete inverses. A control
failure remains a failure even when an underlying source CLI exited zero.

## Scope

This package defines an additive CI entry. Its own execution result is pending
until a new workflow run completes. Historical source passes and the prior
CI13 run are preserved as evidence; they are not counted as this CI15 execution.
The native image size and all numerical, lifetime, Owner, wire and regression
checks require the separate original cold/native gates.
