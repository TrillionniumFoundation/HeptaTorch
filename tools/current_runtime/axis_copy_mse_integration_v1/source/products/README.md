# Portable joint source and cold-product verifier

This is a new path and physical-identity successor of the complete 28,264-byte checker published as Git blob `919dac4e2c83e6ec05d3db5846a56b4ec08b7cd5`. Its only performed validation at handoff is source syntax/AST comparison and exact whole-file forward/inverse derivation. The publisher executes the restored-file verification once in the final public entry.

## Run in the public restore controller

Use a fresh output directory and the Python isolated/no-site/no-bytecode flags:

```sh
python3 -I -S -B generated-v1/verify_joint_products_portable_v1.py \
  --fusion /absolute/restored/fusion \
  --basis /absolute/restored/basis \
  --source-report /absolute/restored/fusion/fusion-source/report.json \
  --identity-manifest /absolute/restored-identity-manifest.json \
  --historical-inputs generated-v1/historical-inputs.json \
  --output /absolute/new-verification-output
```

`--historical-inputs` defaults to `historical-inputs.json` beside the portable checker. The file is the complete original 224-input ledger, fixed at 88,643 bytes / SHA256 `295036d11969d6c7ac4705ad345d49229b530303f91da9c60f73647ac119e804`.

The identity manifest has an absolute `restore_root` and `files` entries with `source` (old absolute path), `path` (canonical relative restored path), `bytes`, `sha256`, integer permission `mode`, and `physical`. The latter maps exactly `st_dev`, `st_ino`, `st_mode`, `st_nlink`, `st_size`, `st_mtime_ns`, `st_ctime_ns`, `st_uid`, `st_gid` to canonical nonnegative decimal strings. It can contain additional package files, but all 224 original inputs are required: 189 from the frozen fusion root and 35 from the baseline candidate. Each used file's seven historical fields, full bytes, and mode are tied to the pinned original ledger. UID/GID are preserved manifest metadata, not claimed independently pinned by the old seven-field ledger.

Each restored input is independently read and checked for its entire content, original mode, regular-file/no-symlink/single-link condition, and stable newly measured physical identity. The old 37 cold input pre/post records still compare exactly. Their equality with restored physical identities is reported as an actual comparison, never assumed. Both cold command namespaces, stream paths, and all 41 delta-body paths are explicitly mapped; the historical command record itself is unchanged and is not executed. The legacy interpreter path is only evidence.

The original checker remains one of the 224 inputs, at its restored `scan-verify-joint-products-v2.py` path. The new checker source, identity manifest, and fixed historical-input ledger are auxiliary inputs with separate current physical records.

## Preserved checks

The 29 modified functions, 12 helpers, six whole-function moves, 31 complete-unit/runtime/manifest inverses, exact import/provider signatures and module DAG, all 14 original limits, 37 pre/post inputs, 32 existing tool records, 66 complete products, 31 object relocation/stack inspections, and entire link request/image gates are unchanged. `source_inverse`, `manifest_inverse`, `products`, and every original non-main function are unchanged in full source bytes and AST. All original constants and pins are unchanged. There is no compiler, linker, native tensor, or Torch execution; the existing execution-denial audit hook is unchanged.

Successful execution adds `identity-mapping.json` and a `portable-review.v1` report schema. The numerical population, source33, original35, and default qualifications are not changed by this verifier. The existing native observations remain separately preserved.

## Reproduce the source derivation

```sh
python3 -I -S -B derive_portable_v1.py \
  --before generated-v1/before.py \
  --historical-inputs generated-v1/historical-inputs.json \
  --output /absolute/new-derivation-directory
```

This parses/compiles Python source text and writes an exact derivation record; it does not execute the generated verifier. `replacements.json` records the 13 explicit substitutions. Their reverse reconstructs the complete original checker byte for byte. `required-inputs.json` contains every old input's complete content/mode/physical binding, plus the three auxiliary roles.
