# views1477 source delivery and reference recheck

This record accompanies the independent native HIA opcode 159 source. It
retains the complete source-admission report, partition manifest, source-only
build report, command arguments, stdout/stderr bytes, EOF and exit status from
a fresh post-recovery source gate. Both processes in this directory exited
zero with empty stderr.

The source gate reconstructed the complete kernels1466 parent, preserved 1,461
parent function bodies byte for byte, replaced five complete bodies and added
eleven functions. The resulting 1,477-function aggregate SHA-256 is
`6ca6dac2d4faf1a5c9728aff19d7f3158f5368608dad188be9014e1b146491ac`.
The 28-unit manifest SHA-256 is
`96389fbc86fce323e55dc0a3cf801ea5695cbc6f71b86caee20191c3773f6fca`.
`source-admission.json` records all direct and inherited source identities;
`source-build.json` records `SOURCE_CHECKED_NATIVE_NOT_RUN`.

The separate archive-only reader rechecked all 1,732 input fixtures and 98,682
recorded actual-PyTorch calls from the unchanged reference archive. It bound
71,124 genuine views to their original input base, shared Storage/Version,
physical and logical bytes, and 27,558 original exceptions. The reader does
not import Torch or execute the HIA runtime. Its exact arguments, streams,
process record and result are the `reference-recheck.*` files.

The actual-Torch archive and its original process/package/source identities
are in [tests/rankn_views/evidence](../../tests/rankn_views/evidence).
The 3,000,843-byte archive SHA-256 is
`ca6e979240f7c1b03b504d3dd0183d4b6ab80d980227206372a2548d79f4a467`.
It retains 29 members, including the original v2 zero-call admission failure.

## Reproduce

Run the standalone `tools/current_runtime/rankn_views_v1/build.py --check-only`
entry point with a new output directory. It reconstructs the complete source
and enforces every profile, parent, manifest and source identity.

Extract `tests/rankn_views/evidence/views-reference-v3.tar.gz` into a new
directory, then run:

```sh
python -I -S -B tests/rankn_views/verify_reference.py \
  --reference /path/to/extracted/views-v3/reference \
  --sources /path/to/extracted/views-v3/tests \
  --output /path/to/new-reference-audit.json
```

The absolute paths in process records describe the original observed runs.
Reproduction may use different paths; content identities and complete
population checks must remain the same.

## Native evidence remains pending

An execution-host reset removed the earlier unarchived cold-build objects,
native requests/responses and whole-Owner observations. This source delivery
does not transfer qualification from those missing records. It contains no
new native execution archive and makes no claim that the full native matrix,
error controls, actual allocation failure or retained-root lifetimes have
completed. Fresh durable native execution and independent replay remain
required. The profile keeps `runtime_qualified` and
`full_pytorch_rewrite_complete` false.
