# Recovered common841 spatial qualification

This evidence was executed on the ROG host against the newly built native images.
It does not transfer a historical report to the recovered source and does not
qualify the later common848 image or the complete 35-suite matrix.

## Actual images

| Image | Source SHA256 | ELF SHA256 | Functions / units |
| --- | --- | --- | --- |
| Common841 | e1277c28d0011c5f2f08de744e6a321231dfe28ec53c0a59b63f76dd63c072e1 | 566f76eb8577bfd8e868bec2df3df016f6e3d2ad847283e876b4a6f0b56fd117 | 841 / 16 |
| Common841 with the PR120 lower-bound change | 46c4d68b2e856d7cc643c39e59a53fe7cbac1c22d6f11c3ad9211c5ef79384cd | b3d6230b7aec9ce834f974b0902f2c758664605c8ea00b46ce3d335f56d0da06 | 841 / 16 |

Both have actual native build receipts. The expanded image changes only the
FMA gate lower bound from 0x33800000 to 0x2f800000. All other functions remain
byte-identical. Native compilation alone is not numerical qualification.

## Executed results

- The frozen PR117 numerical, ownership, automatic-differentiation and control
  assertions pass on common841 in both explicit oneDNN modes. Each run covers
  90 FMA cases / 1,800 exact words, the original 3,534 spatial data frames,
  20 AD cases, 257 exceptional runs and eight mixed owner pipelines.
- On the expanded image, the same unchanged frozen assertions fail in both
  modes with `missing native refusal`. The retained first failure is the
  original domain-1 input (first F32 word 0x337fffff), batch 2, opcode 128,
  expected status 10. These failures are evidence of the deliberate domain
  change; they are not relabeled as a pass.
- A separate ABI probe actually executes signbit126, direct bias-first133,
  legacy126-to133 mapping, and unknown134/135. Signbit on +0, -0, +Inf, -Inf
  yields Bool bytes 00010001. Unmapped legacy bias126 produces status7.
  Mapped/direct133 results match actual Torch, input release preserves output,
  fresh ownership and audit53 are checked.
- Four historical parents were independently rebuilt on this host, matching
  their exact original source and ELF hashes. The original combined797 FMA
  and spatial/AD reference preflights pass here. Those preflights confer no
  qualification on common841.
- The ROG default-MKL spatial preflight also passes. This is a separate host
  observation; it does not erase the old CaaS default-MKL failure.

The common841 runs explicitly use MKL_CBWR=COMPATIBLE, ATEN_CPU_CAPABILITY=avx2,
OMP_NUM_THREADS=1 and MKL_NUM_THREADS=1. Mode0 has no oneDNN ISA cap and actually
observes jit:avx512_core; mode1 explicitly caps AVX2 and observes jit:avx2.
Both observe the pinned oneDNN 3.13.3 build. The exact wheel hash remains
0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3.
The new genuine installation receipt is
a8a6215714ba096ac1080e2eb1986a854ab801921f29da1cd2873bae20490c05.

## Explicit adapter boundary

`replay_spatial_bound.py` requires actual source/ELF hashes and an actual
native build receipt. It pins the original verifier, receipts, wire modules,
and all exact parent executables. Original qualifier files are not edited.
The default adapter changes only:

1. Candidate source/ELF identities.
2. The explicitly recorded installation-receipt hash in the complete report
   comparison; exact installed Torch component custody remains required.
3. The legacy spatial bias opcode126 to physical133 in request opcode slots,
   followed by the inverse response-opcode normalization.

Every physical request and response is retained. The map never changes scalar
arguments or payload words equal to126. Signbit tests use no mapping. Candidate
and historical parent binaries are distinguished by their actual SHA256.
All other response bytes and all original numerical/owner assertions remain.
The successful replay checks four mapped parent-process commands and twenty
mapped spatial-child commands. The adapter refuses optimized Python execution
and rehashes all bound inputs after execution.

The optional semantic-successor hook exists for a later, separately identified
qualification. It was not used for any result in this archive.

## Evidence

`archive.json` binds the complete xz archive and every transport part.
`members.json` lists every original path, size and SHA256. The archive
contains 251 files: complete reports, actual failure logs, physical byte
journals, source/build receipts, six unique native executables and their
sources, exact-parent/reference records, and the executed adapter sources.
Only repeated staged executable copies are omitted; their identities and
original paths are recorded and their unique executable is included.

The 1,694,924-byte archive SHA256 is
4a62055330c89859935e213e7d2301d33578708dbff69f931e08b8fc0a61efe2.
It is below 4 MiB and therefore has one transport part. Exact reconstruction
and all 251 member hashes were actually checked after assembly.

From the repository root:

```bash
python3 tools/current_runtime/unified_cpu/verify_evidence.py \
  --directory validation/recovered-spatial-common841-20261204 \
  --output /your/ext4/task-directory/spatial-evidence.tar.xz
```

The output must not already exist. Verification does not extract files.
The full native and oracle replay entry point is:

```bash
python3 tools/current_runtime/unified_cpu/replay_spatial_bound.py --help
```

Use the pinned Torch interpreter and select the oneDNN environment before it
starts. Supply exact parent binaries reconstructed by
`rebuild_spatial_inputs.py` and the bound candidate source/build receipt.
Set TMPDIR to an ext4 directory with adequate quota. Fresh execution is required
for a different common image.
