# Lowprecision Adam v7: complete finite native regression

Candidate runtime: e1fca132c5aec4645524464ad6b80fb7a7e2196d59bb3ae5243585b248ff5ce9, 15,949,692 bytes. PROFILE: cabc377f15f6d4ce0c30344dce7ce9969525db1b74b2dcf4359131a1c9200c5f, 137,751 bytes. New image: 317071454a185df56d813149389da46992c3f63f55ca0453164978b3f3d36b3f, 16,515,072 bytes, with 262,144 bytes under the unchanged 16 MiB cap.

## Actual HIA repair

Relative to v6, two existing private functions change through three exact edits and one new private helper. adam_lowp_inline_update_v1 preserves the original arithmetic and gives the repaired quotient NaN precedence over the parameter NaN in the final Half addition. adam_lowp_inline_element_v1 preserves owned_amsgrad_maximum and its original lane/layout calculation, then applies adam_lowp_half_maximum_result_v7 before the original round/store. For Half NaN operands this helper selects the fixed scalar quiet NaN or full-vector all-ones NaN according to existing inner/lane geometry.

BFloat16 retains the original result. Global rounding, public wire ABI, Owner/dtype admission and client14 are unchanged from v6. Complete old/new bodies, generator inputs, all three affected units relative to parent8b83, and full source/profile inverses are included.

## Actual checks

| Identity | Complete result |
| --- | --- |
| Source34520 | Complete113 and original64 PASS: 4581 functions / 44685 blocks / 211173 instructions / 64 units |
| Fresh65 source-agent12848 | 64 new objects plus new link PASS, 95.901495699 seconds; no reused objects |
| Original scalar VM58868 | 24 fixed operation cases PASS, 440907 steps, 33-body closure / 28 executed functions, CPU4.899215 / wall5.025946 |
| Native2695 | 8 cases /72 stages /24 Adam steps /72 public53 /5776 frames PASS, CPU18.351658 / wall18.646639267 |
| Native33192 | 32 cases /288 stages /96 Adam steps /288 public53 /23104 frames PASS, CPU58.976201 / wall59.380690336 |

Both native cohorts retain the original oracle, exact bit/stride/storage/version/checkpoint comparisons and ordinary valid API construction. Both returned exit0, actual dual EOF, reaping and complete descendant cleanup. Limits remain 90 CPU /120 worker wall /150 outer wall /2 GiB /nice19. All14 source/native caps are unchanged. Source preparation retains 60 CPU /90 wall /2 GiB; the original VM retains20M steps.

The32 cover Adam/AdamW, Half/BFloat16, row sizes31/32/33, transpose/gapped/singleton layouts, broadcast gradients, empty tensors, AMSGrad, repeated updates, zero/None gradients and checkpoint restore. MACHINE proof is separately owned by the source agent and does not substitute for these new application runs.

## Failure preservation

The v5 failures, v6 numeric failures and interrupted20694 remain FAIL in preceding delivery18270e42221d3398679df950988ecb0314ee4434. The new supervisor uses the separately proven two-edit exited-parent race repair; original limits and other refusal paths remain.

The first VM24 setup failed before executing the VM because full64 contains six duplicate private memory-provider names. Original records are unchanged. Its outer terminal incorrectly says source_VM_executed=true, while its worker report correctly says false. The new control uses the unchanged original parser to build an exact transitive scalar closure, rejects any reachable ambiguous name and rewrites no HIA body or call. All six duplicate names are outside this closure. Its outer records the worker's actual execution field.

## Entry and complete custody

Run prepared-source-v7/PREPARE_COMPLETE113.v7.py with --package <exact original8b83 complete113>, --frozen <prepared-source-v7/frozen>, --output <new directory>. Parent bytes, original14 caps and complete source boundaries are enforced. Historical native requests retain exact original physical bindings; later runs require a new explicit execution identity.

Three whole carriers retain401 files /30,781,898 expanded bytes:109 source/model/binding records,62 inline8 records,230 layout32 records. Full CRC, raw DEFLATE EOF, hashes and unchanged-original readbacks passed. Nested source proof3,585,512 bytes and VM proof1,542,919 bytes are complete. The109-file carrier excludes duplicate package bodies; exact PATCH/full units/complete inverses and parent113 lineage reconstruct source. Native65 binary custody is separate.

These results cover this image and these finite lawful populations. High-rank Half/BFloat16 Adam, complete Owner, fullSOURCE, aggregate cgroup enforcement and full PyTorch rewrite remain open. NaN bit observations bind the recorded CPU/AVX2 reference. All physical observations and64-bit VM returns remain in original raw report/proof bytes.
