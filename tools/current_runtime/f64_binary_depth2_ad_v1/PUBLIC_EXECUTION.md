# Recorded public verification

The complete public entry was actually executed once from this package's frozen core files. It returned exit 0 in 13.289818635 seconds, with complete stdout/stderr endings and empty stderr. Its eleven subprocesses all passed. The final report explicitly separates the eight historical/current populations, the ModuleList Torch56 reference, the neg44 reference, and the expanded neg64 reference.

The original entry report and controller terminal are directly readable in `evidence/public-entry/`. `public-execution.json` describes a complete recovery index for **3,081 execution files / 278,319,965 bytes**. Exact duplicate payloads refer to complete files already restored from the main archive, its compressed archive/index, or the unchanged public source. Only 53 new byte strings require the additional 481,036-byte record archive. The recipes preserve every output file, original mode, original path and recorded physical identity; they do not assert that a restored copy has the old identity.

After running the main public entry, verify every complete recorded output without producing a second expanded copy:

```sh
python3 -I -S -B tools/current_runtime/f64_binary_depth2_ad_v1/verify_public_execution.py --base-restoration /tmp/heptatorch-f64-depth2-review/restored --output /tmp/heptatorch-f64-depth2-entry-record
```

Add `--restore-record` to materialize the entire historical execution tree under the new output directory. Both forms fully read every referenced payload, verify its whole-byte hash and mode, and check the original eleven process terminals and both streams. They do not execute native code, a compiler or Torch. The producer also actually ran the verify-only form successfully; its full controller and report are retained in `evidence/entry-record-verify-control-v1/` and `evidence/record-verification/`.

The original `public-inputs.json` used by the successful run is unchanged. Publication receipts and their recovery reader were added after that run, and are identified separately; they are not described as inputs to an execution that preceded them. Git whole-byte readback binds the final complete namespace. The original syntax error in a later metadata-preparation stdin snippet is recorded explicitly in `evidence/publication-preparation-syntax-error.json`; Python rejected it before executing any statement, and it did not affect the source, native results, or successful public entry.
