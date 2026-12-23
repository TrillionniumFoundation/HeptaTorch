#!/usr/bin/env python3
"""Compare independent large composition4 actual-Torch observations; retain failures."""
from pathlib import Path
import argparse,gzip,hashlib,importlib,json,sys,types,traceback
R=Path('/home/qq/heptatorch-c491-r41-recovery/HeptaTorch')
P=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(allow_abbrev=False)
for key in ('client','binary','output'):parser.add_argument('--'+key,type=Path,required=True)
parser.add_argument('--expected-image-sha256',required=True);args=parser.parse_args()
E=args.output;C=args.client;B=args.binary;SHA=args.expected_image_sha256
F=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
watch={}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p,e=None):
 p=Path(p);st=p.stat();raw=p.read_bytes();end=p.stat()
 assert all(getattr(st,k)==getattr(end,k)for k in F)
 v={**pin(raw),'physical':{k:str(getattr(st,k))for k in F}}
 if e:assert pin(raw)==e,str(p)
 if str(p)in watch:assert watch[str(p)]==v,str(p)
 watch[str(p)]=v;return raw
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x')as f:json.dump(x,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
E.mkdir(exist_ok=False)
read(B,{'bytes':B.stat().st_size,'sha256':SHA})
read(Path(__file__).resolve())
mods=sorted((C/'heptatorch').glob('*.py'));assert len(mods)==14
for p in mods:read(p)
backend_path=R/'tools/current_runtime/rankn_mul_mixed_grad_r43_v1/mixed16/native.py'
raw=read(backend_path,{'bytes':20508,'sha256':'b59326afb61e74197da0ae60578429fc02fa98ace22e6a2d1fd9e0d7deda774b'})
module=types.ModuleType('v32_existing_native_backend');module.__file__=str(backend_path)
sys.modules[module.__name__]=module;exec(compile(raw,str(backend_path),'exec'),module.__dict__)
class ImplicitBackend(module.NativeBackend):
 def backward(self,tensor,seed,retain):
  return self.call("backward",lambda:tensor.backward(seed,retain_graph=retain),
                   handle=tensor._handle,seed=0 if seed is None else seed._handle,retain_graph=retain)
for p in sorted(backend_path.parent.glob('*')):
 if p.is_file():read(p)
sys.path.insert(0,str(C));api=importlib.import_module('heptatorch')
rows=[]
index=json.loads(read(P/'SOURCE_INPUTS.json'))
for name,expected in index['files'].items():read(P/name,expected)
plan=json.loads(read(P/'plan.json',index['files']['plan.json']))
assert len(plan)==4 and {(x['rank'],x['kind'])for x in plan}=={(r,k)for r in(5,64)for k in('chain20','wide17')}
observer=types.ModuleType('composition_implicit2_observer');observer.__file__=str(P/'observe.py')
exec(compile(read(P/'observe.py',index['files']['observe.py']),observer.__file__,'exec'),observer.__dict__)
ref=gzip.decompress(read(P/'torch-reference.json.gz',index['files']['torch-reference.json.gz']))
assert pin(ref)=={'bytes':1420257,'sha256':'3b3f163bd6960a229d1b88c36f0c0af2bca93390110d4a0da1ae3b67f494a20c'}
reference={x['id']:x['observation']for x in json.loads(ref)}
save(E/'plan.json',plan);save(E/'inputs-before.json',watch)
for case in plan:
 d=E/'cases'/case['id'];s=None;original_wrap=None;owned=[];revoked=set();errors=[];backend=None
 row={'case':case,'status':'FAIL','torch_reference_used':True}
 try:
  s=api.TensorSession(B,expected_sha256=SHA,trace_directory=d/'native',timeout=15)
  original_wrap=s._wrap
  def wrap(response,*,rankn=False):
   previous=s._tensors.get(response.value);t=original_wrap(response,rankn=rankn)
   if previous is None:owned.append(t)
   return t
  s._wrap=wrap;backend=ImplicitBackend(api,s)
  observation,details=observer.observe_case(backend,case)
  diff=module.differences(reference[case['id']],observation)
  row.update(observation=observation,details=details,differences=diff)
  row['status']='PASS'if not diff else'FAIL'
 except BaseException as error:
  row['error']=module.error_record(error,True)
  row['status']='FAIL'
 finally:
  if backend:row['native_progress']=backend.progress
  def cleanup(label,fn):
   try:fn()
   except BaseException as e:errors.append({'step':label,**module.error_record(e)})
  if s is not None:
   cleanup('audit_before_release',lambda:module.need(s.audit(),'pre-release audit'))
   for t in reversed(owned):
    if not t._released:cleanup('release_'+str(t._handle),t.release)
   cleanup('audit_after_release',lambda:module.need(s.audit(),'post-release audit'))
   for handle in sorted({t._handle for t in owned}):
    def revoke(handle=handle):
     module.refusal(api,lambda:s.native.command(96,handle,4),1,'released diagnostic handle');revoked.add(handle)
    cleanup('revoke_'+str(handle),revoke)
   if original_wrap is not None:s._wrap=original_wrap
   cleanup('close',s.close)
  row['lifetime']={'status':'PASS'if not errors else'FAIL','all_public_handles_revoked':revoked=={t._handle for t in owned},'owned_wrappers':len(owned),'errors':errors}
 try:
  row['replayed_frames']=module.BASE.replay(B,SHA,d/'replay',d/'native',api.NativeSession,api.NativeError);row['wire_replay']=True
 except BaseException as e:
  row['wire_replay']=False;row['replay_error']=module.error_record(e,True)
 save(d/'result.json',row);rows.append(row);print(json.dumps({'id':case['id'],'status':row['status'],'native_status':row.get('error',{}).get('native_status'),'lifetime':row['lifetime']['status'],'wire_replay':row['wire_replay']}),flush=True)
for p in list(watch):read(p)
save(E/'inputs-after.json',watch)
r={'status':'PASS'if all(x['status']=='PASS'and x['lifetime']['status']=='PASS'and x['wire_replay']for x in rows)else'FAILURES_PRESERVED','cases':4,'passed':sum(x['status']=='PASS'for x in rows),'lifetime_passed':sum(x['lifetime']['status']=='PASS'for x in rows),'wire_replay_passed':sum(x['wire_replay']for x in rows),'image':watch[str(B)],'all_input_bytes_and_nine_fields_unchanged':True,'actual_reference':pin(ref),'observations':rows}
save(E/'report.json',r);print(json.dumps({k:r[k]for k in('status','cases','passed','lifetime_passed','wire_replay_passed')}),flush=True)
raise SystemExit(0 if r['status']=='PASS'else 2)
