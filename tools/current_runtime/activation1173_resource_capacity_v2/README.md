# Separate capacity-aware GELU/CELU resource fixture

This package is an independent four-resource entry per selected operator on the exact already-built1173 image934fd5e51bf6adae90fe6d5c4275b3cebcfd0aa8c9e59cd799d740f91dbabe71. It changes the formerly fixed VmSize+65536 resource window using complete actual Owner capacity, the actual emitted16-byte allocator header, and the native process's recorded page size. It does not change the original main/lifecycle qualifiers or any native HIA.

Read ALLOCATION_ACCOUNTING.md for the whole allocator identity, source derivation, exact finite formula, preserved failure boundaries and pending actual tests. derivation.json contains the four complete original resource files and the exact one-line changes. capacity-header-derivation.json preserves the earlier unsealed accounting draft. framework-derivation.json preserves complete old producer/reader bytes and explicit forward/inverse segments for the new resource-only scope.

The producer qualify.py accepts --operator gelu or celu, the two actual build directories and their complete hashes, --expected-native-sha256, its own --expected-qualifier-sha256, --expected-fixture-contract-sha256, the existing paired Oracle lock, and original reference directories. It executes exactly four resource cases for that operator and keeps all original predicates and premeasurement observations. Its output has a separate PASS_FOUR_CAPACITY_AWARE_RESOURCE_CASES_ONLY scope.

The pure read_record.py requires the actual native report hash, its own full reader hash, the new source contract hash, and fresh output. It performs no native or Torch execution. It replays all original resource predicates and all physical records with additional whole-budget verification.

No new resource execution is started by seal.py or source_controls.py. Original fixed-window GELU and CELU failures remain failures. This package claims no full PyTorch rewrite or qualification transfer.
