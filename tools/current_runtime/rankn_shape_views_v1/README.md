# Standalone HIA rank-N singleton-axis views

Opcode 161 adds `unsqueeze`, `squeeze()`, `squeeze(dim)` and `squeeze(dims)`
over the exact 1,488-function index-view parent. All operation bodies are HIA.
The parent is preserved by a complete byte-for-byte inverse: only its outer
dispatcher changes, all other 1,487 functions remain unchanged, and ten named
functions are added. Python only composes, builds and checks records.

| Identity | Value |
| --- | --- |
| Core functions / compilation units | 1,498 / 28 |
| Complete HIA source bytes | 4,809,789 |
| Source SHA-256 | `7213ed7333b395dbe0eb6ee52214bb535cc5823ae95435423b4d632e27f05699` |
| Native ELF bytes | 6,184,960 |
| Native ELF SHA-256 | `e01eedbe9949b8444f13354a9c688d1fc5057892eec0fb6bd110edf540f02f61` |
| Partition manifest SHA-256 | `ebbb3ab33421caa195da79e7ba800f595a415a1b37f6dd6ad1cd7a5399761baa` |
| Parent source SHA-256 | `0da2dedb3287db273dad5694a7856c000f8541026495960e2be2208201139048` |

The source and output tensor domain is CPU, no autograd, strided F32, Bool, I64,
F64, F16 and BF16, with rank at most 64. Successful unsqueeze consequently
accepts source ranks 0–63. Results are genuine views with private shape/stride
geometry, shared Storage/Version and a retained original root. Scalar and no-op
squeezes also produce fresh view descriptors. [PROTOCOL.md](PROTOCOL.md) records
the argument and ownership rules.

## Build and qualification

The complete source inverse, frozen standalone cold build and strict reader of
all 28 compiler processes plus the linker have passed. Use new output paths:

```sh
python -I -S -B tools/current_runtime/rankn_shape_views_v1/build.py \
  --check-only --output /absolute/new-source-check
python -I -S -B tools/current_runtime/rankn_shape_views_v1/build.py \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session --output /absolute/new-cold-build
```

The actual pinned CPU Torch reference completed **1,642 ordinary inputs and
159,598 calls**, including 136,966 successful views and 22,632 ordinary API
exceptions. Inputs cover every rank from 0 through 64, six dtypes, contiguous,
gapped, zero-stride, overlapping, empty and channels-last layouts. Source sizes,
strides, offsets and storage extents are each at most 4,096; successful
unsqueeze output ranks stay within 64. The executed collector preserves raw
physical/logical bytes, original base identities, versions, exact errors,
source hashes, original process streams and loaded pinned package identities.

The complete native matrix and independent whole-Owner replay have passed:
103 native children, 30,945 frames, 55,116 complete Owner observations, and
all 1,642 public-root release / retained-view / final-reclamation lifetimes.
The source and small result checkpoint is recorded under
`evidence/rankn-shape-views1498-native-20261212/checkpoint`. Its manifest lists
the complete large raw records as external dependencies until their separate
archive is published; this checkpoint alone is not a self-contained replay bundle.

This source profile keeps `runtime_qualified: false` for broader promotion;
the finite ordinary-input qualification does not close the full regression gate.
The default runtime is unchanged. Autograd, other devices, direct rank-N mutation,
full PyTorch coverage, and upstream malformed geometry behavior are outside this
qualification. This is an unfinished rewrite.
