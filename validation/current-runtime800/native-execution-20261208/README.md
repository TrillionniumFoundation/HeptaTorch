# Canonical800 independent historical execution readback

The archived GitHub run 47665805461 contains a real, scoped passing execution of all 35 mandatory suites (16,365 cases) and the additional mandatory F64 view gate (1,124 cases), bound to source aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c and ELF 083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5.

The independent audit re-read all 346,786 archived files and 701,358 declared input bindings. It checked all file hashes, extents, modes, the single XZ footer, TAR zero padding, original report links, producer exits, the 15 compiled objects and the fixed-oracle provenance. It did not run native or Torch again.

The actual CI checkout was merge commit 4f5cbea88450a680cdca568356ad85b97abd7c19, whose parents include workflow head 844ac490983468e0d6e3c436cd877f5ad1552af0. Current d7130 tracked execution inputs match by actual bytes: 479 materialized files plus 62 missing sparse-checkout files read from current git objects. Original and current filesystem permissions are reported separately.

The three bound state files in executed-state-snapshots are preserved exactly. Editing their status or evidence links changes current input bytes; the original numerical execution remains historical evidence. A subsequent source-only admission check must not be counted as another native execution.

All four strict F64 consumer sqrt groups remain FAIL. The separate RNE implementation is correct for all 1,984 mismatching values under an independent exact-rational midpoint check. This does not qualify a public tensor sqrt operation or close bitwise Torch compatibility.

Whole-project gates remain HOLD. No full PyTorch rewrite, schema closure or legacy-consumer retirement is claimed.
