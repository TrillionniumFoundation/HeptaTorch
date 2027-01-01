# Complete actual Scalar audit failure capture

The sole formal audit run 53038038595 failed in the independent reader. Capture v3 downloaded and fully read the 287,476,493-byte failure artifact: all 1,336 members, 644,877,214 decoded bytes, complete CRC/SHA-256/Git blob identity and EOF. Its process exited zero in 22.203350534000492 seconds with complete stdout/stderr and termination records.

The original worker failed at original_processes() after 3.4925822939999875 seconds. The 1,880-byte original-runtime-audit stdout contains two source-defined JSON records: the complete 53-file materialization status and its manifest identity, then the final audit report. Treating this as one document raised JSONDecodeError: Extra data. This checkpoint preserves every byte of all six historical stdout streams. It does not yet repair or rerun the reader.

Both earlier local capture failures remain complete: v1 failed DNS under the minimal environment; v2 reached HTTP 200 but its workspace output creation failed ENOSPC before any artifact byte. The full v2 and v3 source inverses retain the existing proxy/trust environment and switch the output to a checked temporary filesystem. No proxy values, signed URL or completion token are published.

The executor disconnected after the successful complete read. The complete ZIP has not yet been Git-frozen in parts and its current local survival is unconfirmed. This checkpoint includes the complete 1,336-member census, every formal-audit member, all historical stdout, fixed original producer sources, complete local capture controls, all actual reports and all captured process streams. The 48,012-byte historical materialization manifest has a complete census identity, but its separate raw Git fetch returned 404 and its text is not yet recovered here.

No native, compiler, linker, Torch or historical worker was rerun. The original child 1500 seconds, outer 1800 seconds and aggregate 4 GiB remain unchanged. Global qualification is zero; the explicit R53/current110 profiles retain the same two prior contracts. Scalar/Scalar remains unqualified; denominators stay 2590 / 688 / 17.
