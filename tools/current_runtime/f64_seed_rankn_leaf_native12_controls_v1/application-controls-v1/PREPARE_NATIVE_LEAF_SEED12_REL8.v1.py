#!/usr/bin/env python3
"""Create one exact seed12 request; no native, VM or Torch execution."""
import ast,copy,hashlib,importlib.util,json,os,resource,signal,sys,time
from pathlib import Path
S=Path('/home/qq/HeptaTorch-work/precision-f64-seed-bridge-r69-v1')
R=Path('/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1')
OLD=Path('/home/qq/HeptaTorch-work/precision-leaf-seed12-controls-r68-v1/df393-baseline-v1/prepared')
CLIENT=Path('/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1/client-cast14-v1/client')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def pair(p):return p['bytes'],p['sha256']
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive output');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole readback')
def module(p,name):
 sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sys.modules[name]=m;sp.loader.exec_module(m);return m
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);cpu=time.process_time();wall=time.monotonic()
 out=S/'native12-prepared-rel8-v1';need(not out.exists(),'new preparation identity');out.mkdir()
 oldraw=(OLD/'REQUEST.json').read_bytes();need(pair(pin(oldraw))==(6335,'74f9f80076743d077e03f12d7ad47843a16494b74172270af34a8705f178bb9f'),'whole original request')
 before=json.loads(oldraw);q=copy.deepcopy(before)
 wp=S/'application-controls-v1/CHECK_NATIVE_LEAF_SEED12.strict.v3.py';wb=wp.read_bytes()
 need(pair(pin(wb))==(22328,'e41487eb28500db1337386059df6a4f5eb5314b25737fa8bd8057c6b49855348'),'whole final worker');compile(ast.parse(wb),str(wp),'exec')
 W=module(wp,'seed12_exact_request_preflight');C=W.load(before,'SUM_COMMON.py');P=W.load(before,'PROC_EXIT_NATIVE_HELPERS.v2.py')
 W._check_fallback_client_sources(C,CLIENT)
 oldworker=Path(before['worker']['path']).read_bytes();need(pin(oldworker)==before['worker']['content'],'whole original worker')
 def fn(b,name):
  t=b.decode();fs=[x for x in ast.parse(t).body if isinstance(x,ast.FunctionDef)and x.name==name];need(len(fs)==1,'one original function');return ast.get_source_segment(t,fs[0])
 need(fn(oldworker,'run_case')==fn(wb,'run_case'),'whole original12/48 case function exact')
 bp=R/'native-binding-v1/NATIVE_IMAGE_BINDING.json';mp=R/'machine-controls/result/REPORT.json';bb=bp.read_bytes();mb=mp.read_bytes()
 need(pair(pin(bb))==(263438,'1b76fadfd274f24c6d76af9a85ddc53dd0ea7c9e2e3f5ccbdcbe71ff5601d1c7'),'whole actual native binding')
 need(pair(pin(mb))==(149223,'43aa60d99ec6b95ca7188865b1a575aeec56108547cc19c18ab368ac1c1dbc73'),'whole actual matching MACHINE')
 br=json.loads(bb);machine=json.loads(mb)
 need(br['schema']=='heptatorch.rel8_c7e29b87.native65-image-binding.v1'and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING','actual new REL8 identity')
 need(P.strict_equal(br['original14_limits'],P.ORIGINAL14)and pair(br['runtime']['content'])==W.SOURCE and pair(br['profile']['content'])==W.PROFILE and br['source_counts']==W.COUNTS,'complete source/profile/original14')
 image=dict(bytes=16420864,sha256='7e015a9d6e873bc333f01906b0a575d4587bcc19fcaa94d8016e7bde197e50f1')
 need(pair(br['image']['content'])==pair(image)and br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'fresh full65 and exact image')
 need(len(br['checked_inputs'])==316 and len({x['path']for x in br['checked_inputs']})==316,'all316 original source/native inputs')
 bound=[]
 for x in br['checked_inputs']:
  p=Path(x['path']);got=P.binding(p);need(got['content']==x['content']and list(got['physical'])==x['physical'],'whole physical/content input '+str(p));bound.append(C.binding(p,x['content']))
 need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['native']['sha256']==image['sha256']and machine['imported_call_occurrences']==27897 and machine['all64_machine_frames_decoded']is True,'complete matching64 machine and actual call census')
 cm=CLIENT.parent/'CLIENT16_MANIFEST.json';cb=cm.read_bytes();need(pair(pin(cb))==(3088,'9e4847e35caab5d4b4851052ee6d2e6484226197179164b7b45d100a4475755d'),'unified complete client16')
 manifest=json.loads(cb);need(len(manifest)==16 and set(manifest)=={p.relative_to(CLIENT/'heptatorch').as_posix()for p in(CLIENT/'heptatorch').rglob('*.py')},'all16 client files')
 bound += [C.binding(CLIENT/'heptatorch'/n,v)for n,v in manifest.items()]
 repl={};originals=[]
 for x in before['control_inputs']:
  if Path(x['path']).parent!=OLD:continue
  p=Path(x['path']);b=p.read_bytes();need(pin(b)==x['content'],'whole original control/oracle '+str(p));originals.append((p,b));target=out/p.name;put(target,b);repl[str(p)]=dict(path=str(target),content=pin(b))
 need(len(repl)==6,'all six original fixed controls/plan/reference copied unchanged')
 q['control_inputs']=[repl[x['path']]for x in before['control_inputs']if x['path']in repl]
 q['plan']=repl[before['plan']['path']];q['reference']=repl[before['reference']['path']]
 plan=json.loads(Path(q['plan']['path']).read_bytes());ref=json.loads(Path(q['reference']['path']).read_bytes())
 need(pair(q['plan']['content'])==W.PLAN and pair(q['reference']['content'])==W.REFERENCE and len(plan['cases'])==len(ref['cases'])==12,'fixed whole original12 plan and oracle')
 need(ref['status']=='PASS_COMPLETE_FIXED_TORCH_LEAF_SEED12'and ref['completed_cases']==ref['passed_cases']==12 and ref['completed_stages']==48,'original full reference48 observations')
 need(all(C.enc(a)==C.enc(b['spec'])and len(b['stages'])==4 for a,b in zip(plan['cases'],ref['cases'])),'all original cases and stages unchanged')
 q['image_binding']=dict(path=str(bp),content=pin(bb));q['machine']=dict(path=str(mp),content=pin(mb));q['client_manifest']=dict(path=str(cm),content=pin(cb))
 q['control_inputs'] += [q['image_binding'],q['machine'],q['client_manifest']]
 q['client']=str(CLIENT);q['image_binding_schema']=br['schema'];q['checked_inputs_count']=316;q['expected_image']=image
 nw=out/wp.name;put(nw,wb);q['worker']=dict(path=str(nw),content=pin(wb))
 actual=S/'actual-native12-rel8-v1';need(not actual.exists(),'new future application identity')
 q['output']=str(actual/'result');q['persistent_report']=str(actual/'REPORT.json');q['worker_report_path']=str(actual/'result/REPORT.json')
 allowed=['checked_inputs_count','client','client_manifest','control_inputs','expected_image','image_binding','image_binding_schema','machine','output','persistent_report','plan','reference','worker','worker_report_path']
 need(C.enc({k:v for k,v in q.items()if k not in allowed})==C.enc({k:v for k,v in before.items()if k not in allowed}),'all nonidentity request fields unchanged')
 need(q['limits']==C.LIMITS and q['cohort']==dict(cases=12,stages=48),'all original execution bounds and full cohort')
 qb=enc(q);put(out/'REQUEST.json',qb)
 changes=[dict(key=k,before=before[k],after=q[k])for k in allowed if C.enc(before[k])!=C.enc(q[k])]
 inverse=copy.deepcopy(q)
 for e in changes:inverse[e['key']]=e['before']
 need(C.enc(inverse)==C.enc(before),'complete request inverse')
 relation=dict(schema='heptatorch.seed64.native12.whole-request-identity-relation.v1',before_raw=oldraw.decode(),after_raw=qb.decode(),before=pin(oldraw),after=pin(qb),changes=changes,whole_run_case_preserved=True,original_reference_and_plan_unchanged=True)
 put(out/'COMPLETE_REQUEST_RELATION.json',enc(relation))
 need([C.binding(Path(x['path']))for x in bound]==bound and all(p.read_bytes()==b for p,b in originals),'all whole source/native/client/control inputs final equal')
 need(bp.read_bytes()==bb and mp.read_bytes()==mb and wp.read_bytes()==wb and cm.read_bytes()==cb and (OLD/'REQUEST.json').read_bytes()==oldraw,'complete fixed originals final readback')
 r=dict(schema='heptatorch.seed64.new-native12-request-preflight.v1',status='PASS_READONLY_COMPLETE_NEW_REQUEST',request=pin(qb),worker=pin(wb),image=image,source=br['runtime']['content'],profile=br['profile']['content'],machine=pin(mb),binding=pin(bb),checked_inputs=len(bound),cases=12,stages=48,imported_calls=27897,limits=C.LIMITS,native_executed=False,Torch_executed=False,source_VM_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall)
 need(r['CPU_seconds']<=10 and r['wall_seconds']<=15,'original preparation resources');put(out/'REPORT.json',enc(r));signal.alarm(0);print(json.dumps(r),flush=True)
if __name__=='__main__':main()
