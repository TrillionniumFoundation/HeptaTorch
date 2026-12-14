# Recovered kernels1466 Original35 V10 outer report

The earlier checkpoint recorded an unobserved launch outcome after connection
timeouts. On 2026-12-13 (America/New_York), the actual remote outer report was
retrieved in seventeen version-bound binary chunks. Its complete 1,095,621 bytes
match the remote file SHA-256
`29c5eeaaab03bed3fbb5acf6dcef4c65d9b2d8df631ea6e72bce3524637f28f5`.
The original bytes are preserved losslessly in `outer-report.json.xz`.

The stored result is **PASS_ACTUAL_1466_ORIGINAL35_AND_F64**. It reports all
35 groups / 16,365 cases and the separate mandatory F64 1,124 cases /
1,175 sessions. The four retained outer supervisor receipts report exit zero,
complete stdout and stderr EOF, empty stderr, no forced cleanup and no cleanup
errors. The full Original35 phase took 3,858.60 seconds; reference custody,
source gates and the separate F64 phase took 11.19, 115.23 and 220.11 seconds.

This result belongs to the historical 1,466-function source
`d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180`
and ELF `aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0`.
It does not qualify the current 1888-function image, promote the canonical
runtime or close the full PyTorch rewrite.

## What was recovered and checked

`retrieval.json` retains the remote file identity, exact original path, mode,
size, full SHA-256, version and every binary chunk's offset, size, SHA and EOF.
`read_report.py` consumes the entire compressed report, reconstructs all
seventeen chunk identities, checks the exact source/image and reported
denominators, and reads all four original outer process receipts.

Run the read-only report checker with a fresh destination:

```sh
python3 -I -S -B evidence/kernels1466-original35-v10-recovered-report-20261213/read_report.py \
  --output /absolute/new-report-recovery.json
```

No native program or Torch process runs during this recovery. The reader checks
the original outer report and its embedded receipts. It does not reread the
historical full native streams, every historical source input, or all downstream
numerical records. The original F64/report.json and original35/report.json
paths returned FileNotFoundError when queried during recovery; this does not
establish whether their contents remain in an archive or another location.
The source-gates/report.json path remained present and its full remote file
hash matched the hash in the outer report, but its full payload has not been
included in this checkpoint.

`report-recovery.json` makes these boundaries explicit. Historical failures and
the earlier timeout observations are retained. The recovered outcome resolves
the uncertainty about the stored outer result without transferring its
acceptance to another image or claiming a new complete physical replay.
