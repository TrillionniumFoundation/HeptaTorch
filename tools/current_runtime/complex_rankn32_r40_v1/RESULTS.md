# Complex rank-N literal32 results

The fixed candidate passed 32/32 contracts: eight owned complex64/complex128 cases across ranks 5 and 64, nontrivial real/imaginary values including signed zero, empty shapes, and 24 malformed/stale-handle trials. The actual Torch 2.15.0+cpu reference passed all eight owned comparisons across 712 complete fields. The candidate executed 836 frames/commands and passed lifetime/audit and full saved-wire replay.

The same matrix on the previous image captured 24/32: all 24 negative trials remained refused and all eight new complex constructions failed. All 24 invalid-request byte strings are identical between images. The baseline passed lifetime/replay with 444 frames/commands. Its original failures remain archived. Fresh untracked complex owners explicitly return query5 scalar zero with an empty payload while preserving all values and version. The original78 mode5 rejection assertion is unchanged.

## Offline restoration

The fixed INPUTS SHA-256 is eeee90af48e6320a5f68f0f0f00df3f9fc7667fb6a8c748fd2d159c79fdad31f.

~~~sh
python3 -I -S -B tools/current_runtime/complex_rankn32_r40_v1/restore.py \
  --inputs-sha256 eeee90af48e6320a5f68f0f0f00df3f9fc7667fb6a8c748fd2d159c79fdad31f \
  --output /absolute/new-complex32-evidence
~~~

Actual restoration recovered all 475 original members (2371034 bytes), including frozen source/driver/plan, actual Torch raw capture, both complete native populations and binary wire traces, replay records, original78 source files, strict checker/supervisor, and 16 original SDK records. Every byte, complete membership and nine physical fields passed verification.

## Native reproduction

Use the thirteen-module client and native products built from [the complete HIA source packet](../complex_rankn_source_r40_v1/README.md). A products JSON contains image/runtime/manifest/build entries, each with an absolute path, bytes and sha256. The fixed image is 14934016 bytes, SHA-256 90b6121074ad3fa688ff45764299b67eecb16d8b33a12dfad85bf6303474d6de. Runtime and manifest must match the same target.

~~~sh
python3 -I -S -B tools/current_runtime/complex_rankn32_r40_v1/run.py \
  --inputs-sha256 eeee90af48e6320a5f68f0f0f00df3f9fc7667fb6a8c748fd2d159c79fdad31f \
  --restored /absolute/new-complex32-evidence \
  --bindings /absolute/qualified-client/heptatorch \
  --products /absolute/qualified-products.json \
  --output /absolute/new-complex32-run
~~~

The actual packaged entry passed the same 32/32 contracts, eight frozen Torch comparisons and 712 fields, full replay and lifetime checks. It performs no compilation or Torch execution; it uses the preserved actual Torch capture. This repeat validates the entry and adds no new independent cases.

Direct reports are in reports/. ENTRY_EVIDENCE.json indexes every original record of the additional restore/reproduce qualification and its 12 actual SDK records. Concatenate its listed entry-evidence parts, base64-decode, then XZ-decompress to inspect the USTAR archive of regular files.

All 17 full PyTorch rewrite gates remain HOLD. The qualification covers exactly the recorded construction, metadata, refusal and lifecycle cases.
