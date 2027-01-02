#!/usr/bin/env python3
"""Freeze one scoped dense-F32 public-sum dispatch change from exact 42cc bytes."""
import hashlib,json,os,re,resource,signal,time
from pathlib import Path
BASE=Path('/tmp/heptatorch-root-integrated-runtime-v4/complete113-v1/package')
HERE=Path(__file__).resolve().parent
RUNTIME='source82/tools/current_runtime/source/runtime.hepta'
UNIT='source82/tools/current_runtime/source/units/scan3920v1_19.hepta'
PARENT_RUNTIME={'bytes':16210794,'sha256':'42cc3d308d1929ec7b1a9b643e76a59debbd65969423e5021d4312e943e80feb'}
PARENT_PROFILE={'bytes':74174,'sha256':'39c5c954780294fa67d7d4d08aa05c77a336a56e57415975caf44508791c5c76'}
UPSTREAM={'bytes':23903,'sha256':'d9e19a2a6646fc6dac5ea041b8badaf6bd5b8492899899dfff09db650edd5e0d'}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole output readback');return pin(b)
def body(raw,name):
 m=re.search(rb'^fn '+re.escape(name.encode())+rb'\([^\n]*\n.*?^end\n',raw,re.M|re.S);need(m is not None,'complete body '+name);return m.group()
