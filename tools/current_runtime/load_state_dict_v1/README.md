# Bounded native state copy and default `Module.load_state_dict`

This packet contains a real native copy operation and a default module loader.
It does not implement public `Tensor.copy_` autograd. It does not change the
default runtime or qualify the original35/source33/global acceptance gates.

## Implemented scope

The private operation accepts equal-shape, equal-dtype F32/F64 tensors from one
TensorSession, rank 0–4, with at most 256 elements. The destination is an ordinary
contiguous leaf; a registered Parameter may retain `requires_grad=True`. The
operation executes without recording an AD edge and preserves the destination
Tensor, public handle, Storage and Version identities, gradient binding, and all
descriptor metadata. It writes data through the existing native typed accessors
and calls the existing version increment once, including for empty and self
copies. No descriptor replacement, temporary requires-grad switch, host tensor
reconstruction, per-element public `tset`, or direct Version write is used.

The source may use admitted native strided layouts. Same-Storage copies require
the same data address and the same shape and strides; other overlap is refused.
Both handles, bounded dtype/rank/count, geometry, shape, overlap, Version capacity,
and every source/destination address are checked before the first store. Cross
session inputs are rejected by the existing client handle contract before the
private command is transmitted.

The exact private command is `(3, 60126, destination, source, 0, 0, 0, 0)`.
Reserved words, live handles, and same-frame reference resolution remain checked.
The command prefix and the narrowly selected complex-guard prefix preserve every
old block byte. Three new helpers reside in unit27; only units27 and28 change.

`Module.load_state_dict` loads ordinary parameters and persistent buffers,
recurses through the existing module registry, reports missing and unexpected
keys, preserves successful earlier key copies when a later key fails, and
returns `_IncompatibleKeys` for successful strict/non-strict calls. It preserves
the upstream scalar-target/checkpoint-[1] compatibility using an actual native
alias. `assign=True`, casts, devices, lazy/meta state, loading hooks, extra-state
protocols, and general public copy AD remain outside this bounded implementation.

Only `_tensor.py` and `nn.py` change in the frozen 12-module client. The complete
whole-file/AST inverses preserve all earlier methods, classes, hooks, and modules.
Integration with later live clients must apply these additions without replacing
unrelated later functions.

## Actual observations retained

| Recorded population | Result | Native sessions | Complete frames |
| --- | ---: | ---: | ---: |
| Original live client / 791d baseline | 0/74 strict Torch comparisons | 74 | 10,539 |
| First copy candidate / 82b3 | 74/74 strict comparisons | 74 | 11,071 |
| New-identity 82b3 boundary baseline | 15/18 controls | 18 | 733 |
| Final b653 candidate | 74/74, 22,003 strict fields | 74 | 11,071 |
| Final b653 native boundary controls | 18/18, 182 checks | 18 | 766 |
| Final cross-session refusal | 1/1, zero private copy commands | 2 | 39 |

All 260 complete sessions / 34,219 frames are replayed by the default public
entry. The current accepted populations are 93 cases / 94 sessions / 11,876
frames. Historical failed populations remain failed under the unchanged
comparison policies; they are not counted as current success.

The unique fixed PyTorch 2.15.0+cpu reference contains the original 74 observations:
60 returned operations and 14 recorded exceptions. It was executed once with
the pinned interpreter/environment and finite lock. All source, request, streams,
terminal evidence, full observations, environment records, and transport SDKs are
included. Public verification consumes that recorded reference; it does not run
Torch or install it. Raw values, layouts, versions, flags, aliases, object
identity, cleanup and exception classes are compared exactly. Full error
messages are retained but are not the equality policy.

### Explicit historical custody gap

The first 18-case native capture returned exit 0 with 688 frames and 14/18
reported controls, but its complete rootfs traces were lost in an environment
reset. Its original request, stdout/stderr and terminal survive. The packet
preserves this gap explicitly and does not claim that those 688 frames were
restored or replayed. A separate unchanged-expectation, new-identity 18-case
baseline and successor retain complete traces. The later observer only omits an
unsupported complex `.grad` query and marks that omission explicitly; all
original control inputs/status expectations stay unchanged.

The first publication compression attempt hit its recorded 180-second deadline.
Its full partial archive and controller records remain included. A new lossless
compression preset was used; original bytes, modes and identity checks were not
weakened. This was not a source, compiler, native, or Torch failure.

## Source and build identity

Final runtime: 12,361,010 bytes,
`b89424a49fbf421ab789d5c48968928439acb8a928eb0d0a3c3dfa06b2bdaba4`.

Final manifest: 6,449 bytes,
`0fdeb870c72faaeba8da9c287546525ac1511c1fd2a594c0f85da604ed86548a`.

Final native image: 14,295,040 bytes,
`b653b886653c8bfdecb0424053785699b0c9c38c555af208f61f274dcce217c6`.

Final build receipt: 49,020 bytes,
`32af64aa37ae840b1c1ab3598c084045841aee53709c6bb6b1f8343b459061ad`.

Both recorded cold builds contain all 32 actual tools, 31 objects, complete
stdout/stderr, source snapshots, linker request, image, toolchain and 37 input
identities. The unchanged builder and stack inspector independently check every
object and the full stack graph. The final candidate has 3,832 functions and
32,562 external calls, 58 above the capacity22 basis. All 14 original limits are
unchanged. This standalone budget is not transferred to another source merge;
any combined candidate needs a fresh full count and admission.

## Portable verification

From this directory, with standard-library Python and assertions enabled:

```sh
python3 -I -S -B verify.py --output /absolute/new/loadstate-replay
```

The output directory must not exist. The reader verifies every public file and
part, reconstructs the complete CAS, restores every original byte/mode under new
physical identities, regenerates the old and final HIA candidates and Python
client, verifies the complete source inverses and 33 source products per
candidate, reinspects both 66-product cold records, and executes the frozen
offline wire/observation/strict comparison readers. It starts no compiler, linker,
native Tensor executable, or Torch. `--restore-only` is available for obtaining
the exact original files without the subsequent offline checks.

Historical identity ledgers remain intact. Restored identities are separately
recorded and are never substituted for the identities of the actual executions.
No source or expectation is rewritten to make an old failure pass.

The loader follows the fixed official PyTorch `d0f2af8` source cited in the
included audit and full upstream files. The upstream license is included as
`PYTORCH_LICENSE` and in the complete original evidence.
