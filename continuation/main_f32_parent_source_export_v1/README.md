# Complete F32 parent source export

This package adds a source recovery and export job. It does not alter the existing F32 capsule, HIA, client, native builder, any existing workflow, or any numerical acceptance rule.

The fixed source checkout is commit `e452f2518b743c202ee12d4f073f7a7b7aef8cf6`, tree `812474713a9790fc6c65ba281f5e9c7dbc5655cb`. The producer is the complete existing `ordinary_f32_leaf_bitmap_cfg_capacity_r46_v1/rebuild.py`, using the exact `ordinary_f32_api_conv_frac_adam_r46_v1` parent capsule. The parent native identity beginning `3e37724f` is retained as source provenance. It is not executed or awarded a new qualification.

## What will run

The workflow first compiles all eleven pinned checkout Python files with actual CPython 3.12, `-I -S -B`, without importing them. The source wrapper then reads every file in both complete capsule namespaces: 144 parent files and 86 leaf files, including the original namespace manifests.

The unchanged rebuild command restores the full 99-shard source bundle, executes the original complete nine-parent forward and inverse verifier, and executes the existing bitmap/CFG whole-source proof. It is called without `--build-native`. The original restore and verifier each retain their 900-second subprocess limit. The original process supervisor owns the complete rebuild process tree under a 1,800-second total source deadline. Its PID/start-time/pidfd cleanup, full stdout/stderr, EOF, exit, and remaining-descendant checks are unchanged.

The full bundle contract remains 51,568,104 compressed bytes, 628,679,279 decoded payload bytes, 879 unique content bodies, 2,113 restored files, and 612,318,776 restored file bytes. These counts describe the frozen input. This package has not yet performed that recovery in hosted JavaScript.

The original verifier checks all nine source/client inverses: base, capacity, conv, adam, d9ff, cumulative_v2, cumulative_v3, forward, and clone. All fourteen existing builder limits remain bound to the fixed original source index. No new native, protocol, or memory test is added.

## Two separate source domains

| Selection | Source domain | Separate actual client domain | Logical entries | Complete raw bytes |
| --- | --- | --- | ---: | ---: |
| parent | original parent82, recovered by the original complete inverse | client14 | 96 | 31,675,941 |
| bitmap-cfg | existing bitmap/CFG after82 | client14 | 96 | 31,664,625 |

The 82-file source domain includes thirteen historical `client/heptatorch/*` paths. The actual client domain contains fourteen `heptatorch/*` paths. Eight bodies are equal across those domains. Five bodies differ: `__init__.py`, `_functional.py`, `_tensor.py`, `nn.py`, and `optim.py`. The actual client additionally includes `_functional_partition.py`.

The exporter preserves both domain names and every original path. It does not strip `client/`, merge the dictionaries, overwrite a historical client body, or claim that 96 means 96 nonoverlapping source files. Identical content can share a Git blob while remaining two separate manifest entries.

The default selection is `parent`, suitable for later complete function-level merges. Its unit18 is 586,992 bytes with SHA256 `2cec38bbe6004fcbec6906607233c1836eb5e61910ef90bec0126b94a715da98`; unit28 is 500,435 bytes with SHA256 `7f5fc60725b46b89fc08d3878f3118fab927b730e795c7a6b78e2f37c69be689`. These are fixed expected source identities, not a claim that the full bodies have already been exported. They must not be replaced by superficially similar units from the independent 53-unit profile.

The bitmap/CFG selection is independent of NLL savings. This package does not compose either optimization with NLL.

## Immutable publication and complete readback

After original source verification succeeds, every selected file is reread in full. Each file must be at most 16 MiB, and both logical domains together must fit within 64 MiB. Strict UTF-8 decoding and code-point boundaries preserve every original byte. Each part is at most 400,000 bytes. A conservative four-byte UTF-8 boundary calculation gives at most 157 parts for either selection.

The publisher uses the same complete blob helper bodies as the previously fixed source-originals publisher. It only sends immutable Git blob POST and GET requests to `https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/blobs`. Redirects and retries are refused. No ref operation exists. The explicit publication credential is supplied only to that workflow step, consumed from its environment, and never put in arguments, reports, or console output.

