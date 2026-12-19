# Actual public Python client on the 3838 HIA native image

Durable job 1a28f48b258-774e-933b completed successfully with exit 0, complete 1,475-byte stdout and empty stderr. It used the complete public build and physical admission from the eight-phase 3838 entry. Its eight client/test/supervisor source files are fixed at commit 0d89f1219146ae97087080513b37596321df78da.

The native image is 13,365,248 bytes / `616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff`. The full actual source is 12,576,479 bytes / `59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec`.

| Actual session | Complete frames | Verified result |
| --- | --- | --- |
| F32 square/sum/backward | 3 | Sum 13, gradient [4,6], object audits before/after reset |
| Atomic rollback and recovery | 8 | Rejected frame preserves all value and metadata bytes; malformed application body leaves the session usable |
| Exact 1 MiB request | 4 | All 262,120 F32 logical words return unchanged, including signed zero, subnormals and a quiet-NaN payload |
| Four concurrent callers | 33 | Each of 32 callers receives its own correct native scalar result; final object audit passes |
| Public example | 1 | Sum 13, gradient [4,6], object audit 1 |

All five owned native processes reached clean EOF and exit 0; every native image byte remained unchanged. The four-session native phase took 4.305759273935109 seconds and the separate public example took 0.5826822412200272 seconds.

The archive preserves 43 complete original files / 2,203,445 bytes: every request/response/frame-index byte, all five transport terminals, both original phase control directories, the immutable source payload and full result reports. The read-only collector independently parsed all 49 owned frame pairs, matched every complete frame hash and confirmed that atomic refusals exposed no trial results. It started no further native process.

Restore the complete records into a fresh directory:

```sh
python3 tests/native_python_session_v1/evidence/H-actual-v1/restore.py \
  --output /tmp/heptatorch-python-session-records
```

The independent Primary restoration passed every complete record byte/mode and gzip CRC/EOF check. The client is a public transport for the HIA runtime; the original84, original35 and complete PyTorch frontend contracts retain their own pending qualification.
