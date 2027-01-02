# ConstantLR on the complete D5 source and tested MultiStepLR client

This isolated candidate applies the three existing ConstantLR HIA body changes to the complete D5 `e5b9115d` package. It adds no function, ABI, import, export, or source unit. The resulting runtime is `b7b7e8eba95c1c90fb5e28151e6c174c2e620f8ffa3b40e3dd50635b9d864d3b`: 16,221,896 bytes, 4,668 functions, 45,304 blocks, 215,077 instructions, and 64 units. The original 14 caps remain exact.

Only `linearlr_command_v1`, `linearlr_header_valid_v1`, and `linearlr_value_v1` change. All other 4,665 complete functions and 63 complete source units are byte-identical to D5. The math provider's import/export lists are unchanged. Unit26 remains byte-identical at 256 declarations. Full forward and inverse relationships include the runtime, changed complete unit, PROFILE, manifest, ENTRY, and both complete 113-file populations.

## Observed checks and their separate budgets

The unique constructor execution **53010** passed under **60 CPU seconds, 90 wall seconds, and 2 GiB address space**. Its child wait CPU was 10.808227 seconds and outer wall time was 11.525665152003057 seconds. It performs the original parent's complete load/check, the full source transformation and inverse checks, writes all 113 candidate files, performs the candidate's complete load/check, and rechecks both complete input populations. The retained worker report records 10.499542432 CPU seconds and 11.190129074995639 wall seconds.

This constructor result is not a claim that the same complete operation passed the separate 10 CPU / 15 wall / 256 MiB ENTRY-only envelope. The root agent owns an independent new ENTRY-only execution. Its report is separate from this delivery; no old D5 execution identity or resource qualification is inherited.

The independent read-only all64 call census **12710** passed under **10 CPU seconds, 15 wall seconds, and 256 MiB**: CPU 3.3244927740000003 seconds, wall 3.4599093639990315 seconds. It counts every actual imported-call occurrence with the original ENTRY call parser, including repeated calls. The total changes from 27,456 to **27,460**, entirely in the math provider, from 375 to 379. No compiler, linker, VM, Torch, or native application ran in this check.

## Client16

The client starts from the exact D5 `multistep-client16-v2` input used by successful MultiStepLR execution 66884. Only `optim/lr_scheduler.py` changes, to the exact ConstantLR module already used by the standalone ConstantLR 24-case comparison. The other 15 files, every pre-existing scheduler class and function, and all optimizer algorithms remain byte-identical. The candidate manifest is 3,088 bytes with SHA256 `b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d`. No D5 combined application result is asserted here.

## Complete byte recovery

The 18-part carrier is a complete 6,762,566-byte ZIP with SHA256 `d721a0e98d441d41abaa959540a4d16c528455e5b361fcb05a7a4a24d21671ab`. It contains 162 members and 36,060,281 expanded bytes: the complete candidate113 and ENTRY, original construction records, client16, complete source relations and controls, and frozen original patch/helper inputs. Original physical observations are retained as decimal strings. Restored paths have new physical identities.

The capture completed under its original 60 CPU / 90 wall / 512 MiB archive budget. The independent reader execution **59946** passed after checking every part, every local ZIP entry, central-directory boundaries, CRC, SHA256, Git identity, complete raw DEFLATE EOF, full restored-file readback, and all 113 profile bindings. It used 1.764995742 CPU seconds and 1.7844529950089054 wall seconds under the same archive budget. It did not run source code from the recovered candidate.

From an installed checkout, recover the entire candidate into a new absolute output directory:

```bash
python3 -B tools/current_runtime/optimizer_scheduler_v1/constant-lr-v1/d5-composition-v1/RESTORE_COMPLETE_COMPOSITION.v1.py --frozen tools/current_runtime/optimizer_scheduler_v1/constant-lr-v1/d5-composition-v1/source-custody-v1 --output /tmp/heptatorch-constant-d5-new-readback
```

The complete package is then `restored/source-recovery-v2/result/package`, its matching ENTRY is `restored/source-recovery-v2/result/ENTRY.py`, and client16 is `restored/client16-v1/client/heptatorch` beneath the new output. Frozen construction input paths retain their original provenance; the independent restorer supplies the complete resulting bytes without requiring those old physical paths.

## Scope retained

The standalone ConstantLR reference/native 24 cases and 183 stages, full streams, and 5,747 frames belong to the separate `f60f7cb6` runtime / `09b50984` image identity. They are not a combined D5 qualification. This composition has no new native65, MACHINE64, application, formal cgroup, full SOURCE, or whole Owner result. The root agent will combine the independently developed reduction changes before starting the next unified native identity.
