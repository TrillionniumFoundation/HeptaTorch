# PReLU ABI source, failure and model evidence

This batch records the single-function correction from failed original1102 source f03ac441d2adc99a2ff21f32dc6c095ea540997165ce7aaf495e19dc176a0777 to a1da44ca7c645e50781f2424eb5bda6edd220d931bac95701ef69635f5d3b4fb. It has no compiled PReLU runtime qualification.

## Complete archive

The complete archive is stored losslessly as [part 000](prelu1102-abi-source-evidence.tar.xz.part-000) and [part 001](prelu1102-abi-source-evidence.tar.xz.part-001). It contains 913 complete regular members including its manifest, with 188,766,705 uncompressed bytes. Run python3 reassemble_archive.py in this directory to reconstruct prelu1102-abi-source-evidence.tar.xz; the script checks every part and the complete archive before creating an output file. [archive-split.json](archive-split.json) records all sizes and hashes. The reconstructed archive is 13,545,372 bytes with SHA256 1a1c4c23c3d4ab5beee68da7a6b8d93897a5903da25387ee98b2f8ca74c1b902 and Git blob identity 6c9ef06b8237011576026b89b39974105998d973. The connector rejected the monolithic request at its 16 MiB transport limit; no monolithic blob upload is claimed. The original archive bytes and all member evidence are unchanged.

[archive-manifest.json](archive-manifest.json) records full bytes, mode and SHA256. Its identical bytes are MANIFEST.json in the archive. Every member was read back completely and compared with input bytes and mode; all original input files were then reread unchanged.

Both frozen production directories integrated_activation1102 and integrated_activation1102_abi, and both execution trees integrated-activation1102 and integrated-prelu1102-abi, are included. This preserves the first source-preflight failure, its source-only successor, the complete failed cold attempt and snapshots, corrected frozen-parser/partition evidence, original HIA model inputs/checkers/results, corrected original800 seal, and 215-source-control results.

The first preflight failed on the malformed incorrect_runtime envelope. Its wrapper correction did not change HIA. The later cold attempt passed 308 variants / 616 refusals but failed the unchanged generic parser's 16-parameter limit. Compiler, linker and native PReLU did not start. Neither failure becomes a PASS.

The corrected body carries 16 parameters and reads rank/order from the same unchanged descriptors. The original parser/partition and all recorded HIA models passed. All 782 source inputs and full original800 inverse passed, followed by 215 variants / 430 refusals. The inherited111 suite was not rerun on this standalone source and remains required on the final combined candidate.

## Reproduction boundary

The archive manifests the four stated directories at packaging time. External compiler/toolchain and reference dependencies retain their recorded paths and identities; this is not a portable full native qualification environment. Paths are relative to /home/qq/heptatorch-work/20261210-96be4b2d. Rebinding requires an explicit validated derivation.

Original HIA model comparison functions remain unchanged under complete file inverses. Source/model results do not execute compiled allocation, rollback or backward. Fresh combined-source cold and native/reference gates remain required. Full PyTorch completion remains false.
