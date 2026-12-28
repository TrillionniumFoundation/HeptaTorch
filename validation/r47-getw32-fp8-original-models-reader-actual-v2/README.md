# Default archive verifier: original failure and exact serialization correction

The original 70-file archive remains unchanged in its v1 directory. Its default reader was actually run once and failed because it equated the original materializer's command-line JSON text with the materializer's canonical `enc(q)` record. Both original byte sequences are preserved.

The v2 archive changes only VERIFY.py, MANIFEST.json, and LOCK.json. The verifier's single complete replacement follows all five frozen writer implementations: the materializer and both observers use their exact original JSON encoders; the binding preparation and final checker store raw `sys.argv[1]` bytes. It checks every original source body pin and preserves every JSON field and both complete strings. The full code and archive-file inverse is included.

Both archive materializations succeeded with create-only files, four workers, per-file fsync and full readback. The v1 reader failed as recorded; the v2 default reader then exited zero. All four executions used the original small metadata budget of 10 CPU seconds, 512 MiB, and a 60-second alarm. Complete terminal requests, starts, exits, and output streams, plus original observed budgets, are included.

This work executes no HIA, model, compiler, or native program. The existing getter7 and FP8 model outcomes remain bound to the same physical 2a148553 index. Complete SOURCE, cold, and native qualification remain pending. These execution receipts are outside the closed 70-file archives.
