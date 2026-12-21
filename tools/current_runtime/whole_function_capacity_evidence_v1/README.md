# Whole-function capacity: complete originals

This package restores the complete captured source, native objects, executable, process records, failed first census, planning decisions, and the original 553 finite regression cases for the capacity repartition.

Run from a clean checkout with Python 3:

```sh
python3 -I -S -B tools/current_runtime/whole_function_capacity_evidence_v1/verify.py --output /absolute/new-directory
```

The command verifies every transport part and archive byte, restores all 5,539 logical files (466,098,703 bytes) with their recorded content and modes, and assigns fresh physical identities. It then executes the unchanged public source checker, independently replays the original stack inspector and all 66 native product checks, and verifies the population and clean terminals of the saved finite reports. It runs no native tensor session, compiler, or Torch oracle.

The fixed runtime is 35fce1ae3495b512a0315de1bb6aaeb727244bff967f48aa5867063238905f88. All 3,770 function bodies are unchanged; 430 whole functions moved between the existing 31 units. Actual relocations fell from 32,722 to 31,397 under the unchanged 32,768 ceiling. The largest object is 806,672 bytes under the unchanged 1,048,576 ceiling. The 14 limits and toolchain are unchanged. Some other source limits remain tight (maximum instructions 8,191 and signatures 256), so this is a bounded improvement.

The original cold produced image 65e2169ef1b3e5136483e584ff5aeda7cfc906a1e8f83cc7bc51e4a644bfb144 using 32 actual tool processes. The 553 original passing cases comprise 322 existing regression cases, 24 nested-view cases, 64 complex-scalar cases, and 143 selection cases. Their complete records are restored; the portable reader does not claim to execute their numerical assertions again.

`verify_cold.original.py` is the original reader. `verify_cold_portable.py` changes only explicit restored-path binding and replay-status metadata, with a whole-file reversible derivation. No original absolute input path is used as a fallback.

Source33, original35, strict paired builds, global ownership, default promotion, and the full PyTorch rewrite remain unqualified by this package. See CUSTODY.md for the exact interruption and partial-log boundaries.
