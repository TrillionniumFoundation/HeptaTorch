# Explicit isolated reader integration for the E48 profile

The original pair job `1a28a5009ab-774e-605d` reached its unchanged
1,200-second deadline and returned exit 124. Its terminal and complete streams
remain preserved at commit `0906ff7a007a79fe145d469626686e8a5599c3bd`.
The two independently completed cold builds remain separate evidence; their
success does not turn that timed-out pair into a successful admission.

This source change connects the profile to the separately reviewed
`portable_f64_factory3485_noalias_pair_v2` reader. It makes five exact byte
edits inside `whole_pair_reader`. All other 22 complete top-level definitions
are unchanged. Reversing all five edits recovers the entire 28,576-byte
profile from commit `36bf801f518816fa6b51d6f10f27717ae7a65dfa`, SHA256
`882251cd128b73bd6ec606b8411da747f6bdff1660dd7b9c1a71d1ffc71a1597`.

## Bound implementation

The new profile is 31,627 bytes, SHA256
`8e841c8885195b65ad7b7bb73879ae792015eb65ef8b1b087872c3a9e27fe607`.
The complete six-file isolated reader lock is 1,094 bytes, SHA256
`11e889e1538a3f3e34d6cdf9f0cee0e6103cc37bde3a7c9a0d14083f8f8e16bc`.
Every reader source file is pinned by complete length, SHA256 and mode in
the generated profile and its complete inverse.

The original cold consumer lock is still
`2b335d98d95f941f818564f40373d84446117ea3000250d2ffd61d431ae95fe5`.
The reader executes four unchanged original single-bind CLIs in fresh
processes, in this order: first build, second build, the unchanged original
96-artifact comparison, first build again, second build again. It preserves
both pairs of complete binding reports and compares all their bytes.
The complete main pair report retains every original field. Its independent
readback reconstructs and compares the entire serialized output, including
both embedded reports and the complete original artifact comparison.

The profile retains its original interpreter selection and original process
runner. The same aggregate 1,200-second deadline, 4 GiB address-space ceiling,
single CPU selection and original cleanup policy remain in force. The new
reader additionally partitions the 4 GiB ceiling between its parent and one
child. The original reader functions and audit hooks remain unchanged.

The profile calls the pure `verify_execution` interface after the child
finishes, checks its precise readback schema and scope, and binds its complete
small source, process and sidecar records. The four large binding reports are
read in full by streaming; they are not added to the profile input byte cache.
The main pair report and all original profile predicates remain present.

## Reproduction and scope

`generation/executed.py` records the actually executed source generator.
`generation/report.json` binds its complete inputs and outputs, exact source
inverses, unchanged complete definitions, original pair return AST and the
unchanged 1,136-byte original artifact-comparison block. The retained
`isolated-pair-basis/profile.py` and `derive_isolated_pair_profile.py` provide
the complete source transformation. The earlier `derive_profile.py` remains
the unchanged generator of the preceding 36bf basis.

The actual source-generation command returned exit 0. It did not execute the
full reader, admit the cold pair, run native code, import Torch, run the
original 33 source gates, or run the F64 and original 35 numerical groups.
Those runtime results must come from their own completed executions over a
fresh explicitly bound deployment. No numerical qualification transfers from
these source checks, the previous profile, or the historical cold results.
