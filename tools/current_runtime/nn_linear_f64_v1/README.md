# Bounded native F64 Linear and complete recorded verification

This namespace supplies the exact final native F64 Linear implementation, its recorded cold-build products, the complete fixed numerical observations, and a portable source/product/wire verification entry. Python encodes native commands and manages registered parameters; it does not compute Linear values or gradients.

The frozen final runtime is `ecb3da6b225ec5d9eeb34ba1b76ff1d712d32c2800eb2b8f847771a21ec9f9db` (12,343,163 bytes). The recorded native image is `d0fe68627e6f68a949f67615a6156b7953ab2ca4499d5e71624b5f2a348bb5ee` (14,274,560 bytes). They are new execution identities, independent of the older images retained below.

## Reproduce the complete recorded verification

```sh
python3 -I -S -B run.py --output /absolute/new/verification-directory
```

The output directory must not already exist. The entry uses only Python's standard library. It restores all selected original bytes and modes, verifies every public input, rebuilds all 31 source units through the unchanged original materializer and source gate, checks every recorded cold-build product and the complete linker request, reruns the original stack inspector on all 31 objects, and replays every selected request/response/JSONL record through the frozen encoders, parsers, assertions and comparers. The stack-path bound and all 14 native limits remain unchanged.

This default entry executes no compiler, native image, or Torch process. Its subprocesses are source checkers and recorded-data readers. The recorded native and reference executions, their complete streams, and their physical input ledgers remain in the capsules. A data replay is not represented as a new numerical execution or a new reference capture.

## Implementation and precise scope

The source reader restores the exact `88b452663375c0975022e7e7f630ea49cf744b68500fdaab1a0110a09a9d5eda` basis by removing 23 complete added functions and reversing 18 whole-function replacements. The remaining 3,787 old functions are byte-identical. It checks each complete unit inverse, the original manifest, explicit whole-function moves, imports/exports, and the resulting module DAG. The final candidate has 3,828 projected functions and 32,598 external calls, below the unchanged 32,768 limit.

Native changes provide the F64 Linear route, F64 uniform initialization with the original RNG state mechanism, the bounded matmul contribution path, and the exact gradient producer/layout/ownership handling exercised by the fixed observations. Default initialization uses native uniform draws; `reset_parameters()` preserves parameter objects. No observation-layer version rewrites are used. The native internal bias-add node and its actual reduction/view producers retain the relevant Storage and Version relationships. Permission to merge a private gradient in place is separate from permission to bind a first leaf gradient under its layout contract.

The accepted domain is bounded by the actual native admission guards and frozen plans. It includes tested F64 rank-1 through rank-4 Linear inputs, the admitted empty and strided cases, gradients, repeated backward, shared outputs, and the admitted output-to-DAG compositions. It does not establish arbitrary matmul parents, arbitrary owner geometry, arbitrary graph depth, or every dtype and PyTorch overload. The explicit terminal-parent and source/ownership prerequisites remain part of the implementation's domain.

Only three frontend ASTs are the proposed live activation increment: `_linear_uniform`, `_linear_parameter`, and `Linear` in `nn.py`. `production/before/nn.py` and `production/after/nn.py` preserve the full exact inverse. The complete historically tested 11-module client is retained in the capsule. The parent integration must compose those three ASTs onto the current main client, preserving later Module, Sequential, shape, fill, and unrelated changes. This namespace does not mutate the main client or choose a default native image.

## Numerical records and retained failures

The unique fixed F64 Torch reference has 46 cases. It is retained whole with its original producer, fixed input plan, interpreter/module/extension observations, lock record, terminal, and SDK. The final image passed all 46. The new post-reset F32 execution passed the unchanged 42 F32 cases and its two separately recorded F64 diagnostics. Their full raw traces are replayed.

The earlier complete F64 populations are retained and must reproduce their real failures: baseline 0/46, candidate v2 19/46, candidate v3 21/46, and candidate v5 44/46. Their strict comparers are expected to exit 1. Their observations and expectations are unchanged. The public driver checks that every resulting comparison equals the recorded result, apart from physical input-location ledgers. Final v6 must reproduce 46/46 and exit 0.

The same final source and image also have independent, complete recorded DAG64 and reduction65 regressions, plus component40, component50, complex-fill44 and complex-fill21. The original component outer155 terminal remains UNKNOWN after an executor interruption. Its 134 fully collected successes, the original interrupted fill21 prefix, and the later complete 21-session capture are kept separately. The combined portable reader verifies all 155 successful sessions without rewriting the interrupted terminal.

The original older RNG18 fixture/capture capsule was not recovered after an executor reset. That custody gap remains explicit. The included newly frozen successor18 is a distinct forward-declared population with its own sole reference and native capture; it is not recovery or repetition of the missing older fixture. All 18 cases, 1,358 wire frames and 90 complete generator-state observations pass the unchanged exact-word comparison. Its full numerical/reference records are public. The producer's private operator SDKs are retained separately; the public capsule includes an explicitly labeled operator projection, original SDK pins and complete stdout/stderr, rather than claiming that projection is the original SDK.

| Final-image population | Successful sessions | Complete wire frames |
| --- | ---: | ---: |
| Fixed F64 Linear | 46 | 3,479 |
| Fixed F32 Linear and two separate diagnostics | 44 | 3,125 |
| DAG64 and reduction65 | 129 | 13,393 |
| Component and fill populations, across the two preserved epochs | 155 | 10,451 |
| New RNG successor18 | 18 | 1,358 |
| Total on the frozen final image | 392 | 31,806 |

Including the four earlier failed F64 populations, the complete public entry replays 576 recorded sessions and 38,856 frames. These additional historical sessions are failure-preservation evidence, not final-image successes.

## Custody and recovery boundaries

The outer capsule is a content-addressed collection of an explicit finite file selection. Its index pins every compressed part, the complete archive, every original byte sequence, mode, and recorded physical identity. Recovery produces fresh physical identities while preserving the recorded ones as historical evidence. Nested capsules are restored and validated by their pinned complete readers, including the earlier v5 checkpoint and the component155 capsule.

The final v6 source, all cold products, and original 46-case capture were restored byte-exactly after a root-filesystem reset. The pre-reset F32 capture and its two offline replay outputs were not recovered; a new F32 capture and new offline replays were explicitly performed and checkpointed. Earlier v4 source recovery is not claimed to recover a lost cold/capture terminal. Failed source/cold/controller records selected for this packet remain unchanged; this packet does not claim to include every historical failed-build object from unrelated earlier publications.

Source33, original35, strict distribution qualification, default promotion, and a complete PyTorch rewrite remain unqualified. The included upstream excerpts are pinned project inputs; the original PyTorch license accompanies them. Hashes here establish artifact integrity, not an additional numerical or global semantic qualification.
