# Exact 2350: original35 execution matrix, update2

This matrix retains all 35 groups and the original 16,365-case denominator from the fixed coordinator. It records only the exact2350 source and ELF below. Counts are not PyTorch API coverage and do not qualify a default-runtime promotion.

Source: `2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a`  
ELF: `f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e`  
Parent mode: `provided_exact_2330`.

## Current state

| State | Groups | Original case denominator |
| --- | ---: | ---: |
| Qualified under explicit applicable contract | 23 | 4,801 |
| OPEN: actual original failure retained | 4 | 8,810 |
| Not yet executed in tracked exact2350 migration | 8 | 2,754 |

The 23 qualified groups / 4,801 original cases retain their already-declared applicable contracts and limits. This does not claim that all historical refusal controls are byte-identical to the current applicable contracts. All four OPEN groups remain OPEN even where complete physical replay passed.

## All original groups

| # | Group | Cases | State |
| ---: | --- | ---: | --- |
| 1 | `bool27` | 27 | Qualified under explicit applicable contract |
| 2 | `original76` | 76 | Qualified under explicit applicable contract |
| 3 | `integral24` | 24 | Qualified under explicit applicable contract |
| 4 | `sum_f32_17` | 17 | Qualified under explicit applicable contract |
| 5 | `current35` | 35 | Qualified under explicit applicable contract |
| 6 | `base270` | 270 | Qualified under explicit applicable contract |
| 7 | `sum32` | 32 | Qualified under explicit applicable contract |
| 8 | `live32` | 32 | Qualified under explicit applicable contract |
| 9 | `logical147` | 147 | Qualified under explicit applicable contract |
| 10 | `resource7` | 7 | Qualified under explicit applicable contract |
| 11 | `asstrided16` | 16 | Qualified under explicit applicable contract |
| 12 | `cat4` | 4 | Qualified under explicit applicable contract |
| 13 | `metadata10` | 10 | Qualified under explicit applicable contract |
| 14 | `generator131` | 131 | Qualified under explicit applicable contract |
| 15 | `public_f64_logical192` | 192 | Not yet executed in tracked exact2350 migration |
| 16 | `f64_48` | 48 | Not yet executed in tracked exact2350 migration |
| 17 | `half47` | 47 | Qualified under explicit applicable contract |
| 18 | `half_logical264` | 264 | Qualified under explicit applicable contract |
| 19 | `half_transactions12` | 12 | Qualified under explicit applicable contract |
| 20 | `numeric_predicates` | 485 | Qualified under explicit applicable contract |
| 21 | `bf16_copy` | 280 | Qualified under explicit applicable contract |
| 22 | `half_mul` | 312 | Qualified under explicit applicable contract |
| 23 | `half_neg` | 371 | Qualified under explicit applicable contract |
| 24 | `half_addsub` | 1,006 | Qualified under explicit applicable contract |
| 25 | `wide_neg` | 405 | OPEN: actual original failure retained |
| 26 | `half_div` | 1,196 | Qualified under explicit applicable contract |
| 27 | `public_f64_arithmetic` | 2,541 | OPEN: actual original failure retained |
| 28 | `same_f64_arithmetic` | 5,088 | OPEN: actual original failure retained |
| 29 | `typed_relu` | 776 | OPEN: actual original failure retained |
| 30 | `signbit` | 97 | Not yet executed in tracked exact2350 migration |
| 31 | `typed_index_select` | 866 | Not yet executed in tracked exact2350 migration |
| 32 | `indexed_f32` | 331 | Not yet executed in tracked exact2350 migration |
| 33 | `forward_nograd` | 462 | Not yet executed in tracked exact2350 migration |
| 34 | `join_forward` | 414 | Not yet executed in tracked exact2350 migration |
| 35 | `spatial_forward` | 344 | Not yet executed in tracked exact2350 migration |

## Newly completed original baselines

Public F64 arithmetic executed all 2,541 original cases: 2,536 passed and five original opcode125 suffix controls failed with actual status7 versus expected4. Complete independent replay passed over 31,679 files and 10,012 Owner archives, while retaining the original gate FAIL. The full result was published at `5671179c3ec7320cc1e1f2a1ca25ebee6ad3eca4`.

Same-F64 arithmetic executed all 5,088 original cases: 5,084 passed and four original opcode125 suffix controls failed with actual status7 versus expected4. Complete independent replay passed over 61,979 files and 20,356 Owner archives, while retaining the original gate FAIL. The full result was published at `2c981acfcd67b0b996b420b85a8175301d3b5671`.

Neither baseline changed an original opcode or comparison. Neither infers later controls that failed children did not reach. The JSON matrix binds the complete reports and full failure diagnoses, including every raw frame from the failed children.

## Remaining original groups

| Group | Cases |
| --- | ---: |
| `public_f64_logical192` | 192 |
| `f64_48` | 48 |
| `signbit` | 97 |
| `typed_index_select` | 866 |
| `indexed_f32` | 331 |
| `forward_nograd` | 462 |
| `join_forward` | 414 |
| `spatial_forward` | 344 |

These eight groups total 2,754 cases. The mandatory F64-view qualification is additional: 1,124 cases / 1,175 native sessions, outside the original 16,365-case denominator. No same-image execution for it is claimed here.

## Different images and joined qualification

Fresh exact2448 wide405 passed all 405 cases under the explicit five-F64-unary and four-unknown-suffix successor contract. Its complete report is bound outside the 2350 rows. It does not alter old2350 wide405 OPEN or count toward this matrix. Preparation of the exact2478 original4984 inherited suite is also outside this denominator; no new2478 execution or PASS is claimed.

The original coordinator still requires shared actual reference cohorts across related groups. Separate fresh standalone references do not establish those joined identities. The complete original35 coordinator, default-parent source/build joins, all required original assertions, and mandatory F64-view gate remain unqualified. Any promoted successor image must execute its own required gates; prior PASS results are not transferred.

Raw Owner archive closure is separate from numerical and replay qualification. This matrix does not assert that every group's full raw archive is already saved remotely.
