# Fixed 1247 source-proof compatibility bridge

This new directory leaves all math HIA, original candidate projects, contracts, cases and validators unchanged. It returns the original canonical800 byte object and a copied source proof with exactly two explicitly declared false aliases: `native_qualification_transferred` and `numerical_qualification_transferred`.

The proof must itself contain `native_execution_performed: false` and no pre-existing alias. Both aliases come from the complete fixed math contract 44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9, whose original native-execution and native-credit declarations must be genuine booleans equal to false. Missing keys, integer zero, conflicting aliases and altered complete contracts are rejected.

`verify_inputs()` returns complete physical `{Path: bytes}` inputs. `verify_source(source_bytes, bind)` first binds the original physical protocol parent, captures the complete bridge and actual completion evidence, executes the original math producer's full inverse once, and requires equality with the real SOURCE9428 sealed proof. Every original sealed input is re-read and bound. `original_proof(proof)` removes only the two aliases and verifies their complete inverse.

The unique source job is 1a2654939e4-10ced-9428. Its real successful terminal, all complete stdout/stderr, three process receipts, source/controls/compiler reports, aggregate, canonical bytes, full source proof and input manifest must be pinned before `source-completion.json` and `source-contract.json` are generated. These files are intentionally absent during preparation; no pending or missing field acts as success.

The sealer requires externally supplied complete SHA256 values for the actual report, terminal and output. It creates declarations only after checking all those real documents. It does not execute a new HIA source inverse, compiler, Torch, native image or cold build. The later caller executes the fresh complete800 inverse and the original profile/tuple gates.

`adapter_controls.check(p, canonical_bytes, adapted_proof)` and the corresponding CLI retain the original439b tuple11 unchanged, add26 proof and14 complete-contract refusals, preserve unknown original proof fields and verify the complete original proof inverse. The complete prior bridge project and control program are retained under `origin/`; `derivation.json` records full-file recovery. The new completion verifier and sealer are explicit new code, with no implicit patch of original modules.

All results remain source-only. No native qualification is transferred and no HIA bytes are changed.
