# Actual legacy2487 binary family result

[Run 49984992814](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49984992814) completed successfully at immutable source commit `a7ca6b84fff02c4eb0e47d194d29d25ed225291c`. All six jobs succeeded: cold construction, int32 and i64 production, both complete pure readers, and the final join.

The unmodified final join record reports 5,118 native input pairs, 15,354 binary matrix calls, 166 actual native child processes, six actual allocation failures and six same-process recoveries. Its application identity is 7,743,169 source bytes with SHA-256 `2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552`, and 9,404,416 native bytes with SHA-256 `d6c7f9ef0fea608bf821432896cafde3caebeff5289f12fd818b411cb176a2b5`.

This directory retains the complete official run, job and artifact metadata, every byte of the 72,903-byte final join log, all five original JSON records from that log, and the root crosschecks. The join itself performs pure readback; its recorded native child counts belong to the production evidence it joined. The root read the full log and metadata, while the CI jobs performed the recorded complete archive and native-image byte comparisons.

This result applies to the exact legacy2487 binary population and image. Guarded2487, explicit2492, mainline unions, typed3104 and full PyTorch acceptance retain their own separate gates.
