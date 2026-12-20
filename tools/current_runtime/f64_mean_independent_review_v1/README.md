# Independent F64 mean and held-view lifecycle review

The unchanged eight-case matrix passes on the `7cf5f7b0` native image. Two additional sum controls also pass: releasing a strided or overlapping parent view no longer prevents the result's backward operation. This directory preserves the earlier failures, the evidence used to locate their cause, and the complete new results.

These are finite functional checks using an independently derived rational reference. Torch was not installed in the local interpreter and was not executed. This package does not establish full numerical interoperability, source33, original35, global owner invariants, or default-runtime qualification.

## Results

| Physical image | Frozen matrix | Recorded checks | Complete native frames | Process result |
| --- | ---: | ---: | ---: | --- |
| `b8c3ff76` | 1 / 8 | 59 | 131 | Eight clean native exits; overall functional FAIL |
| `cf10cbcc` | 6 / 8 | 301 | 407 | Eight clean native exits; overall functional FAIL |
| `7cf5f7b0` | 8 / 8 | 343 | 447 | Eight clean native exits; overall functional PASS |
| `7cf5f7b0`, original two sum-release controls | 2 / 2 | 67 | 84 | Two clean native exits; functional PASS |

The final eight-case execution took 3.544234485 seconds; the two sum controls took 1.271363131 seconds. Both outer processes exited 0, produced no stderr, and reached both EOFs. Input bytes and recorded physical identities were checked before and after each execution.

The fixed matrix covers non-power-of-two counts 3 and 5, an empty input, an unchanged explicit seed reused across backward calls and graphs, output retention, pre-existing input and output gradients, repeated backward, a released nested-mean parent, and released strided and overlapping parent views. The independent sum control retains the same pre-existing-gradient and seed requirements. The matrix and its original assertions did not change between the three images.

The original six diagnostic controls are retained in both collector versions. They showed that both old b8c3 and first-mean cf10 failed the two sum parent-release cases, while cf10 mean with the parents kept public passed. The first collector failed to catch a secondary audit error and aborted four children with exit -15; their `binary_after` fields are null. Those four transports remain failed and incomplete. The corrected collector preserved the same case expectations and recorded all six normal native exits.

## Release boundary and source review

Two read-only observation sessions captured four complete owners each. All eight compressed snapshots decode to 3,495,040 bytes in total. The archive includes every owner byte, every captured mapping, all 84 descriptor words for each selected tensor, all eight family inventories, all request/response frames, and both terminal records.

In the first mean image, public release retired the parent view's family1 row and cleared its active flag and view-root fields even though its internal graph reference remained 1 and the result still named it as a parent. Audit then refused with status 9 and backward refused with status 7. Complete post-release owners remained byte-identical across these two refusals. The observation code only read its own native children; it made no memory writes.

The successor adds a selected held-view path to `typedclone2711_previous_tensor_row_release`. It requires F64, rank at most 4, active and live descriptor flags, positive internal references, requires-grad, kind 44, and zero public references. It then uses the existing complete node validator and exact incoming-parent count. Failed validation still rejects. Zero internal references still follow the existing cleanup path.

The independent source review checked the whole projected source in both directions: substituting the complete release body takes source `6c5e734a...` back to the exact `25d8e9d1...` first-mean source, and the forward substitution reconstructs every successor byte. The other three mean bodies and all other functions are unchanged between those two sources. This is a local source review; it does not replace the full source33 admission callback or prove arbitrary owner states.

See [source-review.json](source-review.json) and [RESULTS.json](RESULTS.json). The full original build receipt, full bodies, source identities, review scripts, and the first review collector's schema error are in phase3.

## Recover and verify all recorded evidence

From the repository root:

~~~sh
python3 -I -S -B tools/current_runtime/f64_mean_independent_review_v1/recover.py \
  --output /absolute/new/directory
~~~

The output directory must not already exist. The reader:

- reconstructs all three complete archives from their text transport parts;
- checks every compressed byte, full decompressed tar, manifest, file byte and mode;
- restores all 442 logical originals (3,183,965 bytes), with explicitly new physical identities;
- recreates the rational oracle matrix byte for byte;
- checks every complete request and response frame against its ledger and exact recorded terminal;
- reevaluates all saved numerical observations against the independent rational expectations;
- decodes every full owner snapshot and checks the complete descriptor and family records;
- preserves the old failures and nonclean exits without promoting them to success.

This is a data-only recovery. It does not launch a native runtime, read live process memory, compile HIA, or run Torch. Its successful exit means the recorded evidence was recovered and checked; it does not turn old functional failures into passes. The independent complete recovery took 1.137675317 seconds, exited 0, and preserved the original failure/PASS distinctions.

The three archives contain 91, 225, and 126 original files respectively. Their compressed sizes are 110,673, 200,748, and 163,268 bytes. Full identities and per-case terminal expectations are in [archive-index.json](archive-index.json).

The complete-reader first attempt incorrectly demanded a post-exit native identity from the four historically aborted children. The original failure is kept under `evidence/complete-reader-failed-v1`; `development/nonclean-correction.json` explains the narrowly scoped data-reader correction. The final reader still requires exact before/after identity for every clean execution.

## Repeat the fixed numerical matrix

Supply a separately restored or built native image with the exact SHA below:

~~~sh
python3 -I -S -B tools/current_runtime/f64_mean_independent_review_v1/run_independent.py \
  --binary /absolute/path/to/heptatorch \
  --sha256 7cf5f7b088a2a97d7515bbf910b5addaa547e145ded6d74b8c84e6580c887bae \
  --bindings tools/current_runtime/f64_mean_independent_review_v1/bindings \
  --matrix tools/current_runtime/f64_mean_independent_review_v1/matrix.json \
  --matrix-sha256 f22039100299f57d4404c74c0e1b683eb8487b602d1b622370c02d47754966d6 \
  --output /absolute/new/result-directory
~~~

The native binary and full source aggregates are external implementation inputs; they are not duplicated in this small review package. Their exact identities and complete build receipt are preserved. Rebuild or restore them through the corresponding mean implementation package. This package neither changes the default runtime nor substitutes the recorded image identity for a new physical execution.
