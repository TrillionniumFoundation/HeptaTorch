# Ordered selected-input retain successor

The fixed Torch oracle completed all 35 cases and 48 backward calls, with 57 total steps. The final three cases expose an ordering requirement: a nonleaf selected before a requires-grad-false target becomes retained before the error; reversing the target order leaves that nonleaf unretained. A selected unused nonleaf is retained without receiving a gradient.

This successor changes one block of Tensor._backward_inputs. It checks each selected target's requires_grad and calls the existing public retain_grad method in selection order before issuing the unchanged opcode142 mode1 command. Python does not calculate gradients. All HIA, manifest, module-DAG, aggregate d570, compiler limits and other thirteen client modules remain byte identical. The original e810 client remains available as the complete predecessor.

The three copied retain implementations are still full-body symbol renames of their originals. Ordinary F32 leaf targets return success without a retained counter. For ordinary F32 nonleaf targets, retained-row offset56 is a boolean assignment; repeated calls skip the first-enable node608 transition and write1 again. Mode1 sees the existing flag and does not add a new context mutation marker. This finite source analysis is not an observation of actual Owner bytes or native cleanup.

The executable SOURCE path preserves the complete original None108 observations, separately executes the complete original inputs64 program on e810, executes all successor64 observations, and compares every old field after removing only the new opcode93 request/frame pairs. It then checks12 explicit ordering, refusal-prefix and error-state observations, the original6 mode1 mutants and3 additional ordering mutants. Original typed21 HIA checks and8 mutations remain byte unchanged.

The source input contains147 complete runtime paths,80 Python paths and7,614,108 bytes. Its SOURCE output layout remains170 files. A full stopped reader's fixed-path custody domain is402=147+1+84+170. Both run and read retain the original strict file identities and guards.

Only the fixed Torch oracle and hosted whole-file derivation have been observed. The new CPython SOURCE execution and HIA numerical comparisons remain pending. The native collector must still compare all57 step states,48 backward outcomes, every gradient/retain/version state and follow-up action, and the original two None-before controls plus28 cases/46 calls. The eight-table-zero and geometry-hold cleanup gates remain unchanged.
