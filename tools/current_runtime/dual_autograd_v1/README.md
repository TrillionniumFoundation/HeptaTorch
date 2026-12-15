# Native dual autograd on the complete unfold2102 parent

This package composes the existing 217/218 and 220/221 native HIA engines into
one **2154-function** application. It retains the complete expand225,
repeat/tile226 and unfold227 parent. The selected application was cold-built
with the fixed compiler/linker and executed by the original218, branching,
IEEE and new mixed-Owner regressions. This is a bounded integration result;
general autograd and a complete PyTorch replacement remain unqualified.

## Exact sources and native build

| Input or result | SHA-256 | Functions / bytes |
| --- | --- | --- |
| Common2019 | `0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6` | 2019 functions |
| Complete unfold2102 parent | `ba5b32843df5d62b846b7f34de3d43f311bfa5511561d4ba0dea222b543d50ae` | 2102 functions |
| Reconstructed IEEE2071 donor | `0056e0583ec9ab91bf9eed9d016abb2fbeee5d3df357bbf34bc4668655f4015f` | 2071 functions |
| Composed source | `96b2c9b1eaf1ec93d686dda4ec409fafd99310e3d5372c5b5e455c3ea88f2fd9` | 2154 functions; 6,752,979 bytes |
| Actual native ELF | `82de1da5493849ae5393a536727619cd039268a60192a6746fb9388a29654b93` | 8,245,248 bytes |

Cold compilation used 39 units and 40 compiler/linker processes. Every object
was compiled in this build. The application remains below the unchanged
8,388,608-byte admission limit, with **143,360 bytes of headroom**. The linker
input transport uses its existing 32 MiB bound; the application limit is
checked separately and is not increased by this package.

`reconstruct.py` recovers common1988 from the complete2019 input and invokes
the unchanged leaf2012, combined2043, chain2069 and IEEE2071 constructors.
Every intermediate complete-source SHA is mandatory. The donor recovery is
a source reconstruction; its old native qualification is not transferred.

```sh
python3 -I -S -B tools/current_runtime/dual_autograd_v1/build.py \
  --parent build/unfold227-native2102-v1/native/runtime.hepta \
  --source2019 build/source2019-r3/aggregate.hepta \
  --compiler build/fresh-pinned-toolchain/hepta-stack-budget/native/stack-module-compiler \
  --linker build/fresh-pinned-linker32/generator-session-linker32 \
  --output /new/output/dual2154
```

Compiler SHA-256 is
`b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`;
linker SHA-256 is
`8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417`.
The command uses those complete native tools; it does not claim to rebuild
the toolchain itself. Python constructs and validates source. Tensor and
autograd execution occurs in the resulting native ELF.

The composer also accepts the explicitly pinned complete2096 parent, yielding
2148 functions. That alternate image is **not** the native profile qualified
by this package's checked-in local receipt.

## Three complete body aliases

The donor adds 52 function names and replaces nine common bodies. The parent
adds 83 names and changes nine common bodies. New names are disjoint. Exactly
three existing body names conflict:

| Donor alias | Full inherited2102 body installed under that alias |
| --- | --- |
| `tb220_previous_command` | `command` |
| `tb220_previous_base_valid` | `u1542_rankn_adview_base_valid` |
| `tb221_previous_tensor_row_release` | `tensor_row_release` |

Only the declaration name changes in those three aliases. The donor's other
49 added functions, including its IEEE arithmetic and ordered graph release,
remain byte-identical. All 83 parent additions remain byte-identical. The
parent's `private_tensor` and `gradient_shape_matches` bodies retain their
empty-gradient, stride and publication semantics.

`compose.py` checks every common2019 ABI, every imported dependency ABI, all
changed/imported SSA bodies, the complete external dependency set, the exact
shared conflict sets, and both source-prefix/append-region forms. Removing
the declared additions and restoring the declared replacements recovers
both complete parent and donor sources byte for byte. The final qualification
collector independently recomposes the same source/admission and also
recovers complete common2019 in original declaration order.

