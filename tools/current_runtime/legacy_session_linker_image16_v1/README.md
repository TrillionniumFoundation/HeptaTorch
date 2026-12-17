# Legacy owned-session linker: 32 MiB input, 16 MiB image

The original Generator entry test sends all 54 production objects to the
three-parameter owned-session linker and requires its four-parameter ABI
refusal to return exit 2. The complete request exceeded the original tool's
8 MiB input limit, so the actual old tool returned exit 3 before checking
the entry signature. This profile removes that capacity obstruction while
preserving the original refusal assertion.

The full HIA source is in `source/linker.hepta`. `source.py` changes exactly
nine constants in three of the original 44 functions. All other functions,
including the complete `f6` owned-session startup and `f26` signature/close
validation, remain byte identical. The generated application keeps its
original 1,272-byte startup and three arguments. The linker executable's
own input/output/work buffers are 32 MiB, and its image limit is 16 MiB.
The relocation bitmap moves to the separate [16 MiB, 32 MiB) workspace
interval; the inherited metadata remains in the lower half.

`build.py` verifies all 413 pinned upstream authoring files, reconstructs
the entire original authoring and HIA sources, and first reproduces the
old 446,464-byte executable exactly. It then compiles and links the new
profile through the original native compiler and a derived bootstrap
startup. Each of its six actual native processes retains complete stdin,
stdout, stderr, the executed ELF, independent process birth information,
and terminal status. `profile-derivation.json` contains complete inverses
to the existing runtime builder and entropy-linker capacity source helper.

```bash
python -I -S -B build.py \
  --inputs /absolute/path/to/restored-runtime-inputs \
  --output /absolute/path/to/new-legacy-cold \
  --lock native-lock.json
```

The actual discovery and subsequent locked build both produced:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Original tool, exactly reproduced | 446,464 | `aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16` |
| New capacity tool | 446,464 | `c7f152c0d10368b6ad891c5af34334ab41f2e83726b635fe931236e2d25f66bb` |
| New complete HIA source | 302,972 | `e1094d16a229b896e6579a59a3def35dd57fa513da5e253da24c1aecffc9f9a5` |

The actual same large four-parameter request returned 3 with the old tool
and 2 with the new tool, with empty stdout/stderr and both EOFs. An original
three-parameter positive fixture produced an identical application ELF
with both tools. A small four-parameter fixture was refused with exit 2
by both. These observations are retained with every native input in the
49,210,607-byte complete originals archive, SHA-256
`d6663868abf1834de66dbf7910b06640576414f3963151a92faa85f89de5330b`.

See `reports/legacy_session_linker_image16_v1` for the actual cold reports,
independent full-source review, and Library save/readback evidence. The
archive contains 1,035 original files, all 30 tool executions across the
runtime build, two legacy builds, and Generator link/ABI preparation.
Numerical Generator131 and original35 qualification require their own
complete original test executions.
