# Recover reports from two fixed original failed native runs

This package prepares read-only report recovery from two original artifacts. Its two fixed inputs feed two independent jobs. It does not rerun the original native or Torch programs and does not grant qualification.

| Original scope | Run | Job | Artifact |
| --- | --- | --- | --- |
| Typed permute, no AD | 51202786564 | 158149757999 | 17616096065 |
| F64 mean, no AD | 51199491086 | 158138606415 | 17617001572 |

The complete repository/run/job/head/workflow/artifact/name/size/digest tuples are in the inputs and the inspection record. Their original heads are `f36e9d0ce52769f4a2b576b7a10da125cc325193` and `cb98c3f53feea9cabb6b89f055268f469b5dc421`. Run/job/artifact metadata came from the parent's verified original metadata. This preparation read immutable source objects; it made no original job-log or artifact-content request.

## Exact reader derivation

The original reader remains unchanged at `continuation/f64_nested_sub_v1/allocation-followup-v1/failure-recovery-v1/read_original_allocation_failure.py`, blob `a2683bb146f1395ae4eb30968232d0e632bf4990`, 34,237 bytes, SHA-256 `62ba68380064506093f326c7990f9e8806b15a0ecb4c4c54f36ab57588cbd14c`.

`read_two_original_failures.py` is a separate complete copy with exactly two literal edits: insertion of the pure `admit_original(config)` function immediately before `main`, and replacement of the original three-line allocation guard with one call to that function. Admission requires one complete, type-exact tuple. Mixing fields between the two tuples is rejected. The helper performs no I/O.

`source-inspection.json` contains both literal boundaries. Applying the inverse restores the entire original reader. All 14 original helper/class definitions, including `RangeFile`, HTTP handling, member selection, failed-attempt accounting and `selftest`, are byte-identical. Apart from the admission call, `main` is unchanged. Historical allocation schema names, console markers and descriptive strings remain inherited labels; they do not change the fixed new tuples or imply qualification.

The original complete input is blob `207e2fe48b91a54311fbe820eed4f62c4cc05e09` from immutable commit `2c2e8cdb3c45d3b86866680eb9baa4edc702a983`. Its entire UTF-8 body is embedded and identity-checked in the inspection record because that historical path has a later input in the active branch. No existing input is replaced.

## Original members and diagnostic fields

The workflows, fixtures, drivers, suites, native adapters and supervisor were read in full, checked against their complete three-part identities, and matched to the original immutable head trees. The inspection record retains the exact original upload steps, source path anchors and diagnostic-key sources.

Each input selects 18 exact suffixes below its original scope directory:

- The complete `qualification/collection-report.json`, which is mandatory.
- For each original child, `torch`, `native-a` and `native-b`: its supervisor `runner.json` and `runner.stderr`, child report, suite report and saved suite progress.
- The source-preflight report and qualification console.

Torch progress is in the child directory; native progress is in that child's `native-adapter` directory. Every projected diagnostic key is written by the pinned original collector, child, suite or supervisor. Each read member is saved whole before the named-key console projection is produced.

The original upload lists four directories under `runner.temp`, including `hia-typed-permute-noad-51202786564-1` or `hia-f64-mean-noad-51199491086-1`. Selectors retain that directory basename, and the unchanged reader rejects ambiguous suffixes. Small terminal receipts and stderr precede larger child and suite reports.

Missing optional members retain explicit absence records. Oversized, encrypted, unsupported, corrupt or unread data follows the unchanged reader's handling. A missing, refused or incomplete collection report prevents recovery success while already saved diagnostics remain available.

## Limits and failure accounting

All nine limits are copied exactly from the original input:

| Limit | Bytes or count |
| --- | ---: |
| One artifact HTTP range | 33,554,432 bytes |
| Reserved artifact-range response-read budget | 134,217,728 bytes |
| Range attempts | 256 |
| Cache block | 1,048,576 bytes |
| Cache capacity | 12,582,912 bytes |
| ZIP members | 200,000 |
| One selected member, compressed and uncompressed | 16,777,216 bytes |
| Attempted selected member bytes | 67,108,864 bytes |
| Inline stderr | 65,536 bytes |

Failed range attempts retain their request slots and reserved response-read bytes, including the extra byte used to reject overlong responses. Failed member reads consume their selected-byte reservation. An exact failed HTTP range is not retried. The reader's unchanged actual ZIP32/ZIP64, response-validation, oversize, CRC and failed-attempt controls execute before any original metadata or artifact request.

Range recovery cannot verify the digest of the complete multi-gigabyte archive. The declared digest is checked against the fixed original API metadata; each retained selected member receives its own complete identity and ZIP CRC validation.

## Independent jobs and actual source controls

`.github/workflows/hia-two-original-native-failure-report-recovery.yml` contains two independent jobs with read-only contents/actions permissions. There is no schedule, manual dispatch, dependency between jobs or native build. A path-filtered push on `hia/continuation-20261215` activates the executable inputs and workflow. Re-run attempts are excluded.

Each job first executes `check_source.py` under isolated CPython 3.12. Its 25 controls cover the whole literal forward/inverse, all 14 preserved original definitions, both valid tuples, all 16 single-field crossmixes, and rejection of the old allocation tuple, unrelated repository/run, missing job and numerically equal floating-point run ID. The controls call the complete imported reader's actual admission function without HTTP or entry-point execution.

Each job then runs the reader once with its fixed input SHA-256. The inherited reader revalidates the completed failed run and exact unexpired artifact metadata before obtaining a signed range URL. The job identifier is bound by admission; the inherited reader does not query a separate job metadata endpoint. It never calls the original job-log endpoint.

The command has a 600-second deadline with SIGINT and a 30-second hard-kill grace. Its step limit is 12 minutes and the job limit is 20 minutes, leaving time for the always-run upload of complete and partial outputs. A hard kill or infrastructure failure can prevent a final report; files already retained remain available for that upload.

Actual CPython controls and artifact recovery are pending at preparation time. The checked source and literal inverse establish the reviewed code and inputs. Actual job results must supply execution evidence. Recovery success means only that the complete mandatory original report was recovered within unchanged limits; original native and Torch qualification remain ungranted.
