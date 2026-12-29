# Native tracked complex64/128 to integer conversion

This increment repairs the 12 original low-rank tracked complex64/complex128 to integer cases: 2466, 2469, 2472, 2475, 2478, 2481, 2484, 2487, 2490, 2493, 2496 and 2499. Both original clients now match the frozen PyTorch reference in all 30 selected cases, including six complex32 integer cases, six high-rank complex32 regressions and six existing ordinary cast cases. Each client ran its full native Owner inspection and request replay. Exact results, byte-level stream pins and child exit records are in ACTUAL_RESULTS.json.

## Implementation

The change edits exactly three HIA functions, with their complete original and replacement bodies in PATCHES.json:

- cast_public_to_copy_r48_v1 admits tracked complex64/128 integer casts at rank <= 4 and copy mode <= 1 through the existing graph validator. Integer outputs allocate with requires_grad=0. The prior complex32 half_copy_tensor route is preserved.
- normalization_cast_copy_into_r46_v1 permits the integer destination only for complex64/128 sources and neg=0, while retaining existing length, geometry and type checks.
- normalization_cast_complex_lanes_r47_v1 reads both components with the existing typed scalar reader. Boolean conversion converts both components and combines their truth values; other integer conversion uses the existing native scalar conversion.

No new imports, exports, ABI, physical units or client changes are introduced. The former complex_element_address_v1 no-gradient restriction remains unchanged; this route uses the already tracked-capable normalization cast component reader.

## Reproduction

INTEGRATE.py reads every file in the immutable 82-source / 14-matching-client / 14-canonical-client parent assembly, checks complete before-function pins, writes a new assembly, proves the whole physical-owner inverse and runs the original 64-unit, 14-limit, full SSA, declaration and CFG checks. It rejects a changed parent or function body.

```sh
python -B tools/current_runtime/complex_wide_integer_cast_r47_v1/INTEGRATE.py \
  --source-index /path/to/parent/STATIC_SOURCE_INDEX.json \
  --guards /path/to/original/guards \
  --output /path/to/new/source
python -B tools/current_runtime/complex_wide_integer_cast_r47_v1/VERIFY_ADMISSION.py \
  --output /path/to/ADMISSION_REVIEW.json
```

The default parent index SHA-256 is 028d4596ad5ff06bad1ca1aaeee69ac0f4f1ca0c469f560039cfae1848d8d3d1 (the prior complex32 integer and high-rank composition). A deliberately composed parent requires the explicit --source-index-sha256 option and must still match all three original function bodies. VERIFY_ADMISSION.py executes the exact extracted new pure HIA predicates using the repository's pinned SOURCE_MODEL.py, over 64,000 public combinations and 1,600 copy-guard combinations, including u64 boundary inputs and eleven deliberately broken predicates. Allocation, data conversion and ownership are validated separately by the original native cases.

## Executed evidence

- Complete110 readback; original64 units and14 resource limits; all aggregate/physical SSA, declaration and CFG checks pass. Highest SSA slot is2046 under the original2047 ceiling.
- Fresh native build:65 compiler/linker children,24.930104s. Binary is16,769,024bytes, leaving8,192bytes below the original16MiB limit.
- Source index SHA-256:666e1227154444a3c0895daee52dfc838afaca19edb6b2dc692f69846c16ca6a.
- Aggregate HIA source SHA-256:c29bc46fb1c33e66ee6ca6ceed834724d509d88ff41f98d2229fdadd14d6d884.
- Native SHA-256:3a5c3e148b72509280121fb2b2fad7ef4f241876c20a91e7da315aea5a8976a2.
- Original canonical client:30/30,17.194732s; original matching client:30/30,17.590159s.
- Public pure predicate:64,000 combinations,180 admitted,eight mutant counterexamples. Copy pure predicate:1,600 combinations,12 admitted,three mutant counterexamples.

records/EVIDENCE_LOCATION.json pins the full8,354,284-byte compressed evidence archive and its22 members. Full transport and Owner files are retained at the immutable paths in the executed result. The earlier all-complex half-copy attempt and its status9 failures remain in complex_integer_cast_r47_v1.

This is an incremental native conversion result. Complete SOURCE admission and the full3043 population remain separate gates. The portable default is unchanged by this package; subsequent combined endpoints require fresh qualification.
