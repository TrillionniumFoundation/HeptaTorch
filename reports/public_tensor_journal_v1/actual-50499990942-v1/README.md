# Actual standalone journal CPython receipt

This report binds run 50499990942, job 155820984902, attempt 1, head 72bf27318217ee1baa9a940104877ef986b20d56. The official run, all jobs, all artifacts and complete 39,196-byte job log were independently fetched again through the GitHub connector.

The log contains the complete source admission, the entire compact actual report and a separately emitted identity of the on-disk report. The full original test source specifies compact stdout and sorted, indented on-disk JSON. Lossless parsing and exact reserialization recover all 12,848 on-disk bytes, SHA256 c3729c6f8645f7a6d619c483a6b137f4c4369c0f9b11be2b92e37cfabffd865e. No report fields are omitted.

The independent reviewer passes 115 checks. It verifies all ten original groups, the complete four source pins, original workflow steps, complete ordered fields and refusal messages, source identity, and original execution flags. It independently reconstructs the roundtrip and abrupt-exit serialization models and the exact serialized byte lengths for the three scaling workloads. The 32/128/512 request runs performed 64/256/1024 writes totaling 19,417/78,026/313,442 bytes. Wall-clock speedup is explicitly not measured. The fsync error is the original intentionally injected OSError; it is not represented as an accidental host storage failure.

The event fields named native_frame and native_status are fixture records constructed by the original CPython test. This execution did not execute HIA, a native Tensor runtime, or Torch. The complete original report retains Tensor_runtime_integrated=false and numerical_qualification=false. The original source contract still says pending; it has not been rewritten.

The official archive 17316450559 is identified as 103,422 bytes and SHA256 f48e98c6a534954cf86273589063f29f85bc188a2603b006aeaab179e627f4df. Its ZIP bytes and underlying journal files were not downloaded in this receipt. The complete report is recovered from the entire actual log and matched to the independently printed on-disk identity. Reported scaling journal SHA values are preserved as actual report fields, not claimed as independently received journal bytes.

Replay complete-replay.js with its complete-replay-inputs.json and an async whole UTF-8 Git blob reader. The actual fresh replay restored the same complete 47,059-byte independent receipt, SHA256 475dfdb83e81b23639d4972b585a71a085d034d9d62e2d459dd3408e7869b89b. The author source-construction syntax error and exact correction are preserved; the actual report and product sources were never altered.

Followup observations separately preserve complete official integration run 50503323059 success and its full log, while marking its report semantics unreviewed here. Native Tensor run 50503323083 was pending at the recorded observation. Neither observation transfers numerical qualification. No workflow was rerun and no refs were modified.
