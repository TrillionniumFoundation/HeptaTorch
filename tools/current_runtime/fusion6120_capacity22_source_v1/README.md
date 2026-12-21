# Whole-function capacity candidate for fixed 6120

This package contains a source-only repartition of the fused runtime. It moves 22 complete functions among the existing 29 core units. The aggregate runtime, all 3,829 function bodies, the two support units, exported function signatures/effects, original builder and stack inspector, and all 14 limit constants remain byte-identical. There are still 31 total units. No compiler, native tensor session or Torch reference is executed by this package.

## Result

The original builder's complete `check_sources` accepted the actual candidate. Every original unit is reconstructed byte-for-byte from the candidate's complete bodies, preserved original header and original body order. The manifest has an exact forward/reverse literal replacement record. All 37 original execution inputs retain their bytes and physical identities across that execution.

| Resource | Before | Candidate | Remaining |
|---|---:|---:|---:|
| External call records | 32,614 | 32,504 | 264 of 32,768 |
| Unit 03 instructions | 8,121 | 7,832 | 360 of 8,192 |
| Unit 18 signatures | 256 | 236 | 20 of 256 |
| Unit 18 instructions | 5,478 | 5,340 | 2,852 of 8,192 |
| Unit 19 signatures | 256 | 253 | 3 of 256 |

The `reduce_axis`, `f64dag_reduction_step_v1` and `f64scalarview_broadcast_v1` functions now share unit 18. The move also brings the unchanged `axis_source_forward` and `reduce` bodies from 19 into 18, preserving the module DAG. A bounded set of other whole-function moves frees signatures and reduces call records. The exact 22 moves and whole-body pins are in `candidate-request.json`; all before/after resources and dependencies are in `source-report.json`.

Unit 00 is now 8,139/8,192 instructions, and unit 04 still has 256/256 signatures. This is a bounded placement candidate for the next axis implementation, not a claim that every future extension fits. The axis implementation itself is not part of this package.

## Reproduce

From the checked-out namespace:

```sh
python3 -I -S -B run.py --output /absolute/new/output
```

The entry verifies every public payload, restores 221 complete original files with their recorded modes into a new physical identity, and runs the unchanged source checker through the preserved materializer. It compares all 35 resulting source/build/inspector files with the recorded candidate. It also repeats two deliberately rejected historical placement proposals and requires the original `cyclic module imports` error. It does not compile or execute the resulting runtime.

If the exact original candidate is already available, the standalone source transformation is:

```sh
python3 -I -S -B materialize.py --basis /path/to/original/candidate --request candidate-request.json --output /absolute/new/materialization
```

The required aggregate source is 12,347,960 bytes / SHA256 `6120f4f22f1cf22a50db53d165390e4193597d3645408caf6bfcdf6dc7672066`; its original manifest is SHA256 `81cebec2c9aa40bad64c9059cb44f879137c661061cdb9ad8ccfe2439f7c83bf`. The package includes that complete basis, so the default entry has no network or old absolute-path dependency.

## Rejected plans and qualification boundary

The earlier four/six-move estimates did lower the source-level call count, but moving `getr` from 00 to 28 creates a module cycle. Both complete candidates were materialized in isolated directories and rejected by the unmodified checker. Their full source bytes, requests, reports, stdout/stderr and exit-1 terminals remain in the capsule. Static closure explorations that exceed capacity are also retained and are never labeled source admission.

The complete 221-member capsule includes the successful source materialization, both rejected materializations, full inverses, all planning source, original observations and the full fixed source basis. Its XZ transport is proven to decode to the exact same tar bytes as the first verified gzip seal. Restored files have explicitly new physical identities; the old identities are preserved only as historical records.

All source-level checks and original limit constants are preserved. Object bytes, linker request/image size, compiler acceptance and actual object stack paths await a future cold build after the axis source changes are composed. There is no claim of current-image numerical qualification, source33/original35 admission, global ownership closure, default selection or complete PyTorch replacement. No live binding or default is changed.
