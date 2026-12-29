# Complete R53 native integration: 842 unchanged cases

All five fixed populations pass on complete source index `6ca4eb49…` and the
fresh `b7c2cf46…` HIA image. Every original runner, case and expected result is
retained in the byte-identical 4,520-byte `FROZEN_INPUTS.json`.

| Original population | Client 14 | Canonical client 14 | Total |
| --- | ---: | ---: | ---: |
| Integrated sum, gradient state, optimizers and page cursor | 340/340 | 340/340 | 680/680 |
| Typed WeakTensor / StrongHold | 38/38 | 38/38 | 76/76 |
| Floating Parameter | 33/33 | 33/33 | 66/66 |
| Gradient clear | 6/6 | 6/6 | 12/12 |
| Shared gradient | 4/4 | 4/4 | 8/8 |
| **Complete fixed population** | **421/421** | **421/421** | **842/842** |

The actual execution contains **866 clean native processes and 91,097 complete
request/response frame pairs**, with zero transport failures. The 24 page-cursor
cases each have their original independent replay, accounting for the additional
24 processes. The clear cases retain their original capture and frame readback.

## Exact aggregate-status correction

The preserved v2 controller ran all seven outer groups to completion. Its reader
incorrectly required the short `PASS` token from the older 680-case controller,
whose successful terminal state is `PASS_FINITE_INTEGRATED_QUALIFICATION`. The
old outer report therefore remains `FAIL`, reporting only the other 162 cases,
even though its complete original 680 child reports 680/680 and exits zero.

The new `run.py` changes only that status adapter and its schema version. It
recognizes the exact original success token, preserves it as `original_status`,
and returns a normalized group status. It retains all original count, native
identity, complete-population and unchanged-input checks. `ADAPTER_DELTA.json`
binds both complete runners. The original v2 runner and execution are preserved.

The separate `readback.py` was actually executed on that completed v2 capture.
It validates the original seven process records and their complete pipes,
rechecks the complete source110/cold65 binding, rereads all 866 native transports,
and requires exact equality with the original complete transport inventory. All
**6,215 evidence files / 62,293,526 bytes** are inventoried before and after.
Its actual result is **PASS 842/842**, in **10.545273514 seconds**, with exit zero,
both pipe EOFs, empty stderr and every bound input unchanged. This readback starts
no native process; its native observations come from the retained v2 execution.

The original failed 672/680 report and the actual new successful 680/680 report
are retained as complete compressed control fixtures. `controls.py` accepts both
with their respective results, reproduces the exact v2 adapter error, and rejects
ten altered status, count, identity, execution and input-stability records.
These are adapter controls, separate from the native case population.

## Fresh execution

The repository's `make r53-integrated-native`, `make r53-integrated-machine` and
`make r53-integrated-test` entries restore the complete source, construct a fresh
image, check its linked bytes and stack paths, and execute this corrected full
842-case entry. Each output directory must be fresh.

```sh
python3 -I -S -B tests/integrated_qualification_r53_v3/run.py \
  --candidate /absolute/candidate \
  --composition-index runtime/integrated_compat_r53/COMPOSITION_INDEX.json \
  --source-index-sha256 6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5 \
  --binary /absolute/native/heptatorch \
  --expected-sha256 b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6 \
  --build-report /absolute/native/build.json \
  --output /absolute/fresh842
```

`readback.py` takes the same image/source arguments plus `--execution` pointing
to the completed original v2 capture and a fresh `--output`. It is deliberately
bound to the original capture paths; moving records does not silently rewrite
their absolute provenance. Fresh native execution is portable through `run.py`.

Full SOURCE semantic admission, the original 3,043-case qualification and the
17 complete PyTorch subsystem contracts retain their separate acceptance gates.

The [complete original capture and independent reviews](../../validation/integrated_highcomplex_review_r53_v1/README.md) retain all 6,215 native execution files in a fully decoded and rehashed archive, alongside the original failed aggregate and its correction.
