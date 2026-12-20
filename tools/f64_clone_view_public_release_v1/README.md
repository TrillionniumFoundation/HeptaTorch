# F64 clone public release with live views

This isolated HIA candidate fixes valid public release of a tracked F64 clone
whose live views and autograd edges retain its private row. The patch counts
both types of references and performs the existing complete clone validation
after pending view collection has drained. It changes exactly two function
bodies in unit 04, adds no imported signature and does not release a retained
object early. See [DESIGN.md](DESIGN.md) and [release-lifetime.diff](release-lifetime.diff).

| Identity | SHA-256 |
| --- | --- |
| Published cd13 basis source | `d6669f15cb2d25234434ff8ba48c1bcd2339d5c814adedbf8c528eccaafa2a53` |
| New complete source | `36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5` |
| New source manifest | `c0cb7c6ce3dac42e358bc3495c172338a6172cbd5d8cfb712560e6b4fd8fe83b` |
| Fresh native ELF | `b8c3ff762d47bb62ea0c4240f0bb5de10b9e1bae6aff9acbbf2fd3b1ad5b6933` |

The ELF is 13,815,808 bytes. A fresh cold build ran all 31
compiler processes and the linker; all 32 exited 0 with complete stdout/stderr
and empty stderr. All 14 resource limits are unchanged. There are
32,440 external calls against 32,768,
leaving 328. Unit 04 remains at 256 signatures;
the other 30 objects equal their published basis objects exactly. Stack use is
364,768 bytes plus the unchanged 4,096-byte helper/startup reserve.

Materialize the complete source into a new directory from the restored basis:

```sh
python -I -S -B tools/f64_clone_view_public_release_v1/materialize.py \
  --basis-source RESTORED/basis/candidate/tools/current_runtime/source \
  --basis-build RESTORED/basis/native-first-v1/build.json \
  --output NEW_SOURCE_DIRECTORY
```

The materializer checks the complete d666 source, its original manifest and
build receipt, replaces only the two exact bodies, emits all 31 units, and
requires the exact candidate source/manifest digests. Its 33 generated files
were actually compared byte for byte and mode for mode with the persistent
candidate; the complete comparison is in the report namespace.

Fresh functionality: release34 **34/34**, original focused20 **20/20**,
original flatten46 **46/46**, original shape68 **68/68**. The same frozen
release34 test against the old image produced **9/34**; the unchanged focused20
produced **19/20**. The old failures and all new records are retained.

This namespace is an independently built candidate. It changes no default
profile, Python binding, owner/source proof, source33, original35, strict
Torch-interoperability flag or full-contract status. No earlier source proof
is transferred to source 36e91. The unpublished pre-reset attempts were lost;
their limited observations and exact reconstruction are disclosed separately
in [RESET_RECOVERY.md](../../../reports/f64_clone_view_public_release_v1/RESET_RECOVERY.md).

All complete fresh sources, pinned compiler/linker, basis image/receipt,
objects, link request, executable, successful and failed test frames, and
controller streams are recoverable through
[the report archive](../../../reports/f64_clone_view_public_release_v1/README.md).
