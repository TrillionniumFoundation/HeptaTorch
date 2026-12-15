# Select backward60003: retained production and public Torch reference preparation

## Current outcome

**The new reference has not run.** The completed result is source preparation, exact retention of the existing production evidence, and a source-only review. The prepared successor preserves the manual entry and also accepts a push only to `codex/hia-native-20261210-closure` when this new reference or CI directory changes. An eventual successful capture is still distinct from a successful numerical comparison; the workflow requires both before it emits its final comparison-success status.

This work launches neither the original native executable nor any original cold, finite, pure, or public-AD process. It does not qualify the separate 2352-function source composition.

## Production identity and prior results

The fixed product is the standalone **2314-function** select_backward v2 source on its existing 2303 ancestor. Production v2a is a repair of the reader identities for this same product.

| Original object | Bytes | SHA256 | Git content identity |
| --- | ---: | --- | --- |
| Complete v2/v2a HIA source | 7,221,013 | `2c79be5f8addb18d347d1ae7a31d7692302db653f0904ce98d8869e76e471d9a` | `38a7e59f7a75c5156671cbfaf83975263ad55078` |
| Original own42 ELF | 8,818,688 | `1ddde164ac2c28ee65739310c8998741b03655017c8e98c5df2f744cbfcc397f` | `d923f481c6f7a6b90714442b8a15060964e07e86` |
| v2 original cold report | 36,851 | `1bdae8b01a97fe0ae1d81d5a013675a1433c1b258ede01a9c3411e1c9d1b1fea` | `c920f59aa6e2dd9fe8d2590e57e232742e46f7b6` |
| v2a original cold report | 37,004 | `02455323d1fbaba759877a2239ec3cf5a6eead2f0709f5101fda6352d37acee8` | `2a57d077b10d1a9a5a3350fdd03a71c8c974f548` |
| v2a original native report | 85,145 | `1cb37f869cef50aff00d84f2aa5b67200c646676f13854793f53b15b81742fa5` | `2f750ab887d08ca0e98d3900f0b2efd67785ebe2` |
| v2a original pure report | 893,641 | `9b44522483f499990c9872e0aa3c8e7558f4ecff0f7f7c6048ecc30773daad25` | `beedad9caea852255cae49de2e8bfce4e957773b` |
| v2a original public noAD report | 3,701 | `e8127375ed5ffb3cb123653e17cbd41b7a33544b93794e73f1a485ce98844aad` | `e4947a823dea593c99c64b7855d95efb436ac984` |

Both cold records retain 42 object compilations and one link. The already-existing finite and pure records retain 72 recipes, 144 lifecycles, 3,288 frames, 5,424 Owner observations, 1,152 complete snapshots, 19,584 fields, and 2,012 output files. The separate original public noAD record retains two Half/BF16 leaf cases, 16 frames, and 18 Owner observations. Its status is an intentional rejection of AD input, not automatic differentiation qualification.

The complete original population contains **2,598 files and 197,359,288 bytes**. Every included source, dependency, compiler/linker, build output, process record, native frame, Owner record/block, pure result, and public-AD record has byte length, SHA256, Git content SHA1, and mode in `native-evidence-lock.json`. Raw original files are recoverable from the 27 data carriers in `tools/ci/select_backward60003_reference_v1/production-carriers/`.

The carrier payload is a deterministic tar stream compressed as XZ: 13,924,988 bytes; SHA256 `cac46587a00aa810842c9e7c1ea9ccbbfe7ad955a20cccd6e272436eb005697a`; computed Git content identity `e66e76309e01d1b3750243ef31c4cd642a8a1194`. The archive's content SHA1 is not a claim that a separate raw-XZ Git object was uploaded. Its complete bytes are retained in the committed carriers. Each carrier and its decoded chunk has independent pins.

## The v2 to v2a change

The byte comparison covers 52 source/dependency/input paths. Exactly 47 are identical. The other five are:

