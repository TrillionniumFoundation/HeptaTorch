#!/usr/bin/env python3
"""Freeze lawful rank3/4 repeat-dimension inputs and unchanged observations."""
import ast,hashlib,json,math,os,resource,signal,time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
ROOT=Path(__file__).resolve().parent
OLD=B/'precision/f32-sum-boundary-d7-v1'
BASIS=B/'precision/f32-sum-boundary-v1'
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
PATTERNS={
 'cancellation32':'0000804b0000803f000080cb000080bf0000003e000000be0000003f000000bf',
 'mixed32':'0000804900008038000080c9000080b80100803f000080bf00008033000000b3',
 'subnormal32':'00000000000000800100000001000080ffff7f00ffff7f800000800000008080',
 'negativezero32':'00000080',
}
# case, shape, strides, offset, exact storage-word pattern, coverage label
GEOMETRIES=[
 ([2,3,8],[0,0,1],2,'cancellation32','rank3-two-zero-inner8'),
 ([2,3,7],[0,0,1],1,'cancellation32','rank3-two-zero-inner7'),
 ([2,3,9],[0,0,1],3,'cancellation32','rank3-two-zero-inner9'),
 ([2,8,3],[0,1,0],2,'cancellation32','rank3-two-zero-middle8'),
 ([8,2,3],[1,0,0],1,'cancellation32','rank3-two-zero-outer8'),
 ([3,2,8],[0,8,1],2,'cancellation32','rank3-broadcast-contiguous-inner-pair'),
 ([2,3,8],[8,0,1],3,'cancellation32','rank3-broadcast-middle-axis'),
 ([2,3,8],[0,1,3],2,'cancellation32','rank3-broadcast-transpose'),
 ([2,3,8],[32,0,2],1,'cancellation32','rank3-broadcast-gapped'),
 ([3,2,8],[0,17,2],3,'mixed32','rank3-broadcast-gapped-mixed'),
 ([2,1,33],[0,191,1],2,'subnormal32','rank3-size1-nonzero-stride'),
 ([2,3,8],[0,0,0],2,'negativezero32','rank3-all-zero-strides'),
 ([2,2,3,8],[0,0,0,1],2,'cancellation32','rank4-three-zero-inner8'),
 ([2,3,2,9],[0,0,0,1],1,'mixed32','rank4-three-zero-inner9'),
 ([2,3,17,1],[0,0,1,121],3,'subnormal32','rank4-two-zero-size1-inner'),
 ([2,8,3,2],[0,1,0,0],2,'cancellation32','rank4-three-zero-second8'),
 ([8,2,3,2],[1,0,0,0],1,'mixed32','rank4-three-zero-first8'),
 ([2,2,3,8],[24,0,0,1],2,'cancellation32','rank4-two-middle-zero-axes'),
 ([2,2,3,8],[0,24,0,1],3,'mixed32','rank4-separated-zero-axes'),
 ([2,3,2,8],[0,1,24,3],2,'cancellation32','rank4-broadcast-transpose'),
 ([2,3,2,8],[0,0,35,2],1,'mixed32','rank4-two-zero-gapped'),
 ([2,1,3,8],[0,999,0,1],3,'subnormal32','rank4-two-zero-size1-middle'),
 ([2,3,2,8],[0,0,0,0],2,'negativezero32','rank4-all-zero-strides'),
 ([2,0,3,8],[0,0,0,1],0,'cancellation32','rank4-empty-broadcast'),
]
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only output');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole output readback')
def fixed(p,n,s):
 b=p.read_bytes();need((len(b),hashlib.sha256(b).hexdigest())==(n,s),'fixed whole original '+str(p));return b
