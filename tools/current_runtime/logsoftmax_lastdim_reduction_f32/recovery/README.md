# Complete recorded evidence for the finite LogSoftmax reduction layer

This directory preserves the complete frozen source and evidence for parent
`4a4b3690548c4d838e5a06f5c18bc4754c21516858ce217931dcd6200fcaf0bf`
and candidate
`5e83785215e51c75a44b20941acd4c4903513cca2bcbeaa2d61e5622df067ea2`.

The single archive contains **93 original files, 70,859,402 content bytes**:
all 22 component files under `layer/`, and all 71 workspace files under
`workspace/`. This includes both complete 1,235-function aggregate sources,
the explicit parent input, all 51,134,976 request-frame bytes, all 345 official
reference cases, both complete native-v1 and native-v2 parent/candidate
outputs, native units, objects, ELF images, linker requests, stdout/stderr,
command receipts, historical runner sources, derivation records, and
authoritative stage receipts. Original file modes are retained.

## Restore and independently read back

From this directory, choose a new output path whose parent already exists:

```sh
python3 -I -S -B restore.py --output /absolute/new-logsoftmax-evidence
python3 -I -S -B revalidate.py \
  --layer /absolute/new-logsoftmax-evidence/layer \
  --workspace /absolute/new-logsoftmax-evidence/workspace \
  --output /absolute/new-logsoftmax-review.json
```

`restore.py` pins the exact manifest, compressed archive, expanded tar, all
93 member identities and modes, and both full aggregate identities. It
refuses existing outputs, noncanonical members, extra or missing files,
symlink/hardlink inputs, and optimized Python. All members are checked
before creating the output. It never executes archived native programs.

`revalidate.py` reads the recorded raw input and output bytes, reconstructs
every descriptor/storage fixture independently, compares every saved case,
verifies all 36 production function bodies and complete transitive closure,
and checks the three complete command receipts for each of the four
images. It neither invokes PyTorch nor reruns the compiler, linker, or HIA
executable. `independent-review.json` records this readback.

## Exactly what improved, and what remains open

Both native runner versions observed 345 cases for each image. The final
runner uses an explicit `--parent-source` argument and was actually
executed as native-v2. All unit, object, ELF, linker-request and response
bytes are identical between native-v1 and native-v2 for each image.

The **45 selected finite regression frames** changed from **12 exact** in
the parent to **45 exact** in the candidate, fixing 33 frames. Across all
345 frames, the candidate matches 129 and the parent matches 96, with no
new mismatches. There are still **216 bitwise mismatching candidate
frames**: six inherited length-seven zero-input scalar-log differences
(`bff91396` versus `bff91395`) and 210 NaN-bit differences. These remain
failures against the recorded PyTorch words. The original reports retain
`OBSERVED_NATIVE_LOGSOFTMAX_FORWARD_CANDIDATE`; restoration and artifact
review do not turn that observation into unconditional numerical success.

The transport returns all three rows of output storage and verifies the
two untouched outer rows. It does not return or qualify the entire owner
state. Full runtime execution, owner protocol, autograd, all layouts and
dtypes, original35, source800 inverse, and cold-build qualification are
not supplied by this package. This archive is restricted to this frozen
finite LogSoftmax layer and does not include a later SLEEF or NaN successor.

## Historical source identities

The original `layer/derivation.json` describes its source-creation stage.
Its `observe_native.py` pin is the executed v1 source retained verbatim at
`layer/evidence/executed-observe-native-v1.py`. The final source has the
explicit parent option, and `native-runner-derivation-v2.json` records both
complete exact replacements. The independent review validates both
versions and every historical file pin without rewriting the old record.

The PyTorch installation and compiler/linker are external pinned runtime
dependencies for a fresh numerical execution. Original reference custody
and actual process receipts are preserved; this restoration does not
recheck an external installation. The neighboring finite Softmax layer
supplies the previous regression-report input and the parent source
history; it has its own separately published complete recovery bundle.
