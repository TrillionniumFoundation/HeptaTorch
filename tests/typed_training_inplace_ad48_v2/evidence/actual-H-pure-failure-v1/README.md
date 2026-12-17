# Complete AD48 v2 failure replay on actual2990

The original full48 native run and its full pure replay both retain 45 passing cases and 3 failing F64 nonleaf-neg cases (scalar, vector, and holes). The original pure job ended with authoritative exit 1. Its 39,378 frames and 103,008 Owner observations were consumed by the unchanged complete replay; every complete per-case record equals its original native record, including all failures. The four full cold-admission records before and after native and pure runs are equal.

The independent reader reread both complete reports, all 48 case files, and the full gzip byte stream including CRC and EOF. `complete-readback.json` is the full 37,078-byte result. The original outer report, resource report, process record, stdout and empty child stderr are preserved verbatim. The resource wrapper correctly retained FAIL; no assertion or expected status was changed.

The independent reader printed its complete retained-failure-readback PASS and both streams reached EOF. Its final authoritative process-status query remains unavailable after SSH control errors; this is not represented as an observed successful terminal. A previous reader launch used the wrong loader argument position and selected the old native readback helper. That separate setup failure and its full request/terminal are retained; its stderr retrieval was interrupted. Neither reader executed native or Torch.

The complete raw Owner corpus and the approximately 5.4 MB compressed report remain on H. This appendix does not claim an independent raw-corpus download or Library custody. Source preparation for3125 grants no numerical qualification to that future candidate.
