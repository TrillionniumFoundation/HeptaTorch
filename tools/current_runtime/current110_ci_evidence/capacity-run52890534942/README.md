# Actual isolated capacity cold build

[Run 52890534942](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/52890534942) succeeded at fixed commit `e87b1aa09c82c3008b2cc6cc9624d9a6e54caed8`. The job rebuilt the complete canonical baseline, executed the new candidate semantics, constructed the private source package, cold-compiled its 64 units and linked a new image, decoded all 64 machine objects and full stack paths, and checked the complete final readback. All nine externally observed services and the complete artifact collector succeeded.

## Measured code-size result

| Item | Canonical baseline | Isolated candidate |
| --- | ---: | ---: |
| Native image bytes | 16,756,736 | 16,748,544 |
| Headroom under original 16-MiB limit | 20,480 | 28,672 |
| Changed unit00 object bytes | 371,032 | 366,184 |
| Complete fresh objects | 64 | 64 |
| Fresh compiler/linker processes | 64 + 1 | 64 + 1 |

The image saves **8,192 bytes**. The changed object saves **4,848 bytes**; all other **63 objects are byte-for-byte identical** across the independently built populations. The candidate image SHA-256 is `081a981fc1fc146e03eae0fb581a47a9d248b3876a43b96f84c6ce8d8b48dfa6`. The complete machine proof retains 8,371 function paths, a 463,760-byte longest path and a 467,856-byte stack requirement.

The candidate changes one HIA function's metadata-read implementation. Its semantic controls retain all 4,271 concrete cases, 61 arbitrary-u64 read sites, 68 trap-prefix checks and thirteen typed mutants. The successful-path metadata-assignment count increases from 246 to 528. The measured size reduction therefore makes no application-throughput claim.

## Original complete evidence

The original artifact is 49,127,382 bytes, SHA-256 `6e18088757d129118055712b0e85d0fb274b2a323d59cfdf5753d76732a29162`. The root read all **883 members / 268,942,595 uncompressed bytes** to EOF, checked every CRC and SHA-256, and compared all 842 collector-recorded files to the complete ZIP membership. Both before/after observations of all nine services remain preserved.

`actual/` contains 63 complete original reports and streams, totalling 2,905,948 bytes. They retain the original absolute paths, integer precision, resource observations, process outcomes and raw stdout/stderr. The root separately checked all nine stage results, all exit/EOF/descendant conditions, 443 contained same-run input records, and the complete bytes of both 64-object populations and both images. The actual verification exited zero; its source and output are included.

`transport/` retains the original single-zlib machine proofs without recompression. Their complete decoded sizes are 4,040,793 bytes for the baseline and 4,048,826 bytes for the candidate. Decode `original_compressed_base64` with strict base64 and one zlib stream; verify both declared compressed and decoded lengths and SHA-256 before using the original JSON. No JSON-number reserialization is needed.

All original fourteen limits remain unchanged, including the 16-MiB image bound. Every service retains the original 4-GiB aggregate memory cap, 600-second bound, stage-specific Nice value, no added CPU quota and complete descendant custody.

## Next application qualification

This is a successful fresh build and machine result. The original candidate tensor application populations have not yet executed; the independent candidate application bridge is being connected for complete API112, copy112, fixed208 and SGD164. Full original SOURCE, original32, both full original3043 populations and all seventeen full subsystem contracts remain separately required. The active canonical source and PROFILE remain unchanged.
