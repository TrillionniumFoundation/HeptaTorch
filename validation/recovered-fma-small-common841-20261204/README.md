# Explicit common841 FMA small-normal successor

Actual execution on the ROG host passes both separately identified checks in
both oneDNN modes:

| Check, per mode | Observed coverage | Result |
| --- | --- | --- |
| Original PR120 qualifier with explicit candidate/parent identities and bias126-to133 wire binding | 90 original cases / 1,800 words; 76 added-domain cases / 1,520 words; all 22 guard/regression records | PASS_ORIGINAL_PR120_WITH_EXPLICIT_BINDINGS |
| PR117 with the declared domain-1 successor | All original 90 FMA cases, 3,534 spatial data frames, 20 AD cases, 257 exceptional runs, eight mixed owner chains; plus 40 actual Torch words for domain-1 in batches 2 and 3 | PASS_EXPLICIT_FMA_DOMAIN_SUCCESSOR |

The unchanged frozen PR117 assertions previously failed on this same expanded
image in both modes with "missing native refusal". Those original failure
reports, full input bytes, and physical byte journals are mandatory inputs to
the successor checker. They remain unchanged in the parent evidence archive.

## Exact image and source delta

The immediate parent source is
e1277c28d0011c5f2f08de744e6a321231dfe28ec53c0a59b63f76dd63c072e1,
ELF 566f76eb8577bfd8e868bec2df3df016f6e3d2ad847283e876b4a6f0b56fd117.
The expanded source is
46c4d68b2e856d7cc643c39e59a53fe7cbac1c22d6f11c3ad9211c5ef79384cd,
ELF b3d6230b7aec9ce834f974b0902f2c758664605c8ea00b46ce3d335f56d0da06.

Both have 841 functions and 16 native units. The source projector changes one
integer immediate in conv_fma_gate_words: the lower magnitude boundary changes
from 0x33800000 (2^-24) to 0x2f800000 (2^-32). All other 840 function bodies and
the function order remain byte-identical. The original PR120 files are unchanged.

The original PR120 matrix exercises both signed lower-neighbor words
0x2f7fffff and 0xaf7fffff in both batches; both parent and candidate must still
refuse them with status10. Nonfinite, subnormal, above-eight, mode2, weight-grad,
auto-route and older numeric controls remain asserted. Physical bias133 is
executed for the historical bias126 controls on both images.

## The sole semantic successor

Original PR117 expects domain-1, F32 raw word 0x337fffff, to refuse. That word
lies inside the expanded domain. The successor checker changes only that
specific measurement call and handles exactly its batch2 and batch3 records:

1. Bind the original frozen failure report, actual source/ELF/build identities,
   recorded full input bytes and physical request/response journal.
2. Run the immediate parent on the same request and require the original status10.
3. Execute actual locked Torch and require aten::mkldnn_convolution.
4. Run the candidate through the original native measurement/ownership code.
5. Compare every output byte with actual Torch and verify unchanged eager inputs.
6. Record each original and replacement control explicitly. Compare the entire
   remaining FMA report and the entire original spatial/AD report unchanged.

The two successful domain controls contribute 40 actual output words. No control
is skipped, no expected tensor is host-generated, and the original frozen gate
is explicitly reported as FAIL. The adapter pins every original qualifier and
rehashes all source, image, build, oracle and prior-failure inputs after execution.

The reference environment is explicit: MKL_CBWR=COMPATIBLE, ATen AVX2, OMP/MKL
threads1; oneDNN mode0 is actual jit:avx512_core and mode1 actual jit:avx2.
The exact wheel and genuine new installation receipt are the same as the parent
evidence. Results do not qualify a different host configuration or later image.

## Reproduction and evidence

The entry point is
tools/current_runtime/unified_cpu/qualify_fma_small_normal.py.
Use --action expanded for the unchanged original PR120 matrix and --action
successor for the explicitly identified PR117 successor. All parent/candidate
source, executable, build-receipt and original-qualification inputs are mandatory;
the successor also requires --original-failure.

The archive has 81 files, including raw native measurement inputs/results,
full physical byte journals, actual Torch/native domain-1 words, original report
comparisons, semantic deltas, failures if any, commands and the executed sources.
It reuses the exact parent archive for the six unique native images, source
build records, original frozen failures and reference preflight; staged binary
copies are listed by identity without duplicating their bytes.

Parent evidence: validation/recovered-spatial-common841-20261204,
commit 8b74f1aeb78fcaeee688e0f86ecfbae27ae695cb,
archive SHA256 4a62055330c89859935e213e7d2301d33578708dbff69f931e08b8fc0a61efe2.

This archive: 1,031,416 bytes, SHA256
c1ea8ee10a1fdf4c9c0f0ea1a5d143a423f36e249187ea5a72ac6f0eecbece6c.
Exact assembly and all members of both archives were verified.

From the repository root:

```bash
python3 tools/current_runtime/unified_cpu/verify_evidence.py \
  --directory validation/recovered-spatial-common841-20261204
python3 tools/current_runtime/unified_cpu/verify_evidence.py \
  --directory validation/recovered-fma-small-common841-20261204 \
  --output /your/ext4/task-directory/fma-successor-evidence.tar.xz
```

These are scoped results on expanded841. They do not qualify common848 or the
complete 35-suite current-runtime matrix. The canonical/default image is unchanged.
