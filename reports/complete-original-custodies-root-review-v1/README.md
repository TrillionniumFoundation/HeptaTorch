# Complete original formal artifacts

| Original run | ZIP bytes | Parts | Members | Decoded member bytes |
| --- | ---: | ---: | ---: | ---: |
| 52979186692 | 170,348,802 | 355 | 9,750 | 908,521,129 |
| 52999943024 | 45,947,465 | 234 | 897 | 355,757,347 |

Root's actual review read all 632 local complete payloads / 293,420,654 bytes against every declared Git body identity and SHA-256, reconstructed both ZIPs without recompression or filtering, and read every member through CRC/SHA/Git/EOF checks. It also reconstructed all four original audit documents / 12,606,224 bytes and checked the complete 93-journal chain / 371 components. The successful review took 14.376549118 seconds under 90 seconds CPU / 1 GiB address space and a 120-second command timeout. Every complete immutable Git body is separately read before main publication.

The first root review stopped at a historical journal-schema mismatch before creating either ZIP: the original chain switches from previous/offset to previous_journal/start_offset. REVIEW_REPAIR.json retains both complete root reader versions and the actual failure. The corrected reader accepts only these two explicit recorded schemas, replays the entire chain and leaves every original artifact unchanged. INPUT.json records the actual original local paths as execution provenance; it does not assert that those paths exist in a fresh clone.

The two physical original worker timeouts remain unchanged. The successful Scalar source run retains its complete artifact, official connector records and 49,436-byte job log, with formal independent semantic readback separate. Capturing or reading these artifacts executes no native image and confers no runtime or whole-PyTorch qualification.
