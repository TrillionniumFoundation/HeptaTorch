# SGD repeated parameters in one group

This isolated client accepts the same Tensor more than once in one SGD parameter group. It emits the fixed upstream warning, preserves occurrence order, keeps one momentum-state entry per Tensor, and serializes repeated occurrences with the same checkpoint identifier. Tensor arithmetic remains in the existing HIA process. The native SGD dispatch, arithmetic, and all Adam/AdamW code are unchanged.

## Source and reference

The base is the 14-file high-rank Adam / SGD-v5 client whose optim.py is 42,121 bytes, SHA256 c0a8abb602d48b5a9da942a03470376df9f141f2d5022018e8311fc6b9f2fc1d. The candidate optim.py is 43,013 bytes, SHA256 3e659af1adaed6a70145e6b783d5b2193207577d42de0d0212656f5cc4953d75. The other 13 files are byte-identical.

PREPARE_CLIENT14.v1.py applies eight exact edits, reconstructs the complete original module in reverse, parses the whole module, and verifies that only the SGD docstring and five methods changed: constructor, group preparation, add_param_group, state_dict, and load_state_dict. The complete before/after module is in source-v1/COMPLETE_SOURCE_RELATION.json. source-v1/client is the installable isolated client; the original client is retained.

The fixed PyTorch source commit is 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457. Complete optimizer.py and sgd.py, and their LICENSE/NOTICE, are retained under inputs/upstream. The actual installed reference reports PyTorch 2.15.0+cpu, wheel git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. These are different revision identities. The two entire optimizer source files are nevertheless byte-for-byte equal to the fixed commit; the actual reference checked this equality and rechecked the complete 15,400-file installed-site manifest before and after execution. The reference uses one intra-op and one inter-op thread and AVX2.

PyTorch assigns repeated positions the last occurrence index when packing one group, because the group mapping comprehension is completed before updating the accumulated mapping. For example, [p, p, q] maps to [1, 1, 2]. The candidate preserves this behavior. The first momentum step collects the prior buffer for every occurrence before numerical execution, creates separate initial buffers where appropriate, and installs the last occurrence's result at group completion. Later occurrences share an existing buffer. That existing numerical path was not changed.

## Actual finite coverage

PREDECLARED_VALID26.json fixes all inputs before either backend runs. SCENARIO_PUBLIC_SGD26.v1.py is input-order orchestration shared by both backends; it performs no tensor arithmetic.

The 26 cases include F32, F64, Half and BFloat16 at ranks 0, 4, 5, 17 and 64; [p,p], interleaved [p,q,p], a mixed F32/BFloat16 group, named duplicate groups added later, one unique-parameter control, an empty BFloat16 tensor, an initially absent gradient, and gapped parameter storage. Configurations cover ordinary SGD, momentum, dampening, weight decay, maximization and Nesterov.

The 261 stages cover initial state, two steps, state_dict/load_state_dict, a third step after restoration, zero_grad(False), zero_grad(True), an absent-gradient step, new gradient assignment and a fourth step. The added-group case has one extra observation. Each tensor observation includes dtype, rank, shape, strides, count, version, logical bits, every storage word, storage extent/offset, leaf status and requires_grad. The comparisons also include group order/names/options, warning category/message/timing, returned None, duplicate object aliases, gradient identity, state membership, repeated checkpoint IDs and live/shared momentum identity.

- Fixed Torch session 22996: all 26 cases / 261 stages PASS; actual child CPU 37.633665 seconds and wall 47.402726 seconds.
- Old-client native session 10613: all 26 cases were attempted. All 25 repeated-parameter cases reject during optimizer construction with the original ValueError; the unique control passes all ten stages. This remains a compatibility failure, not an expected-refusal success.
- Candidate native v1 session 62594: cases 00–13 complete 140 stages, then the original process observer raises ESRCH while reading a vanished /proc entry and kills the cohort. There is no final worker report. Its full original failure and partial files are retained; it is not an aggregate PASS.
- Candidate native v2 session 79229: all 26 / 261 PASS. The actual complete transport contains 18,164 frames, 222 ordered native SGD commands and 261 successful public53 checks. The original outer supervisor measures 43.123638 seconds child CPU and 45.321218737 seconds wall, exit zero, both true EOFs, and no remaining owned process identities.

Both native cohorts bind the same already-built 38b5 runtime plus MOV32-compiler image: 16,441,344 bytes, SHA256 0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d. READ_COMPLETE_NATIVE_BINDING.v1.py actually reread the complete 113-file source package, all 64 new objects, the full link request, all 65 original process records and the image. It did not compile, link or inherit application results from another run.

## Process-observer repair and additional controls

The v2 process helpers differ from the complete original helpers only by treating ProcessLookupError from a /proc/<pid>/stat read as the same vanished-process observation as the existing FileNotFoundError. Other OS errors still propagate. PID/starttime, ancestry, process-group, wait, full-pipe EOF and cleanup checks remain in place. COMPLETE_PROC_EXIT_CONTROL_INVERSES.json includes all four whole control files and seven exact edits, including the dependent names and hashes.

The targeted observation test passed 16 original/new OS-exception checks plus two real ordinary process tests: 128 rapidly exiting children and a deliberate exit-7 process. These are process/pipe tests, not HIA, Owner, malformed-wire or tensor tests. Ten independent pure-client metadata controls also passed, including cross-group rejection, nonrepeated warnings, last-occurrence checkpoint numbering, named groups and atomic failed group addition. They do not grant numerical qualification.

The native trace reader preserves the original complete frame/event/transport association. Its only metadata extension recognizes the same immediate legacy 13/41 -> 147 fallback for the four already-admitted floating dtypes, with the exact corresponding width and unchanged header, geometry, typed metadata, extent and EOF checks. The complete four-edit inverse is retained separately. Every numerical command joins one recorded API action and one ordered parameter occurrence. The last applicable returned momentum handle must equal the state actually installed by the client.

## Limits and custody

All native executions retain 90 CPU seconds, 120 seconds worker alarm, 150 seconds outer deadline, 2 GiB address-space limit and nice 19. The complete original 14 HIA/build caps remain unchanged. These local runs do not claim aggregate cgroup enforcement, arbitrary Owner-state correctness, full SOURCE, all optimizers, or full PyTorch compatibility. The fixed 2,590 / 688 / 17 acceptance inventory was not relaxed.

Only ordinary public Tensor/optimizer inputs were executed. No damaged Owner or malformed wire was executed, no native compiler/linker was rerun, and no branch/ref/workflow was changed by this contribution. Raw requests, responses, events, native transport records and original failures remain in their exact execution directories. The complete raw carrier is delivered separately from the source/result core; its index identifies the complete population and preserves original input metadata without inheriting old inode identities on restoration.

The worker, requests and reports contain the actual absolute paths from their original execution. Reproduction requires an explicitly new request and an exact image/client binding at the new paths; editing historical reports is not a portability mechanism.

