# Active source gate and original log parts: complete official evidence

This packet records one batched observation of the five explicitly requested workflow runs. It preserves every byte returned by the official GitHub run/jobs endpoints, both newly completed part logs, and the newly successful active short32 source log. It does not infer a queue cause.

## Active short32 source

Run `50172778169`, head `b933045b02e93bc09a26dbc08f3cf6e552777d4a`, job `154724929821` completed successfully. The complete 6,757,044-byte log has SHA-256 `cebfb2d79dd9e12dd6bb5ea8685155b69e225137b65dffaa2401ae4232786a34`. Its four raw UTF-8 parts concatenate without separators; the manifest records all byte offsets and full part identities. The separately preserved original JSONL contains all 108 unfiltered JSON records in their original order, without parsing and reencoding their payloads. Of those, 105 are binary-chunk carrier records covering eight named source-evidence outputs. This receipt does not decode those eight exported files.

The actual source-step outcome is success with activation true, no missing inputs, native_executed false, and public qualification HOLD. All 13 executing physical sources were independently read at the exact immutable head. The eight Python bodies remain byte-identical to the original inactive implementation. The complete discovery lock binds the already observed dedicated linker, but source success does not establish new short32 application success.

The single artifact is `17171899126`, 42,098,015 bytes, SHA-256 `5c62871fd79946b695f2fc2dfe2d1a32df754640b73a1a12cf0f81c5076e7ce0`. This is official artifact metadata; this batch did not download its ZIP or TAR.

## Original failed-job-log parts

Run `50171331999` retains its exact `cf94607968364e589e99924c9bedcd009e900ecc` head. The first complete 37-job page in this batch reported preparation and part 1 successful; the after-log page reported preparation and parts 1 and 5 successful, with 34 parts still queued. Both entire part logs and their complete 67-record JSONL streams are included. Each has 63 interval chunk records. No interval or complete 17-member payload join is claimed by this receipt. The complete inputs were handed to root for the separately published BOM-aware host.

## Other exact observed states

At this batch's snapshot, short32 native `50172778620` was executing source gate step 5; active pure replay `50167447750` was executing original-source checkout step 4; F32 source `50174743511` was executing its bounded3205 source derivation step 5. The complete original step and runner fields are preserved. These are snapshots, not assertions about their later states. The aggregate run status and individual job states are retained independently.

No workflow was cancelled, no Git ref was changed, and no native/Torch/source gate was reexecuted by this receiving agent. All prior actual failures remain failures. The text-record extractor is the unchanged previously reviewed 1,401-byte helper; no new admission test population is introduced.
