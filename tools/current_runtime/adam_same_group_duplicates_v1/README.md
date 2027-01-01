# Repeated parameters in native Adam and AdamW

The exact current 8b83 HIA source, 66380775 native image and c6e85cb5 client pass the **eight-case, 72-stage** repeated-parameter cohort. [The original native report](actual-native8-v2/result/REPORT.json) and [terminal](actual-native8-v2/TERMINAL.json) retain the actual execution 28483. [The complete fixed reference](actual-reference8-v1/result/REPORT.json) belongs to the original execution 10382 and was recovered unchanged after reconnection.

## Observed behavior

The cohort combines Float32 and Float64, Adam and AdamW, AMSGrad enabled and disabled, ranks 5 and 64, and two or three occurrences of the same parameter within one group. Layouts include contiguous, transposed and gapped tensors. Every lifecycle observation is compared to the frozen Torch 2.15.0+cpu reference, including shared optimizer state, ordered repeated updates, missing gradients, zero gradients, checkpoint roundtrip and final restoration. The original duplicate-parameter warnings and last-occurrence checkpoint numbering remain visible in the reference records.

All **6,884 frame pairs**, **24 actual optimizer-step commands** and **72 public53 observations** pass. All 337 source/image/client/reference bindings are retained before and after. The original bounds remain 90 CPU seconds, 120 worker-alarm seconds, 150 outer seconds, 2 GiB and nice 19. Actual child CPU is **27.132512 seconds**, wall **31.645226 seconds**, with exit 0, both EOFs and all owned processes gone. This is a finite application result on the current bytes; it does not transfer qualification from another image or claim complete optimizer/Owner compatibility.

## Complete original custody

[COMPLETE_INDEX.json](complete-original-custody-v1/COMPLETE_INDEX.json) maps all **123 members /18,455,982 original payload bytes**. Five canonical parts reconstruct the entire **1,945,804-byte ZIP**, SHA256 `c941299cb5816647bbb460baea83270fe4550603d1de0adabd580b234ec113c6`. The archive includes every reference/native case, full protocol streams, controls, plans, all 14 client files, both terminals and the fixed installed-site manifest. Original JSON bodies and their exact integer observations remain unchanged. The current source/native65 build is separately preserved by checkpoint216.

The read-only capture execution94954 performs no Torch, source or native replay. Its original worker and wrapper records are retained alongside the archive. Before native execution, one control predicate was corrected to match the original per-case DUPLICATE reference status. Both complete worker versions and their exact inverse remain under [native-controls-v1](native-controls-v1). The old worker was never executed; no case, oracle or resource bound was changed.
