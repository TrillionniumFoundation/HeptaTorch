# Integral source portable archive reader: actual execution

The complete 125-file package was materialized from pinned originals and read independently by `READ_PACKAGE.py`. The reader decoded and checked all 110 complete original parent files, all frozen controls, and the actual ef9b SOURCE records. The actual reader process returned 0 in 0.3869167560187634 seconds under a 60-second wall/CPU and 2 GiB address-space bound. This archive check did not execute SOURCE, a compiler, or a native program.

`REPORT.json`, `INPUTS.json`, `RUN_PACKAGE_READER.py`, `stdout.txt`, and `stderr.txt` retain their exact original bytes. `ROOT_REVIEW.json` records the separate full root readback and all 125 manifest comparisons. The package is at `tools/current_runtime/integral_leaf_diagnostics_graph_source_r47_v1`.
