# Strict JSON reader for public SGD records

Version 4 fixes the two malformed JSON inputs found during the independent review of version 3. After either the structural-array comma or the top-level-object comma, the reader requires another value/key and rejects the closing delimiter. Duplicate-field detection, complete-file hashes, individual row hashes, metadata stability, bounded values, EOF checks and the original numerical/Owner predicates remain unchanged.

The complete runnable diagnostic package is preserved at [local_five_v4](../../tests/public_sgd_return_state_v1/local_five_v4/). The historical v3 source and its two accepted malformed fixtures remain intact.

## Exact changes

| Module | Change |
| --- | --- |
| stream_inputs.py | Two explicit trailing-comma rejection guards |
| run_one_bounded.py | Replace the one frozen reader SHA-256 with the actual v4 digest |
| check_streaming_original.py | Replace the same one frozen reader SHA-256 |

The complete forward and inverse transformations cover all three modules. The other 54 Python source bodies remain byte-identical. The ten parent JSON/README bodies also remain identical. The complete package has 67 source leaves and 755,974 bytes.

## Actual validation

- The complete 57-source Python AST check exited 0 (96d299).
- Both original invalid documents were accepted by the preserved parent reader and rejected by json.loads and the v4 candidate. The candidate's exact assertion messages are retained.
- The entire 280,547-byte valid fixture produced equal values and identical lazy/disk serialization. The actual regression exited 0 (353756).
- The original complete checker was run against all 54,764,065 bytes of the first original case. It exited 0 (42c4f7, terminal 2d1438). All 6,096 structural rows, 6,096 frames and 12,914 Owner rows were retained. Lazy and disk serialization reproduced every original byte; the complete 5,821,740-byte compressed journal also retained its original SHA-256.
- ROOT independently evaluated the complete V8 verifier, reproduced its full result, verified the three whole-module inverses, and bound all 134 old/new source inputs to the current tree and proposed files. The result is [root-review.json](root-review.json).

The supplied [source-pack.json](source-pack.json) and [complete-review.json](complete-review.json) contain every complete source body, every original tool receipt, the original checker failure and its explicit canonical-key correction, the full two invalid fixtures, and the complete legal fixture. [check_grammar_v4.py](check_grammar_v4.py) retains its exact actual execution source, including its original fixture path. The complete review states how to transport that fixture into an independent directory while preserving its pinned bytes. The generic original complete-record checker accepts explicit --root and --output arguments.

No native, Torch, cold build or original UNKNOWN task was rerun. This closes the two demonstrated JSON acceptance defects for the v4 source, without claiming a general proof for every JSON grammar difference. The expanded lifecycle reference schema and the default-three formal adapter remain separate open work. Historical 283 and the private original eleven provenance conditions remain unchanged.
