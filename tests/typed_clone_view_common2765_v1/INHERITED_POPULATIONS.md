# Original numerical populations on typed-view2776

The actual source is `89464148309c082426a4dea33832a6e63cb8c2cb9b3bb91290fc406f7b2f4ba2`; the actual ELF is `6451b1a5da266abe0d9f5ca9ad16d08b9d0fb3922e7545151a3bb720567d49eb`. All four populations below were executed on this same ELF. Every gate reads the complete cold build before and after execution: 53 objects, 54 native compiler/link processes, all 16 outer inputs, all three outer processes, and the complete parent, view-donor, and component-ancestor source inverses.

| Original population | Actual execution | Complete checks |
| --- | --- | --- |
| normal4 | 4 sessions on each of the original2732 and new2776 ELFs; 8 native children | 56 frames per image, 64 original Owner witnesses, 75,144,960 Owner bytes compared |
| F32 probe8 | 16 sessions on each of the original2711 and new2776 ELFs; 32 native children | 240 frames per image, 320 original Owner witnesses, 322,948,608 Owner bytes compared |
| retained48 | Newly collected pinned Torch reference and 48 native lifecycles | 96 clones, 96 retains, 144 backwards, 888 frames, 672 whole Owner observations, 469,744,128 Owner bytes checked |
| inline60 | Newly collected pinned Torch reference and 60 native lifecycles | 120 clones, 120 retains, 180 backwards, 1,110 frames, 840 whole Owner observations, 587,180,160 Owner bytes checked |

The original numerical drivers are unchanged files with fixed complete SHA256 identities. The differential reader executes every original request, compares every response byte against the original and both actual ELFs, compares the complete live Owner bytes between the two ELFs, reconstructs every saved original Owner witness without loss, and retains complete rollback and child-EOF assertions. It does not sample fields or mask differences.

The retained48 and inline60 drivers retain the original complete descriptor, storage, version, hold, and graph predicates. The inline decoder retains the complete inverse back to the original Owner reader and checks all 84 descriptor words. Both actual populations reclaim every Owner. The original retained48 population remains in place alongside inline60.

## Execution

Run the wrapper with Python assertions enabled and isolated imports:

```sh
python -I -S -B tests/typed_clone_view_common2765_v1/inherited_populations.py \
  --gate normal4 --binary "$HT2776_BUILD/native/heptatorch" \
  --build-report "$HT2776_BUILD/native/build.json" \
  --source "$HT_ORIGINAL_NORMAL4_NATIVE" --parent-binary "$HT_ORIGINAL2732_ELF" \
  --output "$HT_NEW_NORMAL4_OUTPUT"

python -I -S -B tests/typed_clone_view_common2765_v1/inherited_populations.py \
  --gate f32 --binary "$HT2776_BUILD/native/heptatorch" \
  --build-report "$HT2776_BUILD/native/build.json" \
  --source "$HT_ORIGINAL_F32_PROBE8_NATIVE" --parent-binary "$HT_ORIGINAL2711_ELF" \
  --output "$HT_NEW_F32_OUTPUT"

python -I -S -B tests/typed_clone_view_common2765_v1/inherited_populations.py \
  --gate retained48 --binary "$HT2776_BUILD/native/heptatorch" \
  --build-report "$HT2776_BUILD/native/build.json" \
  --owner-source "$HT_ORIGINAL_NORMAL4_SOURCE" --python "$HT_PINNED_TORCH_PYTHON" \
  --output "$HT_NEW_RETAINED48_OUTPUT"

python -I -S -B tests/typed_clone_view_common2765_v1/inherited_populations.py \
  --gate inline60 --binary "$HT2776_BUILD/native/heptatorch" \
  --build-report "$HT2776_BUILD/native/build.json" \
  --owner-source "$HT_ORIGINAL_NORMAL4_SOURCE" --python "$HT_PINNED_TORCH_PYTHON" \
  --output "$HT_NEW_INLINE60_OUTPUT"
```

Each output path must be new. The complete admitted build and its original producing paths must remain readable. The wrapper checks every baseline file and its mode before and after execution, preserves the original child requests, full stdout and stderr, terminal status, the complete before/after build proofs, complete numerical reports, and the exact producer source files.

The fixed normal4 source is the original `native4-v1` subtree, with 140 files. The F32 source is the original `probe8-native` subtree, with 719 files. In this execution both came from the fully verified original archive of hosted run49978992679: all eight archive parts, all 31,714 entries, all 28,483 file bodies and modes, 2,558,410,957 logical bytes, and the complete gzip stream through CRC and EOF. Only the required 1,088 original files, totaling 35,181,281 bytes, were materialized. The complete extraction record is retained in each checkpoint.

## Scope and preserved evidence

The original hosted F32 reference, native, and pure records are retained in the F32 checkpoint under their original identity. The new differential run independently executes both ELFs; it does not claim a new Torch capture or new pure execution. Retained48 and inline60 each have a new actual Torch capture, with the original fixed loaded-member checks. These checks do not claim a new census of the entire installed Torch distribution.

The four actual reports are in `reports/typed_view_common2776_v1/`: `normal4-dual-elf-actual-v1.json`, `f32-probe8-dual-elf-actual-v1.json`, `retained48-actual-v1.json`, and `inline60-actual-v1.json`. The matching complete raw checkpoints were individually saved to Library and then fully hashed and checked against their Library identifiers and versions. `inherited-populations-library-v1.json` records all four exact filenames, sizes, SHA256 values, original tar identities, and Library IDs.

These results qualify the four stated finite populations on this exact2776 ELF. They do not transfer qualification from a parent image, claim that the new direct-view96 population has run, close the separate MIN40 undefined-return boundary, or claim a complete PyTorch rewrite.
