# Inline the complete address path of one existing HIA reader

Only `r43_local_getw_scan3920v1_27` changes. The 178-byte forwarding body becomes a 5322-byte HIA body with three blocks, 142 value instructions and no helper calls. No function or import is added. All other source bytes remain unchanged: canonical getw and its address helpers, the other 31 forwarders, descriptor scanning and both clients.

The unsigned plain/pooled branch is retained. Plain pointers enter the eight-byte payload read directly. Pooled pointers first read exactly header bytes 139280 through 139287, compute `(139264 + (552 * slots + 144 modulo 2^64) + (pointer & (2^63 - 1))) modulo 2^64`, then perform the same eight ordered payload reads. Types, range semantics and shifts 0 through 56 are unchanged. A header trap precedes all payload reads. Neither branch writes Owner memory.

## Actual complete component check

The unchanged original 16098-byte HIA VM executes every real byte-load instruction through a closed renamed function namespace, without read primitives. All original 202 cases remain: 186 address/layout cases and 16 truncated header/payload buffers. Every prior input, baseline, return/error, whole-memory identity and byte-read trace agrees. There are 111 successful reads and 91 original range failures. Ten dynamic mutants cover incoming arguments, return, duplicate/missing payload bytes, shifts, pooled boundary, header bytes, stride and pointer mask; all were detected.

The actual model exited zero in 466693126 ns, using 398485668 CPU ns, under 20 CPU seconds / 512 MiB / 60-second alarm. Root read the entire 224087-byte proof and independently recomputed all 202 unsigned addresses, ordered physical traces, 64-bit values and trap prefixes using BigInt. All helper-call and block-count changes are checked. Successful plain reads remove 20 original model blocks and pooled reads remove 39; these are model control-flow counts, not native speed measurements.

Run `python3 -I -S -B VERIFY.py` for portable replay. Its actual invocation exited zero in 267248842 ns and reproduced the entire proof byte for byte, including ten mutants and the prior202 observable fields. All eleven controls and the original complete prior202 proof are included.

## Capacity and remaining gates

The existing unit retains 256 signatures. Blocks change from 1626 to 1628 and value instructions from 8021 to 8162, within the unchanged 8192 limit, leaving 30 slots. TRANSFORM.py inverts the entire aggregate and owner byte for byte. Original aggregate: 15627348 bytes / SHA-256 `9a7ad540cbfd7c338be8249ae9663ccb3968e232568f787d0c5b594eee05e54a`. The resulting exact identities are in model-v1/SOURCE_RELATION.json.

Complete SOURCE/SSA/CFG/ABI validation, original 65-child cold compilation, all fourteen native limits and paired original128/full3043 execution remain required. The native V1 unroll pipeline remains independent and must be measured before choosing this further inlining. No earlier native qualification is transferred and no full PyTorch rewrite closure is claimed.
