# Complete original3043 timeout evidence

[Run 52883855836](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/52883855836), at source commit `782ac5c3f5d5b5f9b42c038feceb9129a165d19e`, invoked both original 3,043-case routes. Both workers hit the unchanged 1,200-second limit. This directory preserves their exact failure records and complete outer result reports.

## Observed result

| Route | Worker elapsed seconds | Worker exit | Outer exit | Confirmed complete cases | Recorded mismatches |
| --- | --- | --- | --- | --- | --- |
| Matching | 1200.048810671 | -9, timed out | 1 | 256 | 0 |
| Canonical | 1200.048657917 | -9, timed out | 1 | 256 | 0 |

The original worker population remains 24 batches and at most 48 native/replay processes per route. Both complete stdout streams contain exactly two batch-completion records, at 128 and 256 cases. Each route also completed its third native batch, but the third replay has no complete terminal or Owner result. That partial batch is not counted as passed.

The original budgets remain 1,200 seconds per worker, 1,300 seconds per outer service, 4 GiB, Nice 0 and no CPU quota; native/replay session limits remain 30/10 seconds. Both worker streams reached EOF, the child was reaped, and the original 15-second descendant cleanup recorded no remaining children. The outer services exited 1 and remain failures.

The two restored 5,888,486-byte and 5,902,465-byte reports are complete **outer** result reports. They explicitly record the missing full native-worker terminal report. No complete native3043 result is fabricated from partial progress.

## Complete artifact and source custody

Artifact `18298223499` is 273,272,619 bytes, SHA-256 `b07b818361429de8c8040aa864119cb7e310f4093f72efa2d7a7096937096271`. The complete archive reader streamed all 25,772 members and 1,468,285,441 expanded bytes, including every CRC and SHA-256. It executed no archived Python, Torch or native program.

The whole 8,166,495-byte member inventory and both complete outer reports are retained in lossless gzip envelopes. Root independently read all thirty-three delivered Git objects, decoded all three streams, matched the twenty-two separately published raw route files to their original archive members, and checked the complete original request, stream, process, resource and cleanup bindings.

The five source controls under `original/` have distinct provenance. `owners.hepta` matches three complete archive members. The other four complete source files match both actual worker requests and their recorded watched-input identities; they are not falsely described as raw files inside the artifact. Each complete outer report retains all 7,358 watched-input records.

## Reproduce the readback

Restore the exact original JSON and JSONL bytes into a new directory:

```sh
python3 restore_failure_reports.py . /tmp/heptatorch-original3043-restored
```

The restore tool verifies the complete fixed envelopes, original compressed bytes and one bounded gzip stream, then writes new files with exclusive creation. It preserves original JSON numbers without reserialization. `ROOT_ACTUAL_RESTORATION.json` records the actual successful restoration of all 19,957,446 bytes.

Given the original artifact ZIP, reproduce its complete inventory and wire census:

```sh
python3 VERIFY_FAILURE_ARCHIVE.py /path/to/complete.zip /tmp/heptatorch-original3043-archive-readback
```

`DELIVERY_LEDGER.json` binds the thirty-three original delivered files. `ROOT_COMPLETE_REVIEW.json` preserves root's source, archive-member and complete terminal checks.

## Measured repair target

The first canonical batch has 107,775 frames, including 72,741 query7/action2 records. The first matching batch has 108,956 frames, including 64,083 such records. Their first two native/replay pairs have identical request, response and frame-log streams, and each complete replay checks all 1,282 Owner observations.

These measurements identify a concrete optimization target in the native Owner/query transaction path. They do not establish that any proposed fast path preserves the entire write set, entry synchronization or rollback. The implementation must preserve those semantics and pass both original full populations under the original budgets before this blocker can close. Full original3043, original SOURCE, original32 and all full subsystem contracts remain separately open.
