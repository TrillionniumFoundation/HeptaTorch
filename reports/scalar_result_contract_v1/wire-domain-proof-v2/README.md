# Complete Scalar record-value source proof

The unchanged whole 16-function HIA closure passed 18,768 abstract region proofs in the actual second attempt (28.583208060998004 seconds). This is a source proof of the record-value contract; production qualification remains unchanged.

For each fixed dispatch opcode 61102, 61103, or 61104 and every one of 48 native default states, seven free u64 record words range over the complete 448-bit domain. All boxes lie inside that domain, all pairs are disjoint, and exact arbitrary-precision volumes sum to 2^448. The first opcode word is fixed equal to the dispatch argument. The record precondition is 64 immutable accessible bytes starting at any record_base in [0, 2^64 - 64], on the 64-bit target.

| Opcode | Boxes per default | All 48 defaults | Meaning |
| --- | ---: | ---: | --- |
| 61102 | 326 | 15,648 | 18 × 18 complete Scalar payload boxes plus both invalid-version intervals |
| 61103 | 56 | 2,688 | Every valid default, all invalid defaults, every nonzero-padding region, both invalid-version intervals |
| 61104 | 9 | 432 | Valid getter, every invalid getter argument, every nonzero-padding region, both invalid-version intervals |

The original getr function is executed symbolically on 64 independent input bits. Its exact eight loads, casts, checked shifts, ORs, loop, and return prove every output bit equals its specified little-endian input bit. Subsequent applications invoke that fully proved theorem at each exact original argument offset; all other 15 functions execute their complete original parsed bodies. Unknown operations, ambiguous branches, or non-singleton final results fail closed. The UInt64 constructor threshold is split at 2^63. OR interval bounds are conservative and are only used where the entire region has the same decision.

The actual proof evaluated 2,723,100 source instructions and applied the decoder theorem 129,168 times. It covered 63 of 64 source blocks. The remaining promote_types.invalid block requires an input type greater than 47, which the complete caller guard excludes; its full original source is retained. There is no source deletion or narrowed payload sample.

All 7,398 original C++ request/observation rows are retained in the full proof and rechecked against the exact frozen 97-member reference ZIP, including constructor types, preserved default, complex default, zero symbolic value evaluations, 3,888 complete class pairs, 3,510 payload witnesses, and all 1,770 full exception messages. The two upstream commit identities remain distinct as recorded in the preceding complete type-domain proof.

Four actual controls refuse a same-count partition with a one-word gap, an overlapping box, the unsplit UInt64 threshold, and a complete getr body mutated to shift by seven rather than eight. These controls exercise exact-volume, disjointness, singleton-result, and bit-permutation checks respectively.

The complete proof is 239,059,958 decoded bytes in 26,169 JSONL records, gzip-compressed to 5,413,957 bytes. All 14 transport parts were created as Git blobs, individually fetched in full, and reassembled in full to the original compressed SHA256. The controller independently decompressed every JSONL record to EOF and verified the complete decoded hash and byte count.

The first wire attempt correctly refused the local basis byte identity before the proof. The published basis includes one additional terminal LF compared with the earlier actually executed type-domain controller. Both complete byte strings, exact identities, actual refusal, and relationship are preserved in the separate ACTUAL_SOURCE_SUPPLEMENT_DELIVERY.json. The second attempt uses a distinct materialized path with the exact published basis. The wire controller itself has identical bytes in both attempts.

Outer packet header/length validation, transactional Owner behavior, C++ frontend implementation, and the formal 1500-second child / 1800-second outer / aggregate 4 GiB runtime gate are not claimed by this proof. It does not grant result_type.Scalar_Scalar qualification or alter the existing R53/default/current110 registry.
