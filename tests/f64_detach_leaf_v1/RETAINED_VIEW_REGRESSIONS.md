# Retained F64 view and audit regressions

All numerical operations, mutation, version updates, gradients and audit
commands in these tests execute in the pinned HIA session. Python builds
literal inputs, compares exact expected bytes and records transport evidence.
No Torch or NumPy numerical fallback is used.

The original `check_versions.py` 32 cases and `check_alias_mutation.py` 8 cases
are unchanged. New `check_derived_views.py` 6 cases distinguish a correct root
gradient from an explicit unsupported operation and protect independent leaf
identity. New `check_retained_audit.py` 6 cases repeat native audits and compare
every complete public descriptor response (13/96/147), tensor bytes, Versions,
and actual gradient bindings before and after each audit. Field 616 is internal;
the test does not claim to expose it directly. Repeated successful audits and
the native exact-count check constrain its cleanup behavior.

| Candidate | Original 32 | Alias 8 | Derived boundary 6 | Audit purity 6 |
| --- | --- | --- | --- | --- |
| v6 owner |28/32|5/8| not run | not run |
| v7 retained-root/sync |28/32|5/8|3/6|3/6 corrected diagnostic |
| v8 audit predicate |29/32|7/8|6/6|6/6 |
| v9 audit order |30/32|8/8|6/6|6/6 |

v7 root toggles, rollback and exact gradients reached the final audit but
failed with status 9. v8 fixed direct root/view auditing, while two Saved-graph
cases still recursively encountered a temporary root count. v9 preserves all
audit checks and postpones view accounting until node semantics have run.

The first v7 descriptor diagnostic incorrectly combined a versioned 147
command with 96 in one frame. That harness source and both harness errors are
preserved separately; the corrected diagnostic uses one complete frame per
versioned command. No original semantic assertion was changed.

## Run

Every runner accepts the same four required arguments:

```sh
python3 -I -S -B tests/f64_detach_leaf_v1/check_retained_audit.py \
  --binary /path/to/heptatorch \
  --sha256 93d0e30d1810592dd43740e33871e0a8fc242671279a6c88ab4f8d8e1b95f04f \
  --runtime-source /path/to/full-aggregate.hepta \
  --output /path/to/new-evidence-directory
```

Use the other runner filenames for their complete fixed matrices. Every
output directory must be new. The original 32 runner intentionally returns
nonzero while its two tracked F64 transpose cases remain unsupported.

## Complete native evidence

The [v9 report](evidence_retained/v9.report.json) and
[complete-frame readback](evidence_retained/v9.trace-readback.json) record 4504
paired frames across 52 processes. The original 32 report's 2625 frames count
successful cases only; its actual complete paired trace count is 2631. Its
two unexpected constructor refusals cause the runner to terminate those
native processes with exit -15, so they are not described as clean EOF.
The alias and both boundary matrices close cleanly: 636, 213 and 1024 frames.

[Prior candidates](evidence_retained/v6-v8-history.tar.gz) include every raw
frame, report, exact executed source snapshot and failed diagnostic. The
[v9 archive](evidence_retained/v9-lifecycle.tar.gz) includes the final complete
traces and build/source provenance. Their adjacent manifest JSON files pin
every archive member, and every member was read back and compared byte for
byte. Native image bytes are not embedded in these test archives; cold
reconstruction requires the pinned original native basis and source change.

The remaining original failures are `float64_transpose_source_to_detached`
and `float64_transpose_detached_to_source`. Unsupported derived-view
multiplication and direct backward still reject atomically. These tests do
not qualify a full PyTorch implementation or transfer independent candidate
results to a different integrated image.