def function_texts(text):
 lines=text.splitlines(keepends=True)
 return {n.name:''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def derive(path,before,changes):
 a=before.decode();body=a
 for old,new,count in changes:
  need(body.count(old)==count,'exact edit multiplicity');body=body.replace(old,new)
 reverse=body
 for old,new,count in reversed(changes):
  need(reverse.count(new)==count,'exact inverse edit multiplicity');reverse=reverse.replace(new,old)
 need(reverse==a,'complete source inverse');compile(body,str(path),'exec');put(path,body.encode())
 return dict(before=pin(before),after=pin(body.encode()),before_text=a,after_text=body,edits=[dict(before=x,after=y,count=n)for x,y,n in changes],whole_inverse_equal=True)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.signal(signal.SIGALRM,lambda *unused:(_ for _ in()).throw(TimeoutError('15 second preparation bound')));signal.setitimer(signal.ITIMER_REAL,15)
 start=time.monotonic();cpu=time.process_time();out=ROOT/'prepared-v1';out.mkdir(exist_ok=False)
 old=fixed(OLD/'CHECK_SUM_BOUNDARY.py',15078,'dce3f90565f6f1770eb886489f5c3d81ae6f8c7ca2eac559ed8e15a55ffdd22a')
 worker=derive(out/'CHECK_REPEAT_SUM24.v1.py',old,[('heptatorch.D7.sum-boundary.actual-cohort.v1','heptatorch.D7.repeat-dimension-sum.actual-cohort.v1',1),('heptatorch.D7.sum-boundary.once-request.v1','heptatorch.D7.repeat-dimension-sum.once-request.v1',1)])
 old_functions=function_texts(old.decode());new_functions=function_texts(worker['after_text']);need(set(old_functions)==set(new_functions),'same complete function population')
 unchanged=[n for n in old_functions if n!='main'];need(all(old_functions[n]==new_functions[n]for n in unchanged),'all original observation/numeric/wire/cleanup functions unchanged')
 outerraw=(OLD/'RUN_SUM_BOUNDARY_ONCE.py').read_bytes()
 outer=derive(out/'RUN_REPEAT_SUM24_ONCE.v1.py',outerraw,[('heptatorch.D7.sum-boundary.once-request.v1','heptatorch.D7.repeat-dimension-sum.once-request.v1',1),("q['cohort']in(dict(cases=20,stages=60),dict(cases=12,stages=36),dict(cases=4,stages=12))","q['cohort']==dict(cases=12,stages=36)",1)])
 helpers={}
 for name,n,s in [('SUM_COMMON.py',4826,'39f3d5d163822a40bbc0a2cace5e9333f8b7a2e558c30d7fb1c0a44af6f3ef30'),('PROC_EXIT_PIPE_SUPERVISOR.v3.py',15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0'),('PROC_EXIT_NATIVE_HELPERS.v2.py',43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13')]:
  raw=fixed(BASIS/name,n,s);put(out/name,raw);helpers[name]=pin(raw);compile(raw,str(out/name),'exec')
 cases=[];geometry=[]
 for case,(shape,strides,offset,pattern,label)in enumerate(GEOMETRIES):
  rank=len(shape);numel=math.prod(shape);need(rank in(3,4)and rank==len(strides)and all(type(x)is int and x>=0 for x in shape+strides+[offset]),'lawful small nonnegative inline geometry')
  max_offset=offset+sum((d-1)*s for d,s in zip(shape,strides))if numel else None
  base_numel=max_offset+3 if numel else 4;words=bytes.fromhex(PATTERNS[pattern]);storage=(words*((4*base_numel+len(words)-1)//len(words)))[:4*base_numel]
  offsets=[]
  for linear in range(numel):
   left=linear;at=offset
   for axis in reversed(range(rank)):
    left,index=divmod(left,shape[axis]);at+=index*strides[axis]
   need(left==0 and 0<=at<base_numel,'every lawful public view address within complete storage');offsets.append(at)
  need(not offsets or max(offsets)==max_offset,'complete affine extent equality')
  cohort='rank3'if rank==3 else'rank4'
  cases.append(dict(case=case,cohort=cohort,label=label,dtype=0,operation='sum',pattern=pattern,requires_grad=True,implicit_backward_seed=True,base_shape=[base_numel],base_numel=base_numel,numel=numel,shape=shape,strides=strides,storage_offset=offset,as_strided=True,storage_hex=storage.hex(),storage_pin=pin(storage),stages=['initial','forward','backward']))
  geometry.append(dict(case=case,rank=rank,numel=numel,zero_stride_axes=[i for i,s in enumerate(strides)if s==0],all_logical_storage_offsets=offsets,base_storage_words=base_numel,maximum_used_offset=max_offset,whole_storage_pin=pin(storage)))
 plan=dict(schema='heptatorch.D7.repeat-dimension-sum.predeclared24.v1',scope='Only lawful complete F32 Tensor/API inputs. Rank3 and rank4 repeated dimensions, zero strides, storage offsets and noncontiguous layouts. Actual Torch and native calls only; no Python numeric oracle. Native admissions remain to be observed.',runtime=dict(bytes=16237479,sha256='240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7'),image=dict(bytes=16384000,sha256='dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4'),dtype_codes=dict(float32=0),limits=LIMITS,cases=cases,cohorts={k:[c['case']for c in cases if c['cohort']==k]for k in('rank3','rank4')},expected_stages=dict(rank3=36,rank4=36))
 need(len(cases)==24 and all(len(x)==12 for x in plan['cohorts'].values()),'fixed finite split before any reference/native run');put(out/'PLAN24.json',enc(plan));put(out/'COMPLETE_GEOMETRY_READBACK.json',enc(geometry))
 put(out/'COMPLETE_CONTROL_RELATION.json',enc(dict(schema='heptatorch.D7.repeat-dimension-sum.control-derivation.v1',worker=worker,outer=outer,unchanged_functions=unchanged,unchanged_helpers=helpers,source_HIA_changed=False,native_identity_newly_restored_not_yet_bound=True,reference_executed=False,native_executed=False)))
 copy_original=(B/'owner/optimizer-scheduler-v1/constant-lr-v1/LOCALIZE_SITE_ONCE.v2.py').read_bytes()
 copy_relation=derive(ROOT/'LOCALIZE_SITE_ONCE.v3.py',copy_original,[('/tmp/heptatorch-fixed-torch215-constant-local-v2','/tmp/heptatorch-fixed-torch215-repeat-sum-local-v3',2),("OUT=ROOT/'site-localization-v2'","OUT=ROOT/'site-localization-v3'",1),('heptatorch.constantlr.new-site-copy.request.v2','heptatorch.repeat-sum.new-site-copy.request.v3',1),('heptatorch.constantlr.new-site-copy.terminal.v2','heptatorch.repeat-sum.new-site-copy.terminal.v3',1)])
 put(ROOT/'COMPLETE_SITE_COPY_CONTROL_RELATION.json',enc(copy_relation))
 elapsed=time.monotonic()-start;used=time.process_time()-cpu;need(used<=10 and elapsed<=15,'unchanged preparation bounds');report=dict(status='PASS_COMPLETE_PREDECLARED_INPUTS_AND_CONTROL_INVERSES',cases=24,cohorts=plan['cohorts'],stages=72,geometry_all_inbounds=True,old_observation_functions_byte_equal=unchanged,whole_controls_inverse=True,whole_helpers_equal=True,old_rank2_patch_unchanged=True,source_VM_executed=False,Torch_executed=False,native_executed=False,CPU_seconds=used,wall_seconds=elapsed,limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=268435456),files={p.name:pin(p.read_bytes())for p in sorted(out.iterdir())if p.is_file()});put(ROOT/'PREPARATION_REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True);signal.setitimer(signal.ITIMER_REAL,0)
if __name__=='__main__':main()
