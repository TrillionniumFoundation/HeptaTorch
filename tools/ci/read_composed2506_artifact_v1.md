# Independent original hosted artifact readback

`read_composed2506_artifact_v1.py` reads one of the six original completed
exact2506 GitHub artifacts after its exact ZIP bytes have been reconstructed.
It streams every file in the nested PAX/gzip archive, keeping only the selected
small original reports on disk. A complete extracted native tree is unnecessary.

The reader binds the original ZIP size and SHA256 to
`composed2506-hosted-completion-v1.json`. It then checks all three ZIP member
CRCs, the complete compressed manifest, every original tar path, file byte,
mode and symlink target, the complete member census, the inner compressed
SHA256, and both gzip footers. All paths remain archive data; executable
members are never run.

The selected reports bind the original 45 cold-compiled units, all 46 complete
compiler/linker processes, their source/object/request/output bytes, the exact
source and ELF, every original gate report, and the original coordinator's
complete stdout/stderr streams. Core, layout and graph counts are checked
against their full original populations. The graph reference records retain
their actual-Torch execution and complete installed-member custody assertions.

Run with a fresh output directory:

```sh
python3 -I -S -B tools/ci/read_composed2506_artifact_v1.py \
  --population chain1032 \
  --artifact /absolute/path/to/reconstructed-original.zip \
  --completion-record tools/ci/composed2506-hosted-completion-v1.json \
  --output /absolute/path/to/fresh-readback
```

The output contains byte-identical selected original reports and a complete
readback receipt. Failures retain their fresh output directory and traceback.
This is an independent check of an existing execution and its complete
artifact. Numerical execution and the original pure Owner replay remain the
original hosted processes; a successor source or ELF requires its own gates.

The offline format fixture exercises binary NUL bytes, a colon filename,
mode0751, a hidden file, an empty directory and a symlink. Three independent
copies change one original file byte, change its mode, and truncate the gzip
footer. All three must be rejected. It is a transport fixture, with no native
runtime qualification:

```sh
python3 -I -S -B tools/ci/test_composed2506_artifact_reader_v1.py \
  --output /absolute/path/to/fresh-format-fixture
```

The current reader has also been checked against the existing exact2506 cold
build's actual 45-unit/46-process report and all141 native root files. Full
original uploaded-artifact review is recorded separately for each population.
