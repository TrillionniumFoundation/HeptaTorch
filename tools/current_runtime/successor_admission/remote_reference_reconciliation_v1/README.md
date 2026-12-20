# Remote reference continuity

The original 72-case functional-shape Torch job now has its authoritative terminal record: exit 0, 1,533 complete stdout bytes, empty stderr, durable output and both EOF markers. The original job is `1a2941a6196-774e-cb81` on `ai395`. It was observed under the same identity and was not launched again. The nine original execution files and the original launch request/response are retained here. They include the 72 observations and 18 argument probes; the complete installed Torch distribution remains outside that execution's selected-input check.

Both inputs left unresolved by the earlier source33 input-recovery review were found at their original ai395 paths. The complete-file measurements match the frozen byte lengths, SHA-256 identities and modes: the 32,185,208-byte interpreter and 209,530,490-byte reference wheel. The SDK receipts retain their current remote versions.

This closes the availability question for those two remote files and the terminal-observation question for that old Torch execution. It does not restore the complete original physical input closure or run source33/original35 on a new runtime. The default remains 3844 / HTOPT067 and overall acceptance remains HOLD.

Run the data reader from a checkout:

```sh
python3 -I -S -B tools/current_runtime/successor_admission/remote_reference_reconciliation_v1/verify.py
```

The reader rechecks every local package byte, the complete original terminal streams and their bindings to the preserved old execution files. It performs no native or Torch execution and no network access.
