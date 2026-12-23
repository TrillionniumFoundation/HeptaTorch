# Cumulative HIA source entry

This fixed package restores either complete 60-file native source variant and the exact common 14-module public client. The default is `copy3d1`. It runs the original 42 compiler processes and one linker process, checks all 14 unchanged limits, and compares every object and complete image/runtime/manifest/link request with the qualified variant.

```sh
python3 -I -S -B tools/current_runtime/cumulative_f64_entry_r43_v1/public/build.py --repository /absolute/HeptaTorch --variant copy3d1 --output /absolute/new-copy-build
python3 -I -S -B tools/current_runtime/cumulative_f64_entry_r43_v1/public/build.py --repository /absolute/HeptaTorch --variant selection20fd --output /absolute/new-selection-build
```

The checkout provides the committed exact-toolchain archive. Compiler and Image16 linker bytes are restored and verified automatically; historical parent builds are not run. `--restore-only` restores source and client without native execution. `--inputs-sha256` optionally pins the complete public package index.

Read the new output's `ARTIFACTS.json` for exact binary and public client paths. The active public client is `output/client`. The preserved `candidate/client` is the historical 13-module source constituent. This entry never replaces the checkout's default client or Make target.

| Variant | Functions / units | Actual ELF external calls | Remaining capacity | Exact image SHA-256 |
| --- | --- | --- | --- | --- |
| selection20fd | 4009 / 42 | 32619 | 149 | 20fd9a20badfc758b8400e3b9e8237f2915ed1655fcbbd2da12ddca3cd22430d |
| copy3d1 | 4009 / 42 | 32664 | 104 | 3d1fda8fc75e0107302a6e9fe2c06d7550e55e8461888d5f511cf15ca3a9576f |

All 4009 owner positions are identical between variants; the original 934 retained positions remain unchanged. Copy3d1 adds seven complete function changes for bounded F64 CopyBackward, with whole-source60 inverses in the qualification archive. The public client includes ACK semantics, partial58 leaf errors, SGD61130, F32 partitions, F64 selection61134, direct select/narrow grad_fn and CopyBackwards naming.

This command proves source and native reconstruction. Semantic qualification is separately recorded in the parent scope. Group grad_fn for tag60135 and broader tracked F64 Copy destinations remain OPEN in these frozen variants. Full35 qualification and default-entry promotion are separate work. No full PyTorch compatibility claim is made.