There are at most 158 POSTs and 158 GETs, including the manifest. Every response is read completely under the original 2 MiB response bound. The returned Git identity, length, base64 body, full bytes, SHA256, and UTF-8 text are checked. A same-process duplicate body can reuse an already completely read object; a failed or attempted object cannot be retried.

The manifest records the separate complete domain maps, original whole-file identities and physical facts, ordered part offsets and identities, fixed commit and source-index pins, and the current real job context. A file is reconstructed by concatenating all its ordered part bodies without separators. The reconstructed full bytes must match the original file, including the original source-index byte count and SHA256.

A separate stopped reader validates the original source process and all original output streams again, reads every saved whole API response, rebuilds every remote blob body, and rejoins every selected original file. It makes zero new HTTP requests. Physical metadata includes JSON integer timestamps; consumers must retain the original JSON bytes or use an integer-preserving parser.

## Workflow and public CLI

The workflow is `.github/workflows/hia-main-f32-source-export.yml`. Its push trigger watches only its six execution paths on `hia/continuation-20261215`. Manual dispatch accepts `parent` or `bitmap-cfg`. There is no schedule, automatic branch write, or hidden replacement of the frozen source checkout.

The job uses Ubuntu 24.04 x86, actual job key `main-f32-source-export`, and two distinct real checkouts:

- `.main-f32-source-export-current`: the current workflow commit and five runtime files.
- `.main-f32-source-export-main`: the two complete namespaces at fixed commit e452.
- Output: `$RUNNER_TEMP/heptatorch-main-f32-source-export-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT`.

Each mode has the same explicit arguments:

```text
python3.12 -I -S -B continuation/main_f32_parent_source_export_v1/export_source.py MODE
  --repository CURRENT_ROOT
  --source-checkout FROZEN_ROOT
  --output OUTPUT_ROOT
  --input-sha256 df580144578152c63b80f198a1ea1500b69473bc4bfd616cc1f04a5ce4412aab
  --selection parent
```

`MODE` is `prepare`, `publish`, `read`, or `emit`, in that order. The first three modes must succeed for the job to succeed. `emit` and artifact retention run after failure as well.

The code validates the real ten-field job context and both detached checkout HEAD files. It does not fabricate a GitHub context for a child. The original supervised rebuild runs with the original supervisor's restricted child environment.

## Time and output limits

| Stage | Explicit limit |
| --- | ---: |
| Two checkouts | 5 minutes each |
| Fixed Python preflight | 2 minutes |
| Original source restore and inverse/proof | 1,800 seconds, within a 31-minute step |
| Immutable publication | 900 seconds, within a 16-minute step |
| Independent complete stopped read | 600 seconds, within an 11-minute step |
| Bounded console emission | 3 minutes |
| Complete evidence artifact | 10 minutes |

The step bounds sum to 83 minutes inside a 90-minute job. The three execution steps each reserve one additional minute around their accepted internal limit; the unchanged supervisor also has its existing explicit cleanup waits. The seven remaining job minutes are overall overhead, not an increased source or test limit. Bounds are not measured runtime guarantees.

Console emission uses the original complete-file framing and all-index reservation under one 2 MiB limit. One exact sort-key edit gives existing manifest, result, readback, and failure files priority. Present priority roles must be emitted whole. All 33 role indices remain present. Source files themselves travel through the immutable parts, not truncated console snippets.

The artifact preserves all source-process streams, original nested process records, reports, the restoration receipt, complete API response files, manifest, and readback. It intentionally does not upload the entire decoded bundle and all nine inverse trees again. The selected full source files are preserved by the immutable part manifest.

## Review boundary

The hosted reviewer performs 414 fixed source, interface, manifest, budget, domain, whole-helper, and workflow checks. It fully reads 25 pinned bindings representing 21 unique blobs and 482,969 bytes. Independent reads may run concurrently; all returned facts and check messages are registered in the declared order. The replay entry compares the complete pretty-two-space-plus-newline finding byte for byte.

Call the immutable replay entry as:

```text
Function("return " + entry_raw)()(readWholePinnedBlob, identityUTF8)
```

No original shard body was fetched by the hosted review. Actual CPython restoration, immutable API publication, and stopped readback remain pending. Native, Torch, cold-build, upstream-equivalence, and numerical qualification remain false.
