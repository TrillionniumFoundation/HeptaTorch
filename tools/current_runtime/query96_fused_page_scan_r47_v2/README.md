# Query96 fused page scan, R47 v2: evaluated experiment

This native HIA candidate fuses the ordinary-row backedge in the descriptor
ownership scan. Exact source checks, a fresh 64-module compile plus link, and a
four-run native comparison pass. At 3000 allocation/release churn constructions,
native CPU totals are 2.54 s before and 2.48 s after for 2000 queries per image.
This 2.36% difference has overlapping sample timings and does not resolve the
original3043 timeout. The candidate consumes 4096 additional image bytes and is
retained as an experiment, not the selected portable default.

## Source and component evidence

The immutable parent is C32 source-v1 runtime
`b5abc742b6ee276239d8a5ad857ccc5f70a8228015e27a3b518d84459c333d77`,
index `30d326256cf7710bfdfc561ed87e92ead4998208d51895f1ce11aee673ff5bcc`.
Only `native_f32_graph_external_owner_r46_v1` changes in the runtime and owning
unit `scan3920v1_27`; the third changed file is the manifest. Both complete
14-file clients and every other HIA function remain byte-identical.

`page_cache_v1.py` is the exact published v1 transform. It retains a directory
word within its 256-row page, refilling at index 1 and page boundaries. V2 adds a
direct edge from `life_owner_read` to itself only when the current row is not a
live lease, the next index is below the original limit, and the next index stays
in the same page. That edge advances index/low bits and retains the buffer,
target, counters and cached word. Lease/end/boundary cases use a slow dispatch
to the original lease/count or loop path. The existing bound of 65536 prevents
index wrapping. The new scalar computations do not read memory or trap.

`records/COMPONENT.json` contains **51 paired cases and 12 rejected mutants**.
The unchanged HIA interpreter executes the exact scan region and complete ten
read-helper closure with all names changed to prevent helper shortcuts. It
compares the original counter/rejection continuation, traps, unchanged whole
memory, retained read order and exact removed directory reads. Cases cover
plain/pooled pointers, page boundaries, ordinary final/page-end rows, invalid
enabled counts, truncated buffers and u64 pointer boundaries. This is a declared
scan-region component, not execution of the complete external-owner function.

An initial boundary mutant survived because descriptor 255 was a live lease;
its lease route already forced the slow path. The verifier fixture was corrected
without changing product source. Corrected quick and full runs reject all 12
mutants. `records/VERIFIER_FIXTURE_HISTORY.json` preserves that failure.

The independent source review checks all 26 control edges, exact argument
types/arity, local definitions, unchanged closed read helpers and maximum nine
parameters. The candidate adds three blocks and fourteen instructions. The unit
is 116 definitions / 1629 blocks / **8120 of 8192 instructions**. The core is
4461 functions / 44281 blocks / 211485 instructions, with 64 units and 26467
imported-call occurrences. Calls and public ABI are unchanged; the historical
descriptor scan remains linear.

## Actual cold build

All 65 processes completed in **18.355596 s** under the unchanged fourteen
limits. The controller checks the exact 110 parent files, all eleven original
function bodies, original builder, core/unit correspondence and ABI/DAG/budget
checks. The wrapper enforces 600 s wall time and 4 GiB POSIX `RLIMIT_AS`; it does
not claim cgroup containment or an observed child-start limit measurement.
Parent files remain unchanged. The exact controller and both complete baseline
and candidate cold-build reports are retained in `records/build/`.

Candidate runtime SHA256:
`60f33db3c621fa09cabf7a8e47e78d2682f6e316ac55e8763d3ba579964f8bf4`.
Candidate image SHA256:
`38a15ffae7e1691076cf3caf9cefa15dd713666273211fe23604a96a434d3823`.
Image size is **16,764,928 bytes**, leaving **12,288 bytes** under the original
16 MiB limit. Maximum stack path is 459,536 bytes; required stack including the
original reserve is 463,632 bytes.

## Paired native timings

The order is baseline/fused/fused/baseline. All runs use the unchanged C32
source-v1 matching client and churn counts 0, 256 and 3000, with five samples of
200 queries per case. The pinned client's floating literal default is float32.
Its exact query96/mode7/action2 route invokes the modified owner function.

Baseline image SHA256:
`94c1d819a89f1984213c28644ee3d199396a73aa7e71ed52369f97f2ca4aa032`.
Baseline full cold-build report SHA256:
`1817d0b969c4aee600ed2e5af1b70b1caa8ba33dacadc42a86b42a601d272645`.

| Run | Image | Median wall ms/query at churn 3000 | Native CPU s / 1000 queries |
| --- | --- | ---: | ---: |
| 0 | Baseline | 1.286 | 1.26 |
| 1 | Fused | 1.291 | 1.25 |
| 2 | Fused | 1.269 | 1.23 |
| 3 | Baseline | 1.308 | 1.28 |

Across ten samples per image, CPU is 2.54 versus 2.48 s. Median wall time across
those ten samples is 1.294 versus 1.272 ms, a 1.71% difference. CPU samples overlap
at 0.24–0.26 s and have 10 ms accounting resolution. No sample is omitted. These
small differences do not establish resolution of the full performance gate.

Every run passes forward `[4,9]`, loss 13, gradient `[4,6]`, true owner before
public release, false owner afterward, clean native exit and no cleanup error.
All runs use the same 240 s wall and 4 GiB address-space bounds. Harness
`getrlimit` and native `/proc/PID/limits` observations are included; there is no
cgroup claim. Complete frame binaries remain remotely, pinned in each report.
All reports, the batch journal, stdout/stderr, exact executed harness/wrapper,
summary and terminal status are in `records/native-benchmark/`.

## Reproduction and remaining scope

From the repository root:

```sh
python3 -B tools/current_runtime/query96_fused_page_scan_r47_v2/verify.py \
  --output /tmp/query96-fused-component.json
```

Build in a fresh directory with `build_candidate.py --parent PATH
--parent-index PATH --parent-index-sha256 SHA --expected-runtime-sha256 SHA
--output PATH --compiler PATH --linker PATH`. All eleven original closure bodies
must match even for a different pinned parent. Exact executed builder arguments
and every source identity are in `records/build/REPORT.json`.

`paired_native.py` accepts `--before`, `--before-sha256`, `--after`,
`--after-sha256`, `--client-root`, `--harness`, and fresh `--output`; the executed
sample arguments are `--samples 5 --queries 200`. Every command is retained in
the batch journal. `records/PROVENANCE.json` identifies remote roots and jobs.

These checks do not replace full SOURCE semantic admission, whole-machine
readback of this exact v2 image, original3043 capture/replay or full PyTorch
registry acceptance. This candidate was built against C32 source-v1; no later
source composition or default-image qualification is implied.
