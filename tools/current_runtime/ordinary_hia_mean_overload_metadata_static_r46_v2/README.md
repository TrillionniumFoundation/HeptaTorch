# HIA Mean overload, saved metadata and leaf handle lifetime

This package contains the completed bounded float32 Mean change and its full verification inputs. The HIA implementation distinguishes an omitted dimension from an explicit dimension or `None`, preserves saved dimension metadata, and exposes the corresponding `MeanBackward0` or `MeanBackward1` graph node. The supported native contract has rank at most 4 and at most 262,144 elements.

The Python client preserves the observed calling conventions and error text for 44 recorded reference calls. A native execution exposed a cached `AccumulateGrad.variable` lifetime error: command 117 returns an already-public leaf handle without increasing its public reference count. The repaired client keeps that cached handle alive and preserves the finalizer for newly wrapped handles. The HIA image is unchanged by this client repair.

## Reproduce

With CPython 3.12 or newer, run:

```sh
python3 -I -B -S tools/current_runtime/ordinary_hia_mean_overload_metadata_static_r46_v2/replay_local_static.py --output /tmp/heptatorch-mean-static
```

Choose a fresh output directory. The command checks every package member, complete source transformations and their inverses, all 14 client files, the original ELF reader and recorded objects. It executes the unchanged original client test with all 44 calls and 572 checks. It also verifies the stored native run, its 709 individual checks, protocol frames and durable process records. The offline replay executes neither the native image nor PyTorch.

## Verified changes and measurements

- Two HIA functions changed; all other 114 functions in the affected owner are byte-identical.
- The owner retains 116 functions, 244 signatures, 1,654 blocks, 7,363 instructions and 983 external calls.
- The existing dead-parameter projection removes 434 internal parameters with a complete inverse.
- The recorded native object grows by 2,467 text bytes and 2,520 total object bytes, remaining below the original object limit.
- The complete 64-object image is 16,433,152 bytes, leaving 344,064 bytes below the original image limit. All 14 build limits are retained.
- The final 82 source files and 14 client files are explicitly bound. The full source still contains 4,415 functions and 24,227 external calls.
- The actual repaired native diagnostic completed 40 successful returns and 4 expected API errors, with all 709 checks passing. Its 4,749 frames and 4,877 commands are included.
- The unchanged original client test completed all 572 checks with zero interface text differences.

The package retains the original native failure with all 41 failed checks and the two publication-wrapper failures. The wrapper corrections accept the already-declared single newline on base64 materials and bind the measured supervisor timeout to its actual 180 seconds. These corrections leave source code, original test predicates and compiler limits unchanged.

The reference source inventory commit and installed wheel commit are recorded separately in the oracle lock. The 44 observations retain their original source and process evidence. Complete SOURCE admission, the full original upstream suites, broad backward numerical behavior and the entire PyTorch rewrite remain separate acceptance work.

Operator paths and host labels in metadata use public aliases. Every projection records the original and public identities. HIA code, client code, compiler objects and binary protocol frames retain their exact bytes.
