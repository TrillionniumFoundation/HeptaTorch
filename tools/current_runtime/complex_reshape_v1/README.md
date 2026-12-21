# Complex reshape and the public shape modules

This increment admits ordinary **no-AD `complex64` and `complex128` reshape** for
rank 0–4 tensors. It uses the existing shape-inference and alias-selection logic.
When a contiguous copy is necessary, it copies both component lanes in native
code without converting them through floating-point arithmetic. Other dtypes
continue through the previous native copy routine.

The public binding snapshots include `Tensor.unflatten`, `nn.Flatten`, and
`nn.Unflatten`. They are ROOT's shape-only **v5** composition: its pre-existing
F32 Linear, Sequential, Module.apply, Identity, and other named AST nodes are
preserved. This package does not include the unqualified F64 Linear development
branch. The two production Python snapshots are in `production/`; the complete
eleven-module execution inputs are in the archive.

## Results and their limits

| Population | Actual result | Complete sessions / frames |
| --- | --- | --- |
| Original shape baseline | 0/113 strict comparisons pass | 113 / 113 |
| Original shape candidate 1 | 81/113 strict comparisons pass | 113 / 2,679 |
| Original shape candidate 2 | 93/113 strict comparisons pass | 113 / 2,952 |
| New native image, fixed shape-only v5 | **113/113 pass** | 113 / 3,392 |
| New 14-case byte/lifetime successor on old 2cdb image | 0/14 pass; original rejections retained | 14 / 214 |
| Same new 14 cases on new ba739 image | **14/14 pass** | 14 / 554 |

All complete populations total **480 sessions and 9,904 frames**. The final
candidate population is 127 passing cases. The shape comparison uses the
previously captured, fixed Torch reference; no new Torch execution was performed.
The new 14 cases use explicit byte-permutation, shape, stride, alias, version,
release-order, and atomic-frame expectations. They cover both complex widths,
transpose and overlap copies, gapped and zero-stride aliases, scalar and empty
aliases, raw NaN payloads, signed zero, infinity, and subnormal component bytes.

The first new recorder assumed all six object-family counts would be zero after
cleanup. Its actual aborted session (11 complete frames, exit -15) and outer
AssertionError are preserved. The corrected recorder explicitly warms and
releases one ordinary scalar, then compares all six final live-family counts to
that initial state. Session-private buffers are included in that accounting.
All 14 numeric, byte, geometry, alias, version, and rollback case expectations
remain byte-for-byte identical across this recorder correction. The earlier
preparation TypeError and its partial outputs are also preserved.

An **older** 14-case fixture and wire population were on a previous Primary
instance that is currently inaccessible. Their previously observed identities
and results are retained as an explicit custody gap, not reconstructed originals.
The new successor fixture has its own hash and executions and is not represented
as a replay of those unavailable files. See `evidence/historical-custody-gap.json`.

## Native change

Exactly two old bodies change, and one helper is added:

| Function | Change |
| --- | --- |
| `complex_command_refusal_v1` | Admit opcode 113 only through the existing full same-dtype, no-AD complex-view guard. |
| `shape_transform` | Replace one copy callee with the new dispatching helper; inference and alias blocks remain unchanged. |
| `complex_shape_clone_contiguous_v1` | Delegate other dtypes to the old routine; copy each complex component as 4 or 8 raw bytes. |

`delta/` contains the complete before/after/added bodies, exact production patch,
and frozen request. The runtime is **d26e86e256d8437305ec8f87e61bc414d869b96c59a001cd8666ac97643f08c4**
(12,236,159 bytes). The ELF is **ba739c958c5e2faae2de5e173d5c818ced17aadefdfe0ec438362b009dc5ca36**
(14,163,968 bytes). Complete product pins are in `evidence/production-pins.json`.

The actual cold build ran all 31 units and the linker, with 32 successful tools,
empty stderr, complete EOF, and 37 unchanged physical inputs. There are 3,806
projected functions and **32,273 external calls under the unchanged 32,768 limit**.
Only units 27 and 28 changed; the other 29 units and objects are byte-identical.
All original 14 limits remain in force. Full runtime, unit, and manifest inverses,
the complete linker request, native stack analysis, and all 66 products are checked.

The source ancestor is the published reduction increment at commit
`2621fa1d099201964288b8ef81f8ea4ef9a7d46f` (runtime 88b452 / ELF 2cdb).
Its needed complete source and cold products are included for offline verification;
its broader source history remains in that published increment.

This is a bounded functional increment. Complex autograd, other unsupported
complex operations, source33/original35 qualification, the default image, and the
full PyTorch rewrite status are unchanged.

## Reproduce the complete offline check

From the repository root, use a new output directory with at least 400 MB free:

```sh
python3 -I -S -B tools/current_runtime/complex_reshape_v1/run.py \
  --output /tmp/heptatorch-complex-reshape-review
```

The entry restores every archived file to a new physical identity, validates the
full source and actual cold products, runs all four unchanged strict shape
comparisons, replays every complete request and response, and validates the
preserved aborted-recorder evidence. Historical FAIL results must remain FAIL.
The entry does not launch the tensor executable, compiler, or Torch.

`archive.json` binds the 15.1 MB XZ archive and every transport part. The archive
contains a complete file-to-content manifest and deduplicated byte atoms. All
4,095 files (247,558,341 bytes) were compared with their original full bytes,
modes, and physical identities before publication. Original physical identities
are evidence and are not assigned to restored copies. The redundant producer gzip
cache is excluded; all 156 files it represented, its manifest, and its successful
verification receipt are included. The producer retains that cache.

## Rebuild the exact source or native image

After the offline entry has restored the inputs, a separate explicit command can
materialize the source without compiling:

```sh
python3 -I -S -B tools/current_runtime/complex_reshape_v1/rebuild.py \
  --restored /tmp/heptatorch-complex-reshape-review/restored \
  --output /tmp/heptatorch-complex-reshape-source
```

Add `--cold` only when a new complete cold build is desired. This uses the original
pinned compiler, linker, builder, stack inspector, and all original limits. It
does not reuse objects or execute the resulting tensor image. Request path
relocation is explicit and exactly invertible; the expected runtime, units,
toolchain, and resulting image must match the frozen production bytes.