def calls(b):return [x.decode() for x in re.findall(rb'"function":"([^"]+)"',b)]
def main():
 start=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
 need(os.getpriority(os.PRIO_PROCESS,0)>=19,'original nice19')
 raw=(BASE/RUNTIME).read_bytes();profile=(BASE/'PROFILE.json').read_bytes();unit=(BASE/UNIT).read_bytes();up=(HERE/'upstream/SumKernel.cpp').read_bytes()
 need(pin(raw)==PARENT_RUNTIME and pin(profile)==PARENT_PROFILE and pin(up)==UPSTREAM,'fixed complete parent and upstream')
 before=body(raw,'reduce');need(unit.count(before)==1,'one owning original unit')
 old='  branch sum32_scalar_selected sum32_scalar_rank(v39,v40,v41,v42,v43,v47,v48) b7(v39,v40,v41,v43,v47,v48,v48)\n'
 new='  branch sum32_scalar_selected sum32_scalar_rank(v39,v40,v41,v42,v43,v47,v48) sum32_vector_kind(v39,v40,v41,v42,v43,v47,v48)\n'
 addition='''block sum32_vector_kind(vsum_s:mutbuf,vsum_op:u64,vsum_x:u64,vsum_p:u64,vsum_y:u64,vsum_n:u64,vsum_zero:u64)
  vsum_tag:u64 = const() {"value":7}
  vsum_is_sum:bool = compare.eq(vsum_op,vsum_tag)
  branch vsum_is_sum sum32_vector_rank(vsum_s,vsum_op,vsum_x,vsum_p,vsum_y,vsum_n,vsum_zero) b7(vsum_s,vsum_op,vsum_x,vsum_y,vsum_n,vsum_zero,vsum_zero)
block sum32_vector_rank(vsum_rs:mutbuf,vsum_rop:u64,vsum_rx:u64,vsum_rp:u64,vsum_ry:u64,vsum_rn:u64,vsum_rzero:u64)
  vsum_rank:u64 = call(vsum_rs,vsum_rp) {"function":"r43_local_getw_scan3920v1_19"}
  vsum_rank_limit:u64 = const() {"value":4}
  vsum_rank_ok:bool = compare.le(vsum_rank,vsum_rank_limit)
  branch vsum_rank_ok sum32_vector_layout(vsum_rs,vsum_rop,vsum_rx,vsum_ry,vsum_rn,vsum_rzero) b7(vsum_rs,vsum_rop,vsum_rx,vsum_ry,vsum_rn,vsum_rzero,vsum_rzero)
block sum32_vector_layout(vsum_ls:mutbuf,vsum_lop:u64,vsum_lx:u64,vsum_ly:u64,vsum_ln:u64,vsum_lzero:u64)
  vsum_dense:u64 = call(vsum_ls,vsum_lx) {"function":"is_dense"}
  vsum_one:u64 = const() {"value":1}
  vsum_dense_ok:bool = compare.eq(vsum_dense,vsum_one)
  branch vsum_dense_ok sum32_vector_calculate(vsum_ls,vsum_lop,vsum_lx,vsum_ly,vsum_ln) b7(vsum_ls,vsum_lop,vsum_lx,vsum_ly,vsum_ln,vsum_lzero,vsum_lzero)
block sum32_vector_calculate(vsum_cs:mutbuf,vsum_cop:u64,vsum_cx:u64,vsum_cy:u64,vsum_cn:u64)
  vsum_value:u64 = call(vsum_cs,vsum_cx,vsum_cn) {"function":"mse_reduce_order_sum"}
  jump b9(vsum_cs,vsum_cop,vsum_cx,vsum_cy,vsum_cn,vsum_value)
'''
 need(before.count(old.encode())==1 and before.endswith(b'end\n'),'one original dispatch')
 after=before.replace(old.encode(),new.encode())[:-4]+addition.encode()+b'end\n'
 edits=[{'before':old,'after':new},{'before':'end\n','after':addition+'end\n'}]
 current=before
 for e in edits:need(current.count(e['before'].encode())==1,'unique exact forward');current=current.replace(e['before'].encode(),e['after'].encode())
 need(current==after,'complete forward')
 for e in reversed(edits):need(current.count(e['after'].encode())==1,'unique exact inverse');current=current.replace(e['after'].encode(),e['before'].encode())
 need(current==before,'complete original function inverse')
 extra=['r43_local_getw_scan3920v1_19','is_dense','mse_reduce_order_sum']
 need(calls(after)==calls(before)+extra,'all original static calls preserved as exact prefix')
 need(before.splitlines()[0]==after.splitlines()[0],'public ABI unchanged')
 runtime=raw.replace(before,after);need(runtime.count(after)==1 and runtime.replace(after,before)==raw,'whole runtime inverse')
 helper=body(raw,'mse_reduce_order_sum');declaration=re.sub(rb'entry\([^)]*\)$',b'external()',helper.split(b'\n',1)[0])+b'\n'
 need(declaration not in unit,'new exact existing-provider import')
 lane=re.search(rb'^fn mse_reduce_order_lane\([^\n]*external\(\)\n',unit,re.M);need(lane is not None,'fixed adjacent existing import')
 newunit=unit.replace(before,after).replace(lane.group(),lane.group()+declaration)
 need(newunit.replace(lane.group()+declaration,lane.group()).replace(after,before)==unit,'whole unit inverse')
 counts=lambda x:dict(functions=len(re.findall(rb'^fn ',x,re.M)),blocks=len(re.findall(rb'^block ',x,re.M)),instructions=x.count(b' = '),units_planned=64)
 patch=dict(schema='heptatorch.public-f32-sum.dense-avx2.scoped-patch.v1',parent_runtime=PARENT_RUNTIME,parent_profile=PARENT_PROFILE,
  changed_functions=['reduce'],changes=[dict(name='reduce',unit=UNIT,before={**pin(before),'source':before.decode()},after={**pin(after),'source':after.decode()},exact_edits=edits,old_calls=calls(before),new_calls=calls(after))],
  new_calls_by_function={'reduce':extra},unit_import=dict(unit=UNIT,before_anchor=lane.group().decode(),after_anchor=(lane.group()+declaration).decode(),provider='mse_reduce_order_sum',declaration=declaration.decode()),
  original_unit=pin(unit),candidate_unit=pin(newunit),runtime_after=pin(runtime),expected_counts=counts(runtime),
  scope=dict(dtype='F32',operation=7,rank_at_most=4,count_at_least=8,dense_predicate='is_dense',existing_helper_unchanged=True,
    original_short_sum_mean_nondense_F64_paths_retained=True,original_admission_allocation_recording_unchanged=True,
    new_numerical_qualification=False,new_native_qualification=False,all_state_first_trap_equivalence_claimed=False),
  fixed_upstream=dict(repository='pytorch/pytorch',commit='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',path='aten/src/ATen/native/cpu/SumKernel.cpp',content=UPSTREAM,git_blob_sha='14641f37fef0d5a0ff3e787510f249519a9447b6'),
  generator=pin(Path(__file__).read_bytes()))
 out=HERE/'source';need(not out.exists(),'fresh patch output')
 put(out/'reduce.before.hepta',before);put(out/'reduce.after.hepta',after);p=put(out/'COMPLETE_PATCH.json',enc(patch))
 names=['mse_reduce_order_sum','mse_reduce_order_lane','mse_reduce_order_cascade','mse_reduce_order_element','native_softmax_exact_add','is_dense','tget','valid_f32','valid']
 context={n:{**pin(body(raw,n)),'source':body(raw,n).decode()} for n in names};put(out/'COMPLETE_UNCHANGED_HELPER_CONTEXT.json',enc(context))
 need((BASE/RUNTIME).read_bytes()==raw and (BASE/UNIT).read_bytes()==unit and (BASE/'PROFILE.json').read_bytes()==profile and (HERE/'upstream/SumKernel.cpp').read_bytes()==up,'all original full inputs unchanged')
 report=dict(status='PASS_SCOPED_SOURCE_PREPARATION_NO_EXECUTION',patch=p,parent_runtime=PARENT_RUNTIME,runtime=pin(runtime),unit=pin(newunit),counts=counts(runtime),blocks_added=4,instructions_added=after.count(b' = ')-before.count(b' = '),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,Torch_executed=False,native_executed=False,source_VM_executed=False)
 need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original small-source limits');put(out/'REPORT.json',enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
