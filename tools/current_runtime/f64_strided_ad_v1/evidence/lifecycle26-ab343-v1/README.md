# Original lifecycle 22 + F64 controls 4 on native ab343

These are new executions of the frozen runners against the physical executable
`/run/heptatorch-lifecycle-recovery-v1/native-f64-strided-ad-v2/heptatorch`:
13,770,752 bytes, SHA-256 `ab343edc242afa0ae5ba4b040d1a88354c4e6179e028756e10b7e5b308269626`.
The original 22 cases and all four frozen F64 controls pass; both controller
processes exit 0 with no stderr. Every runner, binding and native image has the
same complete bytes before and after execution. Inputs and assertions are unchanged.

The source/native construction is the separate `f64_strided_ad_v1` package at
commit `6ac923129817e86a3bf8bcf61f443d31a4b5f2df`. This packet does not rerun its
build or transfer physical qualification from ee294, a public build, or any
earlier execution. The 22-case identity remains
`EXACT_ORIGINAL22_962c026d_8cfd07d0_4a4c7b6e`; the four-case identity remains
`FROZEN_RECONSTRUCTED_F64_CONTROLS4_V3_13398c3a_822405cc`.
Historically missing originals are not claimed restored by these new runs.

The exact gzip container preserves 228 original members and
1286335 original bytes: all requests, native/controller process
records, bidirectional frames, independent expected values, terminal results,
complete frozen test and binding sources, and source/native before/after pins.
The native executable itself is in the parent native build archive.

Run `python3 -I -S -B restore.py` to validate the exact container and every member.
Add `--restore /absolute/new/directory` to restore bytes and modes. Verification
does not run a native process. Both suite reports and their receipts are also
included directly for review. This finite 26-case result is not a full PyTorch
rewrite or an arbitrary F64 derived-AD claim.
