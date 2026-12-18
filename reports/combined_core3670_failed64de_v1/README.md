# Complete record of the original core3670 link failure

The unique production job `1a28ad92643-774e-64de` completed with authoritative exit 1. Its complete source admission and 32 compiler processes succeeded. The original linker exited 2 after receiving the 16,858,764-byte request; its stdout and stderr were both empty and complete. This record preserves that failure.

The unique archive job `1a28ae08b8a-774e-650f` completed with authoritative exit 0. It copied all 231 ordinary files under the original build root, retaining 95,755,911 bytes and every original file mode. It reread all inputs and verified that the complete population was unchanged. Archiving executed no compiler, linker, runtime or Torch process.

The 132 canonical Base64 files in `archive/parts/` reconstruct the complete original XZ archive. `archive/transport.json` records every encoded and decoded part identity, the full XZ and TAR identities, and the full embedded archive index identity. The independent Primary recovery checked XZ CRC64 and EOF, the complete TAR, all 231 archived files, all file modes, the original 51-file source package, every compiler terminal record, and the failed linker terminal record. `primary-recovery-report.json` retains every complete file identity and restored path.

Run the ordinary file recovery from a checkout with:

```sh
python3 -I -S -B reports/combined_core3670_failed64de_v1/restore.py \
  --archive reports/combined_core3670_failed64de_v1/archive \
  --output build/core3670-failed64de-recovered
```

The output directory must be fresh. The reader restores and hashes files; it does not run archived tools or products. `authority-join.json` separately joins the complete saved requests, actual launch identities, authoritative terminals, and all four complete stdout/stderr streams for the production and archive jobs.

Independent review of the original object tables found 32,951 allocated relocation rows, exactly matching the complete source call census for each of the 32 objects. This exceeds the unchanged 32,768-row capacity by 183. The independently published census is commit `1adc0308316a3aa4b0e108c5fdbac5a850399d42`, manifest `tools/reviews/core3670_link_capacity_v1/evidence/actual-object-census-v3/publication-manifest.json`.

The subsequent source-only partition revision is independently frozen in commit `cf529091715ada0e37ba7e3ddd93c83af5d00138`, manifest `tools/current_runtime/combined_core3670_v3/evidence/partition-capacity-source-v2/publication-manifest.json`. It retains all aggregate bytes, complete function bodies, topological order, eight frozen builders, and original limits, while planning 32 units with 32,029 external calls. It has no new native-build qualification. Its new Make entry is source-only.

The old N-D numerical comparison failure remains recorded independently. No successful native build or numerical qualification is granted by this archive or by the partition source revision. The original 14-field/Owner qualification remains open.
