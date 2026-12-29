# Frozen native requires_grad attribute suite, R53 v2

`run.py` executes 160 separately created native processes against one explicitly pinned ELF and one complete fourteen-file client. The same controller is used for all before/after stages. It uses exact dyadic or complex seed bytes as an independent identity-leaf VJP oracle; tensor arithmetic runs in the HIA executable.

| Case family | Count | Contract exercised |
| --- | ---: | --- |
| Leaf flags and dtype admission | 80 | Real ranks 0, 1, 2, 3, 4, 5, 8, 16, 32 and 64; complex and integer/bool ranks 0–4 |
| Empty tensors | 6 | Shape, bytes and leaf-state preservation |
| Attribute deletion | 6 | Explicit rejection without state mutation |
| Non-bool assignments | 36 | Exact rejection of integers, None, strings, lists and floats |
| Backward and held gradient lifetime | 20 | Disable, query, ownership audit, rejected backward, reenable, clear and rebind |
| Nonleaf assignments | 12 | Both boolean assignments rejected without changing leaf or nonleaf storage |

Each backward case audits the native session while a disabled leaf still owns a gradient. It then checks the native refusal for disabled backward, clears the binding while a public gradient remains held, executes another backward, and verifies that the old gradient and seed bytes are unchanged. Every case releases all held values and audits the resulting native ownership state.

The transport checker is the unchanged published `tests/python_sgd_lifecycle_r52_v1/run.py` implementation. It verifies all envelope/body bytes, ordered request and response frames, exact executable identity, clean EOF, stopped process, zero exit code, empty stderr and no trailing stdout. Failed semantic cases remain failures even when their native processes terminate cleanly.

```sh
python3 -I -S -B tests/python_requires_grad_attribute_r53_v2/run.py \
  --client /tmp/heptatorch-gradient-state/candidate/canonical-client14 \
  --binary /tmp/heptatorch-gradient-state/native/heptatorch \
  --expected-sha256 68ff2167998b41e6c3fbe378c8a983f7a8d3ea161f5949035dac35720991bc64 \
  --output /tmp/heptatorch-requires-grad-canonical-results \
  --label gradient-state-canonical
```

Repeat with `client14` and a fresh result path for the matching client. An integrated successor must supply its own exact image hash and retain this original controller and case plan.

## Original evidence

`evidence/PACK_RECORDS.py` independently checks every raw trace again, archives all three chronological stages without changing payloads, and reads every archive member back. `evidence/REPORT.json` binds each original run, its complete plan, native image, result file and frame count. Decompress `evidence/ARCHIVE_INDEX.json.gz` to obtain the byte identity of every member in all three archives; its uncompressed identity is retained in the report.

The eight suite runs contain **1,280 native case processes and 61,604 request/response frame pairs**, including all observed failures: 69/160 on each original client, 147/160 after the setter-only change, 152/160 on the first native candidate and 160/160 on the final candidate. All 8,997 original raw files survive archival and independent readback. Earlier executor-loss records are explicitly outside these fresh v2 archives. The independent four-case shared-gradient supplement lives in `tests/gradient_state_r53_v1/` and does not alter this 160-case denominator.
