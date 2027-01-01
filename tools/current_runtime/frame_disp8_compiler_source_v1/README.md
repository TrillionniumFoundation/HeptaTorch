# Independent RBP MOV64 disp8 compiler candidate

This is a separate compiler-source candidate based on the exact already generated MOV32 ABI3 source. Only authoring function mem / HIA function f20 changes. All other 127 complete bodies, all 128 function signatures, the MOV32 constant emitter and all original limits remain unchanged. It shortens only REX.W MOV64 loads/stores with base RBP, register 0..7, and a low32 displacement whose signed value is in [-128,127]. High32 displacement bits are ignored exactly as in the original emit4. All other ordered emission calls remain the original fallback.

The original source producer, complete control derivation, original 42 fixed producer inputs, additional fixed decoder, complete source/HIA forward and reverse relation, both physical compiler partitions and all actual process records are included. The independent checker separately regenerates the entire HIA source with the original fixed lowerer and reruns both original physical unit checks.

## Actual source and proof results

Unique source session 35297 passed with 8.779511 total wait CPU seconds and 8.82274083700031 wall seconds. The original source budget is 60 CPU / 90 wall / 2 GiB / nice 19. The new complete HIA source is 492,654 bytes / d4eacb7bbce4d8a370e956cdf8fd40d8239f8c559c05fe4f4b08b15fcd405bcb: 128 functions, 1,608 blocks, 8,392 aggregate operations. The original two-unit partition has 105 declarations / 5,645 operations and 65 declarations / 2,747 operations respectively, within each original unit limit. The front-end unit is byte-identical.

Unique independent checker session 90560 passed with 12.882383 wait CPU seconds and 12.984491360002721 wall seconds under the same original source budget. Its disjoint complete-domain partition covers all 2^256 opcode/register/base/displacement combinations and exactly 2^44 shortened combinations. The proof compares every effective displacement bit, operand width, direction, register and RBP memory base; all fallback paths retain their original ordered emitter calls. Fourteen substantive source mutations with updated source pins are rejected, and an independently spelled equivalent guard/mask is accepted.

The actual finite phase component runs the complete old/new authoring mem and unchanged emit/emit4/emit_bytes/state access helpers through exact checked byte-buffer intrinsics. All 39,456 cases verify entire output/workspace buffers, cursor values and returns across discovery, sizing and output phases, including all 4,096 short encoding classes with three free-high32 representatives. This is source interpretation, not execution of a newly compiled native producer. The complete 35,044,226-byte JSONL remains recoverable byte-for-byte.

## Complete proof custody

Both original gzip bodies are fixed by complete SHA256 and Git identity. Seven canonical transport parts retain 1,157,131 compressed bytes, decoding to 35,681,919 original bytes. Capture session 88122 passed in 1.888014 wait CPU / 1.9623928569999407 wall seconds. Independent inverse session 45690 passed in 3.73469 wait CPU / 4.085380276002979 wall seconds. Both use 60 CPU / 90 wall / 512 MiB / nice 19. The independent reader checks every part, exact offsets and lengths, canonical base64/JSON, single gzip CRC/ISIZE/EOF, original full hashes, all original phase rows in order and their complete buffer result pins. Original modes and 64-bit nanosecond metadata are preserved; restored physical identities are new.

Use proof-transport-v1/INDEX.json with READ_COMPLETE_PROOFS.v1.py and the fixed index SHA256 cd87d7f773c25763f468c88d7749e6499d82d6783d1eeba2d70f9d23553943db to reconstruct all four original compressed/decoded files. No model or native code is executed by the reader.

## Layout audit and remaining qualification

All position, relocation, phase, ELF-symbol and stack-metadata functions remain complete and byte-identical. Their full bodies and the complete transitive mem caller inventory are embedded in the proof. Function/block positions and relative patches use the actual emitted cursor. The displacement choices depend on explicit operands; frame(w) depends on source variable count, not machine-code positions. The unchanged literal short-branch snippets have been read separately. This source audit does not replace a complete actual object/instruction/CFG/relocation comparison.

A new producer bootstrap, convergence and full runtime object/image relationship are still required. No new compiler or runtime native execution occurred in this source delivery. The original fixed runtime is unchanged. The earlier actual fb49 density census found 137,508 eligible MOV64 encodings and a theoretical unrounded 412,524-byte saving; this delivery does not claim that saving as an observed new image size. Invalid-output-capacity error ordering, arbitrary output/workspace aliasing, instruction-fetch placement and VM step-count equivalence are not asserted.

Every payload in COMPLETE_DELIVERY.json is fully read back from immutable Git. Root alone publishes main/ref changes. Full SOURCE admission remains null and default/full-PyTorch qualification remains false.
