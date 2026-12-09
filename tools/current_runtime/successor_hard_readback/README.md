# Complete Hard1044 successor record admission

This directory adapts the frozen complete Hard1044 physical reader to the actual
1009-function image. The actual live Hard v3 run and the complete record reader
both exited successfully. This is the original 1,044-case / 814-total-backward /
282-view-backward scope, including all 67 original live assertion ASTs.

The actual image is:

- Source: `5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7`
- ELF: `5e8d7b44f4d7599c2c25ef60edde94ea4aec1042580a392be5e0c2ba132added`
- 1,009 functions and 21 translation units, independently read from both real cold builds.

## What changes

`reader.py` derives two complete original files using exactly five metadata
changes: the gate source/image constants, the qualifier SHA, and the qualifier
and supervisor paths. It recovers both original files byte for byte. Every
original gate definition and every reader definition except the two path
literals in `process_admission` remains byte-identical. All original assertions
are checked as unchanged ASTs.

The live qualifier has a separate three-site complete inverse to the frozen
qualifier: require both physical builds and the actual 972 predecessor, select
the complete 1009 source admission, and select the unchanged original capture
module. All 67 original assertion ASTs remain unchanged. The supervisor's
complete `identity`, `process`, and `recheck` definitions must be byte-identical
to the original CI.

The additional admission binds the actual successful outer process, both
complete outer streams, the real pre-spawn intent, the actual 972 source/image,
and the complete common two-cold/source-to-original800 proof. The unchanged
original input binder receives this additional input domain; its predicates and
final full reread are retained.

## Actual verification

The durable ai395 execution records are preserved in
`evidence/hard-v3-ai395/`; the complete raw capture remains under the recorded
task directory identified by the copied process records.

| Gate | Actual result |
| --- | --- |
| Live original Hard scope | H job `1a25a837273-e37d-2296e`, exit 0, complete durable stdout 266 bytes, empty stderr |
| Complete physical reader | H job `1a25a8d3a80-e37d-22a30`, exit 0, complete durable stdout 148 bytes, empty stderr |
| Complete metadata/source inverses | H job `1a25a8c1f73-e37d-22a10`, exit 0; five metadata plus three qualifier removed-site rejections |
| Additional outer-record controls | H job `1a25a8f93c2-e37d-22a57`, exit 0; 29 private fixture mutations rejected |

The original physical reader checks the full file census, pre-spawn input
snapshots, process/PID/argv/environment identities, source inputs, all eleven
reference provenance predicates, complete reference wheel entities, native
transport/Owner records, all 2,935 expected entities, and both complete streams.
The recorded scope has six native sessions, 1,064 actual forward calls,
831 actual backward calls (829 successes and two expected exceptions), and five
arithmetic calls.

The earlier Hard v2 worker succeeded, but its outer supervisor failed because
it compared the 282 view-backward denominator against the 814 total-backward
denominator. Its original source, raw records, and outer failure remain intact.
Only the separately executed successful v3 run is admitted here.

## Use

Run with an isolated, unoptimized standard-library Python:

```sh
python3 -I -S -B tools/current_runtime/successor_hard_readback/reader.py controls --output NEW_SOURCE_REPORT.json
python3 -I -S -B tools/current_runtime/successor_hard_readback/reader.py read \
  --recorded-output ACTUAL_QUALIFICATION_DIRECTORY \
  --execution-directory ACTUAL_EXECUTION_DIRECTORY \
  --output NEW_READBACK_DIRECTORY \
  --outer-terminal-status ACTUAL_H_TERMINAL_STATUS.json \
  --expected-outer-terminal-sha256 SHA256_OF_THAT_EXACT_JSON \
  --expected-outer-job-id ACTUAL_H_JOB_ID \
  --outer-stdout COMPLETE_OUTER_STDOUT \
  --outer-stderr COMPLETE_OUTER_STDERR \
  --expected-first-build-sha256 EXACT_FIRST_BUILD_RECEIPT_SHA256 \
  --expected-second-build-sha256 EXACT_SECOND_BUILD_RECEIPT_SHA256
```

The terminal-status and stream files must come from the actual durable process
API. The reader requires a confirmed successful terminal publication, integer
exit 0, no timeout or cancellation, complete untruncated synchronized durable
streams with exact byte counts, empty stderr, and the exact final live summary.
`controls.py` uses private copies to reject failed, incomplete, altered,
miscounted, or wrong-image outer records. Its private fixtures do not constitute
execution evidence.

## Scope

The live qualifier executed the original numerical and ownership assertions.
The separate reader validates the complete serialized physical records and
preserves the original result gate. It does not independently replay every
numerical predicate, reconstruct all native requests, or execute native code,
Torch, or a compiler. These bounded results do not imply a complete PyTorch
rewrite, broad dtype/device coverage, or completion of the separate full33
successor extension matrix.
