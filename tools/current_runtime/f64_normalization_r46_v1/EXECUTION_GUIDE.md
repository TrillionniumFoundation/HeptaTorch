# Tested execution entry points

The source and all qualification entry programs are the exact bytes executed for this package. The frozen execution manifests each have SHA-256 `b90f1b03776ae65c452fbbd3935ca8e93ce005ae2740d3b429db60abc9800d31`. Their membership is immutable. The final `INPUTS.json` additionally indexes reports and evidence tools; its full-file digest is recorded by the publication handoff.

## Interpreter contracts

The native normalization worker and the Torch oracle use separate pinned Python executables. Keep their roles explicit.

| Role | Executable bytes | SHA-256 |
|---|---:|---|
| Native normalization and public build | 7,477,160 | `52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41` |
| Original Torch oracle and core/F32333 launchers | 32,185,208 | `56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574` |

The first public F64/F32 normalization launch accidentally used the oracle executable as the native worker. Both stopped at the executable pin before any cases. Their complete failed reports and process records remain under the public preparation/failure and authority archives. The successful retry changed the executable and fresh output directory only.

The frozen oracle is Torch 2.15.0+cpu at commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with its original default AVX512 profile and one thread. F32333 and Copy36 keep their original AVX2 profile. The published controllers enforce the original environment, inputs and comparison rules.

## Commands

Set `PACKAGE` to `<checkout>/tools/current_runtime/f64_normalization_r46_v1`, `CHECKOUT` to the checkout containing all pinned parent namespaces, and `WORK` to a fresh output root outside the checkout. Set `NATIVE_PY`, `ORACLE_PY`, `TORCH_PACKAGE`, `COMPILER` and `LINKER` to the byte-identical inputs required by the contracts.

```sh
"$NATIVE_PY" -I -B -S "$PACKAGE/reconstruct.py" \
  --repository "$CHECKOUT" --output "$WORK/source" \
  --source-inputs-sha256 b90f1b03776ae65c452fbbd3935ca8e93ce005ae2740d3b429db60abc9800d31

"$NATIVE_PY" -I -B -S "$PACKAGE/build.py" \
  --source "$WORK/source/candidate" --client14 "$WORK/source/client14" \
  --compiler "$COMPILER" --linker "$LINKER" --output "$WORK/cold" \
  --source-inputs-sha256 b90f1b03776ae65c452fbbd3935ca8e93ce005ae2740d3b429db60abc9800d31
```

The build writes the native executable at `$WORK/cold/native/heptatorch`. It must have SHA-256 `41d3ce9eeab2d438134a138813349cb1465422b776cfb2f5a6de735b4ede314b`.

Run `run_f64.py` and `run_normalization.py` with `NATIVE_PY`. Run `run_f32.py` and `run_core.py` with `ORACLE_PY`. Each accepts:

```sh
--source-directory "$WORK/source" --native "$WORK/cold/native/heptatorch" \
--torch-python "$ORACLE_PY" --torch-package "$TORCH_PACKAGE" \
--output "<fresh-output-directory>" \
--execution-inputs-sha256 b90f1b03776ae65c452fbbd3935ca8e93ce005ae2740d3b429db60abc9800d31
```

`run_core.py` additionally requires `--python "$ORACLE_PY" --torch-source "$TORCH_PACKAGE/optim/sgd.py"`. Preserve the existing asserted Python/torch file pins. No original native test needs an oracle import or a fallback implementation.

The public runs have separate, complete authority records: 722 Float64 normalization, original F32 normalization494, F32221+112, Complex2/35/56, training8 and composition52. The additional private same-image F64338, broad2130+14, identity16 and Copy36 groups retain their complete original controls and fresh observations in the evidence archives. No parent-image behavior result is transferred.

## Evidence restoration and full package verification

The 22 archives preserve 157,799 original files and 2,191,924,870 bytes, including all earlier failures, the Saved24 12/24 result and all public qualification logs. Original permissions and nine physical metadata fields remain in each embedded manifest. Restored files necessarily have new inode and timestamp metadata; byte content, membership and original mode bits are verified.

Run `materialize_evidence.py` with `--evidence-index-sha256 840e3de904958d95f18a6ca6eb474f69eb1bd576f5e7198bf7665480129f08dc --output "<fresh-evidence-root>"`. Without `--groups`, it restores all 22 groups. The actual published entry was executed in four disjoint batches whose union contains every group; all complete reports are retained.

Run `verify_package.py --inputs-sha256 "<final INPUTS.json digest>" --output "<fresh-verification-root>"` with `-I -B -S` to check all final package files, complete evidence part membership and byte identity. The final qualification index states the exact scope; Saved24 and the long original35 suite are not qualified on this image.
