# Ordinary CPU F32 Conv2d: complete HIA source and 300 recorded qualifications

This package contains the complete 4,355-function, 64-unit HIA candidate and the 14-file Python client that were used for 300 actual CPU F32 Conv2d qualifications. The native image is 16,777,216 bytes, SHA-256 `365c5dddb9e12fffd21c59a4c7a5ed1e9ac3bb37ba588dbccde553c6370cd789`. All 300 original cases, 300 Owner audits, and 300 complete wire replays passed. The recorded comparisons preserve the unsuccessful baseline and earlier candidates as well.

## Implemented behavior

`heptatorch.functional.conv2d` and `heptatorch.nn.Conv2d` expose the HIA convolution and retained autograd graph for CPU float32 rank-three and rank-four inputs. The change implements bias-only gradient tracking, batched and unbatched public graph metadata, native SqueezeBackward1 provenance for an unbatched result, module initialization and representation, and single-term multiplication with its signed-zero behavior. It preserves the existing reduction order for multi-term convolution. Gradient versions and storage relationships come from the native graph.

The public API accepts integer or paired stride, padding and dilation, groups, and optional bias. `padding='valid'` and symmetric `padding='same'` are exposed; asymmetric same padding and nonzero padding modes remain unsupported. This candidate requires an explicit TensorSession. Other dtypes, accelerator backends and complete PyTorch Conv2d compatibility remain outside this 300-case qualification.

## Frozen population and comparisons

| Population | Cases |
| --- | ---: |
| Functional convolution with bias | 96 |
| Functional convolution without bias | 48 |
| Repeated backward | 12 |
| Saved tensor mutation | 64 |
| Released parents | 12 |
| No-grad execution | 4 |
| Module forward and backward | 16 |
| Module initialization | 16 |
| Functional errors | 16 |
| Module configuration errors | 16 |
| **Total** | **300** |

The original numeric rule uses float32 absolute and relative tolerances of 1e-6. Signed zero and special values retain their original bit-sensitive comparisons. Shapes, strides, dtype, offset, leaf and requires-grad flags, versions, native gradient-node names and held object identity retain the original exact rules. Error cases compare exception classes; complete messages remain diagnostic evidence. Initialization checks shape, version, finite values and bounds, without claiming identical random draws.

The observer's v2 change explicitly releases the module default generator after tensor teardown, then checks the same eight Owner tables. All 300 Torch semantics and all 300 baseline semantics and wire records were shown unchanged by that observer correction. The original worker, correction record and transition proof are included.

| Image stage | Passing cases | Owner | Replay |
| --- | ---: | ---: | ---: |
| Original 4b2f baseline | 0 | 300 | 300 |
| First Conv2d candidate | 164 | 180 | 300 |
| Second Conv2d candidate | 271 | 300 | 300 |
| Current candidate | 300 | 300 | 300 |

The third source candidate's compiler failure is retained in the history. The final candidate corrects the new squeeze handler's SSA naming; it passed the complete build. The archive includes 7,797 current reference and candidate evidence files and 85,971 request frames with complete response bytes. Binary request and response records remain byte exact. Publication projects private host and filesystem identities in metadata and rebinds only the top-level plan identity; all case semantics are checked unchanged and the original comparator is copied byte for byte.

## Complete source and reproduction

`source-shards/` is a compressed, content-addressed archive. `SOURCE_BUNDLE.json` pins every shard and decoded payload. `NAMESPACE.json` fixes this public directory's file membership, bytes and modes. The archive contains all 82 source/build files, all 14 client files, both pinned build tools, the complete published 4b2f foundation, source edit inverses, controls and observation records. Visible `changes/` files expose every changed or added HIA function and all three client diffs.

Run these commands from this package directory with Python 3 on x86-64 Linux, using new output directories:

```sh
python3 -I -B -S restore_source.py --output /work/conv2d-restored
python3 -I -B -S verify_source.py --package /work/conv2d-restored --inverse-output /work/conv2d-inverse
python3 -I -B -S verify_qualifications.py --package /work/conv2d-restored --output /work/conv2d-comparisons
python3 -I -B -S REBUILD_SOURCE.py --package /work/conv2d-restored --output /work/conv2d-cold
```

The source verifier reconstructs the complete immediate 4b2f parent and runs its original verifier for four additional complete parent trees. It checks all old owners and typed ABIs, module dependencies and all 14 original limits. The qualification verifier recomputes every original 300-case comparison, including all historical failures, reads every evidence file and checks complete recorded wire equality and Owner replay results. It does not run Torch or claim new behavioral observations. The cold builder freshly builds all 64 objects and links the runtime; all 65 products must match the qualified image byte for byte, with 24,075 external relocations and the full linker request reconstructed.

## Remaining integration work

The qualified image exactly reaches the existing 16 MiB image limit. No limit has been raised. Integrating Conv2d with the independent Adam, Dropout and newer Frac candidates requires additional capacity work and fresh tests of the resulting image. The foundation's activation results are retained as history and are not transferred to this Conv2d image. This package does not promote the default runtime or change the full PyTorch acceptance registry, whose state remains HOLD.
