# Public11 actual CPython SOURCE controls

GitHub Actions run [51186651631](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51186651631), job 158094837536, completed successfully at commit f0ea824d3bd90d49368cbbfc77dc727c788817c3. The fixed workflow is `.github/workflows/hia-public11-progress-source.yml`.

The original execution verified eleven complete inputs, compiled seven Python sources, and passed all thirteen named progress and failure-handling controls. Two controls used the original process supervisor: a normal return and a three-second interrupted process. Both retained complete stream termination and cleanup results. The original report, input readback, final readback, stdout, stderr, and exit file are preserved without modification under `original/`.

`original-job-log.txt` and its complete tool response preserve the original successful log retrieval. The executable analysis verifies all 64 transport records, decodes all 52 base64 parts, and compares their complete bytes and identities to the six preserved files. It also compares the full report's JSON token stream against the nested retained report without converting large integer tokens. Run, job, and artifact metadata are included separately. The archive digest is metadata; this package's original files were recovered from the complete job log.

`analyze-actual-source.js` exports `analyzePublic11SourceActual(I, B, H)`. Read `analysis-input.json` as I. B maps each input blob SHA to its complete UTF-8 body. The included helper bootstrap exposes H.identity through createRootHelpers; only H is used by the analyzer. The complete returned object contains 432 successful checks and is saved in `complete-analysis-return.json`.

This result establishes actual CPython SOURCE behavior, including preservation of primary exceptions and execution of cleanup when recording fails. Torch, HIA compiler execution, native tensor execution, numeric tensor comparisons, candidate installation, and full PyTorch qualification are not granted by this run. Their original false scope fields remain intact in the preserved reports.
