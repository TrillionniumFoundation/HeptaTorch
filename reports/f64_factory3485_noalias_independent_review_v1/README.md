# Independent source review of the 60029 factory inline path

The fixed candidate command (17,160 bytes, SHA256 a48e9a53fdab92aaf6bc82fcb957cc3907b156e67e416cb5606a44cff0153d4e) passed a separate literal and CFG relation checker. It retains 104 reachable helper instructions and 25 helper call sites, has 28 blocks including the unchanged ordinary dispatcher, and retains all branch edges whose condition is not fixed by opcode 60029. Four semantic changes were rejected. The checker does not import or execute the proposed specialize.py; that complete source was independently read and is preserved under inputs.

The source input is the complete failed unit _22, 409,055 bytes, SHA256 84a0c9209f424e0900008059e7c5a88a4bc1dedbc4ca4d35498d07333996baa9. It was recovered and fully verified from the fixed partition archive published at commit 24d4320. The original absolute paths and full whole-file identities used by this execution remain in report.json and review.py. Restored copies have new physical identities.

## Relation and error behavior

The proof is conditional on the original legal, distinct borrowed input/output/state buffers and the immutable input record selecting opcode 60029. The typed 99–102 prefix, scalar 96 prefix, and three internal fixed factory decisions can then be reduced. The original three additional opcode reads remain. Dynamic reserved-field checks, current error-state checks, from_wire, publication, finish_command, response stores, and the final return remain as exact original instructions after inverse renaming. The output address remains the original at parameter. No scratch allocation or dummy buffer is introduced, and none of the three old helper functions or their dropout route is changed by this candidate.

The fourth helper capability is removed only from CFG parameters and arguments on this selected path. The old helper's opcode 99 route consumes it as native_dropout's scratch input; that original helper remains intact. The pre-existing call that passed the same mutable state twice is not claimed to have been a working native baseline.

## Scope

The independent execution was ordinary Python source comparison. It did not interpret HIA or run a compiler, native executable, Torch, the complete 3485 source gate, or any original35 workload. The five fixed branch choices are explicitly documented in the checker and report; the checker is not an arbitrary opcode evaluator. It checks complete retained instructions, dynamic edges and arguments, block order, two tail-call-to-jump substitutions, and the unchanged public selector and previous-command block. The negative controls remove a repeated read, swap from_wire fields, alter a response address, and reverse the factory selector.

The raw exec observation is recorded separately. It is not relabeled as a two-file stdout/stderr capture. The parent team's source gate, compiler and numerical results require their own actual evidence.
