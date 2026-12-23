# F64 CopyBackward with an owned old graph: reproducible checkpoint

This increment implements CopyBackward for tracked float64 destinations on the exact published `f64_copy_backward_r43_v1` source basis. It preserves the previous destination graph as an owned private Tensor descriptor, binds its actual Storage and Version, retains both edges for self-copy, and propagates an actual zero contribution through the old graph.

**128 of 136 exact comparisons pass. Eight Saved-version error messages remain open.** Those eight cases raise the correct RuntimeError and preserve expected gradients and complete owner state, but expose generic HIA error text instead of the detailed PyTorch CopyBackwards message. The original full comparisons and failures are retained. This is not a complete PyTorch or Copy API qualification.

## Reproduce

Obtain the exact 60-file source basis restored by `tools/current_runtime/f64_copy_backward_r43_v1` at commit `134dc898037c27266157f136ee490f2c59606d0f`. Every source member is pinned; an arbitrary checkout is not an accepted basis.

```sh
python3 -I -S -B run.py \
  --basis /absolute/path/to/exact-parent60 \
  --output /absolute/path/to/new-output \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --inputs-sha256 36988f360dfc5bd4b0b797adc1ae002a35215e11b7d7b07c424f366471d453ed
```

Compiler: 729088 bytes, SHA-256 `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`. Linker: 450560 bytes, SHA-256 `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. Source, tools, fixtures and observers are checked by complete bytes and nine physical file fields before and after execution. The actual PyTorch 2.15.0 CPU references are frozen in the payload; replay does not require an installed PyTorch.

The command restores all 87 qualification payload members, performs the full 60-file transform and inverse, executes the original 42 compiler processes and one linker process, checks every object and final image byte-for-byte, and runs the unchanged exact control programs. It creates complete raw owner observations and fresh-process wire replays.

Successful checkpoint execution reports `PASS_PUBLIC_CHECKPOINT_128_WITH_8_SAVED_TEXT_OPEN`. The nested extra26 qualifier deliberately remains exit 1 with its eight full message differences. The outer entry accepts only those exact recorded differences and checks every original numerical, metadata, ownership, lifetime and wire predicate. It does not turn these eight cases into passes.

## Observed results

| Control family | Exact comparison | Full owner, lifetime and wire replay |
| --- | ---: | ---: |
| Original Copy22, dtype/id derived to F64, newly collected Torch | 22 / 22 | 22 / 22 |
| Original general Copy contract | 52 / 52 | 52 / 52 |
| Original F32 CopyBackward | 22 / 22 | 22 / 22 |
| Previously published F64 extension | 14 / 14 | 14 / 14 |
| Old graph, released destination, self-copy chains, distinct copies, retained grad, NaN/Inf old gradients, Saved errors | 18 / 26 | 26 / 26 |

Each Saved failure independently replays opcode 57 and requires both complete owner bytes and the exact owner base pointer to stay unchanged. A subsequent successful layout-event query can relocate unchanged owner bytes; its endpoint pointers are recorded separately. The previous overstrict public-endpoint pointer observer and its failure report remain in the payload.

Image: 15155200 bytes, SHA-256 `c97e3efb2a51657dd88f3061866560a9a1156e1c785fbbc37c18397d32a0ee81`; 3988 functions, 42 units, 32703 external calls, 65 calls of headroom. All 14 native limits remain unchanged.

## Source and inverse

Five whole functions change: `f64mmad2806_clone_valid`, `r43_copy_grad_guard_v1`, `f64dag_identity_vjp_v1`, `f64dag_local_valid_v1`, `r43_copy_ad_prepare_v1`. Four private helpers implement bounded ordering, snapshot, paired-edge handling and capture. Original history transfer and retained-cleanup blocks are fully bound in the derivation. Global `history_snapshot` and `history_capture` remain byte-identical.

One unchanged whole function, `dtype_original_weak_create`, moves from scan unit 01 to 02 to satisfy the unchanged instruction limit. Its body and ABI remain exact. Original/new unit prefixes, function orders, manifests and all source members are pinned. `source/apply.py --reverse` recovers the exact parent 60 files.

Source client13 remains unchanged. Execution uses the separately pinned prior CopyGradFn client13, including its 92701-byte `_tensor.py`. This checkpoint does not qualify the independently evolving public client14.

## Evidence and limits

`CHECKPOINT.json` binds the authoritative durable public job, final report, image and source results. The `recorded/` archive contains complete public reports, streams, requests, binding inverses and all 26 failed-frame replay records. The qualification archive contains original controllers, probes, owner/replay helpers, exact client, full Torch references, source/cold evidence and failure reports.

Original raw process owner captures and request/response streams remain at the host roots in `CHECKPOINT.json`; this checkpoint does not claim they are uploaded to Git. Running the public entry regenerates complete captures and independently replays them. Saved error text parity remains separate unfinished work; this checkpoint and its failures stay immutable.
