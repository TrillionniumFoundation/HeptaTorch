# Common2712 clone and leaf-gradient source integration

This composer joins three independently derived HIA changes on the exact same
common2712 source. It produces 2,763 functions and 9,075,080 bytes with SHA256
`3adb0043d0a77b380db8ba6db16cf1b0040e19b97a50ec9d0abfae3eb44e90ce`.

| Input change | Standalone source | Integration scope |
| --- | --- | --- |
| F64 leaf seed layout | common2713 | Preserve the complete direct dense leaf stride vector when installing the first gradient, including singleton zero strides. |
| Half/BFloat16 clone | common2750 | Integrate the frozen typed clone kernels, retained-gradient support and the two existing graph-collector release sites. |
| F64 CloneBackward | common2724 | Add the F64 clone identity VJP, independent output storage and version, backward traversal and lifetime preservation. |

Each complete original composer runs against the fixed common2712 parent. The
union verifies all three complete outputs, inverses each whole source to the
parent, rejects overlapping replacements and namespaces, and admits exactly
23 replaced functions plus 51 additions. The other 2,689 parent functions are
unchanged. Function counts describe this source image, not PyTorch operator
coverage or contract qualification.

The combined checks inspect all 74 changed or added functions, 883 direct call
ABIs, the full call graph and unchanged external dependencies. They retain the
original read-only validation closures and check 11 additional read-only roots.
The old public route partition is identical except for the precise, pinned
complete body identity of the deliberately extended `rankn_clone_ad_command`
handler at private opcode 60020. No other route fields are ignored.

Cross-component checks ensure that only the two original `graph_collect_since`
release calls enter the typed retention predicate and that its fallback reaches
the current F64 release wrapper. The old F64 backward body remains an exact
renamed alias and the sole seed caller; the seed layout correction therefore
retains the original assignment order and version behavior.

## Reproduce source admission

From the repository root, with the exact parent aggregate available:

```sh
python3 -I -S -B tools/current_runtime/common2712_clone_union_v1/compose.py \
  --parent /absolute/path/to/common2712/aggregate.hepta \
  --output /absolute/path/to/new-source-output
```

The parent has 8,929,615 bytes and SHA256
`5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026`.
`evidence/source-admission-v1.json` is the complete actual source-admission
report, including all three original composer reports. The build wrapper
derives the complete frozen image16 build driver and verifies its full inverse;
compiler, linker, partition, stack, ABI and process checks are preserved.

## Execution status

The complete source composition has passed. This integrated image has not yet
been cold-built or executed against the native or PyTorch reference suites.
No runtime qualification transfers from a standalone input version. The next
required gate is a fresh cold build and comparisons on this exact same ELF for
F64 direct leaves, F64 CloneBackward, typed retained clones and existing F32
overlap behavior. Full PyTorch rewrite and global qualification remain open.
