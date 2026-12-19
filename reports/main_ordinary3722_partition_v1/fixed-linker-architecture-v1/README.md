# Fixed compiler/linker capacity investigation

The complete source investigation identifies a real relocation-table capacity and two real module-DAG checks. It does not authorize changing existing native gates.

The fixed image16 linker is 307,129 bytes / cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c. All 44 complete functions are bound to the original 56,090-byte authoring source; its nine published image/workspace edits are reconstructed and reversed. The input capsule also contains the full original compiler generator and the fixed ownership/module/stack adapters, all bound to the fixed baseline/upstream identities. The generated final compiler HIA is only identity-pinned here, not independently received in full.

The original patch table has 32,768 rows of 24 bytes at [1,572,864, 2,359,296). The complete f5 rejects count >= 32,768 before inserting another row, so this table accepts at most 32,768 rows. The existing source planner uses the separate stricter prediction condition external_calls < 32,768. The old module compiler's private 14,336-entry fixup table is a distinct structure: local relocations are resolved there, while kind-3 external calls are emitted as canonical ELF type-4 / addend-minus-4 rows.

The fixed module checker constructs a module dependency matrix from all declared imports, validates providers and whole ABIs, and rejects cycles through f24. The fixed stack checker f34 independently requires provider-first module ordering. A whole-function DAG can therefore still be rejected for a module cycle; a planner may not simply relax its module order and claim native acceptance.

The linker accepts canonical ET_REL objects but emits final ET_EXEC bytes with no section table and no unresolved-symbol mode. Reusing that final image as a partial object is unsupported. A new partial linker must implement checked ET_REL output, exact nine-section layout, symbol/ABI/stack remapping, full relocation conservation, a valid private helper suffix and an acyclic quotient module graph. Actual bounded cluster feasibility has not been demonstrated.

The smaller concrete alternative is now recorded separately in the object-streamed source candidate: retain the complete original f5 and fixed table, validate the entire request first, then recompute and apply one original object's table at a time. Only f0/f4 change in that isolated candidate. It retains the original image/workspace/object count limits and both module-DAG gates, and introduces an explicit per-object/whole-request capacity contract. It is source-only and has not been compiled or executed.

This report preserves the final 3722 mapping's actual source prediction of 34,235 external calls and its failure against the existing strict threshold. It does not promote that mapping, the independent 3727 mapping, or old cold builds into a new native qualification.
