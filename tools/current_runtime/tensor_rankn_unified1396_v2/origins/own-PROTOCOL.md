# Rank-N Tensor geometry v1: implementation draft

Fixed parent /home/qq/heptatorch-work/20261210-96be4b2d/is-set-to1317-draft-v1/source-v1/aggregate.hepta
SHA256 f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79
Independent production namespace /home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_geometry_v1.
This is the complete first implementation draft. No parser, compiler or native qualification is claimed before the actual reports.

## Wire147 version1
The original frame/header,64-byte command records,transaction and1MiB frame limit remain unchanged. Payload offsets are absolute,8-byte aligned,after the entire command table; complete lengths/ranges and overlap are checked before access.
- create: [147,1,1,geometry_offset,geometry_bytes,data_offset,data_bytes,0]
- query: [147,1,2,handle,0,0,0,0]
- read logical bytes: [147,1,3,handle,0,0,0,0]
- fresh contiguous-C copy: [147,1,4,handle,0,0,0,0]
- release one public reference: [147,1,5,handle,0,0,0,0]
- detached Storage alias: [147,1,6,source_handle,geometry_offset,geometry_bytes,0,0]
Geometry payload: [dtype,rank,storage_offset_elements,storage_elements,sizes[rank],strides[rank]].
Create data has exactly storage_elements*dtype_width bytes; raw bits are preserved. Alias dtype and Storage length must equal the actual source. Alias shares data Storage and Version but has an independent geometry allocation and no autograd edge.
Response prefix remains [147,status,result,payloadbytes]. New Tensor result is a real type1 public handle. Query/read result is the queried real public Tensor handle, including for zero-length payloads. Query/read variable responses have checked output capacity. Reserved words must be zero.

## Domain and arithmetic
rank0..64; public dtypes0,1,2,4,5,6; noAD construction/copy/alias; sizes0..262144; numel<=16777216; storage_elements<=16777216.
Strides and element offset are nonnegative signed64. Ordinary byte offset<=1073741824. Lengths/products/sums/maximum Storage index and C-copy strides are checked before arithmetic. Zero-size dimensions are detected before logical product. Empty tensors and zero strides/overlap are supported within these bounds.
Empty offsets can exceed Storage length only through the existing ordinary empty-Tensor live rule; encoded/high-bit/large-empty-view ABI is excluded. Unsupported AD/backend/rank/overflow domains are explicit refusals.
Rank<=4 created by147 uses original inline geometry and is available to original supported operators. Rank>4 is rejected at legacy Tensor gateways before old inline consumers. No general rank-N autograd/reduction/backend qualification is claimed.

## Representation
The original672-byte descriptor and real type1 Tensor/data Storage/Version/public-refcount remain.
+0 rank,+8 numel,+16 data address,+216 Storage,+224 Version,+232 byte offset retain meanings.
For rank<=4,96..127 sizes and128..159 strides are unchanged.
For rank>4,96..159 becomes a tagged union:
96 tag;104 private internal type6 geometry hold;112 exact geometry length;120 descriptor node;
128 creation incarnation(+320);136 rank;144/152 zero.
Geometry Storage exact length=64+16*rank bytes:
[magic,1,rank,node,incarnation,numel,exactbytes,0,sizes[rank],strides[rank]].
Existing alloc creates its Storage/internal hold. Extended geometry is registered as kind6,flag(+24)=1,tag(+32)=4; slot+40=node,+48=creation incarnation,+56=exact geometry byte length. All old flag0/tag0..3 and flag1/tag0 paths remain unchanged. The new tag is not accepted by public_hold. Capture Owner+80 immediately before another allocation. private_hold must validate flag1/exact bytes. Geometry Storage must retain its exact single-owner strong/weak counts; the full header binds node/incarnation/rank/numel/length. Two descriptors cannot share one geometry object; data aliases get distinct geometry allocations. No internal geometry hold is exposed as a public releasable hold.
All noAD/retained/view/incoming fields preserve valid old values. Geometry does not use grad_fn or unknown fields.

## Release and audit
Validate union ownership before calling the full original retained_row_release_original.
Only when that call actually cleared descriptor+240 may geometry hold_release run, followed by clearing the union. Retained/live failure branches keep geometry. All failures use the original outer transaction and whole-Owner rollback.
so_audit calls the full original slot/reference/extent audit first, preserving its returned failure; it then validates every extended descriptor. The kind6/tag4 branch in so_audit_records independently validates the reverse live descriptor association and preserves the original Storage reference-count path. Both directions must match, so an orphan, forged incarnation/length or shared geometry hold is rejected. half_dtype_audit preserves all old noAD and offset checks and the complete rank<=4 branch; only rank>4 enters the new validator.
Allocations either reach their owning descriptor or disappear with failed trial rollback. Lifecycle tests must observe allocation,release,alias order and actual OOM recovery, not infer them from final counters alone.

## Legacy boundaries and full inverse
Planned changes: command,public_node,scalar_peek_public,private_tensor,valid,half_dtype_audit,retained_row_release_original,so_audit,so_audit_records.
Whole aliases preserve prior bodies. New147 lookup calls the original public lookup alias then the new complete geometry validator; it does not recurse through guarded public lookup.
Every non147 command delegates to the exact prior dispatcher.
Legacy public/peek/private/valid gateways reject rank>4. Direct entry routes bypassing command and global GC/history/Saved/gradient/audit scans require full callgraph classification and independent review. Guard wrappers alone do not establish this coverage.
The complete1317 source inverse and all unchanged function bytes are mandatory.

## Query payload, fixed before source seal
[version1,dtype,rank,numel,offset_elements,storage_elements,storage_handle,version_handle,version_value,requires_grad,is_view,base_handle,geometry_hold,geometry_bytes], then sizes and strides.
Geometry hold is diagnostic identity only; public_hold must reject its internal flag. Query is whole-Owner read-only.

## Responsibility
native_ops owns implementation/source controls/own compiler/native and full physical replay.
scope_audit owns independent lifetime/legacy closure and fixed Torch geometry references.
root owns checked linear-index offset helper and its independent model, and all Git refs.
Existing jobs and frozen inputs are unchanged; no old qualification transfers.

## Compiler capability correction v2
The within-Owner copy helper takes exactly one mutable Owner capability. The two caller sites in contiguous copy pass that capability once; the separate Owner-to-response byte-copy helper remains unchanged. This preserves copy order and fixed bounds while respecting the original compiler's mutable-capability alias rule. The first refused source and compiler records are retained independently.
