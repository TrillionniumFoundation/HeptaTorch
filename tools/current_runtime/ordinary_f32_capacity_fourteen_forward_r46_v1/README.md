# Fourteen ordinary F32 forward functions: isolated source capacity capsule

This capsule reconstructs one isolated native source candidate from the frozen
`ordinary_f32_api_conv_frac_adam_r46_v1` parent. It verifies both the complete
82-file parent inverse and the complete earlier six-forward source inverse,
while retaining all 14 client files unchanged.

The actual original cold build completed all 64 object compilations and the
link step. Its measurements are:

| Measurement | Isolated result |
| --- | ---: |
| Complete HIA functions | 4,376 |
| Owning units | 64 |
| External call relocations | 23,973 |
| Native image bytes | 16,764,928 |
| Change in executable sections against the 3e parent | -11,746 bytes |
| Change in native image against the 3e parent | -12,288 bytes |
| Remaining original image allowance | 12,288 bytes |
| Other complete object files unchanged | 63 |

The native SHA256 is
`4270c9229217219cf4261ce4c6b6720e991086a6969781bb648d3d036a086925`.

These are source and cold-build results. This capsule has no new native or
Torch behavioral qualification, inherits no 3,918-case score, and does not
close the separate cumulative image capacity blocker. The fourteen-forward
transformation replaces the earlier six-forward transformation. Its isolated
12,288-byte image reduction must not be added to the earlier isolated
4,096-byte reduction.

## Source changes

Fourteen existing ordinary F32 forward functions share two complete native
helpers in the original SiLU owning unit. The existing six-forward helper ABI
is retained. One complete SiLU word wrapper is inlined into its sole caller so
that two imports unused in the resulting complete unit can be removed. All
4,374 original function owners and typed ABIs remain intact, as do the
original module dependency graph and all 14 hard limits. The resulting SiLU
unit has 170 definitions, 256 signatures and 5,996 instructions.

The capsule contains the complete transformation, all changed before/after
bodies, both new helper bodies, the complete ordered-effect proof, the
complete SiLU inline proof, source patches and their inverses, the original
caller and F32 admission evidence, the previous six-forward reconstruction
metadata, and all 65 expected cold product identities. Softsign's two-parent
record, SELU's phase reads, Round's distinct gradient reads and arbitrary
operation argument, and Square's requires-gradient conversion retain their
original semantics and event order.

## Restore and verify

Keep this directory beside the fixed parent namespace in the repository.
Run with Python assertions enabled and a fresh output directory:

```sh
python3 -I -B -S tools/current_runtime/ordinary_f32_capacity_fourteen_forward_r46_v1/rebuild.py --output /path/to/fresh-output
```

The command verifies exact namespace membership, bytes and modes for this
capsule and the fixed parent, restores the parent package, verifies its
complete source and nine reference-tree inverses, applies this capsule's
complete byte patches, replays the complete transformation and scope checks,
and reconstructs both earlier source trees from the new candidate. It
verifies all old typed ABIs, owners, module dependencies and original limits.
No native program, Torch program, compiler or linker is executed by this
default command.

Use `--parent-namespace /path/to/ordinary_f32_api_conv_frac_adam_r46_v1`
when the fixed parent namespace is elsewhere. A previously restored exact
parent package may be supplied with `--parent-restored /path/to/package`;
the same complete parent checks still run.

For an explicit fresh cold build on Linux x86-64, append
`--build-native`. That uses the original compiler and linker embedded in the
fixed parent package, then checks every object and the final native image
against this capsule's 65 expected identities. It also verifies every
compiler input, process result, relocation count and complete link request.
This optional build does not execute the native tensor runtime or Torch.

## Qualification and history

`COLD_MEASUREMENTS.json` records the original isolated build and actual
object measurements. `PROVENANCE.json` binds the frozen original source,
derivation, admission, effects and independent-review identities.
`HISTORY.json` retains the three unsuccessful earlier nine-forward
admission/diagnostic attempts together with the completed fourteen-forward
source and cold records. Complete original logs remain bound by the internal
handoff; no timeout is converted into a successful qualification.

The source-only public entry point derives from the already published
pure/shared-forward portable framework. Its whole-file reversible changes
are recorded in `REBUILD_WHOLE_INVERSE.json`, and the full original entry
point is retained as `rebuild-original.py`. No memo engine or alternative
source gate is used by this capsule.

`LOCK.json` freezes every other member of this namespace. Additional
historical evidence belongs in a separate namespace so that this exact
membership remains stable.