- `qualification/support.py`: its profile digest changes.
- `source/artifacts42.py`: the accepted whole-source bytes, SHA256, and partition-manifest SHA256 change from the stale v1 identities to the already-produced v2 identities.
- `source/execution-sources.json` and `source/profile.json`: the corresponding reader-source digest changes; JSON key order is canonicalized.
- `qualification/source-lock.json`: the corresponding reader and manifest digests change.

A separate structural check proves those are the only semantic changes in those five files. All HIA files and the fixed recipe file are byte-identical. The old records are retained with their original statuses; neither the earlier refusal nor earlier source claims are overwritten.

## Prepared public reference

The new namespace is `tests/rankn_select_backward60003_v2_reference`. It calls `torch.ops.aten.select_backward.default` and verifies the complete operator schema. Tensor construction uses ordinary `torch.frombuffer`, `torch.empty`, `torch.as_strided`, and `detach`. Lifecycle mutations use `fill_(0)` under `no_grad`. The collector reads ordinary storage bytes and metadata; Version and view status use the same read-only accessors as the successful 60002 reference pattern. It does not rewrite output bytes, Bool values, Version, or exception observations.

The population is the exact original 12 representative geometries crossed with six dtypes: F32, Bool, I64, F64, Half, and BF16. Representative ranks are 1, 2, 3, 5, 8, 16, and 64, including negative axes/indices, gapped/transposed/zero-stride/singleton input layouts, scalar gradients, and empty outputs. This is a finite population, not all possible ranks or geometries.

Both release orders produce the original five stages: source created, copied, source mutated, output mutated, and survivor. The 1+2+2+2+1 snapshots per lifecycle retain exactly these 17 fields:

`dtype`, `shape`, `strides`, `offset`, `numel`, `width`, `storage_bytes`, `physical_hex`, `logical_hex`, `version`, `is_view`, `requires_grad`, `is_leaf`, `grad_fn`, `has_grad`, `device`, `layout`.

The pure comparator requires all **19,584 field comparisons** without exceptions or normalization. It also decodes every logical element using the Python standard library. Numeric equality has zero tolerance; NaNs are classified as NaNs for diagnostics, while payload and signed-zero bytes remain governed by the exact raw-field comparison. Therefore numeric equivalence cannot turn a byte-level discrepancy into a pass.

The reference retains 1,272 ordinary public argument observations:

| Observation family | Retained native status | Public expectation | Comparison role |
| --- | ---: | --- | --- |
| Positive/negative out-of-range axis or index; selected empty axis | 2 | `IndexError` | Shared error semantics |
| Negative output size | 7 | `RuntimeError` | Shared error semantics |
| Rank-zero output | 7 | `IndexError` | Shared error semantics |
| Gradient rank exceeds the selected target rank | 7 | `RuntimeError` | Shared error semantics |
| Rank 65 output | 7 | Original Torch return or exception retained | Outside native rank64 domain; no equivalence claim |

The first four families total **1,128 shared error comparisons**. The rank65 family adds **144 explicit observations**. Source/output snapshots are hashed before and after each public argument call; mutations on an error path are reported as differences. The 576 protocol-only original refusals remain in the retained native evidence. They are not sent to Torch or represented as public Torch argument semantics. The original late-frame, released-handle, and noAD controls likewise retain their own scope.

## Reused official environment and process evidence

Thirteen original repository dependencies are byte-identical to the successful 60002 reference capture, whose retained provenance identifies run `49572840056`, head `72224c58193bfc350f70bbee1e6922d6da620bcd`. No qualification transfers from that run.

The future worker retains the same fixed official CPU wheel, independent copied Python installation, complete 12,567 wheel-member verification before and after, original 900-second process-tree supervisor, raw stdout/stderr, PID/argv/EOF receipts, and full installed inventory predicates. The wheel contract is PyTorch `2.15.0+cpu`, commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, 209,530,490 bytes, SHA256 `0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`.

The new staging contract contains 11 local source/data files, six unchanged custody dependencies, and its lock: **18 files**. The CI contract covers 57 exact code/data/carrier files. The actual workflow and contract are additionally observed and rechecked, for 59 bound files.

