# Exact-limit native HIA partitioning

This producer changes only the complete partition function in the sealed portable partitioner. It removes the heuristic of 3,600 instructions, 1,000 blocks or 65 definitions per unit and packs complete functions using the existing native limits. Imported declarations count toward the 256-function ceiling; actual source bytes, 8,192 instructions and 2,560 blocks are checked before sealing a unit. The unchanged full parser verifies every sealed unit, and the unchanged source checker verifies complete function bodies, signatures and acyclic dependencies.

The input is the complete 3,324-function source with the ScalarType reply Owner fix. No HIA function or Owner body changes. The original partition file is included, and an exact inverse recovers every original byte. All other seven builder inputs, native tool pins, timeout/resource limits, stack analysis, 64-object cap, 32-MiB link-input cap and 16-MiB image cap remain in force.

## Source and capacity check

Run compose.py with --parent, --builder-root and --output. It derives a separate builder directory, verifies all source dependencies, and records both legacy and dense partitions. A separate capacity fixture adds 32 genuine HIA functions, each with 512 instructions forming a dependent wrapping-integer-add chain. Its complete parent inverse and all 3,356 functions' SSA/call structure are checked. The old partition must exceed 64 objects and fail the original object-count gate; the dense partition must pass that exact gate. The fixture is generated from source, not by editing ELF metadata.

The paired-cold controller runs two independent native builds of the unchanged 3,324-function runtime and compares every generated product and mode. It also cold-builds the complete capacity fixture with the same pinned compiler and linker. Native application behavior is a separate same-image gate: successful compilation does not transfer the older image's numerical or Owner qualification. The capacity functions are compiled but are not added to the production opcode protocol.

This reduces avoidable object-count pressure. It does not remove the native 64-object or 16-MiB image limits and does not establish full PyTorch parity. Canonical declaration, derivative and subsystem acceptance remain under their source-owned verifiers.
