# Frozen joint-v6 FE97 source proof: public restore and run

This scope restores the entire 7,860,710-byte archive (SHA256 `03921e4ae14dfcd859840a01d45a6092f5ef823765fe1520e6b1e2ed45352c1f`) and executes its original complete `run_fe97.py`. It is a source admission gate for the fixed 3,950-function joint-v6 image. It does not assert native numerical qualification or completion of the PyTorch rewrite.

## Run

Use Python3 with all assertions enabled. No external Python package, native binary, Torch installation, network or repository checkout is needed after this directory has been obtained.

```sh
python3 -I -S -B tools/current_runtime/fe97_joint_source_r40_v1/run.py --inputs-sha256 <published PUBLIC_INPUTS.json SHA256> --output /absolute/fresh/output
```

For a restore without execution, use `restore.py` with the same two arguments. Both output directories must be absent. The immutable publication handoff records the exact manifest pin; every input is fully hashed before and after execution.

## Complete evidence retained

The160 archive parts restore206 complete regular files totaling25,438,104 bytes. The package includes the actual13,055,669-byte HIA source, canonical800 source, the original linked18-function support unit, every proof helper and source input, full failure history, and the entire100,065,614-byte previous successful report in gzip form. The186-file component retains171 original files byte-for-byte, changes only its public current entry, and includes14 explicit proof additions. `ORIGINAL171.json` pins each unchanged original file independently.

The source gate retains97 aggregate functions plus the2 original rounding leaves. All18 current variants have complete reversals;79 aggregate bodies remain identical. It retains the original459-function closure separately and explains the current532-function closure. Both release domains and the gradient-binding domain cover all256 families. There are277 explicit added proof cases and4 complete lifecycle partitions. All18 original corruption roles and8 added corruptions must be rejected. The original4,096-step/128-depth guard and64-leaf/255-attempt limits remain fixed.

No original numerical value, all84 owner fields, all8 record tables, or any of the14 native toolchain limits is relaxed. The untouched source inputs and full original and current reports remain available after restoration. The new public execution writes its full report, compressed report, exact invocation and complete stdout/stderr under the requested output directory.
