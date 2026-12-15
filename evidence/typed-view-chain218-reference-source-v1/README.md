# Wire 218 independent official reference observations

This workflow captures 30 fixed Half/BF16 inputs: 26 inputs within the intended finite HIA domain and 4 separate upstream observations for excluded parent layouts. No HIA compiler, linker, candidate executable, native qualifier or gradient model is run. The published 2073 source remains unchanged.

The first 24 rows are exactly the previous 24 inputs, in their original order. Rows 25–30 are six direct-leaf merge cases: two distinct view operands feed Add, with canonical, zero-singleton and positive-singleton leaf strides for each dtype. These isolate the first/recreated grad Version and layout at a leaf convergence. Existing rows retain shared nonleaf convergence, identical operands, both ancestor operand orders, unequal branch depths, offsets/holes, depth 8/rank 64, signed zero/subnormal seed words, and empty final views. Depth 9 and late-overflow rollback remain future native controls; they are not presented as reference results.

## Real observations

The original full 17-field snapshot, tensor constructor, image and alias-relation helpers are unchanged. Every case attempts the frozen lifetime using real Tensor.backward(seed) without retain_graph/create_graph arguments. Sources never prescribe grad Version, layout, numerical values or domain-observation success. Per-case exceptions retain their original type/message/traceback and partial snapshots. The worker writes all 30 lines and reports actual counts. The independent reader validates complete lines, all snapshot fields and physical/logical projections, alias identities and the original process/custody records. It does not substitute expected gradients. The summary prints actual gradient Versions, strides and bytes; any error in a supported input makes that summary fail after preserving its complete report. The four excluded-domain observations are not required to raise in Torch.

## Runtime and custody

The workflow derives from the already published 217 reference-only workflow. It retains fixed checkout/upload action identities, official Torch 2.15.0+cpu and fixed NumPy/support installation, complete private interpreter preparation, the strict original lock and complete 12567-member installation checks before and after. Four original processes use the unchanged 900-second supervisor: installation-before, private-interpreter, fixed30-view-chain218 and installation-after. Full sources, environment/provenance, all original process streams/receipts and failure outputs are archived. Artifact upload retains the original one upload retry and finalized artifact ID/digest requirement.

The 20 exact push paths are the workflow itself, eight new execution sources and eleven existing preparation/custody dependencies on the actual closure branch. No broad product trigger is introduced.

## Identity stages and limits

Input JSON -> observer pin -> worker/collector coupling -> independent reader source pins -> workflow pins. Runtime source inventories record all five producer files without embedding their own complete hashes. Review/manifest/checker evidence stays outside the five-member producer directory. This direction has no source-hash cycle.

All nine execution blobs were actually created and fully fetched. The whole workflow has 21 positional forward/inverse edits; the V8 checker reconstructs the full input JSON and verifies the unchanged helpers and original 24/26 rows. Earlier generic text-inverse checks matched identical destination strings in unrelated contexts; their failures are retained and the final checker uses exact original occurrence offsets. No product source was changed to hide a failure.

Python AST, YAML execution, official Torch observations and new native results are still UNBOUND. The workflow runs its seven-module AST check before installation. Only ROOT publishes or triggers the workflow. The separate 24-input native draft is not the 30-input native qualifier and cannot borrow these future observations.
