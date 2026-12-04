# Explicit F64 trunc quiet profile

The pinned PyTorch wheel does not have one bitwise F64 `trunc` answer
across all hosts. The original [hosted recovery](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/47412518790)
ran on AMD EPYC 7763 with `MKL_CBWR` unset and preserved signaling NaN
payload bits. On Dot's Intel Xeon Platinum 8573C, unset and explicit
`AVX2` both quieted them, while explicit `COMPATIBLE` preserved
them. This is an observed result on these hosts, not a CPU-vendor
rule. PyTorch's exact [CPU kernel](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/UnaryOpsKernel.cpp)
uses an F64 [VML specialization](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/cpu/vml.h)
for trunc.

The optional native `quiet` image changes one NaN branch, setting only the
quiet bit. Original source and defaults remain pinned. The strict qualifier
does not select a profile automatically or normalize oracle outputs; the
wrong explicit profile still fails. The source gate binds both the alternate
parent and alternate strided child and verifies byte-exact inverse projection.
This is a scoped F64 rounding result, not an Abs extension, common-runtime
replacement, or full PyTorch declaration claim.

## Reproduce

Use the exact original artifact 15885190142 (SHA-256
`b380c14b8ed52c447c4db8f4ed96c92fb7b3e2fcc65a57e9203d93f292d27dcb`).
Extract `heptatorch-fixed858/candidate/aggregate.hepta` as `parent.hepta`
and `heptatorch-recovery-f64-strided/rounding/cold-a/aggregate.hepta`
as `strided.hepta`. Set `COMPILER`, `LINKER`, `ORACLE_PYTHON` and
`INSTALL_REPORT` to the original locked tools and CPU wheel environment.
Run from repository root, using fresh output paths:

```sh
p=tools/current_runtime/opt_in_f64_rounding_strided
for role in parent strided; do
  for build in a b; do
    out="quiet-$role-$build"
    python3 -I -S -B "$p/project.py" --numeric-profile quiet \
      --quiet-recovery-role "$role" --parent-source "$role.hepta" --output "$out"
    python3 -I -S -B tools/current_runtime/build.py \
      --manifest "$out/source/manifest.json" --source-root "$out/source" \
      --compiler "$COMPILER" --linker "$LINKER" --output "$out/native"
  done
  cmp "quiet-$role-a/native/heptatorch" "quiet-$role-b/native/heptatorch"
done

ATEN_CPU_CAPABILITY=avx2 MKL_CBWR=AVX2 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 \
OPENBLAS_NUM_THREADS=1 "$ORACLE_PYTHON" -I -B "$p/qualify.py" \
  --repository . --build quiet-strided-a/native --parent-build quiet-parent-a/native \
  --parent-source quiet-parent-a/aggregate.hepta --install-report "$INSTALL_REPORT" \
  --output quiet-qualification --composed-parent --numeric-profile quiet
```

This command demands exact agreement with the named process's real wheel.
Matching the string `AVX2` is not sufficient, and the run must not be
declared successful if the observed oracle preserves bits.

The Dot controls additionally ran the other quiet cold build with
`MKL_CBWR` genuinely unset, historical preserve with `COMPATIBLE`, and
the same quiet image with `COMPATIBLE` as a required mismatch.
Once all four outcomes exist, compare their archived outputs:

```sh
python validation/recovery-f64-quiet-profile-dot-20261204/compare_profiles.py \
  PRESERVE_PASS QUIET_EXPLICIT_PASS QUIET_UNSET_PASS QUIET_WRONG_PROFILE_FAIL
```

## Separate hosted jobs

The original [#136 failure](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/47423062607/job/145356361677)
used the preserve image on an Intel runner with `MKL_CBWR` unset. Its
retained fixture-4 expectation proves the two exact sNaNs quieted; the
binary did not vary. That job did not attempt the quiet image.

- `f64-strided` uses explicitly named `MKL_CBWR=COMPATIBLE` and keeps
  the strict preserve rounding and abs suites unchanged.
- `f64-quiet` builds the quiet images independently. Two isolated oracle
  processes record raw fixture-4 bits, one with `COMPATIBLE` and one
  with `AVX2`. A strict native negative control must reject the former
  at the exact expected data-word mismatch. The latter must actually
  observe the quiet bits before the full positive suite can be attempted.
  A preserving host is reported as **not qualified** for quiet. Unknown
  bits fail. No mode is selected by vendor or environment text alone.

The upload retains both effective-oracle probes, both cold image pairs,
the strict refusal, and all raw qualification outputs for the positive
when attempted. Neither result claims cross-host default parity.
