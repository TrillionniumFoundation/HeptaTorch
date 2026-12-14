# Actual common1972 decimal parser/control qualification

The new common1972 ELF executed the complete original decimal parser/control gate and its complete physical replay. The outer process exited 0, with stdout and stderr EOF, zero stderr bytes and no forced cleanup.

- 13,206 valid integer calls, 272 invalid integer refusals and 12 format refusals.
- Original late-overflow transactional rollback, stale-handle and dtype controls.
- 396 actual frames, 784 Owner observations, 5 Owner manifests and 12 Owner blocks; all records consumed by the unchanged physical replay.
- Source SHA256: 958c40ceb7b00375969383b07f8d493b83082687b0a1926989bd3376f91f834a.
- Native SHA256: e14f453f038d1eefac99f7f2f0ed2260a622b1ae782400106e6a5943743e5ae9.

The complete-record.tar.gz archive retains all 136 evidence files, including the actual raw wire streams, Owner CAS, full producer snapshots, build-admission report, extracted original definitions and outer supervisor streams/receipt. Its uncompressed evidence totals 4,781,482 bytes; archive size is 493,468 bytes, SHA256 5316f17fca6ebda0ece4749ed467b4f88fef65a2383aa76806d7edb4d7eb4df7.

This is the decimal parser/control subset. It executes neither the original44 fill gate nor a Torch reference, and claims no full PyTorch or full autograd qualification. Every success here is from this actual common1972 execution, with no old native PASS transfer.
