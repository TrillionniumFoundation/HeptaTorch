# F64 Linear and complex reshape: one fused program and 519 fixed sessions

This namespace preserves the completed fusion of the bounded F64 Linear,
F64 DAG/reduction, component-constant, and complex reshape implementations.
All 519 native sessions below ran against the same source, ELF, and eleven
Python modules. The numerical, layout, alias, lifetime, error, and RNG-state
comparisons retain their original fixtures and policies.

The public command restores the complete selected source/build/recorded-input
closure, rebuilds the source from its exact inverse, verifies every recorded
cold-build product, and runs the original offline readers. It does not execute
the ELF, compile another image, or acquire a new Torch reference.

```sh
python3 -I -S -B tools/current_runtime/nn_linear_complex_fusion_v1/run.py \
  --output /an/unused/output/directory
```

Use an unused output directory. Python and its standard library are sufficient
for the default entry. Source parsing and restoration need temporary disk and
memory; a process killed by the execution environment is a failed invocation,
not a successful replay. All generated requests, stdout, stderr, terminals,
restoration identities, and reports remain below the selected output directory.

## Exact program and client

| Product | Bytes | SHA-256 |
|---|---:|---|
| Complete runtime | 12,347,960 | `6120f4f22f1cf22a50db53d165390e4193597d3645408caf6bfcdf6dc7672066` |
| Manifest | 6,388 | `81cebec2c9aa40bad64c9059cb44f879137c661061cdb9ad8ccfe2439f7c83bf` |
| ELF | 14,278,656 | `791dffd64233d11c43c6386660cc9a52d504913a2bed4bdce8ad02c305522545` |
| Original cold-build report | 49,052 | `92665113df7f079fa68dac41cd050cf2c114fc7462189420f6166d3f8858cbff` |
| Tested `nn.py` | 41,576 | `82cb2c5053d0e4153258ab51c796614ea942330cf8f4992d0d5d48066c887c15` |
| Tested `_tensor.py` | 46,796 | `18e1c19b809df50b2ea25ca3e7ed2d05131c9077b104cfbf58708de3e11365ff` |

The source contains 3,829 projected functions in 31 units, with 32,614 external
calls. Relative to the complete `ecb3da6b…` v6 source, this fusion changes exactly
two whole bodies (`complex_command_refusal_v1` and `shape_transform`) and adds
`complex_shape_clone_contiguous_v1`. The other 3,826 old bodies remain byte
identical. No function is relocated. The complete runtime, old manifest,
changed units, imports/exports, and unchanged units are checked in both
directions. All fourteen original source/build limits and both toolchain
executables remain unchanged.

The original cold build completed all 32 tool processes with zero exit status,
both EOFs, and no stderr. The default reader independently consumes all 31
complete objects and their source requests, the complete linker request, the
ELF, both toolchain snapshots, and all 37 recorded inputs. It reconstructs the
entire linker request and reinspects the 31 objects with the original stack
inspector. These are recorded-product checks, not a new cold-build claim.

The tested client starts with the complete `b196ecc5…` main `nn.py` and replaces
only `_linear_uniform`, `_linear_parameter`, and `Linear`. The other ten modules
are byte identical to that main client, including its Module-target, Sequential,
Flatten/Unflatten, and complex-shape changes. The package includes the complete
before/after files and the exact three-segment whole-file inverse. Later main
changes must be composed explicitly; this namespace does not update live files.

## Fixed populations on the fused image

| Population | Sessions | Recorded frames |
|---|---:|---:|
| F64 Linear | 46 | 3,479 |
| F32 Linear, plus two separately labelled F64 diagnostics | 44 | 3,125 |
| Shape modules | 113 | 3,392 |
| Complex reshape successor controls | 14 | 554 |
| F64 DAG | 64 | 8,363 |
| F64 reductions feeding the DAG | 65 | 5,030 |
| Separately frozen RNG successor population | 18 | 1,358 |
| Component constants, including Saved/error and gradient versions | 40 | 5,954 |
| Component views | 50 | 2,678 |
| Complex fill reference population | 44 | 1,338 |
| Complex fill controls | 21 | 481 |
| **Total** | **519** | **35,752** |

The three portable groups cover 217/10,550, 147/14,751, and 155/10,451
sessions/frames. Each reconstructs every recorded request and response, applies
the existing observation logic, consumes the complete streams, and checks the
native session terminals. Comparisons preserve complete original Torch reports;
the RNG successor checks exact words and complete 5,056-byte states. The F32
reader continues to count its 42 F32 cases separately from its two F64 scope
diagnostics. No assertion is relaxed to make these totals pass.

This is finite functional evidence for the implemented, bounded domains. It is
not a theorem for arbitrary graphs, owner layouts, dimensions, or concurrent
mutation. The F64 Linear graph and lifetime restrictions remain those enforced
by the native implementation. There is no Python numerical fallback.

## Recovery and retained failure boundaries

An executor replacement removed the earlier rootfs expansion. The complete
49-file source and 111-file cold capsules had already been preserved. They were
decoded and compared in full, including file modes, into a new physical tree.
The old device/inode/timestamp records remain observations of the old execution;
they are not assigned to the new files.

The first post-build full product/stack readback report files were not recovered
from the old rootfs. Their original requests, stdout, stderr, and successful
terminals remain. This entry produces new complete readback reports from the
preserved source and cold bytes, and labels them as new executions.

The first shape113 offline invocation used the wrong group-schema name and
failed. Both complete group files, their exact one-literal inverse, and the
original exit-1 record remain. The correct schema passed the unchanged reader;
the native capture was not repeated.

The historical earlier RNG18 fixture gap remains explicit. The successor18 here
is a separately frozen population with its own reference and full records; it
does not reconstruct the missing historical IDs. Likewise, this new fusion155
has one successful physical epoch and does not overwrite the earlier v6
outer155 UNKNOWN or partial21 history retained by the v6 package.

Transport deduplication removes duplicate stored bytes only. Every logical
selected file is restored with its exact content and mode. Nested portable
capsules include their complete member indexes and original readers. The file
selection is fixed before sealing and excludes the publication directory itself
and private operator SDK. Original finite reference records are included;
complete installed-Torch-distribution qualification is not asserted.

`source33_qualified`, `original35_qualified`, `default_promoted`, and
`full_rewrite_complete` remain false. Global owner/allocator obligations and the
unchanged original admission gates are not closed by this packet.
