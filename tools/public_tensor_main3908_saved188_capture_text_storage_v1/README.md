# Exact Tensor188 capture-text storage

This module stores the complete text of an already captured Tensor member invocation as an ordered sequence of existing whole-text references and new scoped literal containers. It does not change the member receiver, runtime capture, original return or throw, ZIP reader, or decoder.

The current package is SOURCE only. The member-0 observation uses the already published Phase A capture and its eleven scoped fragments. The proposed eleven literal containers have not been created, and this package does not authorize a new member or an actual storage run. The old g16:244 execution remains UNKNOWN.

## Fixed sources

The profile binds the unchanged runtime capture source b0b3add12c824e62cf2b49461d3f302278b0b3cd, the complete saved-ZIP join 9489f9ed66d3ba36940394918a6b2cf300c68dfa, and all eight original immutable canonical Base64 text pins. It also binds the original ZIP identity, 4,757,234 bytes with SHA256 4ccce90ed48f5520421e80c3e20c99c03337863e3950ee0b83f2c7151f3d2fe7.

The eight existing source texts must be supplied as complete, already read strings. Each is verified positively by exact UTF8 byte length, SHA256 and Git blob identity. No digest is inverted, no substring is treated as a whole source, and no Base64 or ZIP payload is decoded.

The original capture is opaque text. The formatter never parses or normalizes it. Large integer and decimal lexemes, escaped strings, tool requests, complete returns and typed throws are retained through exact text coverage. Only the new storage manifest and scoped containers are JSON.

## API

Evaluate factor.js to obtain createTensor3908CaptureTextStorage(U, UTF8, Git, J, profile). The identity, strict UTF8, Git identity and lossless JSON factories are pinned in replay-input.json. Git is the identity object with gitBlob(bytes). The returned object exposes factor and reconstruct.

Call factor with:

- storage_scope_id: an independent evidence scope ending in -capturetext-v1.
- capture_label: member-NNNN/phase-A or member-NNNN/phase-B.
- original_capture_raw: the entire original capture string, retained before subsequent persistence.
- complete_original_capture: the exact blob_sha, bytes and sha256 of that original string.

The second argument is exactly eight rows with ordinal, complete_pin and complete_raw. The rows must match every declared existing source. A caller can take these strings from its already verified capture vault or verified immutable-read cache; this API does not fetch them.

factor returns manifestRaw, manifestPin, manifest(), newContainer(segmentOrdinal), and verification. The manifest is defensive data. newContainer is available only for a new scoped literal segment; it rejects a borrowed-reference segment. It regenerates one complete container and checks its planned pin and path before returning path, pin and complete_raw.

Call reconstruct(manifestRaw, manifestPin, readWholeText) with an immutable whole-text callback accepting (pin, role). It verifies the entire manifest and every requested text. A borrowed source is fetched at most once per reconstruction; new containers are checked against their exact scoped serialization. The return contains complete_original_capture_raw and its exact original identity, complete segment and read records, and zero decoder/member/write flags. The reconstruction itself performs no mutation.

## Exact representation and limits

Each manifest row records contiguous UTF16 character and UTF8 byte intervals, its ordinal, and complete text identity. Borrowed rows refer to an entire declared source at range zero through its full length. Literal rows refer to a new container holding the entire intervening text plus its capture/scope/interval identities.

Matching is deterministic: earliest next occurrence, then longest complete source, then lowest source ordinal. Base64 character validation is a linear ASCII scan; it never decodes. Literal splits preserve complete Unicode code points. Every positive segment, every offset, every per-source occurrence count, total bytes, character count, and final EOF must agree. Full reconstruction must match the original complete capture identity.

The independent evidence-storage bounds are:

- Maximum complete capture text: 268,435,456 UTF8 bytes.
- Maximum literal text per container: 65,536 UTF8 bytes.
- Maximum complete serialized container: 675,000 UTF8 bytes.
- Maximum manifest segments: 8,192.
- Maximum borrowed occurrences: 4,096.
- Maximum existing source text: 900,000 UTF8 bytes.

