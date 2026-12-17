# Actual typed-training2925 execution

The full H cold build used 55 new native units, produced ELF `b1e580647e0d386fc918594bf4d0235b08bddf34d03df93592af51b7972e0092`, and completed in 62.014353218 seconds. All complete source and compiler/linker inputs remained unchanged. The earlier Primary cold attempt hit the unchanged memory reserve guard and its failure is retained.

The original twelve leaf diagnostics executed against the fresh H 48-row PyTorch reference. All twelve processes completed. F32 had no observed gaps; F64 had 18 and F16/BF16 had 36 combined. All 54 gaps were status-5 graph refusals for the original scalar-multiply or saved-square graph construction. The original graphs, literal Storage mutation, Version changes, Owner rollback, cleanup, and numerical comparison predicates were preserved. These diagnostics do not qualify the complete PyTorch contract.

Subsequent F64 clone/elementary and Half elementary implementations are recorded separately. Historical failures in this directory remain unchanged.
