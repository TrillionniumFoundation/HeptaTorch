# Ordinary Tensor length error contract

This isolated client increment changes only the scalar `Tensor.__len__` error text to `len() of a 0-d tensor`. It keeps the original TypeError, one shape observation, non-scalar result, and all HIA and binary bytes. The complete method is 166 → 149 bytes. The frozen client context and the canonical main context have separate complete forward/inverse records; the frozen 142475-byte client must not replace canonical main.

## Actual finite results

The same original complete64 cold image (SHA256 `5a506b0f1858a1d98b72f670c5b19fd42e171c32a07fc1aaa31ce2587bb0a60c`) ran both clients. Baseline v5 failed all three exact scalar TypeError-message checks; candidate v6 passed them. Four complete original F32 eager test bodies from fixed PyTorch commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457` passed in both clients, with 12 original assertEqual calls each: test_len_3d, test_len_empty, test_len_large_batch and test_len_different_dtypes. The builtin, bound and unbound scalar cases are explicitly derived from the complete original Tensor method contract; they are not presented as original scalar tests at that commit.

Each native run retained all 47 paired wire frames, all 17 complete Owner observations, and seven before/after comparisons of all eight live tables and 84 input descriptor words. A fresh native process replayed each complete stream and Owner census exactly. Original baseline failures, raw authority records and terminal witnesses are preserved. The fixed new uv Python3.12.16 reference and Torch2.15.0+cpu passed all eleven original provenance expressions. The actual native worker imported Torch only for its original test framework and assertions; no Tensor numerical fallback was used.

## Offline replay

```sh
python3 -I -S -B tools/current_runtime/ordinary_tensor_len_error_contract_static_r46_v1/replay_local_static.py --output /tmp/heptatorch-length-static-report
```

Use a new output directory outside the package. The standard-library runner verifies every physical member, both client contexts and full inverses, four independent verifier negatives, original test bodies/decorators, every recorded frame, Owner observation and actual terminal. Evidence bundles contain individually indexed lossless zlib/base64 members. Private paths, host/job identifiers and nonces have explicit reversible aliases; numerical JSON integers, binary frames and Owner bytes are unchanged. Private originals remain separately archived. This replay starts no process and imports no Torch.

## Qualification boundary

Only the original eager bodies were executed. The make_dynamo_test compiled passes and Dynamo setup/teardown were not executed. Full SOURCE, compiler, cold, autograd, tracing, Torch-function overrides, non-F32 domains and all17 closure are not claimed. Existing SOURCE and five-suite bindings remain frozen. This package records a finite client error-contract correction, not a replacement for full acceptance.

The first offline packaging attempt is retained in full. It incorrectly treated the JSON `stdin.bin` record as binary frame data, causing the exact runtime-input comparison to fail. This sibling projects only textual identities and leaves `.frames.bin`/`.owner.xz` bytes untouched. Length-preserving aliases retain original control-inverse offsets. The complete producer/request/runner repair and both first packaging authorities are included. No product or native test was rerun for this packaging correction.

The second packaging producer rejected overlapping identity-alias prefixes before publication completed. The final aliases encode their original byte length and are prefix-distinct; every projected file must reverse to its original exact bytes. That failed producer, its complete raw records, and full producer/request inverse are also retained. The native and reference results remain the original runs.

A third preparation rejected an identity alias that appeared literally in its own preserved repair controller. The final producer chooses only length-preserving, prefix-distinct aliases absent from the complete input-text corpus and verifies the full inverse for every member. All three rejected packaging attempts remain recorded; no product test result is substituted.
