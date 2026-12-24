# Hardswish HIA portable source and cold build

This gate restores the complete source published in fbc5f2b4a8a571ef025dd8cbaa7099c3fd0473e7, reconstructs all source/client inverses, and executes 64 compiler processes plus the linker in a fresh directory. It verifies all 65 products, 23,820 external relocations, the complete linker request and the final 16,666,624-byte native image.

The input lock binds all 161 files in the published namespace, the native digest and the original fourteen limits. The workflow passes the complete lock digest explicitly. All source and compiler/linker inputs are in the source archive; the runner does not download additional material.

Run with `python3 -I -S -B run.py --repository /absolute/checkout --output /absolute/new/output --lock-sha256 SHA256_OF_LOCK_JSON`.

The result is `PASS_PORTABLE_SOURCE_AND_COLD_BUILD_ONLY`. This gate does not run behavior populations, change their policies or promote a default runtime. Original behavioral results and remaining full PyTorch contracts remain in `docs/qualification/r46_current_native_progress_v1.json`. Complete subprocess stdout/stderr, the reconstruction and build reports, all cold products and the final report are retained. Failure returns a nonzero exit status and preserves available diagnostics.
