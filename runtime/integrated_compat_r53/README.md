# Complete R53 integrated HIA source package

This package combines native gradient-state and shared-owner repairs, F32 tuple/list multi-axis sum, the page-cursor owner query and the verified SGD/Adam/AdamW interfaces in one source tree. It contains all 82 native source files and both complete fourteen-file clients.

| Property | Exact identity |
| --- | --- |
| Source files | 110: 82 + 14 + 14 |
| Uncompressed source bytes | 32,877,921 |
| SOURCE.tar.xz | 2,550,228 bytes; SHA256 `733f0befd3d4c23a333b680196a0f186fed43efb2ce6bf9d7c0da85a749ae68b` |
| SOURCE_INDEX.json | SHA256 `90638dc65495b0ddb046d0bc8946b3f76b1dcc2246fb11f18da744aeede4dc70` |
| Original composition index | SHA256 `d8abaf4192fabfabc9da50497ca83111da6ab50c42678039264acc643f303e8b` |
| Native image | 16,769,024 bytes; SHA256 `f2b4a1a55586f9ea7cc0a5714e7457cf871da9f6f3139ba05f71b5d7034c6ad7` |
| Native core | 4,458 functions, 44,336 blocks, 211,617 instructions |
| Original image limit | 16,777,216 bytes; 8,192 bytes remaining |

Complete composition preserves the original fourteen resource limits, 64-unit interfaces and highest SSA slot of 2047. Exact inverse checks cover all 110 files. Its fresh cold build completes all 64 compiler children and one linker without object reuse, with zero exits, complete EOFs and empty stderr. `COLD_BUILD.json` preserves the full build record.

## Actual first integrated execution

The complete unchanged population reports **672/680**, with a failing aggregate status. Both clients pass all 76 sum cases, 160 gradient-state cases and 92 optimizer cases. Each client passes 8/12 page-cursor cases; the four failures involve complex64/complex128 Node identity queries at rank 1 and tracked construction at rank 5. Complete high-rank complex/Owner integration is the next source increment.

All 696 actual native transports are retained: 688 stop cleanly and eight failed page captures abort with exit code -15. Their eight replay sessions are never started. The test entry continues to return a nonzero status while these cases fail. It retains the original cases and expectations.

## Restore, build and qualify

Use Python 3.12 or newer on Linux x86-64. Each output directory must be fresh.

```sh
make r53-integrated-native \
  HT_R53_INTEGRATED_PYTHON=python3 \
  HT_R53_INTEGRATED_OUTPUT=/tmp/heptatorch-integrated-r53

make r53-integrated-test \
  HT_R53_INTEGRATED_PYTHON=python3 \
  HT_R53_INTEGRATED_OUTPUT=/tmp/heptatorch-integrated-r53 \
  HT_R53_INTEGRATED_TEST_OUTPUT=/tmp/heptatorch-integrated-r53-tests
```

The native entry restores the exact compiler/linker from the committed archive and compiles every original unit. The executable is `native/heptatorch`; paired clients are `candidate/client14` and `candidate/canonical-client14`. The test entry binds the complete source index, every client file and actual build record to this image before executing the fixed 680-case population.

For restoration alone, use `make r53-integrated-source` with another fresh output. The unchanged loader is `tools/current_runtime/r50.py --package runtime/integrated_compat_r53`. `COMPOSITION_INDEX.json` retains the original composer metadata separately from the loader's exact index schema.

## Reproduction records

The complete composer lives in `tools/current_runtime/integrated_compat_r53_v1/`. `tools/current_runtime/package_integrated_r53.py` creates the source archive from the indexed source and an actual successful cold build, then rereads every member with the original loader. `PACKAGE_REPORT.json` binds every member, archive, image and build receipt. `PORTABLE_RESTORE.json` records an actual CLI restoration and all 110 output rereads.

The unchanged finite suite plans and actual executions live in `tests/integrated_compat_r53_v1/`. CI runs a fresh build and complete qualification, preserving raw protocol streams and child records on failure as well as success. Source composition, cold construction, finite native behavior and complete PyTorch acceptance retain separate status records.