These bounds supplement evidence storage. They do not replace or alter the original 16 MiB member limit, 64 MiB total expansion limit, CRC, hash, EOF, or archive/member limits.

Private factor state keeps the original string, eight verified source-string references, and the segment table. Literal containers are generated one at a time rather than retained as a second full aggregate. Complete reconstruction necessarily returns one complete original string. No cumulative member-state snapshots or all-member capture array are introduced.

## Root persistence protocol

After a separate Root review and authorization, Root can use the formatter only after it has retained the complete original capture and original return/throw state.

1. Bind the exact formatter/profile/source publication and complete original capture pin. Supply the eight already read complete source strings.
2. Factor and verify the complete cached reconstruction. Capture the full returned manifest and original capture before subsequent persistence.
3. For each new literal segment, obtain newContainer, create only that independently scoped JSON container, and perform complete immutable readback. Never CREATE the borrowed canonical text, the old bare aggregate, or an old unknown wanted receipt.
4. Preserve every complete storage request, return, throw and unknown state using Root's durable IO. An unknown CREATE stops; do not blindly retry. A proposed identity does not prove a remote object exists.
5. Persist and read back the complete manifest, then reconstruct from the verified remote containers and previously verified immutable sources. Record a separate completion receipt only after the complete original text identity and EOF match.

The factorization manifest deliberately retains status COMPLETE_POSITIVE_TEXT_FACTORIZATION_NOT_PERSISTED and persisted=false. Those describe its pure generation state. Root's later durable completion receipt must separately bind that exact immutable manifest and all successful whole readbacks; it must not rewrite the manifest to imply the formatter performed IO.

The profile's SOURCE_ONLY_NO_ACTUAL_CAPTURE_FACTORED status and null actual fields were frozen before the published-sample study. They are source configuration, not an execution result. The separately pinned SOURCE observation below records the sample that was actually studied.

## Published member-0 SOURCE observation

The original capture logical identity is 5fa275fedcdfac26f1551bca8cf6088338ccece0, 6,570,453 bytes, SHA256 94b8cd6b3ac7b372f983c9a64f47496ee09708518714fafa0939c64a7f052daf. That aggregate was never created as one Git object and must not be directly fetched.

The existing published manifest d05bba3bc118a2768b196dfb8a365ed873297bbe and all eleven scoped fragments were fully read. Their complete ranges and the original whole identity were verified. The eight complete source texts were obtained from the capture's existing string vault and matched positively to the profile pins; no original ZIP canonical blob was fetched for this study.

The exact sample representation has nineteen segments: eight borrowed occurrences containing 6,342,980 existing text bytes, plus eleven proposed literal containers. The literal text itself contains 227,473 original bytes. The serialized new containers total 257,427 bytes, and the proposed manifest is 20,651 bytes. Complete reconstruction is byte-for-byte identical to the original capture.

All eleven new container pins in the observation are explicitly proposed and not_CREATED. This SOURCE package stores the plan and observation, not those actual evidence containers.

## Verification and replay

The finite controls use only explicit NON_NATIVE data: five positive cases and sixteen refusals, with 195 checks. They cover repeated/no borrowed text, UTF8 and escaped text, unsafe numeric lexemes, bad source/capture identities, invalid ranges/order/EOF, wrong scope, changed-preservation flags, corrupt containers, and attempting to request a borrowed source as a new write candidate.

replayTensor3908CaptureTextStorageSOURCE(input, readWhole) reads twenty-five complete immutable SOURCE and already published capture objects, performs 144 source/interface checks and the 195 NON_NATIVE checks, and compares all three expected complete outputs byte-for-byte: controls, sample plan and sample observation. Its denylist blocks the nonexistent logical aggregate and all eight original canonical ZIP blob GETs.

The initial formatter source and its two complete reversible edits replacing the long grouped ASCII check with the linear scan are preserved. That initial source was not used for actual member execution.

No member receiver, archive decoder, native code, Torch, original job-log API, GO/START, or ref mutation is performed by this package. Numeric qualification and actual storage completion remain outside its scope.
