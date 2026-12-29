# Complex format ingress: fresh65 and unchanged native diagnostics

The complete `to_tensor` ingress fix now runs in native image `e09e853ccff08313f807ab7ebd8f4716091876accdcccdbe38d219e9d6b5acce`. All 64 original compiler children and the linker completed, all 65 products were fully read, and no object was reused. Construction took 129.04329304400017 seconds (131.1128852099937 seconds for the bounded outer operator). The original 600-second / 4-GiB resource profile and all 14 build limits were preserved.

The image is 16,748,544 bytes, leaving 28,672 bytes below the unchanged 16-MiB cap. The core has 4,460 functions, 44,257 blocks and 211,191 instructions. Relative to the c6d8 base, the four complete HIA changes add 40 instructions, three blocks and four call sites, with no new function. All 110 original source/client inputs and all 28 external client files remain bound; seven physical files change.

The unchanged original probe16 population has zero cast and metadata errors across both clients. The unchanged original cases 990, 1080 and 2888 now pass all six forward snapshots and all 18 backward results and gradient snapshots. Gradient versions are 0/1/2 for cases 990 and 2888, and 1/2/3 for case 1080, identically for both clients.

Case 2888 now completes its explicit channels-last complex64-to-complex128 copy, producing shape [1,1,2,3] and strides [6,1,3,1]. Its three complex64 gradients retain strides [6,6,3,1] and exact frozen bytes. The formerly failing command108 requests at canonical frame175 and matching frame266 are byte-equivalent at the command level and now return status0 rather than the preserved prior status7.

All four native processes exited 0 with clean EOF and no residual output. Four final audit calls returned true. All 998 request/response frame records were independently read, framed and hash-checked against their complete indexes; the eight complete wire streams are retained as base64. The original diagnostic programs, frozen examples, whole request/controller inverses, physical changed units and full operator records are included.

The initial collector failure and the 0c1fc partial backward result remain at their original paths. This packet closes the identified ingress failure on these exact native cases. Complete SOURCE, whole-machine readback, full original3043 behavior and full Owner capture/replay remain independent gates for this endpoint. Full PyTorch qualifications remain 0/2590 declarations, 0/688 derivatives and 0/17 subsystems.
