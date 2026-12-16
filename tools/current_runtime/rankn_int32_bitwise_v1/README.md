# Private Int32 binary bitwise operations

This extension adds HIA implementations of same-Int32 bitwise AND, OR and XOR to the exact complete acquire2440 source. It adds three functions and changes one tensor callee in the existing opcode158/version1 command. The resulting source contains 2443 functions. That internal count does not close a public PyTorch API or a subsystem.

## Native implementation

The fill, output constructor and dtype dispatcher are whole-function derivations of the current Int32 binary implementation. The fill retains both bounded four-byte loads, checked broadcast offsets, original output store, and exact failure path. Its arithmetic combiner is replaced with the existing complete I64 bitwise combiner. Since both loaded words are zero-extended 32-bit values, AND, OR and XOR remain within the same 32-bit storage domain.

The output constructor is derived from the corrected Int32 binary-layout tensor. It calls the current private four-byte layout chain, including the empty-stride wrap correction. Dimension, rank, stride and offset metadata remain 64-bit. The obsolete F32 layout route is not used for the new tensor.

Both inputs must pass the existing same-Int32, no-gradient admission. Dtype promotion, mixed input dtypes and additional output variants remain separate work. Every non-Int32 dispatch retains the whole original I64 tensor implementation. No public opcode, command ABI or external dependency is added.

## Exact source ancestry

The fixed parent is the complete acquire2440 aggregate with SHA-256 c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e.

The source ledger binds all twelve complete source containers, four complete original-function inverses and thirty-three existing geometry, storage and ownership helpers. It also executes the complete predecessor source checks: twelve empty-layout controls, twelve checked-layout controls, seven binary controls and seven unary controls. Eleven additional controls cover source extent, SSA, block arity, data and geometry widths, the bitwise combiner, corrected layout, original fallback and actual command hook.

When a complete parent is supplied, patch.py requires its exact identity and complete 2440-function source extent. It verifies all preserved bodies, changes only rankn_i64_bitwise_command, appends the three new functions, reconstructs every original parent byte, checks the entire candidate SSA and call graph, and requires reachability from the actual outer command.

## Verification entry points

Run the source-only check from the repository root:

    python3.12 -I -S -B tools/current_runtime/rankn_int32_bitwise_v1/patch.py --output /tmp/int32-bitwise-source.json

To apply the extension to an independently reconstructed complete parent:

    python3.12 -I -S -B tools/current_runtime/rankn_int32_bitwise_v1/patch.py --parent /path/to/acquire2440/aggregate.hepta --output /tmp/int32-bitwise-2443

Both output paths must be fresh. A successful source check remains source evidence. The caller must preserve the complete parent constructor and actual source/cold-build artifact reader. The patch does not reconstruct its parent, invoke an assembler or execute a native image.

## Required same-image numerical gate

The original I64 bitwise population remains mandatory: 2559 pairs, 7677 action calls, 7485 successful outputs and 192 broadcast refusals; twelve lifecycle cases; three same-frame successes; eight late failures; and three actual allocation failures followed by three same-child recoveries under the original 56 MiB limit. A complete Int32 adaptation, fresh actual private-PyTorch observations and complete raw Owner replay are also required on the new image.

An earlier 172-pair physical subset is not the complete new matrix. Historical I64 evidence and completed tests for another image cannot qualify this candidate.

Full PyTorch rewrite acceptance remains HOLD. Native execution, Python API equivalence, device support and training qualification are not established by these source files.
