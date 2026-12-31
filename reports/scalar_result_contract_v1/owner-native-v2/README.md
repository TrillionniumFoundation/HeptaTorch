# Scalar/Scalar complete native observation, new physical run

This evidence preserves the second physical native observation after the executor reset. It does not reuse the missing first observation as an artifact.

The exact candidate image is 16,769,024 bytes, SHA256 `f16eca064f79e3a2cbb06361e2b08e77d5ab755cda1f448bcf1d6f31fed085ea`, restored from the already published complete 65-process cold-build archive. The complete 7,398-row C++ reference is restored from the already published fixed R46 reference archive. Torch was not executed again.

## Actual observations

The new native observer exited 0 after 94.384156259 seconds; the independent replay exited 0 after 12.893251101 seconds. Both processes were reaped, both output streams reached EOF, and both stderr streams were empty. The enclosing durable stage completed in 108.858847590 seconds, including archive creation and complete member readback.

- 7,398 scalar observations: all 3,888 default/type-class combinations and 3,510 payload boundary witnesses.
- 5,628 successful scalar results and 1,770 exceptions matched the actual reference. The independent verifier checked complete exception text and source enum names, including the operand order.
- 2,304 ordered default transitions and 2,304 complete default-mutation rollbacks.
- 3,696 protocol refusals.
- 20,411 complete request/response frames and 40,822 complete Owner endpoints.
- All adjacent Owner chains and all response records were independently parsed. The 49 stored Owner images include the initial empty image and 48 complete 305,808-byte mappings; every byte outside the permitted default word was checked.

## Complete artifact

`../owner-native-v2-complete-archive/part-000.json` through `part-005.json` contain consecutive base64 byte spans. Each part records its offset, length, SHA256 and the complete archive identity. Concatenate decoded `content` fields in increasing `part` order, checking every span and offset. The result must be exactly 2,233,438 bytes with SHA256 `6d96a3c7152275bda08df477f3a4cef2d945aa453461cf8c97e65efc6ac561b1`.

`CENSUS.json` fixes all 94 complete members and all 56,889,194 decoded bytes. The archive contains the complete native report, request and response frames, frame trace, all Owner gzip files, the complete independent 7,398-row join, all source controls, all 25 original Owner helper inputs, and both actual processes' complete stdout, stderr and terminal receipts.

The previous replay's incorrect 4,096-byte initialization assumption is preserved with both complete source versions and its exact inverse in `OWNER_REPLAY_COMPLETE_CORRECTION.json`. The corrected verifier requires the full 305,808 bytes and the exact complete Owner SHA256. The original failed replay's full temporary output was lost at reset; `../owner-observation/EXECUTOR_RESET_OWNER_EVIDENCE_GAP_V2.json` records this gap explicitly.

## Qualification boundary

This is a local diagnostic observation under the original 1,500-second child deadline and 1,800-second outer deadline with nice 19. Aggregate 4 GiB cgroup admission was not observed in this local run. The formal source/toolchain/65-process/machine64 pipeline, additional live Owner families and framing refusals, and complete source-owned universal Scalar contract admission remain separate gates. Finite payload boundary witnesses are not a proof for all scalar values.

No production registry or profile selector is changed. The existing R53 and current110 pair profiles retain their existing behavior. The new Scalar/Scalar entry remains unqualified, and the 2,590 / 688 / 17 denominators are unchanged.
