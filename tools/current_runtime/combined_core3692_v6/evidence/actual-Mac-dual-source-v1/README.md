# Actual Mac source gates for the MSE rank correction

The original durable job `1a28b752642-774e-67ce` completed with exit 0, 908 bytes of stdout, and zero stderr. Both complete source gates passed. The MSE3619 v5 source is 11,677,464 bytes / `5b59a4533856cb19be23f712406b87d8c45028aec45e3ae0cf0962bd15ca36ae`; its complete proof is 117,308 bytes / `bedb43be59e786c76ba7f8979ab4a5a29167a27b4695e790b2ffc1fc92e4b87b`. The common3692 v6 source is 11,877,133 bytes / `24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3`; its complete proof is 691,935 bytes / `4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870`.

All 3,618 and 3,691 other complete function bodies stayed unchanged. The executed gates reproduced the complete original 82,538-byte MSEv4 proof and the 418,244-byte common proof. Five and seventeen direct whole-source inverses, all 18 prior MSE controls, and four new rank controls in each gate passed. The separately executed standalone proof is byte-identical to the one reconstructed inside the combined gate. All 133 and 353 source inputs matched their frozen source manifests.

## Recovery and full records

The tool runtime reset after the source job finished, during read-only evidence collection. The six-file checkpoint preserved the complete three principal reports. This package now preserves all 20 source output/input/phase records, nine selected original durable job records, the exact executed bootstrap, renewed authoritative status and complete-stream SDK responses, and all version-bound chunks used to recover the included files. The original durable request contains the exact command, 1,200-second timeout, launch nonce, and digest `2059e4f01bf42700eeb1a491c4705774ff7b892ff1b5cb4f66af4925ab06c0d6`; the original exit and witness records and the two durable streams remain unchanged. The original pre-reset launch-response SDK was not recovered. The recovered durable request and launch records are preserved directly; no synthetic launch receipt replaces it.

No source producer was re-executed during recovery. `complete-record-join.json` records a pure join of the complete saved proofs, frozen source identities, previous proofs, phase streams, and original durable identity. The corresponding JavaScript function and SHA256 helper are included. `complete-readback.json` connects every recovered file to its complete byte identity, original read version, contiguous chunks, and full raw SDK records.

The parent recovery report documents the preceding 448-member archive recovery. This run reread the complete existing parents and copied their exact bytes; it did not replay that archive's numerical tests or rerun its recovery.

## Scope

This is a pure Python source qualification on Mac arm64. The original Linux pidfd supervisor, compiler, linker, native runtime, and fixed Torch collector were not executed in this job. The six previous signed-zero numerical differences remain historical failures. A fresh paired Linux build and the unchanged strict public matrices are still required. Original 14-field/Owner qualification and the full PyTorch rewrite remain open.
