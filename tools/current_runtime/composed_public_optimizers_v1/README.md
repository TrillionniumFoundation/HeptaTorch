# Composed native optimizer source candidate

This complete source/client candidate combines the frozen RMSprop public-state implementation and denominator repair, F32 Adagrad public state, and Half/BFloat16 Adam v7. Its complete source contains **4,588 HIA functions, 44,768 blocks and 211,656 operations across64 units**. It is an experimental source candidate. The installed default remains the separately validated 8b83 release.

## Restore and check the complete source

From the repository root, select a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/composed_public_optimizers_v1/RESTORE_SOURCE.py --output "$PWD/.heptatorch-composed-source"
python3 -I -S -B .heptatorch-composed-source/composed/result/ENTRY.py --package "$PWD/.heptatorch-composed-source/composed/result/package" check
```

The first command reconstructs all18 complete transport parts and all138 archive members, checking exact ZIP identity, every raw DEFLATE EOF, CRC, complete SHA256/Git identity and Unix mode. It executes no archived program. The archive is7,036,187 bytes, SHA256 `131208419d65039350b0c18d41211bdfd7754af03421b0d67b9ca11c60408a73`, and retains35,290,029 original payload bytes. Original physical observations remain in their exact original JSON; restored files have new physical identities.

The second command runs the restored original source entry. Its distinct actual execution49367 passes the complete source envelope and all113 input reads. Source-envelope checking is separate from native compiler acceptance. The restored public client is in `.heptatorch-composed-source/composed/result/client/heptatorch`.

## Composition and independent review

The complete runtime is15,993,769 bytes at `658cce52d5dee5ef3709235e899686233415893f0343bfa89105b3f582a76f6d`. Its PROFILE is25,681 bytes at `f39a85356b764c7862d96c49477175c76f630dfabdecba5448f29164e96cdd9c`. The composed optimizer client is77,788 bytes at `821a8bbe14f31c730d0312972ca4844ebe7356ed5ee9bb68209f664414aaa3c8`.

Against the exact4,540-function common ancestor, the RMSprop/Adagrad and Half Adam branches modify disjoint sets of3 and10 complete original bodies and add disjoint sets of7 and41 functions. All original ABI headers and4,527 other complete bodies remain identical. The merge preserves the three existing provider relocations;61 other complete unit files remain identical. Unit26 has143 definitions,2,437 blocks and7,497 operations; the original builder independently checks every declaration and all14 limits. All64 unit dependencies remain acyclic.

The public client preserves the complete Half client prefix and the entire RMSprop/Adagrad append, including their ASTs;13 other client files are unchanged. Actual composition89285 passes in6.336759 CPU/6.481682 wall seconds. Complete capture54280 passes in5.358744 CPU/5.708592 wall seconds. Independent restore16333 passes in1.266632 CPU/1.306684 wall seconds. A separate peer reader80523 verifies all4,588 bodies, all3×113 parent/candidate inputs and the complete client relationships. Its original failed assumption and the prepared/executed final-LF distinction remain recorded.

## Native blocker and repair under validation

The source candidate contains the exact new Adagrad state-binding body from the separate9fa8 parent. That parent's actual native49326 compiles26 units, then refuses unit26 with exit2; linking never starts. A separate four-function diagnostic isolates the refusal to `adagrad_public_state_bind_v1`. Its `discard` and `complete` blocks reuse the global SSA names `cs` and `ck`.

[The complete local alpha repair](../adagrad_public_f32_v1/ssa-alpha-repair-v1/COMPLETE_ALPHA_RELATION.json) changes only the complete-block names to `complete_s` and `complete_key`. Root verifies the whole forward/inverse and finds no duplicate SSA declarations in the repaired body. The current frozen658c archive remains the original candidate; this later repair has not been applied to its bytes. A new source/profile/native identity must be generated and tested. No repaired native result is claimed here.

The separate RMSprop ordinary held-reference release repair also remains under validation; its interrupted36796 result is UNKNOWN. The old numerical/native failures remain unchanged. Complete source-level relations, component cases and restored-source checks do not grant full PyTorch, whole-Owner or aggregate-resource qualification.

[COMPLETE_DELIVERY.json](COMPLETE_DELIVERY.json) records every delivered body. [Checkpoint227](../../../reports/checkpoint227-root-review/ROOT_REVIEW.json) joins this candidate to the original failures and subsequent proposed repairs. Capture, restore and restored-entry process records created after the archive snapshot are delivered separately. The executor went offline after these completed observations; further one-time compilation verification is being prepared for CI.
