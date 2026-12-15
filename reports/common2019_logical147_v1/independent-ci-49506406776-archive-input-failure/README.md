# Logical147 CI: native pass with a required archive input missing

Run49506406776, attempt1, exact headbbb392a7caea55905b96070775cc5cab4f628772 completed with failure. All147 original cases,150 native sessions,6,396 original assertions,18 packet controls and2 actual allocation controls passed. The double-cold117-artifact binding, post-run whole input check and strict raw reader also passed. The original logs retain those actual results.

The final archive completeness assertion failed because one explicitly required file was absent: `workspace/continuation/20261117/evidence/root-sum-integral-logical147-reviewed-intent-v1.json`. The archive reader successfully read every member that was present, and artifact16870667970 was finalized; neither fact makes the complete workflow pass. All4,816 present files,5,482 tar members and the missing-input report remain recorded.

The repair must restore the original required file or its correct byte-identical source path and run the required workflow again. The final completeness assertion remains required. The complete original149,289-character job log and official run/jobs/artifact records are preserved here; no failed status is changed to success. The root agent did not redownload the276MB ZIP.
