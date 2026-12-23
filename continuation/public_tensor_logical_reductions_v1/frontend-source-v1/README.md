# Public any/all logical reductions: isolated frontend SOURCE candidate

Status: complete source candidate, pending actual CPython SOURCE and separate native admission. This package adds an implementation; it does not add a full-domain acceptance entry or transfer earlier numerical qualification.

## Implemented public entries

| Entry | Existing native opcode | Allocating output |
| --- | ---: | --- |
| Tensor.any(dim=None, keepdim=False) / heptatorch.any(input, dim=None, keepdim=False) | 118 | Bool Tensor |
| Tensor.all(dim=None, keepdim=False) / heptatorch.all(input, dim=None, keepdim=False) | 119 | Bool Tensor |

The immutable parent is the current five-predicate Runtime 45f911c140b53f7b78d4732ad49acba087101609 and canonical SOURCE fixture aff599cbb03e787980d870c2bec458e2a0e3d2e6. The candidate c656d162145bb3c7358473aae51b8e51d6f9444d makes exactly two anchored insertions. All 213 original definition regions and every byte outside those insertions are retained. Tensor.any, Tensor.all and Runtime._logical_reduce are the only three new definitions in the Runtime file.

Functional any/all live in logical_reductions.py. Two exact initializer edits import and export those real functions. Existing tensors.py keeps its ordinary Python builtin any/all resolution; no global functional definition shadows them. The existing mean, predicates, integer-axis parser, scalar-index methods, _load and _save are unchanged.

## Explicit implemented scope

Inputs use the existing CPU descriptor domain: dtype codes 0/1/2/4/5/6 (float32, Bool, int64, float64, float16, bfloat16), rank at most 4, at most 262144 elements and at most 262144 per dimension, with nonnegative element strides below 2^60. The original native descriptor and logical reducer retain their own refusal statuses and layout rules.

| Dimension argument | Wire/shape contract |
| --- | --- |
| None | UINT64_MAX axis count; reduce every real dimension. |
| Empty tuple or list | Axis count 0; reduce no dimensions and perform the original native Bool conversion. |
| Exact Python int | One signed-int64 axis. |
| Tuple/list | At most 4 axes; exact integer first item; later exact bool items convert to 0/1. |
| Scalar input | Only axes 0/-1 normalize to its effective dimension; result remains rank0. |
| keepdim | Exact Python bool; reduced real dimensions become1. |

Scalar bool and first-item bool are refused. Integer subclasses, user __index__ objects, Tensor/SymInt axes, generators, out= and dtype= are outside this declared interface. Duplicate and out-of-range axes are sent through the original native 118/119 route and preserve the original NativeError; the wrapper does not replace them with a host precheck.

The fixed reference basis is PyTorch commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e: complete native allocating schemas, the real Python argument parser, index checks, allany_meta, dimension wrapping and reduction utilities. The component binds 11 complete files and 21 complete source functions. The historical 147/192/264 reference producers call ATen .dims, so their earlier finite results do not qualify this new public parser.

The existing HIA logical_truth, logical_axis_mask, sd_axis_mask, logical_plan/logical_reduce and dispatch providers remain byte-identical. The component binds six complete current provider units and 11 complete function bodies. Floating truth clears only the IEEE sign bit before its nonzero test: signed zeros are false, while NaN, infinity and other nonzero encodings are true. Empty reductions retain the existing any=false/all=true identities. These are source correspondences, not new measured native outputs.

The wrapper executes the original locked metadata/request/adoption/cleanup path. Successful replies must have the exact Bool shape/numel, no autograd edge, a fresh Tensor/Storage/Version, Version 0 and offset 0. It compares the complete input metadata dictionary before and after. The native reducer controls result strides; the frontend does not force a contiguous layout. Failed postconditions close only the newly adopted result and preserve the primary exception, including a secondary cleanup note.

## Known Owner boundary and admission hold

This candidate retains the current c7 Owner support source. Its retained-Owner classifier covers canonical no-grad/history-zero Bool/I64 metadata queries. Floating 13/96 metadata queries can commit a replacement Owner before a later 118/119 refusal. The SOURCE fixtures cannot establish whole-public-call Owner equality, and no historical failure is reclassified.

