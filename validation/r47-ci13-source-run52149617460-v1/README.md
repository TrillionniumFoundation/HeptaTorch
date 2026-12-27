# CI13 source execution records: run 52149617460

This package preserves seven complete original UTF-8 files from the successful source-only CI run at commit ed4125b2677d09a9e72c2241541413bda8aaca8f.

The compressed bundle contains the full final report, full artifact index, original inputs, final generic source index and report, the complete 2,600-member ZIP audit, and the complete collection of 91 original control/request/launch/receipt/cgroup/stdout/stderr records. The reader restores every original byte and checks the original fixed lengths and SHA256 values. JSON integers are parsed by Python; the original record text is never regenerated.

The original ZIP is 168,892,715 bytes with SHA256 670610d5f549ba6ee16c92d4f09d978c2defef5fdb2ccdc2a44d8b0314bfff32. Its full 2,600-member audit covers 816,804,108 logical bytes, including all 2,598 artifact-index rows. The ZIP itself and all 2,600 member bodies are not copied into this small record package. The original ZIP location and every member digest remain available in the preserved audit.

## Verify or restore

Run the checked-in reader with the standard library only:

```sh
python3 -I -S -B VERIFY_RECORDS.py --output /absolute/fresh/directory
```

Without --output, the reader only verifies. With --output, it writes seven original files under records/ and all 91 nested original records under actual/. It requires a fresh output directory and verifies every restored file.

The package manifest and lock bind every checked-in member. Base64 parts are bounded at 48 KiB of text, decoded strictly in order, and form exactly one zlib stream with complete compressed and decoded SHA256 checks.

The reader checks the recorded thirteen-stage identity, commands, dependencies, budgets, complete exit records, observed cgroups, original environment, and output hashes against the frozen source records. This is a readback of an existing CI run. It does not run source materializers, the compiler, linker, native runtime, Torch, or another CI job. It does not transfer native or behavior qualification.
