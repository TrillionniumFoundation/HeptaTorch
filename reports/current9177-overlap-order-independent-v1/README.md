# Independent overlap-order source and actual12 review

The independent read-only auditor v3 passed 84,286 checks over 350 fixed complete input files (86,395,999 bytes). Its actual execution used 5.856606021999999 CPU seconds and 5.8599207929983095 wall seconds. It did not launch a native executable, compiler, original source VM, or Torch. The reviewed original12 execution and its original65 build remain separate historical executions.

## Exact reviewed candidate

The parent runtime is 15,851,173 bytes / SHA256 75f042c44e8a5de49429068dc3251fddf0ebc3cce9ed14be82b90386dbb0db46. The candidate is 15,856,647 bytes / SHA256 9177c5fbfb5dae63905741c89c014d5a3f6079fc7510cf2b5545ebea430615fb. The actual native image is 16,773,120 bytes / SHA256 5740d04417a92693426e1010660ebf3d6eac881c0be4c16309711a56f191369d. Its size is 4,096 bytes below the original 16,777,216-byte file cap; that observation is not a promise of additional linkable code capacity.

The independent checker rereads both complete113 packages, restores the entire old runtime and unit24 from the actual candidate, verifies all 63 other units byte-for-byte, and checks all 4,525 old headers and 4,521 unaffected bodies. The only four changed package members are runtime, unit24, manifest and PROFILE. The candidate has 4,526 functions, 44,616 blocks, 209,865 instructions and 64 units. All 14 original limits remain fixed.

## Semantic scope

The new helper recognizes only nonempty descriptors containing an axis with size greater than one and stride exactly zero. Empty tensors and singleton zero-stride axes do not enter this new overlap-error path. Metadata admission and leaf/kind checks precede the intentional layout deferral. The helper's source has only the original descriptor-reader calls.

The two write loops test mode4 before the new metadata reads. Their complete original entry operations, edge arguments and remaining blocks are reconstructed with alpha-renaming, establishing that all other u64 mode values preserve the original paths. The command change adds only status611304 with mode4 to the existing semantic-commit predicate. Existing611302/611303 handling and ordinary status7 handling remain byte-identical outside that narrow predicate change.

A new611304 error occurs before the prohibited destination write and version bump. Earlier completed writes to an existing momentum buffer can therefore remain committed. A buffer that is itself internally overlapping fails before its own scale write. This is intentionally different from treating every optimizer refusal as a complete Owner rollback.

The current frontend changes only optim.py's accepted version4 semantic-error value and its precise RuntimeError mapping. The original full optim.py body was fetched independently by Git blob 1e86c6e9195a858ce2c600eb5634b80c0bc70bff. The remaining13 client files and the complete Adam body are unchanged.

## Actual12 evidence

The review recomputes type-sensitive equality of all 47 action/state rows and their 88 parameter-state entries. The first eight cases use exactly the same complete Torch observations and plans as the retained earlier failure reports. The four parameter-overlap cases retain the completed two-version momentum update while leaving the overlapping parameter's bytes and version unchanged. The four overlapping-buffer cases preserve the buffer and parameter before the first prohibited write.

The review completely parses all 2,037 original owned request/response frames from 12 sessions and binds every frame to its original log hash and sequence number. It checks all 34 version4 SGD command replies, including ten611304 replies and one611303 reply, and all normal native exit-zero/EOF records.

The unchanged client intentionally receives ordinary atomic status7 for 50 legacy release probes and six legacy metadata probes. Each is independently matched to the immediately following successful rankN147 release5 or metadata2 request with the same handle. These statuses are retained as real refusals; they are not relabeled as successful legacy commands.

The original12 worker retains90 CPU/120 wall/2GiB/nice19 and150-second outer bounds. Actual original wait CPU is37.498824 seconds and outer elapsed is49.059722575002525 seconds. The original source-v3 execution retains10 CPU/15 wall/256MiB, with actual wait CPU8.2755 seconds. The reviewed original build retains600 seconds overall,120 seconds per tool,4GiB requested address-space and all14 caps.

## Refusals and preserved audit failures

Eighteen independent negative controls reject wrong mode/error predicates, altered old operations, singleton/empty/positive-stride classifier changes, metadata-check changes, lost momentum version, changed parameter bytes or plans, false EOF, excessive CPU, truncated responses and trailing unparsed bytes.

The audit's own v1 and v2 failures are preserved with full code, reports and executor receipts. V1 compared atime as part of the complete stat tuple; reading its newly created immutable original-optim file changed atime. V2 corrected this to retain dev/inode/mode/nlink/size/mtime_ns/ctime_ns, then correctly encountered the original client fallback refusals which its initial all-zero-status assumption had omitted. V3 explicitly validates those56 existing two-frame fallbacks. No original source, native output, reference result, cap or test population was changed to obtain the independent pass.

The original source-controller v1 export-format failure and v2 MemoryError also remain distinct failures. The source-v3 repair preserves the complete HIA transformation.

## Qualification boundaries

This is an independent source-and-artifact review of the exact9177 candidate. It is not a new native run, general invalid-descriptor proof, whole-Owner-memory equality proof, aggregate-cgroup qualification, full MACHINE decode, complete SOURCE/Core admission, or full PyTorch qualification. The12 public traces do not contain complete Owner-memory endpoint dumps. Modes1–3 preservation here is structural; no new native regression of those modes is claimed. The earlier49ca native28 results and this repaired611304 behavior retain distinct identities.

## Reproduction

AUDIT_SOURCE_AND_ACTUAL12.v3.py accepts --inputs FROZEN_INPUTS.json --original-optim ORIGINAL_OPTIM.py --output <new-directory>. The frozen input table records the exact original local source/artifact paths and full SHA256/Git pins. Restore those exact original inputs before replaying; the checker does not download or regenerate them. Its own independent read-only review limits are30 CPU/60 wall/512MiB and do not replace any original execution contract.
