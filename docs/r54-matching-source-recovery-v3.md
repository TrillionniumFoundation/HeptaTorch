# Matching SOURCE v3 installer recovery and actual Core failure

The recovery code and exact original execution records in `tools/current_runtime/r54_matching_source_recovery_v3/` restore the complete 27-file SOURCE stage and preserve the next observed failure for a narrow follow-up repair.

## Completed implementation

The recovery producer reconstructs the original installer from all 440 fixed inputs, preserves the complete 27-file stage, and verifies 21 whole-source inverses and 16 AST relations. Its first actual attempt exposed a missing `json` dependency in the original refusal-wrapper environment. The repair adds that import while retaining the entire original 49-control wrapper body. All original 49 and 12 additional refusal controls then run successfully.

Actual producer `1a2c6b9e149-49c7-2183c` completed with exit 0, no timeout and both output streams at EOF. Its complete report records 440 fixed inputs / 81,631,289 bytes, 448 ordered pure reads / 82,576,021 bytes and 897 actual input-read records. The failed producer and its original process replies remain included.

Actual installer `1a2c6bcb866-49c7-218bb` completed the complete 27-file stage with exit 0, no timeout and both streams at EOF. The full 903,909-byte report is preserved. ROOT independently checked all 888 actual ordered reads: 8 complete bundle inputs and 440 complete before/after fixed-input pairs, with exact hashes and every original version field equal. Integer metadata was parsed without precision loss.

The original preparation bounds remain 15 CPU seconds, 30 alarm seconds, 35 outer seconds and 256 MiB. The subsequent SOURCE bounds remain 180 inner seconds and 2 GiB, with the original 420-second outer supervisor.

## Actual SOURCE result and next repair

The full SOURCE job `1a2c6bf5d6c-49c7-2192d` reached the Core stage and failed with exit 1 without timeout. The exact Core failure is an old complete source-preimage assertion in `GraphTask.__init__`: the matching client's request method now contains failure-state bookkeeping, while that adapter still expected the earlier 638-byte body. The full Core ACTUAL/WAIT4/stdout/stderr and both complete endpoint reads are included alongside the parent SOURCE reports.

The next repair must bind the exact current request body, preserve the original model and all lifecycle comparisons, and rerun the complete SOURCE stage. This checkpoint does not claim that full SOURCE, native compilation, native numerical acceptance, or the full PyTorch rewrite has passed. Their qualification fields remain null.
