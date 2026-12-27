# Final composed-client int64 qualification

The newly executed matching and canonical matrices each pass all 1,260 cases.
The two 31-case boundary runs from the fresh development acceptance use exactly
the same clients and native image. Together they provide 2,582 passing cases.
Their reference is independent broadcast indexing and signed modular integer
arithmetic; this qualification does not execute Torch.

Both client file maps equal this package's complete final 14-file identities.
The executable is the independent 64-compile plus one-link development build,
with SHA-256
`38d0806b575a2c8ac197b5e385a4f29125ef356a7ce55210e61b70c528c78267`.
The archiver independently verifies all 110 actual assembly files and matches
every HIA unit to the manifest and recorded compiler input.

Run the portable matrix once for each client, using fresh output directories:

```sh
python3 -I -S -B tests/current96_int64_rankn_r48_v1/run.py \
  --client build/development-cast-int64-r48-recovery/assembly/client14 \
  --native build/development-cast-int64-r48-recovery/cold/heptatorch \
  --native-sha256 38d0806b575a2c8ac197b5e385a4f29125ef356a7ce55210e61b70c528c78267 \
  --output build/recovered-final-int64-matching

python3 -I -S -B tests/current96_int64_rankn_r48_v1/run.py \
  --client build/development-cast-int64-r48-recovery/assembly/canonical-client14 \
  --native build/development-cast-int64-r48-recovery/cold/heptatorch \
  --native-sha256 38d0806b575a2c8ac197b5e385a4f29125ef356a7ce55210e61b70c528c78267 \
  --output build/recovered-final-int64-canonical

python3 -I -S -B tools/current_runtime/current96_cast_int64_r48_v1/archive_int64_evidence.py \
  --matching-run build/recovered-final-int64-matching \
  --canonical-run build/recovered-final-int64-canonical \
  --assembly build/development-cast-int64-r48-recovery/assembly \
  --native build/development-cast-int64-r48-recovery/cold/heptatorch \
  --boundary-evidence validation/development-cast-int64-r48 \
  --evidence-root build/final-int64-evidence-r48
```

Use another path for a new execution and retain the same verified source and
image identities. The archiver requires a fresh result destination under
`--evidence-root`; the committed package contains this execution's preserved
evidence. Existing
boundary evidence is checked against its full archive index before it is reused.
Its two native runs belong to the same recovered final build, not an older
component build.

The fixed matrix covers ranks 0, 1, 4, 5, 6, 8, 16 and 64; 35 shape/layout groups
per client; add/sub/mul; scalar, tensor and reverse forms; and supported integer
alpha. Layouts include contiguous, transposed, strided, overlapping and empty
inputs. Comparisons include raw result bytes and shape/stride metadata. Boundary
cases cover signed 64-bit extrema and invalid scalar types or ranges.

All 70 matrix native sessions closed cleanly without retries, stderr or trailing
unframed stdout. The 420 original transport files are retained in
`qualification/int64/wire-traces.tar.gz`, with every archived member read back
and checked against `WIRE_INDEX.json`. Boundary transports remain in the
already published development acceptance archive; their identities are included
in `INT64_QUALIFICATION.json`.

This finite population validates the exposed native integer operations. It does
not establish all PyTorch native-schema or subsystem contracts.
