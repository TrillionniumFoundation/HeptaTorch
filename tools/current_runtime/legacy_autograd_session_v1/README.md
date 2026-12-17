# Legacy autograd session admission on canonical2483

This source package repairs the missing transaction-level admission rule for the original version 1 autograd families. It derives a 2,487-function candidate from the complete failed canonical2483 source. It is a source-only candidate: no compiler, native process, Torch process, or new regression has been run for this package.

## Actual failure and preserved evidence

Original run 49930625347, job 153892908588, at commit 40106c9acf9ffe4ec0a2a21af82e9815c5bce6bc remains **FAILURE**. Its finite284 and branching12 steps succeeded; family94 stopped in the first isolation8 case. Native44 and the final422 readback were not completed.

The complete original child stderr says:

    ('dtype5-rank5-family217', 'unselected-mixed-217-220', 0, 7)

The saved final request contains these two complete version 1 records:

    [217, 1, 1, 4311744515, 4311744514, 0, 0, 0]
    [220, 1, 1, 4311744515, 4311744514, 1, 0, 0]

The actual response has status 0 and successful records for both operations. The unchanged original test requires status 7 and complete Owner rollback. The before/after Owners are both 436,880 bytes, with different complete hashes; their control word at byte 4088 is zero in both.

Read-only recovery run 49938596744, job 153920430486, succeeded. It read all 37,981 TAR members, checked the whole original ZIP and TAR identities, preserved the complete family94 subtree and required sources, and decoded all five physical Owner files. That recovery did not execute archived source or rerun any native test. Its complete Git evidence roster is c2701296f6b27761ae9fd0dd71f9e0f4dd266a14. The evidence contains the full official log, all 1,750 unfiltered JSON objects, all 19 reconstructed complete text files, and every byte of both 13-frame streams as hex. The original native failure is not reclassified.

## Source cause

The fixed canonical2483 source has no transaction family scanner, no family selector wrapper, and no direct control-word use at byte 4088. Its unchanged entry dispatches each legacy command in sequence. Consequently a successful 217-v1 command can be followed by a successful 220-v1 command in the same unselected frame, and the Owner module commits the successful trial.

The historical complete source in tools/current_runtime/unified_autograd_v1/gateways.hepta defines the missing contract. Its original isolation test remains byte-identical. This repair retains that contract only at the original version 1 boundary. It delegates all actual operations to the current canonical implementations.

## Exact dispatch boundary

| Request | Legacy family classification |
| --- | --- |
| Version 1 opcodes 168, 217, 218 | 217 |
| Version 1 opcodes 220, 221 | 220 |
| Version 2 or version 3 of 217/221 | None; current dispatch retained |
| Explicit mixed-family opcode 2300 | None; current mixed graph implementation retained |
| Opcode 60011, including version 2 | None |
| Opcode 60012 | None |
| Every other record | None; current dispatch retained |

“None” means that the new legacy admission layer does not select or conflict with a legacy family for that record. The existing command handler still validates the exact opcode, version, action, handle, and arguments. No unsupported version becomes accepted by this layer.

The read-only scanner examines the entire bounded record array after the original frame_valid succeeds. An unselected frame containing both legacy families returns 7 before either family command executes. An already selected session refuses a record from the other legacy family, including empty queries. New explicit routes retain their current handlers and do not select a legacy family.

The scanner temporarily writes 256 | family only in the Owner module’s private trial. The command wrapper records bit 512 after a successful version 1 state-introducing/release command: backward, view/Tensor creation, nonempty gradient publication, or the original release actions. Empty gradient get, no-op clear, and ordinary metadata/value reads do not claim a family.

After whole-frame success, entry commits the family only if a qualifying legacy command claimed it. Otherwise it restores the prior selector. Late failures and mixed frames are dropped by the unchanged Owner transaction code, preserving the full original Owner. Growth retries clone the original Owner again. Selection therefore survives successful neutral operations and complete Tensor reclamation, while a failed first selection cannot bind a session. The original targeted-gradient semantic-error path remains restricted to its separate single-opcode142 request.

## Complete source preservation

| Source | Bytes | SHA256 |
| --- | ---: | --- |
| Original canonical2483 | 7,734,059 | 43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284 |
| New candidate2487 | 7,743,169 | 2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552 |
| Four gateway bodies | 9,050 | ae4085b805973cba1a0335d976f2be50a7c5c0d6f1322ef7f247911206ed8674 |

There are four whole-source edits. Three replace entry, command, and state_header with wrappers. The fourth appends the read-only classifier and complete aliases of the three original bodies. Each alias changes only its declaration name; every original instruction, branch, call, and signature type remains intact. All other 2,480 complete functions remain byte-identical and in their original order.

The full ledger records every before/after string, sequential-stage identity, and position. Independent complete forward, positional inverse, and global inverse checks recover the exact parent. The four gateway functions contain 27 blocks and 31 edges; all call arities/types, block arguments, SSA definitions, return types, and reachability are checked. These are source checks, not native execution.

No numerical kernel, error normalization, allocator, pool-growth policy, Owner extent, original clone/retry/commit function, or existing new dispatch function changes. The previously unused legacy control word gains its explicit original meaning. The new state-header wrapper retains the complete old header predicate and admits only committed values 0, 217, and 220 after it succeeds; temporary values cannot become valid committed state.

## Reproduce the source

Use the complete parent source, with every support path in contract.json present in the same repository checkout:

    python3.12 -I -S -B tools/current_runtime/legacy_autograd_session_v1/compose.py \
      --source reports/legacy_autograd_session_v1/original2483.hepta \
      --output /new/empty/legacy-autograd-source

The composer reexecutes the complete original canonical-leaf constructor and its whole inverse. It derives the gateway text from the complete frozen historical gateway source, replays all four whole-source edits and both complete inverses, checks all unchanged functions and current dispatch bodies, and writes the full parent, candidate, constructor sources, and source-admission report to a fresh directory. It does not compile or launch the candidate.

The existing original isolation gate must execute without a case selector:

    python3.12 -I -S -B tests/unified_autograd_isolation_v1/run.py \
      --binary /fresh/candidate2487/heptatorch \
      --output /new/empty/isolation8 \
      --repository /complete/HeptaTorch

That command is a future native qualification step. It has not been run for this source package.

## Required fresh regression before a repaired runtime claim

The receiving builder and workflow must use a new namespace and actual fresh candidate builds. The old canonical2483 source, binding, receipts, and failed run remain unchanged.

The complete backward422 population must run: finite284, family94 (branching12, IEEE52, isolation8, layout/autograd6, empty16), and native44, followed by the full independent saved-data readback. Keep all 23 original family source files, every original reference file, the 1,800-second child limit, two-worker limit, and every numerical, Version, publication/acquire/release, Owner, rollback, error, and resource predicate.

The original isolation8 cases cover both dtypes, ranks 5/64 and selected families 217/220. All 200 exact Owner refusals, 16 committed backwards, eight modern-view positive controls, 48 neutral empty-gradient checks, 24 neutral allocation-prefix checks, eight successful compound selection frames, and 16 complete reclamations remain required. The original test explicitly does not claim an opcode168 positive control.

The same new candidate also needs full current training48/public48, binary, comparison, reduction, default-F32 and explicit-F32 regressions. Their previous successes on a different image are not qualification for candidate2487. Version 2/3 handlers and opcode2300 must be exercised with real accepted input, while unsupported-version and malformed requests retain their original outcomes. No source model substitutes for actual numeric or Owner observations.

No public API acceptance counter, full-backward flag, OPEN obligation, or old failure conclusion is changed by this source package.
