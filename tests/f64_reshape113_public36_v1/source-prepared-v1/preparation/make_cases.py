#!/usr/bin/env python3
"""Freeze new ordinary F64 reshape cases without executing a tensor library."""
from pathlib import Path
import hashlib,json,math,struct
HERE=Path(__file__).resolve().parent
FIELDS=['dtype','element_size','shape','strides','numel','storage_bytes','storage_offset','version','requires_grad','is_leaf','is_view','retains_grad','logical_hex','storage_hex']
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def words(values):return [struct.unpack('<Q',struct.pack('<d',x))[0]for x in values]
def make():
 cases=[]
 def add(name,shape,target,values=None,raw=None,operations=(),mutate=False,release_base=False):
  raw=words(values if values is not None else [float(i)-2.5 for i in range(math.prod(shape))])if raw is None else raw
  assert len(raw)==math.prod(shape)and len(shape)<=4 and len(target)<=4
  cases.append(dict(index=len(cases),name=name,dtype=4,base_shape=shape,storage_words=[f'{x:016x}'for x in raw],operations=list(operations),target=target,mutate=mutate,release_base_before_observation=release_base,expected_snapshot_count=6+(2 if len(operations)>1 else 0)+(2 if release_base else 0)+(6 if mutate else 0)))
 add('scalar_to_scalar',[],[],[1.25]);add('vector_to_matrix',[6],[2,3]);add('matrix_to_vector',[2,3],[6]);add('identity_matrix',[2,3],[2,3]);add('rank3_dense',[2,1,3],[3,2]);add('rank4_dense',[1,2,1,3],[1,6]);add('singleton_axes',[1,6,1],[2,1,3]);add('one_inferred_dimension',[12],[3,-1])
 trans=dict(kind='transpose',axes=[0,1])
 add('transpose_to_flat_copy',[2,3],[6],operations=[trans]);add('transpose_identity_shape_alias',[2,3],[3,2],operations=[trans])
 add('offset_dense_alias_and_version',[12],[6],operations=[dict(kind='as_strided',shape=[2,3],strides=[3,1],offset=2)],mutate=True)
 add('positive_hole_stride_copy',[14],[6],operations=[dict(kind='as_strided',shape=[2,3],strides=[7,2],offset=1)])
 add('unused_singleton_stride',[6],[6],operations=[dict(kind='as_strided',shape=[2,1,3],strides=[3,77,1],offset=0)])
 add('view_of_view_copy',[12],[4],operations=[dict(kind='as_strided',shape=[3,4],strides=[4,1],offset=0),dict(kind='as_strided',shape=[2,2],strides=[4,1],offset=5)])
 add('public_base_release_before_result',[6],[6],operations=[dict(kind='as_strided',shape=[2,3],strides=[3,1],offset=0)],release_base=True)
 add('copy_storage_and_version_independence',[2,3],[6],operations=[trans],mutate=True)
 add('positive_zero_raw_copy',[4],[2,2],raw=[0,0,0,0]);add('signed_zero_raw_copy',[4],[2,2],raw=[0,1<<63,1<<63,0]);add('positive_infinity_raw_copy',[4],[2,2],raw=[0x7ff0000000000000,0x3ff0000000000000,0x7ff0000000000000,0]);add('negative_infinity_raw_copy',[4],[2,2],raw=[0xfff0000000000000,0xbff0000000000000,0xfff0000000000000,1<<63]);add('quiet_nan_payload_raw_copy',[4],[2,2],raw=[0x7ff8000000000001,0xfff8000000001234,0x7ff8abcdef012345,0xfff8000000000000]);add('signaling_nan_payload_copy_only',[4],[2,2],raw=[0x7ff0000000000001,0xfff0000000001234,0x7ff0abcdef012345,0xfff0000000000002]);add('empty_explicit_shape',[0],[2,0,3],raw=[]);add('empty_unambiguous_inference',[0],[-1,3],raw=[])
 assert len(cases)==24 and sum(c['expected_snapshot_count']for c in cases)==160
 return dict(schema='heptatorch.f64.untracked-reshape113.public24.cases.v1',cases=cases)
def main():
 cases=make();b=enc(cases);out=HERE/'new-cases';out.mkdir(exist_ok=False);(out/'cases.json').write_bytes(b)
 plan=dict(schema='heptatorch.f64.reshape113.reference-plan.v1',case_source=pin(b),expected_case_count=24,expected_snapshot_count=160,expected_backward_success=0,expected_saved_errors=0,original_tensor_fields=FIELDS,rows=[dict(index=c['index'],expected_snapshots=c['expected_snapshot_count'],successful_backward=0,expected_saved_errors=0)for c in cases['cases']],ordinary_public_mutations=4,raw_copy_only_nonfinite_cases=[18,19,20,21],original84_reference_not_resampled=True,comparison='exact_all14_fields_and_complete_initialized_storage_bytes_no_nan_normalization')
 (out/'reference-plan.json').write_bytes(enc(plan));print(json.dumps(dict(status='PREPARED_NEW_CASES_NO_RUNTIME',cases=24,snapshots=160,fields=2240,case_source=pin(b),plan=pin(enc(plan))),sort_keys=True))
if __name__=='__main__':main()
