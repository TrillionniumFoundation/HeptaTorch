#!/usr/bin/env python3
"""Freeze one ordinary native12 request after the new complete native binding succeeds."""
import argparse,ast,hashlib,json,os
from pathlib import Path
RUNTIME=(16107085,'e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719')
PROFILE=(38681,'7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8')
PLAN=(13069,'8e8d68bce985a8d16146be6e759f7c3b799d1410b4068080b3d276baf42c89dd')
REFERENCE=(637098,'0a066036b0dc9371252716c3d19b866fe280237acf72ff809d8e69e4b7c0d945')
CLIENT=(2683,'37962526aa012d4825a3bcd8ff1391f83b5543221b0d96bdb60ca39039eb9987')
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def read(p,want=None):
 need(p.is_absolute() and not p.is_symlink(),'absolute unaliased input')
 with p.open('rb') as f:
  a=os.fstat(f.fileno());b=f.read();need(f.read()==b'','complete EOF');z=os.fstat(f.fileno())
 keys=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k) for k in keys),'unchanged input identity')
 if want is not None:need((len(b),pin(b)['sha256'])==want,'exact fixed full input '+str(p))
 return b
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in ('controls','client','client-manifest','binding','reference-root','directory','request'):ap.add_argument('--'+k,type=Path,required=True)
 a=ap.parse_args();need(all(getattr(a,k).is_absolute() for k in ('controls','client','client_manifest','binding','reference_root','directory','request')),'all paths absolute')
 need(not a.directory.exists() and not a.request.exists(),'one fresh independent execution identity')
 br=read(a.binding);binding=json.loads(br)
 need(binding['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING' and binding['source_units']==64 and binding['completed_native_processes']==65 and binding['objects_reused'] is False,'completed whole new native65 reader')
 need((binding['runtime']['content']['bytes'],binding['runtime']['content']['sha256'])==RUNTIME and (binding['profile']['content']['bytes'],binding['profile']['content']['sha256'])==PROFILE,'exact new highrank lowprecision source identity')
 need(binding['native_application_execution_inherited'] is False and binding['aggregate_cgroup_qualification'] is False,'no inherited application or cgroup qualification')
 image=Path(binding['image']['path']);read(image,(binding['image']['content']['bytes'],binding['image']['content']['sha256']))
 files=json.loads(read(a.controls/'REPORT.json'))
 need(files['status']=='PREPARED_BOUND_TO_REPORTED_NATIVE65_FULL_READER_PENDING','fixed generation report')
 known={r['path']:r for r in files['files']};control_inputs=[]
 names=['CHECK_NATIVE_ADAM_LOWP_RANKN12.v1.py','RUN_NATIVE_ADAM_LOWP_RANKN12_ONCE.v1.py','READ_COMPLETE_RANKN_NATIVE_BINDING.v1.py','PROC_EXIT_NATIVE_HELPERS.v2.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','ACTUAL_NATIVE_PINS.json','COMPLETE_CONTROL_RELATIONS.json']
 for n in names:
  p=a.controls/n;b=read(p,(known[n]['bytes'],known[n]['sha256']));need(pin(b)['git_blob_sha']==known[n]['git_blob_sha'],'exact generated Git identity')
  if n.endswith('.py'):ast.parse(b,filename=str(p))
  control_inputs.append(dict(path=str(p),content=pin(b)))
 p=a.reference_root/'PREDECLARED_ADAM_LOWP12.json';pr=read(p,PLAN);plan=json.loads(pr)
 r=a.reference_root/'actual-reference12-v2/result/REPORT.json';rr=read(r,REFERENCE);reference=json.loads(rr)
 need(plan['ranks']==[0,4,5] and len(plan['cases'])==12 and reference['status']=='PASS_ACTUAL_FIXED_TORCH_ALL12_ADAM_LOWP_LIFECYCLES_ONLY' and reference['completed_stages']==108,'complete unchanged existing lawful oracle')
 cr=read(a.client_manifest,CLIENT);manifest=json.loads(cr);need(len(manifest)==14 and {x.name for x in (a.client/'heptatorch').glob('*.py')}==set(manifest),'complete client14')
 for n,want in manifest.items():need(pin(read(a.client/'heptatorch'/n))==want,'all fourteen exact client bodies')
 for p,b in ((a.binding,br),(a.client_manifest,cr),(a.reference_root/'PREDECLARED_ADAM_LOWP12.json',pr),(r,rr),(Path(__file__).resolve(),read(Path(__file__).resolve()))):control_inputs.append(dict(path=str(p),content=pin(b)))
 worker=next(x for x in control_inputs if Path(x['path']).name=='CHECK_NATIVE_ADAM_LOWP_RANKN12.v1.py')
 args=['--client',str(a.client),'--client-manifest',str(a.client_manifest),'--image',str(image),'--binding',str(a.binding),'--binding-sha256',pin(br)['sha256'],'--plan',str(a.reference_root/'PREDECLARED_ADAM_LOWP12.json'),'--reference',str(r),'--output',str(a.directory/'result')]
 q=dict(schema='heptatorch.adam-lowprecision.native-rankn12-request.v1',kind='candidate-native',limits=LIMITS,cohort=dict(cases=12,stages=108),worker=worker,arguments=args,control_inputs=control_inputs,worker_report_path=str(a.directory/'result/REPORT.json'),expected_worker_status='PASS_ACTUAL_NATIVE_ADAM_LOWP_RANKN12_ALL108_FIXED_TORCH_STAGES',scope=dict(ordinary_valid_Tensor_API_only=True,damaged_Owner_or_malformed_wire=False,reference_reexecution=False,old_qualification_inherited=False,covered_ranks=[0,4,5],rank17_rank64_covered=False),runtime=dict(bytes=RUNTIME[0],sha256=RUNTIME[1]),image=binding['image']['content'])
 raw=(json.dumps(q,indent=2,sort_keys=True)+'\n').encode()
 with a.request.open('xb') as f:need(f.write(raw)==len(raw),'complete create-only request')
 need(read(a.request)==raw,'complete request readback')
 print(json.dumps(dict(status='PREPARED_NEW_REQUEST_NOT_EXECUTED',request=pin(raw),path=str(a.request),directory=str(a.directory)),sort_keys=True))
if __name__=='__main__':main()
