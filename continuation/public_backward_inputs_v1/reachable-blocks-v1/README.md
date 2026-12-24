# Backward(inputs): remove two unreachable HIA blocks

This is a separate SOURCE and two-cold-build successor of the published Enum-fixture repair. It changes exactly two unreachable blocks in the new `public_backward_inputs_v1` HIA unit. It preserves the previous failed module, producer, input, workflows, actual failure reports, and all numeric plans.

## Actual failure and bounded source diagnosis

The original cold-A build recorded 51 successful compiler processes and then rejected the complete 68,159-byte `public_backward_inputs_v1` module with exit code 2. Both compiler streams were genuinely empty, with EOF and the empty-byte digest recorded. The compiler input matches the complete original module identity. No missing stderr was reconstructed, and no old log or artifact session was reopened.

The original functions `backward_inputs_check_node_v1` and `backward_inputs_release_saved_v1` each retained a `done` block after their incoming branch was replaced by an unconditional jump to `execute`. Each dead block consists of its header, one constant assignment and one return. They are neither entry blocks nor edge destinations.

The fixed upstream generator's `check_graph` requires every declared block to have reachability flag 1 and otherwise calls `fail(w, 43)`. Complete capacity, owned-module and ABI3 adapter source was reviewed and preserves that requirement. The ABI3 profile binds the compiler executable SHA-256 to `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`, matching the actual failure record. This is a source-level explanation of a concrete incompatibility. The actual compiler did not emit its internal failure code, and the final generated compiler body was not separately read in this review. A new successful cold build remains the compilation acceptance gate.

## HIA change

Only the two complete 56-byte dead blocks are removed. The complete module shrinks by 112 bytes to 68,047 bytes. All remaining block text, edges, function headers, imports, exports, calls and operands remain unchanged. Gaps in original SSA names remain; no live instruction is renumbered or rewritten.

| Property | Original | Candidate |
| --- | ---: | ---: |
| New module definitions | 16 | 16 |
| New module imports | 60 | 60 |
| New module signatures | 76 | 76 |
| New module blocks | 203 | 201 |
| New module instructions | 770 | 768 |
| Aggregate functions | 4,230 | 4,230 |
| Aggregate blocks | 43,415 | 43,413 |
| Aggregate instructions | 199,407 | 199,405 |
| Source external call sites | 22,396 | 22,396 |
| Complete units | 53 | 53 |

The candidate aggregate identity is `71ecee989a8b5995d8f62eb6ff35e1bc94bd6eb4`, 14,661,420 bytes, SHA-256 `8e3df4f7d2cf918d903cf69cbdac830d8b4739254ee54730b6d2199aadc30ef1`. Whole original 6fa aggregate parts were reassembled and checked, the original d570 aggregate was derived and matched exactly, and the two complete function substitutions were reversed to restore d570 byte for byte.

The packet changes only those two bodies, their exact edit chains and identities, the corresponding typed observations, the one unit endpoint and its derived counts, and aggregate counts. The manifest changes only the new module digest and aggregate facts. Ownership, module dependencies, topological layers, the other two edited units, the original builder, and Owner support remain unchanged.

## Executable SOURCE checks

The original producer is derived through seven exact nonempty literal groups. The original client controls remain 108 prior None observations, 64 inputs observations and six code mutations. All 21 typed HIA observations and eight existing typed-body mutation refusals remain.

The successor adds complete reachability checks for all 19 added functions. Two negative controls reinsert each exact original dead block, reproduce its whole original function, confirm that the original typed gate still accepts it, and require the new reachability gate to reject it. The complete original and current graphs, exact failure messages, whole function delta and complete source projections are retained in the report.

The original packet, failed module and manifest are fixed runtime inputs. The producer independently reconstructs the original failed aggregate and verifies complete module, packet, manifest and aggregate inverses. No original baseline guard is bypassed. All five original joint SOURCE families execute on their exact separately materialized source70/client14 baseline, and the current client controls execute on the actual unchanged final client14.

The fixed core registry is 149 files, including 78 Python files. The actual source custody domain is 404 files: 149 fixed inputs, the caller input, 84 recovered source/client files and 170 complete output files. This file count is separate from the unchanged 400 readonly-Owner SOURCE observations.

## Actual two-cold entry

The independent workflow is `.github/workflows/hia-backward-inputs-reachable-two-cold.yml`. It uses the original x86-64 runner, fresh current and retained checkouts, the same original86 recovery, independent SOURCE run and read processes, and the original two-cold build/readback machinery. Before importing project modules, isolated CPython 3.12 compiles every fixed Python source without writing pycache.

The workflow binds 170 runtime files, including 94 Python files, and checks out 172 current paths plus the original 68 retained files. Its cold sub-contract binds 154 files. The same original compiler and linker are consumed from the verified recovery.

The original limits remain: recovery 2,040 seconds; SOURCE run 600 seconds; independent SOURCE read 600 seconds; cold parent 2,040 seconds; each builder 330 seconds; each native compiler or linker 120 seconds. All 14 builder limits remain byte-for-byte fixed. Each of the two builds must execute all 53 module compilations and one link, completely read all 57 products, preserve all 46 unchanged original objects, match every physical relocation to the 22,396 source call sites, and match the other build's products. There is no retry.

The original 45 output roles, one shared 2 MiB complete-or-index console budget, 64 MiB report/stream bounds, complete artifact retention and stopped-process checks remain. An INDEX record is never treated as receipt of the corresponding full report.

## Interfaces and retained boundaries

`apply_repair.py` keeps the original `calculate`, `verify_candidate`, `run` and `read_source_report` APIs and the 170-output layout. Its CLI remains the original repository/input/SHA/source/client/output interface. The source-phase wrapper keeps independent `run` and `read` modes. The cold producer retains `source_state` and `read_complete(A, custody, root, J, I, output, stopped_module, outer)`.

All client14 bytes remain exactly the original e810 endpoint of this standalone 53-module predecessor. Its known ordered-target semantic successor, the unified 070 image, GC repair and native numeric integrations remain separate explicit work. This compile-only candidate does not transfer their qualifications. The frozen 35-case/48-attempt inputs reference plan and original 28-case/46-attempt None plan remain unchanged.

The deterministic hosted review completed 5143 assertions and whole-read 212 fixed versions totaling 24,919,602 bytes. This is source/interface evidence. No CPython, native compiler, HIA application or Torch was executed by that review. New actual compilation and all numerical/cleanup qualifications remain pending until their corresponding actual jobs pass.
