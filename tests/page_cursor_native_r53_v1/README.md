# Finite native descriptor-page and graph-owner regression

run.py uses either unchanged client restored from the combined47 source
package. Tensor arithmetic, graph state, allocation, backward execution,
and ownership queries are performed by the native HIA process.

The 12 cases are ranks 1 and 5 for each of:

| Source | Operation |
| --- | --- |
| float32 | self multiplication |
| float64 | self multiplication |
| float16 | cast to float32 |
| bfloat16 | cast to float32 |
| complex64 | cast to complex128 |
| complex128 | cast to complex64 |

Each case visits exact historical descriptor counts
254, 255, 256, 257, 510, 511, 512, 513, 1023, 1024, and 1025.
Real native create/release commands fill the history. Opcode 54 checks the
count after each batch. Public owner and liveness queries inspect the held
output Node and accumulator, and their identities survive every boundary.

After the last boundary a second independent graph is created on a later
page. Its native owner queries must be true while live, actual backward
values must match, and owner queries must be false after release. Both
Python Node wrappers must then be collected.

The first graph has three retained backward calls. Expected gradients,
exact gradient bytes, releases, Node collection, persistent page storage
counts, and the final native audit are checked.

## Execute

Build the candidate with
tools/current_runtime/page_cursor_portable_r53_v1/apply.py.

Build its original baseline independently:

~~~sh
python3 -I -S -B tools/current_runtime/r50.py \
  --package runtime/combined47_native_r47 --output /tmp/heptatorch-cursor-baseline \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session
~~~

Run the candidate matching-client suite:

~~~sh
python3 -I -S -B tests/page_cursor_native_r53_v1/run.py \
  --client /tmp/heptatorch-page-cursor-native/candidate/client14 \
  --native /tmp/heptatorch-page-cursor-native/native/heptatorch \
  --expected-native-sha256 7679d0be7d2a76966a968b04151d0361ef5c1dea7eef607c99f6c8c7b9036505 \
  --output /tmp/heptatorch-cursor-matching-candidate
~~~

Use the same controller with the baseline image and its client14 directory.
The baseline SHA256 is
3b17c3b2b83a19f4f30a42ac2ccae03da5ad9d5b7ba26eeddbf074553592ee72.
Repeat both suites with canonical-client14 and fresh output directories.

Compare each client pair:

~~~sh
python3 -I -S -B tests/page_cursor_native_r53_v1/compare.py \
  --baseline /tmp/heptatorch-cursor-matching-baseline \
  --candidate /tmp/heptatorch-cursor-matching-candidate \
  --output /tmp/heptatorch-cursor-matching-comparison
~~~

## Full replay and custody

Every case captures all original request/response frames, the frame log,
termination report, stderr, and output after the last response. A second
fresh native process receives every captured request body in original order.

Some unchanged client paths record a native refusal before their release
fallback. Replay must reproduce that exact refusal status. These frames are
retained and their full bytes are compared. Unexpected success or a
different refusal fails replay.

The runner requires identical stream bytes, frame pins and ordinals,
complete envelopes, no trailing bytes, stopped processes, exit zero, clean
EOF, empty stderr, no cleanup error, no automatic retry, and unchanged
native/client/controller inputs. The comparator also checks the preserved
controller and full observation files between both independent builds.

## Separate expected-success contract

probe_grad_clear.py exercises six half/bfloat/complex cast-backward cases.
The contract is successful x.grad=None followed by a None getter.
Refusal remains FAIL and produces a nonzero process exit. The probe records
before/after gradient bytes and the owner audit after cleanup. These
diagnostics are reported separately from page-cursor replay.

This finite plan does not establish every private owner-table entry, raw
page address, unrestricted SOURCE admission, all 3,043 compatibility
obligations, or a complete PyTorch replacement.

## Recorded fresh execution

All four suites (candidate and baseline, each with matching and canonical clients) passed 12/12. Both complete baseline/candidate comparisons passed. The recorded total is 48 case runs, 528 descriptor-boundary observations, 48 later-page live-graph cases, 37,796 original capture frames, and 37,796 independent replay frames.

[evidence/REPORT.json](evidence/REPORT.json) summarizes the finite results. The five complete tar.xz bundles preserve all original file payloads, including every native frame, event log, process-termination record, observation, and known-failure diagnostic. [evidence/ARCHIVE_INDEX.json](evidence/ARCHIVE_INDEX.json) lists every payload hash. The exact archive-creation controller is preserved as evidence/ARCHIVE_CONTROLLER.py. Tar headers are normalized; every decompressed payload was compared with its original bytes and all original files were reread after archival.

The separate grad=None diagnostic remains FAIL: six unique cases, each failing on both native images, for 12 failed runs. The complete case results are identical between baseline and candidate. These failures remain explicit alongside the finite page-cursor passes.
