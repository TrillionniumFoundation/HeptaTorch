# Latest fixed reference and mixed-group checks

The original native48 capture now has a fresh Torch comparison: all 48 cases and 288 full parameter/gradient/momentum snapshot fields match. See FIXED_TORCH48_COMPLETE_LEDGER.json and actual-torch48-v1. The exact fixed reference wheel and complete installed-site inventory are preserved separately from the repository target source commit.

The additional mixed-overlap-original-v1 delivery records eight real native cases. The original mixed4 cohort has two passes and two overlap exception mismatches. The four preexisting-buffer cases expose a further HIA ordering defect: early layout rejection prevents the momentum mutation that occurs before Torch's overlap exception. This defect remains open and no native status 7 is relabeled indiscriminately. The original complete traces and failures are retained.

# Rank-N SGD for the current HIA Python client

The current-runtime client now sends stateful and high-rank SGD updates through public command `61130`, version `4`, one parameter per native frame. It admits Float32 and Float64 leaves with ranks 0 through 64, preserves the existing low-rank plain-SGD wire path, and wraps new momentum tensors with the correct rank-N metadata and reference lifetime.

The change is confined to `candidate/heptatorch/optim.py`. All other 13 current-client files and the complete Adam implementation remain byte-identical to the fixed parent. `SOURCE_RELATION.json` contains both entire optimizer sources. The older `bindings/python` frontend is a separate ABI baseline and is not replaced by this delivery.

## Actual native verification

`actual-v1/result/REPORT.json` records 48 successful cases against the newly compiled `49ca21e7` HIA runtime, image SHA-256 `c6a7f14227e93a55800c13473d42ef5199ee671f938fc9865e7ed9298cfe167f`. These are real owned native processes. The tests execute no source VM or Torch model. An independent exact dyadic oracle checks all parameter, gradient and momentum bytes.

The fixed cohort covers both dtypes; scalar, rank-4, rank-5 and rank-64 tensors; two empty layouts; plain SGD, dampened momentum, Nesterov, weight decay and maximization; first and continued momentum; closure invocation; state dictionary restoration; zeroing and dropping gradients; and undefined-gradient no-ops. All 5,464 request/reply frames are preserved. The 88 version-4 requests each contain exactly one complete parameter command. Every native process exits zero with complete EOF, no request retry, no extra output and no cleanup errors. Actual total waited child CPU is 7.760285 seconds and wall time is 7.923607 seconds, within the fixed 90 CPU /120 child wall /150 outer wall /2 GiB limits.

This finite API result belongs to the exact image and client shown in the report. Full PyTorch, universal Owner, full-schema and derivative qualifications remain open. Mixed-group semantic-error edge cases and a fresh Torch comparison are subsequent work.

## Complete source and result custody

`delivery/CAPSULE.json`, its three archive parts and `COMPLETE_CAPTURE_INDEX.json` preserve every one of the 335 source, control and actual stream files (4,718,911 decoded bytes). The exact original archive is 511,927 bytes, SHA-256 `8654974a25b6a067468afda8ceed0479f2886903607fb2736a79f8a556b38ea2`. Every member has complete CRC, SHA-1, SHA-256, EOF and physical readback. The HIA executable itself is retained in the separate complete original65 combination delivery.

Use the fixed current-runtime executable with `candidate` on the Python import path. The candidate package exposes the existing `TensorSession` and `optim.SGD` API; tensor calculations remain inside the HIA process.
