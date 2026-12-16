# Original 3,292 graph cases on the exact cumulative 2455 image

These adapters execute the complete frozen graph gates on this exact source:
`b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e`.
The selected ELF is
`f8834c96f65d67bae52c71a3bb9ea92e12877e8ba1ab5a846539cc7e90afdacb`.

## Recorded qualification

`result-v1.json` binds the completed actual native runs and normal complete raw
replays for all 3,292 cases. They passed 13,168 backward calls, 3,292 gradient
clears, 21,096 prefix rollbacks and 18,776 stale refusals with zero actual
mismatches. The readers consumed 97,766 frames, 146,608 Owner observations,
185,679 complete files and 102,556,435,200 reconstructed logical Owner bytes.

The initial concurrent admission attempt lost the executor session and is
retained separately. A later disk-space pause stopped direct2088 before native
execution. Its fresh native run subsequently completed all 2,088 cases and all
132 sessions successfully, but exhausted disk space while writing only the
outer integration receipt. The complete original raw replay then verified
every frame, Owner and original file. Receipt continuation preserved all
2,097,152 truncated bytes as the exact prefix of the completed original
deterministic receipt and changed no other raw file. The normal canonical
replay ran again afterward. The failed outer process remains recorded with
exit code 1; neither HIA nor Torch was rerun to recover the receipt, and no
failed numerical result was relabeled. The result pins each recovery record.

The separate extra controls have their own receipt when executed; their counts
are never merged into this 3,292-case qualification.

| Population | Original cases | Backward calls | Gradient clears | Prefix rollbacks | Stale refusals |
| --- | ---: | ---: | ---: | ---: | ---: |
| `chain1032` | 1,032 | 4,128 | 1,032 | 7,476 | 7,476 |
| `direct2088` | 2,088 | 8,352 | 2,088 | 12,528 | 10,440 |
| `layout112` | 112 | 448 | 112 | 672 | 560 |
| `version60` | 60 | 240 | 60 | 420 | 300 |

`admission.py` derives the whole preceding 2431 admission. It rechecks the
original paired 2414 ancestry, freshly regenerates all six source compositions,
and checks all 44 compiled native units, objects, linker and process artifacts.
The final source has exactly 41 additions and nine changed original functions.
The complete original inverse and native-artifact predicates remain explicit.
The candidate itself has one fresh native build; no paired-candidate claim is
made.

`derive.py` pins and reversibly specializes the whole preceding graph adapter,
runner and replay entry. The underlying original native/replay modules, case
counts, numerical comparisons, geometry, Owner census, rollback, lifetime and
transport predicates remain unchanged. Their complete source inverses and the
new profile inverses are retained in the reports. No result from 2414 or 2431
qualifies the new executable.

Run each original population against its complete separately recorded actual
Torch reference. Use a fresh output directory and keep the entire native output
for replay:

```sh
python3 -I -S -B tests/rankn_extensions_autograd_v2/run.py \
  --population chain1032 \
  --runtime /absolute/path/to/exact2455-build/native/heptatorch \
  --build-report /absolute/path/to/exact2455-build/build.json \
  --reference /absolute/path/to/complete-chain-reference \
  --output /absolute/path/to/native-output \
  --source-sha256 b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e \
  --native-sha256 f8834c96f65d67bae52c71a3bb9ea92e12877e8ba1ab5a846539cc7e90afdacb
python3 -I -S -B tests/rankn_extensions_autograd_v2/replay.py \
  --population chain1032 \
  --runtime /absolute/path/to/exact2455-build/native/heptatorch \
  --build-report /absolute/path/to/exact2455-build/build.json \
  --reference /absolute/path/to/complete-chain-reference \
  --native /absolute/path/to/native-output \
  --output /absolute/path/to/replay-output \
  --source-sha256 b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e \
  --native-sha256 f8834c96f65d67bae52c71a3bb9ea92e12877e8ba1ab5a846539cc7e90afdacb
```

Repeat with `direct2088`, `layout112` and `version60`, selecting each original
reference population without adding or removing cases. Run complete historical
admission processes sequentially on a memory-constrained host. Both before and
after build admissions still execute in full.

`controls.py` separately executes the whole original extra protocol/lifetime
control function and its complete raw replay. It covers invalid headers and
no-AD use, depth nine, the old 60015 chain route, nonleaf gradient access,
overlapping intermediate views, private-root access, stale handles and hidden
ancestor release/backward. Its counts are not added to the 3,292 Torch cases;
it neither reruns the 1,032-case population nor claims native allocation-failure
coverage.

The original finite CPU F32 rank-5-through-64, bounded view-chain and seed domain
remains unchanged. Mixed general graphs, higher-order differentiation, complete
dtype/operator coverage and full PyTorch parity are outside these gates.