## Completed verification and remaining execution

Completed in this pass:

- Original production file capture, full archive readback, and recheck that original bytes were unchanged.
- Exact source/reader-delta proof for all 52 compared paths.
- Parsing of every prepared Python source and the workflow YAML.
- Actual source-only staging of all 18 reference files into a new namespace.
- Actual restoration and readback of all 2,598 original files as data.
- Pure admission of all original result files, fixed recipe order, 17-field populations, and public refusal frames.
- Standard-library decoder checks for all six dtypes, signed-zero bytes, NaN payload bytes, and ordinary unequal values.

The source-only review status is `PASS_PREPARED_SOURCES_AND_RETAINED_BYTES_ONLY`. `official_reference` and `strict_reference_comparison` are explicitly null. No Torch import or original native/pure process occurred.

The prepared `.github/workflows/select-backward60003-reference.yml` keeps `workflow_dispatch` and adds `push` with the exact branch `codex/hia-native-20261210-closure` and only two path filters: `tests/rankn_select_backward60003_v2_reference/**` and `tools/ci/select_backward60003_reference_v1/**`. It stages a new official reference, restores original production files as data, captures the new public-operator observations, and then runs the pure comparison in the same retained environment. It does not compile or execute the restored HIA/ELF files. It retains the original-capture result even when the later strict comparison fails, and only emits its final success status if comparison plus all artifact identities succeed.

The current reference lock is SHA256 `548425844752a4a2e5d35431041da62b14e313efe4c6bbc39c02959d5ebf4c3c`; the CI source lock is `db2f7d6a9ec2d9625c6689cb2865ae15b53fe230375ec6cedb66b5835ca9155c`. The complete lock pins and source-only receipt are supplied with this review. This task has neither moved a ref nor triggered the workflow. The publishing parent can start a new official observation through the narrow push entry.

## Official design references

These references support the ordinary API design. They are not substitutes for execution of the pinned wheel:

- [PyTorch 2.15 `torch.as_strided`](https://docs.pytorch.org/docs/2.15/generated/torch.as_strided.html): bounded strided views; general overlapping in-place behavior is not a broader guarantee. This population records only the actual fixed `fill_(0)` observations.
- [PyTorch 2.15 `Tensor.copy_`](https://docs.pytorch.org/docs/2.15/generated/torch.Tensor.copy_.html): source broadcasting behavior.
- [PyTorch 2.15 `torch.frombuffer`](https://docs.pytorch.org/docs/2.15/generated/torch.frombuffer.html): ordinary buffer-backed CPU tensor construction.
- The supplied production source package retains the complete official `TensorShape.cpp` and `derivatives.yaml` snapshots with their own pins; the former contains `select_backward_symint`, and the latter records the explicit select_backward declaration. Those retained files were read as source data.

## Preserved manual predecessor and push successor

The original manual-only version remains sealed in `evidence/manual-v1/` with its complete 62-blob receipt journal and 75-entry original upload plan. Its workflow Git identity is `a5bba1a88368b296be06955971e6b0bdfe32a066`. The successor workflow is `bcdab30bed48cff39e28f4c366dcff7158f499ed`. The reference core, original-data carriers, and reference lock remain byte-identical.

`evidence/push-successor-v2.json` contains whole before/after text and both complete diffs for the workflow, CI verifier, and CI lock. It proves exact reconstruction in both directions. Besides the trigger, the verifier renames its provenance field from an observed dispatch source to an observed trigger source, and corresponding CI self-pins change. All other 56 exact CI inputs are unchanged. The successor and its YAML passed fresh source-only checks; neither check executes Torch, HIA, or an old process.

GitHub documents a default-branch or initial-registration prerequisite for the manual entry. The narrow push path initializes this new workflow on the authorized work branch while preserving later manual use. See [GitHub workflow-dispatch reference](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_dispatch) and [manual workflow guidance](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow).
