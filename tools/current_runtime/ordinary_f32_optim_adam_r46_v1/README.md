# Ordinary F32 Adam — frozen HIA source and Adam96 evidence

This namespace publishes the independently qualified Adam v7 candidate. The complete frozen matrix passed **96 / 96**, including **96 Owner audits and 96 fresh native wire replays**. Its native image is **16,773,120 bytes**, SHA-256 **6b28f8d90e01c26dd2b98dcbc1a4f100e7303429b5e298b490710d7c84014e2c**.

The qualification covers ordinary CPU float32 Adam with rank 0 through 4 inputs, Python scalar hyperparameters, parameter groups, lazy native state, parameters without gradients, state save/load identity, closure behavior, partial commits, and the frozen constructor and stepping errors. The tested modes include AMSGrad, coupled and decoupled weight decay, maximize, zero beta values, noncontiguous inputs, and empty inputs. The implementation executes native HIA arithmetic; the Python client binds the optimizer lifecycle and its public state tensors.

This is a bounded optimizer qualification. It does not qualify the complete optimizer subsystem or all PyTorch contracts. It does not inherit the parent image's 3,050 behavioral cases. CUDA, sparse and complex parameters, differentiable or capturable stepping, foreach/fused execution, and tensor-valued hyperparameters are outside the supported native path.

## Source changes

Relative to the complete frozen fa36 parent, this candidate changes three existing HIA functions and adds seven functions. The original function owners and typed ABIs, all fourteen compiler/linker limits, and every other existing HIA function remain unchanged. Only `heptatorch/optim.py` changes among the fourteen client files.

The native state bridge binds real owned Adam state through the existing optimizer protocol and checks tensor identity, shape, dtype, Storage/Version binding, and references. It preserves lazy state and the observed partial-commit order. The two existing F32 element kernels call the new scalar square-root closure; their remaining operations are byte-identical to their original bodies. Generic arithmetic and all existing F64/L9 functions remain unchanged.

The arithmetic evidence is tied to the frozen Torch CPU build and the observed AMD execution profile. Its EXHA fast-domain seed derivation covers all 8,192 normalized bins, with the recorded hardware observation covering all 2,130,706,432 positive normal F32 input words. The source verifier rederives every normalized seed bin and the original 156 square-root observations. The complete existing `sqrtf` fallback remains outside the stated fast domain. No claim is made of bit equivalence for every rare branch or other CPU dispatch profile.

## Restore and verify

These commands use Python's standard library. Assertions must remain enabled. Each output directory must be new.

```sh
python3 -I -B -S restore_source.py --output restored
python3 -I -B -S verify_source.py --package restored --inverse-output inverses
python3 -I -B -S verify_qualifications.py --package restored --output compared
python3 -I -B -S verify_privacy.py --package restored --namespace .
python3 -I -B -S REBUILD_SOURCE.py --package restored --output cold
```

The restorer checks exact namespace membership, each shard, compressed and decoded payload hashes, all restored file bytes and modes, and rejects duplicate JSON keys, unsafe paths, links, and existing output directories.

The source verifier reads the complete 82 source files and 14 client files, checks all 4,359 definitions across 64 units, their typed imports and owners, the unchanged limits, and all 23,950 external call sites. It reconstructs the complete immediate Adam v4 parent and the complete fa36 parent, including aggregate runtime, individual modules, manifest, and all client bytes. The public complete function bodies and optimizer diff are also available under `changes/`.

The qualification verifier executes the original comparison program on stored observations. It rereads all 3,175 original evidence-file projections, checks every per-case RESULT against its aggregate, verifies every complete request and response stream against its fresh replay, and counts all 124,368 request frames. It does not execute HeptaTorch or Torch. The original worker, comparator, case values, comparison policy, numerical words, and Owner/replay predicates remain unchanged.

The cold rebuild runs the pinned compiler and linker in 65 fresh processes. It verifies all 64 objects and the final native image against the frozen products, reconstructs the complete link request, and checks all 23,950 relocations with the original limits. It never runs the resulting HeptaTorch image or Torch. The bundled tools target Linux x86-64.

## Failure history and identity projection

The evidence retains the original **0 → 20 → 69 → 74 → 96** result history, source-generation failures, failed mathematical hypotheses, and the earlier linker rejection. They are historical outcomes and are not reclassified as passes. The three already-authorized parameter-ID snapshots retain their exact ID-to-parameter-index bindings; no other decimal error contents were normalized.

Source, client, worker, and comparator bytes are exact. Personal paths, private addresses, and private host identities in report and log projections use stable placeholders or portable member names. Nested JSON strings, Python literals, and declared hexadecimal/base64 streams are checked after decoding. Every projected evidence member records both its private original identity and its public byte identity. The complete originals and reversible private projection ledger remain in the internal handoff.

The public package verifies its projected evidence and exact source membership. It does not claim that public projections restore private original log bytes. The original H job identities, launch nonces, terminal states, exit results, and stream-length commitments remain distinguishable from the public projected stream hashes.

This namespace is frozen after publication. Later integration, additional qualifications, CI records, or historical archives use separate namespaces.
