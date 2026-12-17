# Portable typed clone2732 HIA build

This package restores the complete 2732-function HIA runtime, original native toolchain and project sources into a new directory, then rebuilds all 53 units and compares every one of the 166 products byte for byte. All project inputs must resolve inside the restored capsule or its freshly produced source partition.

The aggregate HIA is 9,043,306 bytes with SHA256 42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea. The resulting static Linux x86_64 ELF is 10,448,896 bytes with SHA256 db4350607cae8c26f327fd92186af41de16ede6717f213f7c343e0ff26c743df.

The capsule contains all 244 original files, totaling 67,085,975 bytes. Fourteen text transport parts decode to the single exact XZ stream; the complete manifest, every part, whole XZ/TAR, every file body and original permission mode are checked. The included module compiler and linker are native tools. Python coordinates restoration, partitioning and process verification.

## Run

Use Python 3.12 on Linux x86_64 and new output directories:

    python3 -I -S -B artifacts/current_runtime/typed_clone2732_v1/restore.py --output /tmp/typed2732-inputs
    python3 -I -S -B artifacts/current_runtime/typed_clone2732_v1/rebuild.py --capsule /tmp/typed2732-inputs --output /tmp/typed2732-build

The completed root cloud build executed all 54 compiler/linker processes, preserved complete stdout/stderr and EOF checks, and reproduced all 166 products including the entire ELF. It used only the text transport parts in a fresh package directory. The separate GitHub workflow performs another independently observed cold build from the committed package and saves all original inputs and fresh outputs.

## Provenance and scope

These originals were recovered from the successful independent normal4 CI run 49965892419. The complete official ZIP digest and every one of its 2,293 original file bodies were verified. Repackaging the selected build inputs reproduced exactly the previously captured capsule: manifest 102,503 bytes / SHA256 39c5149ae06e4cd2dc4d8f3fd845ce13b9f6be5e567183d132362f2c19eab90d and XZ 5,182,572 bytes / SHA256 f853abad2ee1c815d719a91e9d1531bc7a98312d82fa9d7d62666018a964175d.

The restore and rebuild entry points retain complete inverses to the original 2696 portable scripts. HIA bytes, compiler bytes, runtime Owner definitions and numerical expectations are unchanged by packaging. The inherited math profile is explicit Intel L9 sqrt and shared VML math; automatic CPU selection is not part of this capsule.

The four captured normal typed-clone cases and their independent complete replay are published separately. This cold-build gate does not execute additional tensor numerical cases or qualify retained48, another image, the default runtime, or the full PyTorch rewrite. The earlier local build session interrupted by executor loss remains an unconfirmed historical session; this is a new complete build from independently recovered CI originals.

Local output coverage in this commit includes the entire authoritative outer terminal, complete stdout/stderr, the exact executed wrapper, and whole-file pins for its stage reports. The GitHub workflow preserves the full fresh input/output tree for its independently observed run.
