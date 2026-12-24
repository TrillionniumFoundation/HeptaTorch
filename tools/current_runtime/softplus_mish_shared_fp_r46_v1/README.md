# Softplus and ordinary F32 APIs: shared floating-point entries

This frozen source package retains Softplus and the completed ordinary F32 APIs and autograd repairs from its parent and removes duplicate implementations of nine scalar F32 entries. Each existing entry delegates with the same ABI to the complete, byte-equivalent software F32 function already present in the lower shared unit.

The nine entries are `addf`, `subf`, `mulf`, `divf`, `fmaf`, `fromu`, `negf`, `packf` and `shrjam`. Original function owners, every other function body including F64 bodies, all fourteen client files, the compiler, linker, verifier and all fourteen build limits remain unchanged.

## Actual qualification

The independently cold-built image has **16,723,968 bytes** and SHA-256 **c92e25e5b4143e556b7742f6e76742cbee25561c423a68f2319dc227da4d36fa**. Its parent has 16,756,736 bytes. The actual image reduction is **32,768 bytes**, leaving **53,248 bytes** below the unchanged 16,777,216-byte image limit. The nine entry symbols shrink from 32,830 to 1,206 text bytes; image alignment accounts for the different total saving. Only the unit containing those entries and the final image differ among the 65 cold products. The other 63 objects are byte-identical, after a complete cold rebuild.

All **1,848 fixed cases** were executed on this exact image: Softplus 200, Mish 152, Hardtanh/ReLU6 252, LeakyReLU/Threshold 324, the bounded existing messages 42, normalization 494, and four existing normalization/Hard activation populations totalling 384. The 494 includes 28 configuration-only cases. The other 1,820 cases have fresh wire replays. Ownership evidence consists of 1,778 ordinary sessions plus 168 audit events across the bounded messages population. Original cases, references, comparers, numerical policies and error checks were preserved.

These are qualifications of the named image and populations. They do not establish completion of the whole PyTorch rewrite. Full behavioral records remain separately indexed by `QUALIFICATION.public.json`; the source namespace is frozen and contains no expandable history archive.

## Restore and verify

Run from this directory, choosing new output directories:

```sh
python3 -I -B -S restore_source.py --output ./restored-source
python3 -I -B -S verify_source.py --root ./restored-source --output ./source-verification
```

The archive contains the complete current 82 source files and 14 client files, four complete source/client parent trees, whole-function inverse material, and the pinned native compiler and linker. Content-addressed blobs avoid storing identical content repeatedly. Restoration checks every namespace member, shard, complete decoded extent, blob, member and file mode, and refuses an existing destination.

Verification runs the unchanged source builder's real dependency and capacity gates, checks all owners and ABI signatures, validates the full closed F32 algorithm renaming, and actually reconstructs each parent from complete function bodies and module framing. The four parents are the immediate Softplus/Mish mother, its combined Mish and ordinary-API parent, its Softplus donor, and its common ordinary-API parent. It also checks that all fourteen current client files match the immediate mother byte for byte.

## Rebuild the exact native image

The bundled toolchain consists of Linux x86-64 executables. Use a compatible Linux environment with Python 3. No compiler download, PyTorch installation, GPU or privileged operation is required for source verification or cold rebuilding.

```sh
python3 -I -B -S REBUILD_SOURCE.py --output ./independent-build --build-native
```

This restores a fresh source tree, verifies all four inverses and invokes the original builder for all 64 objects plus the link process. It checks every resulting ELF product against the recorded full-byte pin and independently reconstructs the complete link request and relocation count. The final native image must match the SHA-256 above. It does not run or transfer behavioral test qualification.

To use an already restored and unchanged tree, add `--root ./restored-source`. Omitting `--build-native` performs restoration and complete source/inverse verification only. Full command output and a structured report are retained in the selected output directory.

## Frozen namespace

`NAMESPACE.json` defines the exact public membership of this source package. Do not append unrelated evidence or build output inside this directory; use a separate sibling directory. Metadata uses relative paths, and the decoded package is scanned for private workstation paths and network literals. Internal full evidence retains the original byte identities identified in the public indexes.
