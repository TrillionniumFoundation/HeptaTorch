# Mixed backward resource v4: actual execution and complete pure replay

The fixed 1083-function HIA candidate passed both additional mixed resource cases and their complete pure replay on 2026-12-10. Each case first completed backward and retained the public gradient aliases, then performed at least one successful pressure allocation, observed three real resource refusals, restored the original process limits, and completed the exact previously refused backward on the same graph and seed.

## Exact scope and execution

| Measurement | Actual result |
| --- | ---: |
| Additional resource cases | 2 |
| Distinct native children | 2 |
| Successful backward calls | 4 |
| Actual resource refusals | 6 |
| Request/response frames replayed | 375 |
| Complete physical Owner records replayed | 115 |
| Uncompressed Owner bytes replayed | 1,073,738,784 |
| Numeric words compared | 11,010,048 |

The maximum recorded absolute error was 5.960464477539063e-08 and the maximum relative error was 3.283285123763433e-06. The reader reran the original numeric predicates and required exact equality of the complete producer counters. This error summary does not replace those comparisons.

The actual producer exited 0 after 305.763 seconds. The pure reader exited 0 after 198.772 seconds. The sole coordinator job, 1a260c6489a-10ced-4dec, has authoritative succeeded/exit 0 status, complete durable logs, and no stderr. The reader executed no native binary, Torch, compiler, live prlimit, or proc query. It recomputed both cold-build physical admission and the complete native-source inverse, the original eleven reference checks, and all 12,567 installed Torch members totaling 751,277,549 bytes.

## Pressure budget and the preserved v3 failure

The previous v3 fixture used VmSize + 65,536 bytes. In that run the complete Owner was 8,563,344 bytes, and the first pressure allocation, frame 77, returned status 3. The minimum of one successful pressure allocation therefore failed; the second backward was never attempted. That run remains FAIL. Its original source, coordinator failure, producer failure, full stderr, four OS records, complete pressure packet/response, and the entire identical before/after Owner are preserved.

The v4 source layer binds the extra window to the actual complete Owner observed immediately before restricting the process:

    aligned_owner = ceil(owner_bytes / 65536) * 65536
    extra_window = aligned_owner + 65536
    restricted_soft_limit = actual_VmSize + extra_window

The pressure filler has 65,536 F32 elements. The 128-allocation bound and the requirement for at least one real successful pressure allocation remain unchanged. The budget is a reproducible fixture condition; actual success and refusal are established by the recorded native responses, not inferred from that arithmetic.

| Original case / graph | Initial complete Owner bytes | Actual VmSize bytes | Restricted soft limit bytes | Successful pressure allocations |
| --- | ---: | ---: | ---: | ---: |
| 702 / duplicate-edge-silu | 8563344 | 24276992 | 32927744 | 20 |
| 18 / diamond-silu-softsign-tanhshrink-mul | 8563344 | 24276992 | 32927744 | 15 |

The real refusals are separate measured events: pressure allocation, standalone second backward, and a transaction containing an in-place marker mutation followed by that same backward. Every refusal preserves the entire Owner dictionary. The marker's data and Version, all prior gradient bytes/metadata/identities, and all old gradient aliases remain unchanged. Releasing pressure holds preserves the old gradients. After limit restoration, the original graph, public handles, seed and backward packet are reused successfully.

## Source derivation and controls

Both complete v3 and v4 producer, reader, resource gate, sealer and coordinator sources are included. Whole-file reverse transformations recover v3 from v4, then the originally published 1083 resource layer and original 1052 resource layer. The underlying mixed gate, both resource graph/seed fixtures, original numeric comparisons, SavedTensor semantics, gradient alias checks and lifecycle predicates remain unchanged.

All 35 source controls passed before the native run. These cover whole-Owner envelope validation and alignment boundaries, complete OS records and PID matching, exact soft/hard limit arithmetic and restoration, and the actual RecordedLimits class's state transitions. The source controls do not constitute native numerical qualification; the subsequent two-case native run and complete replay provide that evidence.

The source-only coordinator first checked the complete already-passed original 1092 native and pure reports. This dependency check does not transfer qualification to these two extra cases. The two extra cases were then executed and replayed independently.

## Candidate and report identities

| Artifact | SHA256 |
| --- | --- |
| Native HIA source | c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214 |
| Actual ELF | 672d7d3bfafa29f4a470e81a9babef62951c59635219ef1f545376c6470d5289 |
| Resource v4 source contract | 0967314c36f88edb3ea11428e4918cbbaac8f7f3646f7029c378e30ba48c32f7 |
| Complete native report | 1994c9c07b7047f85e703f83e2d0985b2e02e85df8e8c8ec62a879481947e85b |
| Complete pure report | ce61bb2c86aca65cb8944d0b3b1f7c50d94f7e5badd1d6a6af709a0b5277f215 |
| Complete coordinator report | b758d29cb60f3837adf9aa2213a3f14a66bfe18e673a8c3f12a2105025d68851 |

## Publication and complete host archive

This publication contains the complete v3/v4 source files, all 35 controls, the complete native/pure/coordinator reports, both native-process records, authoritative process receipts and logs, the complete raw archive member index, and the original failed pressure Owner in lossless base64 of its original xz bytes. Decompressing that included Owner reconstructs all 8,563,344 bytes and verifies SHA256 1f8ef10d3511af1b172b40be8825e2072593d9c662195c1c81ebebfba7ca2ab9.

**The complete raw archive is NOT in this publication.** The large reference/actual JSON rows and the remaining frame/Owner streams are retained in the complete archive on ai395. The small outcome summary explicitly marks its omitted large gradient snapshots; the complete pure replay verified those original snapshots without omission.

The host archive contains all 1,819 files from the completed v4 output tree, the failed v3 output tree, and both complete top-level source directories: 417,801,151 original bytes. Every archive member was read back and compared for exact bytes, size, mode and SHA256; every original file was then re-read and the entire original directory census rechecked.

- Physical path: /home/qq/heptatorch-work/20261210-96be4b2d/integrated-activation1083/resource-complete-evidence-v4/complete-resource-evidence.tar.xz
- Archive bytes: 28110312
- Archive SHA256: 809910a29dcdc4fe68c0860aceb744c5081aa337b36746ccba72f4bf07a98274
- Complete member-index SHA256: 32fcbf76eb574107bc1f3e667575d732d380dcb7c089f5bf36315e5d988f23d5

The shared official reference wheel, cold-build pair and external source ancestors remain external inputs. This is not a claim that the archive alone is a portable qualification environment.

Separate receipts also record the already-completed full original1092 archive (111,898,908 bytes, SHA256 73ea687ab01e427e9360f5f0708614b738f9efa7bb4da4888b127c35fd7c27e0) and additional844 archive (78,048,080 bytes, SHA256 8c29ffc9260fbb2aadddba175067d885b4cfee1f899699b903c498bef0353a40). Those archives likewise remain on the host; their receipts are not an upload of their raw bytes.

These results apply to the exact 1083 candidate above. They do not qualify the forthcoming 1119 candidate, cover all PyTorch features, or close the full PyTorch rewrite.
