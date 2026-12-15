# Combined2393: six-dtype select_scatter and Float32 slice_scatter

This HIA candidate combines the independently authored six-dtype select_scatter60006 and Float32 slice_scatter60007 implementations. Its own SOURCE check, 43-object cold build, select356 native/pure pair, and slice102 native/pure pair completed successfully. The new image has 2,393 functions, 25,343 blocks, 103,322 instructions and 43 source units.

## Exact implementation

The complete source is [generated-v1/aggregate.hepta](generated-v1/aggregate.hepta), 7,436,812 bytes, SHA-256 `08133c683273462ef095fa0bbdb82dbd076fa7a50527ba4eb4a9b2dae41dd892`. The [composer](compose.py) starts from the complete Float32 slice2393 parent and replaces only the two select60006 admission/tensor bodies from the six-dtype parent. All other 2,391 bodies, all ABIs, the complete slice60007 implementation and the outer dispatcher stay byte-identical. The complete common ancestor and both parents are included under inputs; [whole-inverse.json](generated-v1/whole-inverse.json) reconstructs both complete parent sources.

select_scatter accepts matching F32, Bool, I64, F64, F16 and BF16 tensors in its finite domain. The base remains canonical, offset-zero, full-storage, no-AD and at most 262,144 elements; src must have the exact selected shape. The selected Bool values normalize to 0/1 in this candidate while unselected base bytes are copied unchanged. Raw Bool02ff, NaN, signed-zero, Version and nonview behavior still require direct official comparison.

slice_scatter retains its two independent F32 guards before the shared admission function. The six-dtype select helper therefore does not broaden the slice dtype domain. Its new output is a complete base copy with only the selected slice overwritten. None and negative bounds, negative dimensions, positive step, empty slices and admissible src views retain the original finite plan.

## Results for this exact source and image

| Stage | Original completed result |
| --- | --- |
| SOURCE | Complete 25 locked files plus the source lock; both parent inverses, all 9 affected bodies, typed checker and 43 original partitions passed. The 54 original output members are preserved. |
| Own cold | Session82280 exit0, complete streams; 43 new objects, 44 compiler/linker processes, 135 complete products. No old object was reused. |
| New ELF | 9,064,448 bytes; SHA-256 `ca8949051685b9291c1ce5616ceaa5f890afb7c4ebfea286721dd41eaf3a19cb`. The complete binary is an archive member, not a claimed independently fetched raw Git blob. |
| select356 | New native95076 and pure95848 both exit0. 260 accepted lifecycles plus 96 separate controls; 7,200 frames, 10,964 Owner records, 4,284 snapshots, 72,828 fields and 5,912 directed relations. All 5,417 native outputs and 2,631,126,336 rollback bytes are consumed by the original replay. |
| slice102 | New native47484 and pure86140 both exit0. 74 accepted lifecycles plus 28 separate controls; 1,890 frames, 2,810 Owner records, 1,186 snapshots, 20,162 fields, 1,588 relations and 1,501 complete native output files. |

The combined image has its own cold and runtime receipts even where the original case-row bytes match a parent. Original public errors, finite implementation-domain controls, late rollback and stale-handle checks remain separate. No private descriptor or fault-injection interface was used.

- [Complete source evidence](../../../evidence/combined-scatter2393-source-v1/root-review.json)
- [Own cold master and complete archive](cold-evidence/master.json): 302 members / 111,186,386 bytes, 22 complete text carriers.
- [select356 master](../../../evidence/select-scatter60006-combined2393-native-v1/actual-master.json): two archives with 5,436 and 20 members.
- [slice102 master](slice102-evidence-v1/master.json): 1,555 complete archive members.
- [Original slice2393 native102](../rankn_slice_scatter60007_v1/finite-evidence-v1/master.json) remains independently bound to its earlier 2dbac393 image.

## Reproduce the source check

From the repository root, use an existing Node executable and a new output directory:

```bash
python3 -I -S -B tools/current_runtime/combined_scatter2393_v1/source_gate.py \
  --root tools/current_runtime/combined_scatter2393_v1 \
  --output /tmp/heptatorch-combined2393-source-new \
  --node "$(command -v node)" \
  --source-lock-sha256 5480d6ab096ae6c2ef882a516b22ebc75a88d8d212246f4e95f036c83f5b1aae
```

This command regenerates and checks source. The original cold controller binds the original physical SOURCE receipts; it is retained with its original lock and is not presented as a portable replay command. A separate new-root SOURCE/cold CI entry is being implemented.

The original outer SOURCE exec SDK was not retained after the earlier state reset. Its complete inner typed/partition receipts and streams, original outputs, and later read-only archive seal are preserved; the missing outer SDK is not reconstructed as an original.

Direct official select_scatter/slice_scatter comparisons, integrated automatic AD, general layouts and complete declarations remain open. Default800/15 and complete-contract counts0/2590,0/688,0/17 are unchanged.
