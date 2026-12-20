# Six functional entries on the merged native3274 build

This packet preserves the complete actual run of `sum`, `mean`, `cumsum`,
`cumprod`, `detach` and `numel` after the eight shape and nine basic exports
were merged into the same Python package at commit
`1b987cbdecb8ea6153cbe2d8139a96ecb76a739e`.

The 74 frozen cases and 18 argument controls passed in 92 native sessions
with 1,902 complete request/response frames. The native image is
`3274a6f49c9a7ce08297bfba68de6831f93a8c2dd11decd352b2eb70ba1f25e2`;
its source is
`f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903`.
The authoritative H job is `1a294febe85-d253-9bb`, exit 0, complete
stdout/stderr and zero stderr. Its outer process took 5.004837580025196 seconds.

## Reproduce the verification

From a complete repository checkout, run:

```sh
python -I -S -B tools/current_runtime/functional_reductions_v1/merged3274_v1/verify.py --output /tmp/heptatorch-merged3274-review
```

Use a fresh output directory. The reader needs the adjacent
`actual4fac_v1` packet; `--basis-package PATH` can select its location.
That dependency is pinned by its complete publication manifest and every
whole file, including the frozen binding copies. Later edits to the live
bindings do not rewrite this historical observation.

The reader restores all 680 new original files (1,778,933 bytes), validates
the whole 217,041-byte gzip archive and exact tar, original modes, all H
retrieval bodies, the authoritative native and sealing process receipts,
all ten transferred source inputs and the generated image profile, including their exact archived physical identities. It reruns the prior complete public reader,
which restores and verifies the fixed actual Torch 2.15 reference and prior
failure records. The unchanged numerical comparison body then compares the
new native observations against that reference: 1,418 checks, zero differences.
The unchanged recorded-transport replay body executes every case assertion
and requires every outgoing request to equal the actual 1,902 recorded frames.

Archive restoration and record replay create new physical files. They do
not re-execute the native binary or import Torch. The actual native execution
is preserved separately by its H receipts and complete records. The original
native ELF is referenced by its full hash and is not one of these 680 record
files; its source/build evidence is in `f64_retained_gradient_layout_v1`.
The eight shape and nine basic source bodies and exports are preserved; the
74-case denominator here covers the six reduction/metadata/detach entries.

The finite contracts still exclude unsupported overloads and broader dtype,
device and subsystem parity. Source33, original35, the full installed Torch
distribution, the default runtime and the full PyTorch rewrite remain
unqualified. No previous failure or original gate has been removed.

The initial public-reader attempt omitted the generated image-profile file from its input denominator. Its source, manifest and failed process records remain in `history/input-count-v1`. The corrected reader checks the exact set of twelve execution inputs: ten transferred source files, one generated profile and the separately pinned native ELF. Successful producer verification records include the checked earlier manifest and complete reader streams; regenerated intermediate trees are reproducible from the pinned archives.
