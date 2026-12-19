# Complete common3700 MSE observations and original strict comparison

The original H native job `1a28c17f7fd-774e-6f78` produced all 192 cases, 288 cycles, 1,680 snapshots and 6,624 protocol frames. Seven binary parts preserve the single complete gzip archive from archive-only job `1a28c22fe28-774e-7014`: 1,504 original regular files, 10,627,231 original bytes, and their actual modes. No native or reference execution was repeated to create this archive.

The independently launched strict job `1a28c417845-774e-7161` completed with exit 0. Its full original report and preparation/source inverses are in `../actual-pure-v3/`. It compared 20,160 public metadata fields and 6,146 F32 words: all words exact, zero tolerated words and zero differences. The original comparison policy is preserved, including its finite tolerances and exact NaN, infinity and zero bits.

From a complete checkout, run `python3 -I -S -B tests/mse_common3700_public192_v1/evidence/complete-native-v2/verify_complete.py`. This read-only verifier checks the complete gzip, every original member, the original manifest hash reconstructed from those members, all 192 per-case reports, all 6,624 complete request/response frame hashes and stream headers, and the full strict report. It does not launch a native image or Torch and does not extract archive paths onto the host.

The original `700f` and `7097` launch histories remain UNKNOWN. Their official future-launch fences and v3 source/request are retained under `../pure-recovery-v2/` and `../pure-recovery-v3/`. No old launch is replayed and no historical process quiescence is claimed.

This closes the common3700 finite public192 MSE regression. Original14 Owner/lifetime and full35/full-PyTorch acceptance remain open.
