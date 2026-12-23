# Native detach for high-rank owning roots with live views

This HIA increment fixes `root.detach()` for validated F32/F64 owning roots of rank 5 through 64 when live views make the older narrow family classifier reject the root. It changes the complete `rankndetach3227_candidate` body and moves that function from compilation unit `scan3920v1_02` to `scan3920v1_03`. All other 3,982 function bodies remain byte-identical to the published V6 basis.

## Admission and products

The original family is checked first. Its fallback requires an owning root, Boolean `requires_grad`, zero operation kind and both parent fields, an F32/F64 dtype, and the complete existing `rankn_descriptor_valid` check. The detach allocator, original validators and owner accounting remain unchanged.

| Product | Bytes | SHA256 |
| --- | ---: | --- |
| HIA runtime | 13,238,557 | `2624f405eda8b32ee557127896c6fe2e51bdcc1ceae16ade76a804c503d01016` |
| Manifest | 8,176 | `0d6560cf560125710ec516cd3cd7b115a8d2066a551df12d816ef98e92cc9699` |
| Native image | 15,155,200 | `0dc64d79fa11efdb3c2965d4dae11bb818545016768e425c9f860cb32e48c978` |

The complete 47-file forward and inverse transforms pass. The unchanged compiler and linker produced all 43 objects and the final image in 44 fresh processes. Independent verification read all 137 product-tree files, exact source/object streams, linker input and complete physical identities. External call sites increase from 32,465 to 32,474, within the original 32,768 limit.

## Actual regression results

| Population | Result on this exact image |
| --- | --- |
| Original Version12 | 12/12 observations, 12 lifetime checks and 12 captured-wire replays; previously 4/12 on V6 |
| Original public regression with the joint fourteen-module client | All 10 phases pass; original requests fully invert and no original test, observer or expected bytes change |
| Subsequent original Node20 | 16/20 observations, 20 lifetime checks and 20 captured-wire replays; four rebase failures remain |

Version12 uses its original version-property client, index `9e46a0882e3116f234b7722f3419b301813ef3a556f214591c152a9c9ec479ff`. Public10 uses the joint complex/version client, index `97405fd028e4181a38315144e08fde7e649e43198bdb8f3e4a8569d1daf4287c`. The original Version12 driver is recovered exactly by reversing only the image path, image hash and unique output path substitutions. Public10 includes its original Python unit-test phases as well as native phases; those are not all independent native numerical cases.

The four original Node20 rebase cases retain the original query-error-population assertion failure. Their fixtures and Torch expectations remain unchanged. This increment does not close tracked high-rank F64 clone, transfer separate Mul-composition results, or promote a default runtime.

## Reproduction and evidence

Use `generate.py` with the exact V6 source tree and fresh absolute `--output` and `--package-output` directories, or the published static `apply.py --basis /absolute/V6/source-tree --output /absolute/fresh-source-tree`. `apply.py --reverse` recovers all 47 original files. `INPUTS.json`, the two manifests and `CONTRACT.json` bind the complete source transformation.

`artifacts/current_runtime/rankn_live_root_detach_r43_v2/complete` contains the full selected source, fresh cold products, original Version12 4/12 and new 12/12 runs, public10 streams, and the original static-cycle and source-root-binding failures: 3,083 files and 737 directories totaling 163,061,331 source bytes. The 3,770,416-byte archive has been fully read back and restored into a fresh directory; every selected file byte and mode was checked. The archive manifest declares the prior V6 native products retained separately. Run its `RESTORE.py` with absolute `--archive` and fresh `--output` paths.

The later Node20 report and terminal are under `qualification`; their subsequent raw streams remain on the producer host and are outside the already frozen core archive. `ROOT_REVIEW.json` records the reviewed source obligations, independently reread process terminals and qualification boundaries.
