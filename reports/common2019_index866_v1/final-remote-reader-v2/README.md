# Exact request and download census for complete Index866 remote readback

Independent review found that the previous source-only reader consumed every HTTP record referenced by the complete range report but did not compare those references with the whole physical request directory. This successor explicitly compares every request, receipt, successful or failed response body, and per-object report with the complete directory census. It also binds all and only the expected downloaded objects and checks both directory censuses again after the original archive member reader finishes.

Actual source/control job `1a27c011953-10ced-1ec74` succeeded with exit 0, 308 complete stdout bytes and empty stderr. The exact new request admission accepted a complete fixture and rejected both an unreferenced failed response body and an unreferenced empty directory. These are integrity controls, not native or Torch cases.

Eight explicit edits reverse to the entire prior source. The original 726-byte archive member reader and complete original-source physical post-census remain unchanged. The previous source was not run as final qualification and remains retained under `../final-remote-reader/`.

The actual all-92-file range readback keeps its original unique execution identity. The new final reader will run only after that task succeeds; its separate output directory ends in `final-remote-archive-v2`. No original numerical, Owner or process budget predicate is reduced, and no final archive or main eligibility is asserted by this source-only checkpoint.
