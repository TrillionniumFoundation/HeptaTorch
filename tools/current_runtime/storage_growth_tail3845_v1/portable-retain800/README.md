# Complete fresh 3845 HIA build

Run the complete public 3844 chain and the storage-growth 3845 successor in a new directory:

```sh
python3 -I -S -B tools/current_runtime/storage_growth_tail3845_v1/portable-retain800/build.py --repository . --output /new/heptatorch3845
```

Use Linux x86-64 and Python 3.11 or later. The repository must contain the exact 726 source inputs in candidate.json. Each input is checked for its whole SHA256, Git blob, mode and stable physical identity. Existing runtime objects are not reused. The previous public entry stays byte-for-byte unchanged and executes its original 3838, Saved3840 and float-cumprod3844 stages before the fresh 3845 stage.

Each original internal phase retains its 1200-second budget; paired native production retains 3600 seconds. The parent entry retains its 14400/8400/7200-second stage budgets; the enclosing parent budget is their sum, 30000. The new current stage uses the existing 7200-second total. All fourteen native limits remain unchanged, including 31 units, 32768 global relocation sites, a 16-MiB image ceiling and 66 products per side/64 compiler and linker processes. The exact new call count is 30961.

The new stage preserves 799 selected parent function bodies and retains an explicit complete inverse for storage_capacity. All 800 selected names remain. Successful completion establishes the fresh source, paired-native and physical-admission chain. Numerical matrices, original35 and a full PyTorch rewrite are not qualified by this command. The report explicitly keeps those fields false.

The executable and complete reports are under current3845/actual and current3845/admission-package. The top-level report.json records the exact current paths and original parent reports.
