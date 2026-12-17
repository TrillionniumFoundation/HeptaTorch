# Original 35 source preparation for the actual 2831 image16 runtime

This increment prepares and checks source and physical build interfaces. It does
not qualify any original 35 numerical group and does not change the canonical
runtime or `qualified_successor_images`.

The actual executions are:

- All 206 original observer files were read at their fixed complete hashes.
  The 51 explicitly derived files and 155 unchanged files all restore to their
  exact complete originals. The original 35 groups / 16,365 cases and the
  mandatory F64 view 1,124 cases / 1,175 sessions remain unchanged. The source
  preparation exited 0 with both EOFs and empty stderr.
- The new `qualification.admit_build` entry actually replays the full image16
  two-cold reader and returns the original `native/build.json` dictionary. The
  actual portable source checker also reads all 54 complete source partitions,
  declarations, imports and dependency relationships. Both interfaces executed
  successfully, with all inputs reread unchanged, exit 0 and empty stderr.
- The unmodified original FE source reader was executed and rejected the changed
  source domain. The diagnostic records the complete failure and all 99 requested
  bodies. It found nine changed FE bodies and three changed bodies in the original
  27-function constructor/ViewInfo domain. The current command and entry are
  explicit delegation wrappers; the old 933 literal command hook does not apply.

The new build entry has a complete whole-file inverse to the original generic
qualification reader. Its physical checks are delegated to the unchanged original
image16 artifact reader plus the actual outer two-cold and full partition readers.
It never constructs a receipt in another producer's layout, executes a historical
binary, or substitutes a historical body for an executing body.

Reproduce the completed source preparation with CPython 3.12:

```sh
python3 -I -S -B tools/current_runtime/successor_image16_v1/derive_sources.py \
  --admission /absolute/path/to/actual/admission.json \
  --expected-admission-sha256 COMPLETE_ACTUAL_ADMISSION_SHA256 \
  --output /absolute/new/isolated/source-preparation
python3 -I -S -B tools/current_runtime/successor_image16_v1/check_actual_binding.py \
  --prepared /absolute/new/isolated/source-preparation \
  --output /absolute/new/interface-readback.json
```

The prepared source directory is explicitly not yet a complete executable
candidate. Required remaining work includes the changed constructor, FE and
command-domain source admission; all 33 original source gates; the entire fixed
validation tree (2,829 files / 708,963,896 bytes) and execution inputs; fresh pinned
reference custody; the same-image full F64 precondition; and all 35 numerical groups
with their complete independent physical readers. No earlier Generator131,
Saved4, view, clone, or reduction PASS supplies any of those new qualifications.
