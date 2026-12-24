# Shared F32 source and exact cold build

This gate checks every file in the frozen 57-member published source namespace, restores all 665 payload files, and executes the original source verifier and four complete source82/client14 parent inverses. It then runs all 64 original HIA compiler processes and the original linker, checks all 65 products against their qualified hashes, reconstructs the complete link request, and counts all 23,890 external relocations.

The expected native image is 16,715,776 bytes, SHA-256 `71eb3bdaad4098b1d51b78d2dba3d843180ba4044670024cf29b8f9ed57f0a15`. The nine shared F32 entry bodies preserve their existing ABIs and delegate to the byte-identical existing algorithms. All fourteen original limits remain fixed. The image is 32,768 bytes smaller than its qualified parent.

Run on Linux x86-64 with Python 3. The pinned compiler and linker are included in the source bundle. Run `python3 -I -S -B tools/ci/shared_f32_rebuild_r46_v1/run.py --repository . --output /tmp/heptatorch-shared-f32-cold --lock-sha256 LOCK_SHA256`, using the SHA-256 of this gate's complete LOCK.json. The output directory must be fresh.

The separate 1,648-case behavioral qualification stays bound to its original actual execution. This workflow performs source reconstruction and a cold build; it does not execute Tensor behavior or promote the default runtime. Full PyTorch acceptance remains open.