The separate 843 Owner repair only extends F64 metadata. It does not establish refusal Owner parity for F32, F16 or BF16. A future native profile must explicitly bind the source/image relation and separately qualify every included floating metadata dtype, or keep the affected profiles held. Strict Owner equality must not be masked or relaxed.

_load and _save retain their parent identities. This intermediate file is therefore not an activated native installation. A later explicit canonical/profile successor is required before regular Runtime construction may admit it. No new Owner or self-seed candidate is silently composed.

## Executable SOURCE gate

The workflow hia-public-logical-reductions-source.yml uses isolated Linux CPython 3.12 with -I -S -B. It whole-reads 102 declared sources (9,464,381 bytes), compiles 53 complete Python files, preserves the original 66-entry input prefix, and adds 36 exact dependencies. Its 104 exact push paths and 104 exact rooted sparse paths include the input and workflow. There are no embedded Python or inline -c programs.

| Planned actual SOURCE population | Count |
| --- | ---: |
| Original isfinite and five-predicate exact-method controls | 150 |
| New any exact-method controls | 86 |
| New all exact-method controls | 86 |
| Complete package imports, original 26 / candidate 27 files | 2 |
| Original real-file change/symlink controls | 2 |
| Original bounded-emitter real-file controls | 2 |

The new method controls execute the actual candidate AST and original Payload/packet source against clearly declared recording fixtures. They cover full frames, parser and geometry boundaries, original native-error passthrough, response and result rejection, source metadata changes, and cleanup failures. They create no Runtime, Tensor or Owner and perform no HIA/native/Torch execution. A SOURCE PASS is not a numerical oracle.

Each method control is retained in a fixed ordered population. The complete package imports verify actual exports and optimizer bridge ownership, copied-file identities and namespace cleanup. The complete original 150 controls are executed through their unchanged source helpers.

Manual SOURCE invocation, from the repository working directory:

    /usr/bin/python3.12 -I -S -B continuation/public_tensor_logical_reductions_v1/frontend-source-v1/source_controls.py \
      --repository "$PWD" \
      --input "$PWD/continuation/public_tensor_logical_reductions_v1/frontend-source-v1/source-input.json" \
      --input-sha256 1fd05a646a7db344de2814c97b0d2ebab910cd763e9ca11a50f88ac79e4d386b \
      --output /a/fresh/source-output-directory

The SOURCE deadline remains 600 seconds, with 30 seconds termination grace; the job is bounded to 20 minutes. The original 1 MiB input read limit and 2 MiB console limit are unchanged. Only the newly derived complete SOURCE report has an explicit 16 MiB write/readback bound. The original bounded emitter emits complete selected files or an explicit index; the full raw output tree is always retained as a hidden-inclusive artifact after the process has stopped.

## Reviewable derivation and publication

frontend-component.json retains both complete Runtime/initializer endpoints and 2/2 whole forward/inverse routes. derivation-source-program.json contains the complete 7-edit SOURCE route and 17 unchanged utility bodies; derivation-emitter.json contains 4 edits; derivation-workflow.json contains 7 edits and the exact checkout/trigger lists. Final hosted source reconstruction independently replayed all five routes and read every fixed source in full.

source-construction-closure.json binds the 102 actual SOURCE inputs and 18 initial payloads against immutable commit 7945b22caa3b42db936026bb04536bae6e23f0b5 / tree e83c876bd17709396d76887ce07ff35d39009018: 87 existing paths and 18 planned new blob paths. It records source-only identity and literal checks, not CPython execution.

All payload paths are new, with explicit before:null. Root owns publication and actual CI. compatibility/full-acceptance.json, tools/acceptance_contracts.py, the canonical registry and VERIFIERS remain unchanged. The 2590-native/688-derivative/17-subsystem full-target ledger remains a separate held acceptance contract.

The core semantic peer 27dcd5d8d1cd5ec03640956f6c17b04246db8352 covers 36 whole inputs and 11 current HIA bodies. It explicitly retains the floating refusal-Owner limitation. The final SOURCE interface peer, when supplied, remains a separate review record; no execution is inferred from either peer.