These inverses establish source preservation. Runtime interoperability is
supported only by the explicit executed cases described below; an inverse
does not prove that every possible mixed graph is valid.

## Same-image evidence

| Gate on this exact2154 ELF | Actual result |
| --- | --- |
| Original218 matrix against 30 archived fixed-Torch records | 44 children; 736 frames; 2,554 Owner reads; 688 snapshots |
| Original full218 raw-capture replay | All44; 734 unique Owners; 32,155,104 rollback bytes |
| Original220/221 shared-branch regression | 12 cases; 84 backward calls; 108 whole-Owner rollbacks |
| Original IEEE regression | 52 cases; 208 backward calls; all65,536 raw16 patterns for each dtype/opcode pair |
| Two independent AD graphs in one Owner | 12 cases; 404 frames; 1,336 Owner reads; 338 complete ownership audits |
| Both engines sharing one leaf/gradient | 8 cases; 356 frames; 1,012 Owner reads; 196 complete ownership audits |

There are 128 actual native children and 3,246 native frames. Pure replay is
an additional read of the44 captured children; it is not counted as new native
execution. All current build artifacts and all selected capture files are
bound by complete-file identities in the collector's report.

The original30 Torch records are rechecked historical evidence. No new local
Torch process was executed for these runs. Branching, IEEE and custom shared
cases use their stated independent dyadic/raw16 expectations. Their model
comparisons are not labeled as fresh Torch differential results. The actual
native execution and the complete original218 raw replay are new.

See `tests/dual_autograd_v1/README.md` and its local receipt for commands,
denominators, report identities and the concrete accepted/refused boundaries.

## Interoperability scope and existing isolation alternative

The shared-leaf cases check alternating finite backward calls through both
engines, identical published gradient identity, clear/rebind through either
entry, public old-gradient survival, private-leaf continuation, final-edge
release, and complete reclamation of all eight ownership tables. A B-created
IEEE gradient remains readable, while finite-only218 rejects accumulation
into it with its original status9 and a byte-identical Owner rollback.

The original217 getter acquires one additional public protocol retain when
the gradient is already public. The original220/221 getter is idempotent.
The new checker preserves that distinction: it verifies the exact encoded
public-count word, permits no other byte to change during a217 reacquisition,
and releases every acquired public reference. Tagged221 roots retain their
own entry restrictions; they are not silently admitted as218 roots.

The concurrently published `unified_autograd_v1` at commit
`689d10f6c12e7a2a83f095eb41347c4014b7fc0a` takes a different explicit contract:
15 shared gateways select a session family and refuse cross-family requests.
Its README and composer were reviewed for this integration. That source
preserves three complete ancestors, but its published observation did not
include the original2077 gate or a new isolation regression. This package
does not import its family selector or transfer its observations. The2154
profile permits the specifically tested mixed cases and retains the original
engine-specific restrictions.

The later isolated-family fix at commit
`5f7ecc23cfec3450ba2c5c2f568c8d72e6409d30` was also reviewed before freezing
this package. It corrects an empty-gradient query that had persisted a
temporary family selector: dispatch now claims a family only after a
successful state-introducing/release operation and full-frame commit. Its
changes are confined to the isolated selector's emitter, gateways, composer
scope and records. Its2166/2185 results remain separate evidence. The2154
source introduces no family selector and contains neither an `ua_` function
nor a literal4088 selector access, so this particular selector bug is not a
shared numerical-kernel fix to import here. That commit does not document a
failure of this three-alias composition. This source inspection and the
executed mixed subset do not establish exhaustive equivalence between the
two contracts or close all boundaries of either candidate.

Remaining restrictions include rank5..64 Half/BFloat16 typed AD, the original
218 finite/depth/Add domain, the original220/221 nonempty contiguous-interval
domain and explicit retained backward contract, and unqualified arbitrary
cross-family graphs. No whole-PyTorch, general DAG, higher-order, GPU or
arbitrary mutation claim follows from this integration.
