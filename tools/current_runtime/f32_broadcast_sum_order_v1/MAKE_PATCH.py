#!/usr/bin/env python3
"""Exact rank-two broadcast-row reduction from the unchanged AVX2 dense helpers."""
import argparse,hashlib,json,re
from pathlib import Path
PROFILE=dict(bytes=81678,sha256='6d74aaad6542eef4f18d5acd27119e409d5493d15e982bb0aa9f3d8f25a2464b')
RUNTIME=dict(bytes=16221896,sha256='b7b7e8eba95c1c90fb5e28151e6c174c2e620f8ffa3b40e3dd50635b9d864d3b')
UNIT='source82/tools/current_runtime/source/units/scan3920v1_19.hepta'
ROOT='source82/tools/current_runtime/source/runtime.hepta'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def whole(raw,name):
 s=raw.index(('fn '+name+'(').encode());e=raw.index(b'\nend\n',s)+5;return raw[s:e]
def one(raw,b,a):
 assert raw.count(b)==1;v=raw.replace(b,a);assert v.count(a)==1 and v.replace(a,b)==raw;return v
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
APPEND='''block sum32_broadcast_rank(br_s:mutbuf,br_op:u64,br_x:u64,br_y:u64,br_n:u64,br_zero:u64)
  br_p:u64 = call(br_s,br_x) {"function":"dptr"}
  br_rank:u64 = call(br_s,br_p) {"function":"r43_local_getw_scan3920v1_19"}
  br_two:u64 = const() {"value":2}
  br_rank_ok:bool = compare.eq(br_rank,br_two)
  branch br_rank_ok sum32_broadcast_shape(br_s,br_op,br_x,br_y,br_n,br_zero,br_p) b7(br_s,br_op,br_x,br_y,br_n,br_zero,br_zero)
block sum32_broadcast_shape(bs_s:mutbuf,bs_op:u64,bs_x:u64,bs_y:u64,bs_n:u64,bs_zero:u64,bs_p:u64)
  bs_shape0_offset:u64 = const() {"value":96}
  bs_shape0_at:u64 = int.add.wrap(bs_p,bs_shape0_offset)
  bs_rows:u64 = call(bs_s,bs_shape0_at) {"function":"r43_local_getw_scan3920v1_19"}
  bs_shape1_offset:u64 = const() {"value":104}
  bs_shape1_at:u64 = int.add.wrap(bs_p,bs_shape1_offset)
  bs_columns:u64 = call(bs_s,bs_shape1_at) {"function":"r43_local_getw_scan3920v1_19"}
  bs_stride0_offset:u64 = const() {"value":128}
  bs_stride0_at:u64 = int.add.wrap(bs_p,bs_stride0_offset)
  bs_stride0:u64 = call(bs_s,bs_stride0_at) {"function":"r43_local_getw_scan3920v1_19"}
  bs_stride1_offset:u64 = const() {"value":136}
  bs_stride1_at:u64 = int.add.wrap(bs_p,bs_stride1_offset)
  bs_stride1:u64 = call(bs_s,bs_stride1_at) {"function":"r43_local_getw_scan3920v1_19"}
  bs_one:u64 = const() {"value":1}
  bs_eight:u64 = const() {"value":8}
  bs_rows_ok:bool = compare.gt(bs_rows,bs_one)
  bs_columns_ok:bool = compare.ge(bs_columns,bs_eight)
  bs_stride0_ok:bool = compare.eq(bs_stride0,bs_zero)
  bs_stride1_ok:bool = compare.eq(bs_stride1,bs_one)
  bs_count:u64 = int.mul.wrap(bs_rows,bs_columns)
  bs_count_ok:bool = compare.eq(bs_count,bs_n)
  bs_shapes_ok:bool = bool.and(bs_rows_ok,bs_columns_ok)
  bs_strides_ok:bool = bool.and(bs_stride0_ok,bs_stride1_ok)
  bs_geometry_ok:bool = bool.and(bs_shapes_ok,bs_strides_ok)
  bs_selected:bool = bool.and(bs_geometry_ok,bs_count_ok)
  branch bs_selected sum32_broadcast_rows(bs_s,bs_op,bs_x,bs_y,bs_n,bs_rows,bs_columns,bs_zero,bs_zero) b7(bs_s,bs_op,bs_x,bs_y,bs_n,bs_zero,bs_zero)
block sum32_broadcast_rows(bl_s:mutbuf,bl_op:u64,bl_x:u64,bl_y:u64,bl_n:u64,bl_rows:u64,bl_columns:u64,bl_index:u64,bl_acc:u64)
  bl_more:bool = compare.lt(bl_index,bl_rows)
  branch bl_more sum32_broadcast_row(bl_s,bl_op,bl_x,bl_y,bl_n,bl_rows,bl_columns,bl_index,bl_acc) b9(bl_s,bl_op,bl_x,bl_y,bl_n,bl_acc)
block sum32_broadcast_row(be_s:mutbuf,be_op:u64,be_x:u64,be_y:u64,be_n:u64,be_rows:u64,be_columns:u64,be_index:u64,be_acc:u64)
  be_row_sum:u64 = call(be_s,be_x,be_columns) {"function":"sum32_broadcast_logical_sum_v1"}
  be_next_acc:u64 = call(be_acc,be_row_sum) {"function":"native_softmax_exact_add"}
  be_one:u64 = const() {"value":1}
  be_next_index:u64 = int.add.wrap(be_index,be_one)
  jump sum32_broadcast_rows(be_s,be_op,be_x,be_y,be_n,be_rows,be_columns,be_next_index,be_next_acc)
'''
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--package',type=Path,required=True);a.add_argument('--output',type=Path,required=True);q=a.parse_args();assert not q.output.exists();q.output.mkdir(parents=True)
 raw=(q.package/ROOT).read_bytes();profile=(q.package/'PROFILE.json').read_bytes();unit=(q.package/UNIT).read_bytes();assert pin(raw)==RUNTIME and pin(profile)==PROFILE;assert pin(unit)==dict(bytes=390775,sha256='0b16c3a01e7cc68d42a89a6e106115f19aa392b724f6c190859736a2d144b4b5')
 before=whole(raw,'reduce');assert whole(unit,'reduce')==before
 b=b'  branch vsum_dense_ok sum32_vector_calculate(vsum_ls,vsum_lop,vsum_lx,vsum_ly,vsum_ln) b7(vsum_ls,vsum_lop,vsum_lx,vsum_ly,vsum_ln,vsum_lzero,vsum_lzero)\n'
 n=b'  branch vsum_dense_ok sum32_vector_calculate(vsum_ls,vsum_lop,vsum_lx,vsum_ly,vsum_ln) sum32_broadcast_rank(vsum_ls,vsum_lop,vsum_lx,vsum_ly,vsum_ln,vsum_lzero)\n'
 after=one(before,b,n);assert after.endswith(b'\nend\n');after=after[:-4]+APPEND.encode()+b'end\n';assert after[:after.index(b'block sum32_broadcast_rank')].replace(n,b)+b'end\n'==before
 clones=[];names=['mse_reduce_order_cascade','mse_reduce_order_lane','mse_reduce_order_sum'];newnames=['sum32_broadcast_logical_cascade_v1','sum32_broadcast_logical_lane_v1','sum32_broadcast_logical_sum_v1'];mapping=dict(zip(names,newnames))
 for name,newname in zip(names,newnames):
  old=whole(raw,name);new=old;edits=[]
  def edit(x,y):
   nonlocal new
   count=new.count(x);assert count>0;new=new.replace(x,y);edits.append(dict(before=x.decode(),after=y.decode(),occurrences=count))
  edit(('fn '+name+'(').encode(),('fn '+newname+'(').encode())
  for target,dest in mapping.items():
   x=('"function":"'+target+'"').encode()
   if x in new:edit(x,('"function":"'+dest+'"').encode())
  x=b'"function":"mse_reduce_order_element"'
  if x in new:edit(x,b'"function":"tget"')
  if name=='mse_reduce_order_sum':
   edit(b'  mso48:u64 = const() {"value":0}\n  mso49:u64 = call(mso48,finish_acc) {"function":"native_softmax_exact_add"}\n  ret(mso49)\n',b'  ret(finish_acc)\n')
  reverse=new
  for e in reversed(edits):
   x=e['after'].encode();y=e['before'].encode();assert reverse.count(x)==e['occurrences'];reverse=reverse.replace(x,y)
  assert reverse==old;clones.append(dict(name=newname,original_provider=name,before=dict(source=old.decode(),**pin(old)),after=dict(source=new.decode(),**pin(new)),exact_replacements=edits));write(q.output/(newname+'.hepta'),new)
 addition=b''.join(x['after']['source'].encode()for x in clones);candidate=one(raw,before,after)+addition;newunit=one(unit,before,after);export=re.search(rb'^exports\([^\n]*\)\n',unit,re.M).group();newexport=export[:-2]+b','+','.join(newnames).encode()+b')\n';newunit=one(newunit,export,newexport)+addition
 assert candidate[:-len(addition)].replace(after,before)==raw and newunit[:-len(addition)].replace(newexport,export).replace(after,before)==unit
 oldheaders=re.findall(rb'^fn [^\n]+',raw,re.M);newheaders=re.findall(rb'^fn [^\n]+',candidate,re.M);assert newheaders[:len(oldheaders)]==oldheaders and len(newheaders)==len(oldheaders)+3
 calls=lambda x:[v.decode()for v in re.findall(rb'"function":"([^"]+)"',x)];assert calls(after)[:len(calls(before))]==calls(before)
 counts=dict(functions=len(newheaders),blocks=len(re.findall(rb'^block ',candidate,re.M)),instructions=candidate.count(b' = '),units_planned=64)
 patch=dict(schema='heptatorch.F32.broadcast-row.vector-reduction.patch.v1',parent_profile=PROFILE,parent_runtime=RUNTIME,parent_unit=pin(unit),unit=UNIT,changed_functions=['reduce'],added_functions=newnames,changes=[dict(name='reduce',unit=UNIT,before=dict(source=before.decode(),**pin(before)),after=dict(source=after.decode(),**pin(after)),branch_edit=dict(before=b.decode(),after=n.decode()),appended_blocks=APPEND,old_calls=calls(before),new_calls=calls(after))],private_helper_clones=clones,unit_export_edit=dict(before=export.decode(),after=newexport.decode()),runtime_after=pin(candidate),unit_after=pin(newunit),expected_counts=counts,scope=dict(dtype='F32 only',operation=7,rank=2,rows='R>1',columns='K>=8',strides=[0,1],logical_count='exact R*K under prior valid_f32',input_admission_allocation_refresh_and_record_unchanged=True,other_dense_F32_mean_F64_and_nondense_paths_unchanged=True,iteration='fixed TensorIterator permutation [1,0], no coalesce; vectorized_inner_sum K elements for each of R zero-stride rows, then ordered CastStoreAccumulate',private_load='tget indexes [0,K), same storage row through original checked logical getter',no_input_writes_or_new_allocations=True,whole_Owner_or_arbitrary_corruption_proof=False,native_or_Torch_tested=False))
 write(q.output/'reduce.before.hepta',before);write(q.output/'reduce.after.hepta',after);write(q.output/'COMPLETE_PATCH.json',enc(patch));write(q.output/'REPORT.json',enc(dict(status='PASS_EXACT_SOURCE_PATCH_AND_WHOLE_RUNTIME_UNIT_INVERSES_ONLY',runtime=pin(candidate),unit=pin(newunit),counts=counts,original_headers_unchanged=len(oldheaders),new_helpers=3,source_VM=False,native=False,Torch=False)))
 print(json.dumps(dict(status='PASS_EXACT_SOURCE_PATCH_AND_WHOLE_RUNTIME_UNIT_INVERSES_ONLY',runtime=pin(candidate),unit=pin(newunit),counts=counts)))
if __name__=='__main__':main()
