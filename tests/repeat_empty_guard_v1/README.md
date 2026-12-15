# Repeat/tile empty-factor boundary432

This separate population crosses six native dtypes, shapes `[0]`, `[2,0,3]`, `[0,1]`, repeat and tile, and 12 explicit factors on the empty axis:

```text
-2^63, -2^63+1, -2^62-2, -2^62-1,
-2^62, -2^62+1, -17, -2, -1, 0, 1, 2^63-1
```

The recipe SHA-256 is `eb7819c975afdc1828bc34fad38491a7522a9d157f639131c1bbdc71fbeede30`. Inputs contain no expected outcomes. Dtype IDs use the original mapping: 0=float32, 1=bool, 2=int64, 4=float64, 5=float16, 6=bfloat16.

## Fresh actual reference

Use the fixed CPU Torch installation selected by `compatibility/pytorch-oracle-lock.json`:

```sh
/path/to/pinned/python -I -B tests/repeat_empty_guard_v1/reference.py \
  --output /path/to/new-boundary-reference
```

The coordinator checks actual Torch version `2.15.0+cpu`, source commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, CPU-only build and AVX2 dispatch. It calls the byte-pinned original repeat `reference.actual` for each input. Observations include complete source/output images, Storage independence, source Version mutation, and output survival after source release. Whole-wheel custody is a separate gate.

## Native comparison

Supply the cold-built ELF, source and complete build inputs:

```sh
python3 -I -S -B tests/repeat_empty_guard_v1/native.py \
  --binary /path/to/native/heptatorch \
  --build-report /path/to/native/build.json \
  --reference /path/to/new-boundary-reference \
  --expected-source-sha e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d \
  --expected-native-sha 7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18 \
  --output /path/to/new-native-boundary
```

The adapter calls the unchanged original `native.execute`. Its full tensor image, Storage/Version identity, input preservation, mutation, release/survival, live-object census, and complete Owner pointer/length/byte rollback checks remain intact. Existing lossless Owner CAS stores evidence. Producer, reference, source, ELF and build-input identities are checked before and after execution.

The included `recorded_reference` is the actual Torch capture used for the committed local result. Replaying it does not execute Torch again. Use the fresh-reference command to repeat the actual Torch phase. `local-validation.json` binds both completed phases and their hashes.

The observed result is 432/432 PASS: 288 successful copied outputs and 144 exact refusals. The original 2,004-case population and original predicates were not modified. This boundary gate does not establish the entire PyTorch contract.
