# Recovery on H after the Primary executor went offline

The Primary exec-server became disconnected. A new isolated sparse checkout of exact main `3c7a5d765bc6ae572996274c42a71faf6ba62a18` was created on the already configured H desktop host. The origin was only read. Its ordinary Git control streams and authoritative durable H process receipts are retained here.

The committed scalar67 cold archive was independently reassembled with its original unchanged restorer. All 1,225 original files and 319,770,636 bytes were verified, including all 66 product pairs and modes. The original complete sources, compiler, linker, failed compiler diagnostics, historical inputs and paired native image were then copied into three explicit new physical roots; every new file was checked again for complete bytes, mode and single-link regular-file status. Five pinned fixed-Torch source files were copied from the same exact Git checkout for source admission.

Both checkout and recovery jobs reached authoritative `succeeded`, exit 0, complete durable streams and no timeout/cancellation. The 30 MB archive is referenced from `tools/current_runtime/optimizer_scalar67_step64_v1/evidence/complete-actual-native-v3/`, rather than duplicated here. The paths and original-to-current mappings are in `original/restore-control/mapping-report.json`.

Recovered files have new physical identities. This step restores saved build artifacts; it does not recompile, execute a native numerical matrix or recapture Torch references. Those subsequent executions must produce their own fresh receipts. The original Primary process state is not inferred from restored files. Shared input roots and this checkout are retained as immutable inputs; later work uses separate output directories or Git worktrees.
