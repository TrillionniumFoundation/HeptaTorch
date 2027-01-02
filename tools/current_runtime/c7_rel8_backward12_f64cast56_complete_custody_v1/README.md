# C7 REL8 backward12 and F64 cast56: complete regression custody

This delivery preserves the two V1 failures before any case ran and the two V2 application runs. It does not execute or replay a native application, Torch reference, compiler, or machine checker.

| Original run | Preserved result | Complete stages | Native frames |
| --- | --- | ---: | ---: |
| regressions-v1/backward12 | FAIL before cases | 0 | 0 |
| regressions-v1/f64cast56 | FAIL before cases | 0 | 0 |
| regressions-v2/backward12, job 1a2d5ce91a4-2493-113f | PASS, 12 cases | 48 | 4,553 |
| regressions-v2/f64cast56, job 1a2d5cee9d9-2493-1144 | PASS, 56 cases | 168 | 5,138 |

The V1 process terminals remain unchanged. Their durable H job identifiers were not supplied to this capture, so the index records null and binds their exact original process-terminal bytes. The V2 reports and terminals retain the original observed limits, exits, EOF and cleanup results. Each application used its original 90-second CPU, 120-second worker alarm, 150-second outer deadline, and 2 GiB address-space limits.

## Complete contents

The archive contains 557 original files totaling 13,734,670 bytes: 22 files from both V1 runs, 500 files from both V2 runs, the complete 16-file client, and 19 distinct external request dependencies. This includes every original case result, raw input/output stream, process request/terminal/stdout/stderr, controller and request present in the four run directories. Fixed plans, references, helpers, supervisors, original control relations, native-image binding and machine report are included as exact external dependencies. The ZIP has 558 members, including the exact ORIGINALS.json census.

The 1,641,699-byte ZIP has SHA-256 8fe425ddf4e86dd653f90c2e6993e57f57613a05881fe8d6952c227a8768cf69 and is transported in 67 exact JSON/base64 segments. Every segment was created as an immutable Git blob and fetched in full for equality. The original per-file physical tuples, including nanosecond integers, are preserved only in the exact raw ORIGINALS.json and restoration report; this delivery does not parse and reserialize those tuples through JavaScript numbers.

## Actual custody and inverse

The capture process 1a2d5d743ad-2493-11e8 exited 0 with both EOFs, using 0.383811904 CPU seconds and 0.4514048230048502 wall seconds. It rechecked every original file and directory population after capture, verified the complete ZIP CRC/member list and all member bytes, and reconstructed the ZIP from all 67 carriers.

The independent restoration process 1a2d5d7c18e-2493-11f6 exited 0 with both EOFs, using 0.110282384 CPU seconds and 0.39346731299883686 wall seconds. It restored all 557 original files into a distinct directory, verified every complete byte string and CRC, and checked that the new files do not inherit original physical identities. Both custody operations retained the declared 60-second CPU, 90-second alarm and 512 MiB address-space bounds.

To restore a checked-out delivery into a fresh directory, run the included restorer with the exact index pin:

```sh
python3 -I -S -B controls/RESTORE_C7_REGRESSIONS.v1.py --index capsule/INDEX.json --index-sha256 0959f134243e8d01c35de1d441d0b2dfd40e18924c5015399ad02c39472afe18 --output /absolute/new/empty-destination
```

The restorer creates the destination exclusively and never executes the restored originals. Archive member hashes identify complete content, including reports that are embedded in the archive; they do not assert that each embedded member was separately uploaded as a standalone Git blob. Only rows in COMPLETE_DELIVERY.json marked whole_Git_readback_equal have that separate upload/readback qualification.

## Related fixed deliveries

The C7 HIA source and complete source inverse are in ledger 825dc10f1eac219ffdbdd872f26b1392ed770804. The strict seed12 observer controls are in 74b5b1bbeb0e6d41539a4134b804047105c47e97. The separately executed seed12 PASS and complete original I/O are in ee0bc08f3fc8a11324f91454df052f606f7c5d1d. This archive adds the two C7 regression runs and preserves their two pre-case failures; it does not replace any earlier execution identity or result.
