# Private length-two zero-stride boundary reference

This independent reference scope records Half and BFloat16 raw-bit behavior for one varying zero-stride view axis of extent two. It does not change the original 24 typed-view reference cases, their observations, any frozen native gate, or HIA source. It makes no native opcode 215 qualification claim.

## Fixed population

For each dtype, the corpus contains all 1,024 ordered pairs of 32 finite/special boundary words, all 144 ordered pairs of 12 signed quiet/signaling NaN words, and 192 NaN/anchor ordered pairs. The 32-word pool includes signed zero, infinity, one and its neighbors, minimum/maximum subnormal, normal boundaries, maximum finite, half-ULP rounding ties and overflow-tie neighbors. The NaN anchors are signed zero, infinity, one and minimum subnormal.

The 1,360 pairs per dtype run on 11 layouts: rank-five zero axes 3 or 4, reduction group counts 1, 8, 16 and 17, contiguous/step-two/expanded seeds, and one nonzero view offset. This is 2,720 distinct typed pairs and 29,920 actual VJP observations. It is a finite boundary corpus, not exhaustive coverage of all raw-word pairs.

Each contiguous leaf base has 2*groups+offset elements, so the view's 2*groups logical elements satisfy the opcode's base-size limit. Only groups base addresses are touched. The complete gradient, including every untouched positive-zero slot, is recorded. Seeds have no AD state and independent base storage. The complete input storage, metadata and version state is compared before and after every observation.

## Observed alternatives

Each row records the actual as_strided VJP; typed sum with both keepdim forms; direct dtype=Float32 sum; explicit widening followed by Float32 sum; a+b; (+0+a)+b; ((+0+a)+b)+0; and both reversed sequential forms. Every Float32 intermediate and final 16-bit cast is recorded as little-endian bytes. The fixed input words are created from raw buffers, so conversion to a Python float does not discard NaN payloads or zero signs.

No assumed addition formula is used to accept an observation. The complete record reader reports every mismatch, NaN selection histogram, negative-zero result and layout-dependent gradient difference. An input-priority inference is limited by canonicalizing output conversions: equal final NaN words do not establish which source NaN was selected.

## Complete private custody

Run collection using the already provisioned exact private Python/Torch installation:

```sh
/usr/bin/python3.12 -I -S -B tests/zero_stride_length2_reference_v1/collect.py \
  --repository /absolute/path/to/frozen941/repo \
  --prefix /absolute/path/to/private-reference \
  --wheel /absolute/path/to/private-reference/pytorch-reference-wheel.whl \
  --copied-manifest /absolute/path/to/private-copy-manifest.json \
  --output /absolute/new/collection
/usr/bin/python3.12 -I -S -B tests/zero_stride_length2_reference_v1/read_record.py \
  --collection /absolute/new/collection --output /absolute/new/analysis.json
```

The collector retains the original complete custody verifier and process supervisor by whole-file SHA256, takes the existing private prefix's exclusive strict-oracle.lock, and executes installation-before, confined interpreter probe, actual reference, and installation-after. All 12,567 fixed wheel members, 751,277,549 member bytes, installed files/modes and original custody predicates are verified. Both full installation reports must match exactly. All actual stdout/stderr and process receipts are retained.

Every producer is copied into the record with exact bytes and mode. The original and staged complete producer inventory, verifier, supervisor and copy manifest must remain unchanged. The reference process keeps every sys.path entry inside the private prefix. No global Torch, old PASS receipt, historical reference substitution or flush-denormal mode change is used.

The read_record.py reader rechecks exact process arguments and all stream bytes, consumes every raw observation, verifies the complete fixed pair/layout population and every original input storage word, and rederives the numerical comparison summaries without importing Torch or spawning a native child. The actual collection report and full archive must be published before treating any numerical conclusion as established.
