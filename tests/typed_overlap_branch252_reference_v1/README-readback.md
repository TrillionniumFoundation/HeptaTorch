# Prepared complete252 output reader

`read-report.py` is an ordinary Python consumer for the future full252 report. It does not import Torch and cannot create a numerical reference.

The exact 24,683-byte reader (SHA256 `c0865e4b84e840a68cc37455d1de7ccde9ef699aa1784f7974a0ec77c31870b3`) was actually parsed and compiled by cloud Python with `-I -S -B`. Its main function has not run because no252 reference report exists. No synthetic outputs or tests mirroring a numerical implementation were generated.

Invoke it only after the reference finishes, with the actual authoritative report size and SHA256:

```text
python3 -I -S -B read-report.py --report /absolute/original/report.json --expected-report-bytes ACTUAL_BYTES --expected-report-sha256 ACTUAL_SHA256 --producer /absolute/fixed/producer.py --population /absolute/fixed/complete-population.json --output /absolute/new/readback
```

It consumes all252 exact ordered cases and all756 backwards. It verifies every complete logical word against the captured physical storage and geometry, every original leaf/view/clone/seed including canaries and Versions, all five nullable targets, all hook sequences, all11 held observations, the repeated identity of the untouched branch, clear behavior, and complete input immutability.

The original Tensor, data-pointer and StorageImpl matrices are all retained as actual data. The reader validates equivalence relations and their observed payload consistency without replacing StorageImpl identity by a pointer or turning None into an empty or zero gradient. Its gzip output contains every case's complete input and held identity matrices, labels, None states and Versions; each complete row is read back with SHA256, gzip CRC and EOF.

The reader leaves the full input report untouched, hashes it before and after, and binds the exact producer and full population. It does not recompute tensor arithmetic or claim a native result. The H launch request, terminal, full stdout/stderr, dual EOF and Python executable before/after checks remain separate required custody inputs; this report-only reader explicitly says it has not validated those external process receipts.

Root's separate cloud Python review in `independent-python-review.py/json` actually compiled the three prepared source files and checked the whole original168 inverse, all15 unchanged functions and all252 complete source rows. It did not execute the original desktop20GiB gate, Torch or native code. The earlier source-only V8 and unexecuted-desktop statements remain unchanged historical records.
