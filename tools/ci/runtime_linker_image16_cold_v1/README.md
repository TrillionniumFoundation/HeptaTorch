# Independent hosted runtime linker cold builds

This workflow performs a new pair of locked HIA tool builds. It does not reuse
the execution status of the earlier cloud builds whose full raw output was lost.
It contains no schedule. A push changing this workflow, its coordinator, or one
of its three frozen production inputs starts a run; manual dispatch is also
available.

The read-only GitHub API chain is fixed to commit
`a626a7d368b6ffc3440fbeb1bffc5db7ffc6df5a`, validation tree
`1ecf4a6266a0f580cdd93d4cf43eba8dec5ef544`, and history tree
`601eed5928f7a2065b7bbd97d1e1935434e87cda`. The coordinator independently
recomputes each tree object and both complete blob hashes. It downloads the
7,078,076-byte original `complete.tar.xz` and its 586,300-byte manifest without
checking out the entire 708 MB validation tree.

Every one of the 1,468 original archive files is read twice, including complete
SHA256, byte count and mode checks. The complete uncompressed tar hash, compressed
checksum and EOF are also required. Only the 413 files selected by the original
whole source contract and 14 explicit startup/tool inputs are materialized. The
427 inputs retain their original bytes and modes, and their complete physical
identities are checked again after both builds.

The independent source review reconstructs the candidate and the full original
in reverse, checks all 44 whole functions, limits the differences to the exact
nine constants in `f0`, `f1` and `f5`, and preserves all of `f6`. Eighty synthetic
buffer-length cases execute the actual HIA capacity guard instructions, stopping
before the first request-header read. These checks are source analysis and do
not execute the native linker or tensor operations.

Each actual cold build invokes the unchanged, pinned production builder. It
first reproduces the original runtime tool byte for byte, then builds its own
bootstrap and successor. The final reader rereads every recorded input and all
six native processes, including their complete input, executable, process birth
record, stdout, stderr and retained product. Both final executables must have
SHA256 `083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89`,
must be byte-identical, and must have distinct physical output inodes.

The artifact contains the original archive and manifest, all API response
bodies, all 427 restored inputs, exact producer copies, the independent source
review, both complete cold directories, both outer process captures and the
final file/mode/hash inventory. Failed runs preserve their output and failure
record for inspection. GitHub creates the final artifact ZIP; the coordinator
does not claim to have verified that later transport before it exists.

The passing status covers two fresh tool builds and twelve native tool
processes. It does not qualify the original 35, any tensor population, the
54-object probe/reordered variants, or a complete PyTorch rewrite. Those remain
separate gates.

```sh
python3.12 -I -S -B tools/ci/runtime_linker_image16_cold_v1/run.py \
  --repository . --output /absolute/new/output --plan
```

Omit `--plan` to perform the explicit recovery and two builds. The coordinator
requires a new output root, isolated Python 3.12, and 20 GiB free space before
execution. The production builder's own six-process checks remain unchanged.
