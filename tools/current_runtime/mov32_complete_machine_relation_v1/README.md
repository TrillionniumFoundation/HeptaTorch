# Complete paired MOV32 object and image relation

The independent v4 reader completed successfully against the two existing 88f4 runtime builds. It read all 128 complete ELF objects, matched the original source and typed ABI across all 64 units, compared every decoded instruction, and reconstructed both complete linked images. It did not execute a compiler, linker, runtime application, source VM, or Torch.

The original image is 16,769,024 bytes, SHA256 f221ad192bc40b4372f731dad5306c2da67ff8ae4a36e8b14a7226d83dc87665. The MOV32 image is 16,441,344 bytes, SHA256 dce1bb7a93bbba885c22e0c4ec91c3a58c7496e74884ee5678399dd05c83e760. The actual allocation saving is 327,680 bytes and the remaining original 16 MiB capacity is 335,872 bytes. Both use the unchanged complete 88f4 HIA runtime; this evidence is not a paired machine proof for the later 38b5 integration.

## Actual coverage

The reader checked 2,545,769 decoded object instructions, including 65,894 exact same-u64 MOVABS RAX to MOV EAX zero-extension replacements, 80,816 branches, 51,823 direct calls, and 26,763 imported calls. It matched all 4,570 defined object functions, all 3,917 imported record occurrences, and 36 helper instructions.

All other instruction bytes are preserved except exact PC-relative displacement rebinding to corresponding logical targets. Branch and call targets are matched by function and instruction position; complete symbols, relocations, function extents, import signatures, call matrices, stack frames, link padding, startup fields and final image bytes are checked. Both images are reconstructed in full from their complete actual objects and the original linker layout. The source population is 4,540 functions, 44,496 blocks and 210,296 instructions across 64 units.

The original stack algorithm gives a 466,080-byte maximum path plus the unchanged 4,096-byte reserve, requiring 470,176 bytes. The sum of all frame sizes is 9,106,944 bytes; that sum is reported separately from the actual maximum path. Every one of the original 14 source/build limits remains unchanged.

## Register and startup composition

The main proof includes full RCX dependency summaries for 4,572 functions including the two helper definitions. No function reads incoming RCX. Six returns can retain a syscall program-counter value, so those return-register bits are not claimed to be identical between physically relocated images.

The additional startup v2 reader completed successfully on the same proof and images. It fully reread the compressed proof, checked its CRC/decoded SHA256 and all 4,572 summaries, then checked all 247 original startup instructions, 41 branches, six calls and three returns. Four calls have unchanged startup-local destinations; two resolve to the actual corresponding step and close functions. No startup instruction reads RCX, including address operands. The original object decoder is unchanged. Three explicit, byte-identical startup forms outside that decoder's object subset (C7 immediate moves, accumulator CMP, and syscall) are handled in this supplemental source.

The claim is conditional on the original x86-64 instruction and Linux syscall semantics and the original ordinary-buffer ABI. That ABI excludes code-as-data and saved return-address/control-stack words from ordinary data buffers. The result does not assert equivalence for callers that observe relocated code addresses or violate those memory boundaries.

## Actual resources

The unique main reader process completed with exit 0, both stream EOFs and reaping, 268.043277 seconds of actual child CPU and 272.925581133 seconds of outer elapsed time. Its original limits are 600 seconds wall time, 4 GiB address-space limit, unlimited CPU limit and nice 19. The complete final input reread is included within that deadline.

The startup v2 process completed with exit 0, both EOFs and reaping, 7.61342 seconds actual child CPU and 7.668004314 seconds outer elapsed time under its original 10 CPU / 15 alarm / 20 outer / 256 MiB / nice 19 limits. Neither process claims an aggregate cgroup resource admission.

## Complete custody and retained failures

The successful main proof contains 2,608,574 JSONL lines and 335,721,066 decoded bytes. Its 37,817,654-byte gzip is preserved in all 73 base64 transport parts, with a complete input hash and per-part hashes in transport-actual-v4/result/INDEX.json. Concatenate decoded parts in listed order, check the full compressed SHA256, then read the gzip through EOF and verify the decoded SHA256 and line count.

The nine other complete success files (including the 19,934,216-byte linked-image report and 32,242,663-byte function report) are preserved in a 2,797,334-byte ZIP, all six transport parts, and the full member manifest. There are no elided proof rows or summarized replacements for the original reports.

All earlier reader outcomes remain separate. The v1 input-shape assumption failed before pairing. The v2 entry-stack classification failed, and its full 1,244,256-byte partial proof is preserved in three parts. The v3 ELF program-header assumption failed after the complete 64-object pairing, and its full 36,666,913-byte partial proof is preserved in 70 parts. Each source version, complete source inverse, actual request, report, stdout, stderr and terminal remains in this delivery. The first startup reader's unsupported C7 failure is also preserved; its v2 successor has a complete source inverse and independent actual terminal.

One supplemental archival call initially reversed its raw-content and target arguments. The five resulting path-text blobs are explicitly excluded from installation; CAPTURE_METADATA_CORRECTION.json records their identities, and all five actual process files were subsequently frozen from the original complete bytes. No process report or prior outcome was changed.

## Installation scope

The install ledger contains only additive evidence and source-control paths beneath this directory. Every listed payload was created as an immutable Git blob and fetched back in full with matching bytes, SHA256 and Git SHA1. Root remains the sole repository ref writer. Existing runtime profiles, registry entries and qualification counts are unchanged.

Full frontend, full Owner, global PyTorch parity and application-result inheritance remain false. The later 38b5-plus-MOV32 Adam cohort has a distinct image identity and requires its own complete application observation.
