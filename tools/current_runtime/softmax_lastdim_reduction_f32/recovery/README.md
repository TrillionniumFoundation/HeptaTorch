# Complete finite Softmax reduction evidence

Run the adjacent restore.py using Python with -I -S -B and --output pointing at a fresh directory. It recovers the complete fixed parent da2a9974 aggregate, candidate 4a4b3690 aggregate, source layer and raw reference/model/native inputs and outputs, including the old failures. All 106 regular-file contents, sizes and modes are checked against manifest.json before writing. The compressed archive and entire expanded tar are also hashed. Optimization (-O/-OO) is explicitly refused.

The single complete-evidence.tar.xz has SHA256 7cbc11b619ff089697a3cca5d46150f204274b7020ef3fb888f512c6ec0c850a and 474252 bytes. Expanded tar: 14970880 bytes. roundtrip.stdout/roundtrip.stderr record the successful complete restore. optimization-refusal.json records the negative guard check.

This standalone distribution is byte-equivalent to the earlier retained 64-part gzip archive. It supersedes that transport for publication; the old source/failed scripts remain unmodified inside the historical evidence. The authoritative recovery entry is this adjacent restore.py. The archived old layer/recover_archive.py is preserved source history and uses the older shard transport.

The qualified state is finite last-axis sum topology plus the 547-frame specialized native reducer. The 164 NaN bit differences in that report concern an auxiliary Torch-add topology reference, not 164 proven whole Softmax failures. No full-runtime, source800 complete inverse rerun, or complete PyTorch rewrite is claimed. Later real-forward or NaN-successor work is deliberately outside this frozen distribution.
