#!/usr/bin/env python3
"""Complete fixed-source review of post-bind view synchronization and release."""
import argparse, hashlib, json, os, re, resource, signal, stat, time
from pathlib import Path
SOURCE=(16105630,'d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395')
FIXED={
 'rankn_adview_common_private_base':(1766,'076d24dc1bca28c6399e51157de0b0893db3cacdd89ddf4087e55bc4ebd85f4d'),
 'to_view_base_node':(5062,'7950f8f815f20edad6bfbbcce57fd4a35a1d274b9456a09bc9e48b91fc750d2d'),
 'adam_rankn_lowp_plain_v1':(3851,'efca5abe9f5313b0d9d4c6c2db069e48633fdcf8847bafe71cd7cb63c3658271'),
 'adam_public_state_bind_r46_v1':(14185,'44f6ff2e076206209f2595611f938990ceaea91cb4843d5cadfd7a771a7060bf'),
}
ROOTS=['adam_public_state_command_r46_v1','adam_public_state_bind_r46_v1','adam_public_state_tensor_r46_v1','to_view_sync_requires','to_view_base_node','rankn_adview_common_private_base','to_view_base_release','scanad3845_view_state','tb221_previous_tensor_row_release','ua2019_tensor_row_release','adam_rankn_lowp_private_tensor_v1','adam_rankn_lowp_plain_v1','owned_rankn_adam_plain','owned_rankn_adam_basic','owned_rankn_adam_counts']
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def phys(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'ordinary source');return {k:str(getattr(s,k))for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')}
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'complete exclusive output')
 need(p.read_bytes()==b,'whole output readback')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--runtime',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time();a.output.mkdir(parents=True,exist_ok=False);before=phys(a.runtime);raw=a.runtime.read_bytes();need((len(raw),pin(raw)['sha256'])==SOURCE and phys(a.runtime)==before,'whole exact source')
 matches=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n',raw.decode(),re.M|re.S));bodies={m.group(1):m.group(0)for m in matches};need(len(matches)==len(bodies)==4633,'all unique complete definitions')
 calls={n:re.findall(r'\bcall\([^\n]*\) \{"function":"([A-Za-z0-9_]+)"\}',body)for n,body in bodies.items()}
 for n,w in FIXED.items():need((len(bodies[n].encode()),pin(bodies[n].encode())['sha256'])==w,'whole selected body '+n)
 helper=bodies['rankn_adview_common_private_base'];view=bodies['to_view_base_node'];release=bodies['to_view_base_release']
 helper_callers=sorted(n for n in bodies if 'rankn_adview_common_private_base'in calls[n]);release_callers=sorted(n for n in bodies if 'to_view_base_release'in calls[n])
 need(helper_callers==['scanad3845_view_state','to_view_base_node','to_view_base_release'],'all three complete source callers')
 need(release_callers==['tb221_previous_tensor_row_release','ua2019_tensor_row_release'],'all original release callers')
 need(calls['rankn_adview_common_private_base']==['strided60015_previous_rankn_adview_common_private_base','retainedlayout_leaf_valid','scanad3845_leaf_strict','owned_rankn_adam_plain','rankn_previous_private_tensor'],'original whole helper call order')
 need('branch ah_ok private(ah_s,ah_node,ah_generation) zero()'in helper and 'adam_rankn_lowp_plain_v1'not in helper,'existing final plain failure has no typed lowp fallback')
 need('v37:u64 = call(v26,v33,v36) {"function":"rankn_adview_common_private_base"}'in view and 'branch v51 b3(v46)'in view and 'v29:u64 = const() {"value":9}'in view,'zero helper result reaches status9')
 need('nl_pointer:u64 = call(nls,nlr,nlg) {"function":"rankn_adview_common_private_base"}'in release and 'branch ng_pre_checked ng_stable' in release,'original release still has an unvalidated legacy helper route')
 need('np_pointer:u64 = call(nps,npr,npg) {"function":"rankn_previous_private_tensor"}'in release and 'ns_same:bool = compare.eq(nsr,nsp)'in release,'prevalidated release uses exact root identity and generation')
 counts=bodies['owned_rankn_adam_counts'];need('f32:bool = compare.eq(dtype,zero)'in counts and 'f64_code:u64 = const() {"value":4}'in counts and 'real_dtype:bool = bool.or(f32,f64)'in counts,'original plain counts accept dtype0/4')
 for n in release_callers:
  need('nf_f64:bool = compare.eq(nf_dtype,nf_four)'in bodies[n] and 'nf_pair:bool = bool.and(nf_high,nf_f64)'in bodies[n],'old high-rank prevalidation initially scoped to F64')
 need('hcs_seven:u64 = const() {"value":7}'in bodies['ua2019_tensor_row_release']and 'hcs_eight:u64 = const() {"value":8}'in bodies['ua2019_tensor_row_release'],'additional existing complex domain is explicit, not lowp5/6')
 need('adam_rankn_lowp_private_tensor_v1'in calls['adam_public_state_bind_r46_v1']and 'adam_public_state_tensor_r46_v1'in calls['adam_public_state_bind_r46_v1']and 'adam_rankn_lowp_private_retain_v1'in calls['adam_public_state_bind_r46_v1'],'mode5 typed state/parameter/retain route exists')
 need('adam_rankn_lowp_private_tensor_v1'in calls['adam_public_state_tensor_r46_v1']and 'ranknmmad3128_shape_equal'in calls['adam_public_state_tensor_r46_v1'],'complete typed private and shape provider exists')
 todo=['adam_rankn_lowp_plain_v1','rankn_previous_private_tensor'];closure=set()
 while todo:
  n=todo.pop()
  if n in closure:continue
  need(n in bodies,'defined candidate admission dependency '+n);closure.add(n);todo.extend(calls[n])
 need(not closure.intersection(['rankn_adview_common_private_base','to_view_base_node','to_view_base_release','to_view_sync_requires']),'no proposed wrapper call cycle')
 selected=sorted(set(ROOTS)|closure);context=dict(schema='heptatorch.d42.adam-postsync.full-source-context.v1',source=dict(path=str(a.runtime),content=pin(raw),physical_decimal_strings=before),roots=ROOTS,helper_callers=helper_callers,release_callers=release_callers,lowp_plain_private_complete_closure=sorted(closure),bodies={n:dict(content=pin(bodies[n].encode()),text=bodies[n],callees=calls[n])for n in selected})
 cb=enc(context);put(a.output/'COMPLETE_CONTEXT.json',cb)
 report=dict(schema='heptatorch.d42.adam-postsync.independent-static-review.v1',status='PASS_STATIC_REVIEW_IDENTIFIED_POSTSYNC_AND_RELEASE_ADMISSION_GAP',source=context['source'],complete_context=pin(cb),full_definitions=4633,context_bodies=len(selected),plain_private_closure=len(closure),helper_callers=helper_callers,release_callers=release_callers,selected_pins={n:pin(bodies[n].encode())for n in ROOTS},findings=[
  'State mode5 already resolves typed lowprecision private parameter/state handles, matches dtype and full rank-N shape, retains exact node/UID pairs, and preserves uniqueness.',
  'Post-command to_view_base_node calls original common-private-base, whose final plain predicate is dtype0/4 only. Its zero result reaches original status9.',
  'to_view_base_release also calls that original helper in ng_legacy. Ordinary high-rank dtype5/6 views do not enter the existing F64/complex prevalidated-root paths and can reach this same missing admission.',
  'A scoped wrapper may first call the complete original common predicate; after its rejection with clean status, call complete adam_rankn_lowp_plain_v1 and then exact original rankn_previous_private_tensor(s,node,generation). No dependency cycles into view post-sync/release were found.',
  'Reuse the same wrapper only at the two justified view base/release callsites. Keep original common predicate and scanad3845_view_state unchanged; the latter has its own dtype0/4 checks.'
 ],preserve_downstream=['held600>0 and original root/view flags','dtype or existing complex component relation','storage216/version224 identity','root incarnation320 before view incarnation320','release prevalidated-root equality and generation check','release clears640/648/656/664 then decrements held600 then original node_release'],runtime_patch_generated=False,native_executed=False,Torch_executed=False,HIA_VM_executed=False,Owner_mutations=False,malformed_wire=False,universal_first_trap_proved=False,whole_Owner_qualification=False,application_qualification=False,aggregate_cgroup_qualification=False,limits=dict(CPU=10,wall=15,AS=268435456,nice=19))
 need(phys(a.runtime)==before and pin(a.runtime.read_bytes())==pin(raw),'whole final input unchanged');report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original read-only bounds')
 put(a.output/'REPORT.json',enc(report));print(json.dumps({k:report[k]for k in ('status','context_bodies','plain_private_closure','CPU_seconds','wall_seconds')}),flush=True)
if __name__=='__main__':main()
