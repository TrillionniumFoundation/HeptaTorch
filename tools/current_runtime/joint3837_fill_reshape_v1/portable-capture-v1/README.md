# Portable restoration of the original joint3836 source capture

`restore_capture.py` reconstructs the exact original capture from the nine public base64 parts in `../evidence/current-body-capture-v1`. It accepts a repository directory and creates a new output directory, so it can run from a fresh checkout without the original worker's temporary files.

```sh
python3 -I -S -B tools/current_runtime/joint3837_fill_reshape_v1/portable-capture-v1/restore_capture.py \
  --repository /path/to/HeptaTorch \
  --output /path/to/new-capture
```

The output contains `capture.json.gz`, `capture.json`, and `report.json`. The gzip is exactly 425,845 bytes with SHA256 `4aa2b6eda4caffec5340c0032a516216d3adebc95641fb585d159b8d3e72a911`; the original JSON is exactly 2,447,960 bytes with SHA256 `7858813355c802f6c06164c532468bb0c72de9f79ed98d27552a32ce794255a1`.

The capture contains 280 selected complete function bodies and the complete index of 3,836 functions. The restorer checks all nine ordered parts, the compressed and decompressed hashes, gzip CRC and end-of-stream, contiguous index coverage, unique names, and every selected body's original index hash. It preserves the original bytes and creates new regular files with mode 0644.

To bind the capture to a separately restored or freshly built complete parent source, add:

```sh
  --aggregate /path/to/parent/source/aggregate.hepta
```

With this option, the restorer first verifies the entire 12,564,779-byte parent source and then checks all 3,836 indexed function bodies against that source, including exact equality of all 280 captured bodies. The report records whether this optional full-source check was performed. The selected capture itself does not contain all 3,836 bodies.

## Actual validation

The original public parts were restored in the primary workspace. Three controls verified refusal of a corrupted part, a missing part, and an existing output directory; the existing directory's sentinel remained byte-for-byte unchanged.

The same program ran on the configured desktop worker against the unchanged complete parent aggregate. Job `1a28e984f1f-774e-8c67` completed with exit code 0, complete 179-byte stdout and empty stderr. It verified all 3,836 aggregate bodies and all 280 selected bodies. The complete original report, durable job records, invocation, and program are retained under `evidence/`.

This utility supplies an input required by the portable successor build. It does not compile or execute HIA, import PyTorch, or grant numerical acceptance to the joint3837 runtime. Its six unresolved F32 Saved-value mutation cases remain tracked separately.
