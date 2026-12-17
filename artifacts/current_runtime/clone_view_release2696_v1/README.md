# Portable clone/view release2696 cold build

This capsule contains the complete frozen HIA aggregate, native toolchain, source build tools, and original native products for the clone/view lifetime implementation.

| Item | Exact scope |
| --- | --- |
| HIA aggregate | 8,951,677 bytes; SHA256 `2d4c1bc3e5625eceef39f07e37349c5d2cb8ecc1934be05de29ba33e0e32377a` |
| Native ELF | 10,362,880 bytes; SHA256 `3091037b375bf81ec65bf96112b720bcac6f6fae0ee52a612e7621ccad86afd0` |
| Frozen capsule | 234 complete original files with their original modes |
| Compilation | 2,696 HIA functions in 53 units; 54 native compiler/linker processes |
| Byte comparison | All 166 new native products equal the original products |
| Platform | Static Linux x86_64 ELF; included native compiler and linker |
| Math profile | Explicit Intel L9 sqrt and shared VML evaluation profile inherited from common2662 |

The implementation fixes normal rank5–64 clone/view graph release by retaining the validated view/base lifetime through ordered tensor destruction. Its source and complete parent inverse are published in commit 8b3362884844745526d6fbde66678df7294c53ee. The complete paired original cold builds are retained in commit 4950f0514923252cf43a7364532dd98c08d8af7d.

## Rebuild

Choose two new, separate directories on Linux x86_64 and run from the repository root:

```sh
python3 -I -S -B artifacts/current_runtime/clone_view_release2696_v1/restore.py --output /path/to/new-capsule
python3 -I -S -B artifacts/current_runtime/clone_view_release2696_v1/rebuild.py --capsule /path/to/new-capsule --output /path/to/new-build
```

Restoration validates the full pinned manifest, one complete XZ stream, the exact tar member population, every original byte, and every original mode. Rebuilding partitions the actual HIA aggregate, invokes the included native compiler and linker, compares all 166 products, and rechecks every input. Every project input must remain inside the restored capsule or the new partition output. Historical source-composition reports retain their original absolute paths; their complete parent evidence is in the separate 463-file archive.

The dedicated GitHub workflow records the exact commit and runner, performs this cold build in a clean directory, and preserves the complete restored inputs, fresh products, and process records as an Actions artifact. It uses read-only repository permissions and does not cancel a running qualification when another commit is pushed.

## Qualification boundaries

The capsule and local cold-build records establish aggregate-to-native reproducibility. The fixed image's mixed40, chain168, direct720, and normal typed-family numerical executions are separate qualifications; their results are not inferred from compilation. The frozen capsule manifest records its creation-time CI state, with later actual CI results published separately. Full PyTorch acceptance remains HOLD.
