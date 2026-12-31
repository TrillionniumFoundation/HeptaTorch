# Independent review of the prefix reader compressed-input bound

The actual 58 ms V8 review passed. It reopens the complete v2 reader, v3 reader, inverse and peer fixture report, checks their exact byte identities, and applies the single edit in both directions over the complete source. The only source change is the 128 MiB compressed-input assertion before output allocation and bit-position state.

For ordinary fixed Uint8Array inputs, successful bit reads keep the bit position at most 2^30. The temporary used by signed alignment is at most 2^30 + 7, below 2^31, and unsigned right shift agrees with integer division by eight throughout that range. Thus the earlier signed-index limitation is excluded within the admitted input domain. The decoded cap remains unchanged.

The independent reviewer also actually checked early refusal with a zero-backing-byte Uint8Array subclass whose length getter exceeds the cap, plus the ordinary empty-prefix result. This checks branch ordering; no oversized backing buffer was allocated. The peer report's 10 positive cases, 18 refusals, 265 gzip prefixes and 3,072 tar prefixes were whole-read and their populations checked, but not rerun here.

The original complete archive is 16,695,296 bytes and the observed compressed prefix is 10,616,832 bytes, both below the new cap. Its earlier v2 observation remains a separate historical event. This review did not execute that original archive audit again, did not execute H/local/native processes, and does not supply a missing whole-archive gzip CRC or EOF qualification.

The full older independent reader review remains under precision-independent-review-v1. All qualification counts and original native resource limits remain unchanged.
