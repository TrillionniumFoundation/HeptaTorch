# Canonical Tensor.__index__ contract

This package records and replays a single 342-byte method insertion into the complete canonical main client at a6de05a15ab929fc293efd57030eef4a8c4454ac. Tensor.item and every existing method are byte-identical to that parent. The other 13 client files and the HIA/native image are unchanged.

The new method holds the existing session gate, reads original native metadata, requires an Int64 or Bool tensor with exactly one element, and converts the existing item result to a Python integer. All other dtypes and empty or multi-element tensors raise the exact TypeError from the pinned upstream THPVariable_index_scalar contract. Values are not routed through float; the signed 64-bit extremes and values beyond 2^53 retain their full value. Existing transport and native refusals propagate.

## Recorded actual result

The fixed Torch CPU reference observed 101 new contract-derived cases: 43 accepted and 58 rejected. The full canonical baseline failed all 101 because it lacked this protocol. The candidate passed all 101. The unchanged original TestCase.assertEqual compared both complete records, 202 comparisons in total, retaining the baseline failures. Both phases used the same actual 16,433,152-byte native image with SHA256 5a506b0f1858a1d98b72f670c5b19fd42e171c32a07fc1aaa31ce2587bb0a60c.

The baseline retained 204 complete request/response frames and the candidate 434. Each had 204 complete Owner observations, a fresh native frame replay, and 101 checks of all eight ownership tables and all 84 words of the input descriptor. Native execution and fresh replay both exited cleanly. Complete requests, responses, Owner bytes, census records, errors, stdout, stderr, runtime requests and witnesses are included in grouped evidence.

Int64 and Bool are the two integral dtypes currently exposed by this client. Scalar and nonzero-rank one-element tensors, signed 64-bit extremes, empty/multi-element rejection and operator.index, direct __index__, list indexing, range, repetition and slicing are covered. Float32, Float64, complex64 and complex128 observations establish rejection only. These records do not qualify numerical computation in those latter dtypes or high ranks.

## Offline replay

Run from a checkout containing this package and the already published ordinary_tensor_item_error_contract_static_r46_v1 sibling:

```sh
python3 -I -S -B tools/current_runtime/ordinary_tensor_index_scalar_contract_static_r46_v1/replay_local_static.py --output /tmp/index-static-new-output
```

The output must not exist and must be outside the package. An explicit --item-package directory is also accepted. DEPENDENCIES.json pins the one required file, original/common_utils.py, from the existing item package; the CLI never downloads it. This retains the complete original comparator source without duplicating the unrelated item archive.

The CLI verifies complete file membership and identities, the original transform and independent verifier, every existing method and both whole-source directions, the fixed 70 mock cases/187 checks, all 101 recorded reference and native observations, every frame and complete Owner census, exact full control/request inverses, and all original job terminals. It does not start Torch, native code, SOURCE admission, compilation or cold construction.

## Provenance and limits

The reference uses the fixed real CPython 3.12.16 and Torch 2.15.0+cpu wheel with commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e; all 11 original custody predicates passed. The source contract is from the separately identified PyTorch inventory commit 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457. These are different commit identities. The original full Dynamo test_nb_index.py is retained, including decorators and compiled branches, and was not executed.

This is an explicitly tested canonical frontend overlay on an already built image. It is not a new SOURCE-admitted client14, a rerun of the 65-process cold build, a full suite result or a closure of every API. The input SOURCE and cold records remain context with their original identities. No HIA or resource limit changed.

One preparation-only failure is preserved: an extra hardlink assertion rejected the already fixed uname executable. The next preparation restored the original complete byte-identity check, leaving all reference predicates intact. It was not a product failure. Public text replaces only private host, path and job identity strings with reversible same-length aliases. Original and published pins are distinguished; binary frames and Owner bytes, including all u64 values, are unchanged. Original bytes and the exact alias map remain in private custody.
