# Fixed-reference seed/leaf factory diagnostic

This independent probe investigates the original Version16 cases 07, `seed_equals_leaf_identity`, and 13, `scalar_seed_equals_leaf`. The eight recovered original case files show normal backward returns on both backends. The native records contain a leaf gradient sharing seed storage; the original Torch records report no leaf gradient. Those files do not record the hidden base or gradient-function history. They do not establish whether the factory contract or native propagation caused the difference.

## Actual execution requested

Two fresh processes use the original private copied CPython 3.12 interpreter, complete fixed Torch 2.15.0+cpu wheel custody, commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, AVX2 dispatch, and one Torch thread. The original 600-second process supervisor and pre-spawn intent record remain in place. One unchanged outer wrapper bounds the parent at 3600 seconds, with its original 30-second cleanup and 60-second sealing phases.

Each child first invokes the complete unchanged original `suite.run_case` twice, for original cases 07 and 13. These baselines use the complete original TorchAPI and have no added `_base`, `grad_fn`, or `next_functions` access. The original suite already performs its own original observations; all of them remain intact.

Only after both original baselines finish does the child construct eight independent instrumented trials: the two original shapes crossed with the original reshape factory or a separately constructed detached leaf, and crossed with the original no-grad copy or no copy. Every trial has fresh tensors. The explicit seed is the exact leaf object. The original reference factory is not edited.

The instrumented trials retain complete base-chain, storage, layout, Version, logical-value, gradient and warning observations before copy, after copy and before backward, and after backward. They traverse the actual grad-function and next-function graph with explicit finite bounds and record any AccumulateGrad variable. Graph getters can trigger lazy view history. The instrumented trials must therefore be interpreted separately from the untouched baselines. No graph node, hook, synthetic gradient, predicted numerical result, or new native behavior is supplied.

There are 20 backward observations planned across the two children: four uninstrumented original baselines and sixteen independent instrumented trials. Returned values and complete raised exceptions are both diagnostic outcomes. A failure to obtain complete observations fails the probe and preserves the partial progress.

## Source and evidence boundaries

The workflow first whole-reads 43 fixed physical source inputs and compiles all 21 Python files plus all six embedded Python programs. It replays the original reference runner through nine exact whole-file edits and back, checks ten unchanged original function/class regions, imports the complete new driver, and executes its actual source-only input-loading path. Two changed-identity controls and one malformed-source control must reject. These are source checks; they execute no Torch or native Tensor operations.

All 23 original reference input files and all original module roles remain unchanged. The original case plan, suite, TorchAPI, ProgressAPI, copied-interpreter custody, eleven provenance checks, original process supervisor and full outcome readback remain bound. The two original private-reference preparation steps are unchanged byte for byte.

Every saved complete observation is read back through the original physical reader and compared against its frozen complete encoding. The original private reference evidence is independently re-read after each child closes. Full stdout, stderr, complete outcomes, partial progress, source reports and original custody remain in the artifact, including failure paths.

The bounded terminal emitter retains its original 7,236-byte function block and two real-file controls. Its total actual encoded terminal budget is 2 MiB. Available per-case reports must be emitted as complete bytes; larger non-case records receive complete file identities and remain in the artifact. The unchanged original archive helper packs and re-reads the complete selected PAX evidence.

This package is not a HIA repair, a native qualification, a comparator replacement, or a reclassification of the old failure. No actual CPython or Torch execution is claimed by the authoring proof. Execution belongs to the new workflow.

## Immutable authoring scope

The 37 existing checkout paths were checked against immutable commit 3a745f2dcbfb20c5415907b66b049d913bbb6df6. The original 2,227,036-byte official wheel-members manifest exceeds the hosted authoring reader's 1 MiB bound, so this authoring record explicitly does not claim a new whole read of that one file. It retains the original complete pin, and the actual workflow and collector require a full physical read and all three identities. The other 38 files in the collector's 39-file source roster were whole-read during authoring.

All new files are confined to this directory and `.github/workflows/hia-permute-version-seed-leaf-factory-reference.yml`. The root agent remains the sole commit/ref writer.
