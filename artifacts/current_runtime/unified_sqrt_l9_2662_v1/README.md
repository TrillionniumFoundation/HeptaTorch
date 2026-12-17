# Actual shared2662 HIA/native capsule

This package contains the complete 8,800,562-byte HIA aggregate and the matching 10,219,520-byte x86-64 Linux ELF, the exact native compiler and image16 linker, all 160 original first-cold-build products, both original build reports, the complete 20-stage source admission, all nine full reader reports and the original builder/helper sources. The original second-cold-build product inventory is identical. This is an explicit Intel L9 sqrt evaluation profile with shared VML math; it does not select a profile automatically.

From this directory, with Python 3.12 and the XZ-capable standard library:

```sh
python3 -I -S -B restore.py --output /absolute/fresh/capsule
python3 -I -S -B rebuild.py --capsule /absolute/fresh/capsule --output /absolute/fresh/rebuilt
```

The restorer checks the entire manifest, one complete XZ stream, every regular tar member, SHA-256, length and mode before reporting success. The restored implementation is `runtime/aggregate.hepta`; the actual executable is `native/heptatorch`. Fixed compiler and linker snapshots are in `native/toolchain/`. The ELF has no interpreter or dynamic segment. It is the project native protocol executable; no Python tensor API compatibility claim follows from having an executable.

The independent fresh build partitions all 2662 HIA functions into the original 51 units, runs the included original builder and fixed native toolchain, and requires all 160 products to match the original build byte for byte. The new build checks every project input is inside the restored capsule or its freshly generated source partition. It does not need the original `/data` paths for aggregate-to-native rebuilding.

Historical reports and the complete source composer/reader are retained without editing their absolute paths. Replaying all twenty historical composition stages still requires their full parent/donor evidence. The portable native rebuild is a separate claim from that historical lineage replay. Fresh numerical gates are published separately against the exact source and ELF identities. This package does not transfer old-image results, qualify AMD behavior, promote the canonical/default image, close the original35 acceptance gate, update the coverage registry, or claim independent CI or a full PyTorch rewrite.

Manifest SHA-256: 9cd0daea5d731495962fa0ae9784e81fc42aac465e321efde977a7248e52dfc2

Source SHA-256: 7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853

ELF SHA-256: 631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de
