# Rebuild and execute the IEEE640 HIA candidate

This entry reconstructs the fixed IEEE operation-order candidate from three published packages, compiles every unit with the original toolchain, and executes the frozen 640-case matrix on the newly built image.

## Run

Use Linux x86-64 and Python 3.11 or newer, from a repository checkout containing the three pinned packages:

```sh
python3 -I -S -B tools/current_runtime/complex_ieee640_reproduce_v1/build.py \
  --output /absolute/path/to/new-ieee640-run
```

The output directory must be new and outside the published input packages. The executable is `native/heptatorch` within that directory. `report.json` records each actual phase, the complete image identity and the numerical result. Each phase preserves its request, stdout, stderr and terminal record under `stages/`.

Use `--checkout /absolute/path/to/repository` when invoking the script from another location. `--build-only` performs source reconstruction, the complete cold build and the independent native-product reader, then stops before the Tensor matrix.

## Complete path

The input index binds all 840 files in the complete complex-scalar evidence packet, the whole-function capacity packet and the IEEE operation-order source packet. It verifies every file's complete bytes, Git object identity and mode, and reconstructs each exact namespace tree.

The command restores the complete v9 originals and checks their source/native records, reproduces the capacity partition and its original controls, then regenerates the one-function IEEE repair and reruns its finite model. It cold-compiles all 31 units and links them using the unchanged original compiler, linker, builder and stack inspector. All 14 resource limits remain. It compares all 31 object identities with the earlier cold and independently reads all 66 new products.

The final phases restore the complete 648-file output tree of the already frozen Torch640 capture, execute the unchanged native worker with the ten frozen Python binding files, and run the unchanged independent comparer against every new native frame. The fresh subject record changes only the build-receipt identity; source, image, fixture, worker, comparer and binding identities retain their fixed meanings.

## Fixed subject and comparison

| Item | Value |
| --- | --- |
| HIA source SHA256 | `dfa963f4196171850ac710d23aa2652106493438875275e83ebffb610db966c6` |
| Manifest SHA256 | `dc830547d1c778549b0f9748d364d96b8338a9cf84a1fff10c17d1f50470e08b` |
| Native image SHA256 | `4f7f605fa9299400c97b58803b7b21d1e29ac0c8ebcd289ed630f434bec2b1e0` |
| Native image bytes | 13,950,976 |
| Frozen fixture SHA256 | `312271e8c2c7b3e612bee493c13d1566947c8be6d68f5c3479ff50bc5782b353` |
| Expected complete matrix | 640 cases, 20,480 native frames, 1,280 output components and 13,440 metadata comparisons |

The pre-observation policy checks exact component classes and finite/zero/infinity signs, with at most four ULPs for finite values. NaN words remain available, while NaN sign and payload are outside the comparison policy. The original failure records and rejected arithmetic model remain in the pinned source package.

The reference is the existing PyTorch 2.15.0+cpu capture at upstream revision `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. This command does not run or require an installed Torch distribution. The reference archive contains the complete recorded capture output; installed-distribution qualification remains separate.

## Scope

The resulting execution qualifies this fixed no-AD real-tensor/complex-scalar matrix on the actual rebuilt image. Source33, original35, global owner qualification, a strict paired admission and all complete-subsystem gates retain their own requirements. The default runtime remains 3844 / HTOPT067.
