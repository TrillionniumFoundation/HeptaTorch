# F64 select/narrow and split/chunk groups: exact native scope

This capsule restores all 60 source files of the qualified 333c image, builds 42 HIA units with 43 real compiler/linker processes, and reproduces every object plus the complete binary. The embedded source client remains the complete 13-module ACK client. An explicitly derived 14-module API client is restored separately for the select/narrow and partition comparisons.

The native image is **15126528 bytes**, SHA-256 **333c0a1d78154a4548e43c72e74c50e094417d0faac6716c9270ba267c2ca85d**. Its source has **3985 functions / 42 units / 32322 external calls**, leaving **446** calls under the unchanged 32768 limit. All 14 resource limits remain fixed.

## Reproduce

Use unoptimized CPython with isolated, no-site, no-bytecode flags. The two tool files are explicit inputs:

- Compiler: 729088 bytes, SHA-256 b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f.
- Linker: 450560 bytes, SHA-256 63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68.
- Torch interpreter: actual Torch 2.15.0+cpu, upstream git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e.
- Parent package: the frozen tools/current_runtime/paired_f64_entry_r43_v1 entry, INPUTS SHA-256 28c5483e1d17efdebd97694fbff95f7c53d177d38f25eec6c0a971a5591a12cc. Only its source restore runs; no parent native build runs.

From a checkout containing this namespace:

~~~bash
python3 -I -S -B public/run.py \
  --compiler /absolute/path/stack-module-compiler \
  --linker /absolute/path/stack-linker-session \
  --parent /absolute/checkout/tools/current_runtime/paired_f64_entry_r43_v1 \
  --torch-python /absolute/path/to/torch-python \
  --output /absolute/new/output \
  --inputs-sha256 <SHA-256 of public/INPUTS.json>
~~~

The narrower build-only entry is public/build.py with the same compiler, linker, output, and inputs-sha256 arguments. Its --restore-only option restores all source60 without native execution. All output paths must be new. Archives have complete SHA-256/size/member/Git-blob identities; restore rejects extra or malformed members. The source inverse is executed against the restored paired source. Every original function body, owner, position, unit declaration, client module, and source member is checked.

## Executed populations and limits of the claims

| Population | Same 333c result | Public run |
| --- | --- | --- |
| Original selection observations | 234/234, 33 sessions | Reexecutes the unchanged original program and actual Torch |
| New selection/partition controls | 16/16 numeric; 16/16 full owner release; 16/16 raw/wire replay | Reexecutes native and actual Torch; also checks the frozen independent Torch result |
| Native schema/reserved-word controls | 16/16; full owner byte rollback; complete release and raw/wire replay | Reexecutes |
| Original paired layout controls | 16/16 with lifetime and wire checks | Reexecutes unchanged |
| Original paired boundary controls | 24/24 with complete owner and replay | Reexecutes unchanged |
| Previously explicit view/leaf domain extension | 32/32 with lifetime and wire checks | Reexecutes the frozen derived programs; original historical failures remain failures |
| Focused regression | 192/192 | Complete separately executed report is included and bound to the same image |
| Original numerical/protocol regression | 2130 + 14; 2134 sessions; 358756 numeric fields | Complete separately executed report is included and bound to the same image |
| Original DAG program | 55/57, 12 sessions | Reexecutes and preserves its two exact failures |
| Original live14 comparison | 45/52 | Reexecutes all 52 and preserves its seven exact failures |

The original DAG failures are the older NativeError catch for a Saved-version RuntimeError, and its older expectation that a generic as_strided constructor must refuse node 17. Both occur on the paired predecessor as well. The strict selection-specific bounded DAG controls remain in the original 234 observations. No original failed observation is relabelled as passed.

The seven remaining original52 failures are explicit:

| Case IDs | Observed difference on this image | Component for later composition |
| --- | --- | --- |
| partition-float32-split_size; partition-float32-split_sections | Gradient version 1/2 versus Torch 0 | Separate F32 partition group increment |
| grad-mode-float64 | Ordinary binary result remains tracked while grad mode is disabled | Separate ordinary F64 no-grad increment |
| sgd-float64-temporary; sgd-float64-cached; sgd-mixed-temporary; sgd-mixed-cached | Native status 7 | Separate SGD/discovery protocol increment |

This image is 45/52. Results from those other component images do not qualify a composed image.

## Native and API changes

The new path covers the existing bounded low-rank F64 domain: ranks 1 through 4, at most 256 logical elements, and the unchanged 16-node F64 DAG bound. Select/narrow use wire opcode 61134 and graph tags 60131/60132. Split/chunk create a shared 60135 group so accumulation and gradient versions match the actual Torch group behavior. tensor_split retains independent narrow semantics. Discovery 61000 retains the registered envelope and rejects unknown versions/reserved words; this standalone scope advertises bits 32 and 4096.

There are 13 whole-function changes and 16 new helpers. All 3969 predecessor owners and positions, including the prior 934 placement changes, remain unchanged. Local read helpers have the exact existing getw ABI/body. Repeated constants are reused only within the same block and type; the complete inverse restores the predecessor bytes.

The lifetime corrections are narrow:

- f64axis_seed_expand_v1 clears public word 200 only after successful retention of a newly created, never-returned internal seed view. Storage, Version and root references are unchanged.
- typedclone2711_previous_tensor_row_release retains its dtype4/rank/live/bound/private/held guards and original validators. Only logical tags 60131/60132/60135 gain the full f64permview_plain_v1 fallback. The original incoming-edge census and its exact count formula are unchanged. F32 predicates are unchanged.

The final unit04 uses all 256 signatures. A later composition with an already full F32 unit04 must free an exact signature; raising the resource limit is not part of this scope. Discovery feature bits must be ORed with other qualified components. The API client changes are limited to Tensor.select, Tensor.narrow, _functional_partition._views, and the new capability predicate; other modules are preserved.

## Evidence

The outer namespace records the qualified cold build, source inverses, comparison reports, phase controllers, failed iterations, and archive custody. Raw original logs remain available at the fixed recorded host paths when their size excludes them from Git; no host-only archive is described as publicly present. The public entry recreates its own complete raw owner captures and fresh wire replays.

Neither the repository default runtime nor its public client directory is replaced by this entry. The full PyTorch rewrite is not declared complete.
