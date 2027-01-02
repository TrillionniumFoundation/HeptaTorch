#!/usr/bin/env python3
"""Derive a later-image request by explicit identities only; no native execution."""
import argparse,ast,hashlib,json,os,resource,signal,time
from pathlib import Path
BASE=Path('/home/qq/HeptaTorch-work/precision-nonleaf-f64-seed-r70-v1/native-view12-baseline-v1')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive output');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole output readback')
def bound(row):
 p=Path(row['path']);need(p.is_file()and not p.is_symlink(),'regular explicit input');b=p.read_bytes();need(pin(b)==row['content'],'exact declared whole input');return b
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--identities',type=Path,required=True);ap.add_argument('--identities-sha256',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));start=time.process_time();wall=time.monotonic()
 raw=a.identities.read_bytes();need(pin(raw)['sha256']==a.identities_sha256,'frozen complete later identities');i=json.loads(raw)
 need(set(i)=={'schema','runtime','profile','source_counts','imported_calls','image_binding','machine','image_binding_schema','image','client','client_manifest','checked_inputs_count'},'complete explicit identity fields')
 need(i['schema']=='heptatorch.nonleaf-seed.final-candidate-explicit-identities.v1','scoped later identity declaration')
 qr=(BASE/'REQUEST.json').read_bytes();need(pin(qr)['sha256']=='2703f5f395da9de3c379ef413e2f533a8b2b51ddbf06ba45cc0f90f500fcf0a6','frozen baseline request')
 q=json.loads(qr);old=bound(q['worker']).decode();need(pin(old.encode())['sha256']=='6ec37bb036bb5cb1dcb1c05ed075b0b50144f4d7a3aceee695fd506d6152d43e','frozen common numerical and audit worker')
 br=json.loads(bound(i['image_binding']));machine=json.loads(bound(i['machine']))
 need(br['schema']==i['image_binding_schema']and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING','actual new complete binding')
 need(br['runtime']['content']==i['runtime']and br['profile']['content']==i['profile']and br['source_counts']==i['source_counts'],'complete declared new source identities')
 need(br['image']['content']['bytes']==i['image']['bytes']and br['image']['content']['sha256']==i['image']['sha256'],'exact new image')
 need(br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'fresh complete native65 qualification only')
 need(len(br['checked_inputs'])==i['checked_inputs_count']and len({x['path']for x in br['checked_inputs']})==i['checked_inputs_count'],'complete new input population')
 need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['all64_machine_frames_decoded']is True and machine['native']['sha256']==i['image']['sha256']and machine['imported_call_occurrences']==i['imported_calls'],'matching actual whole64 MACHINE')
 client_raw=bound(i['client_manifest']);need(client_raw==bound(q['client_manifest']),'same complete fixed client16 bytes')
 need(i['client']==q['client'],'same actual immutable client directory for these two cohorts')
 current=old;edits=[]
 changes={
 'SOURCE=':'SOURCE='+repr((i['runtime']['bytes'],i['runtime']['sha256'])),
 'PROFILE=':'PROFILE='+repr((i['profile']['bytes'],i['profile']['sha256'])),
 'COUNTS=':'COUNTS='+repr(i['source_counts']),
 'IMPORTED_CALLS=':'IMPORTED_CALLS='+str(i['imported_calls'])}
 for prefix,new in changes.items():
  lines=[x for x in current.splitlines()if x.startswith(prefix)];need(len(lines)==1,'one exact identity assignment')
  before=lines[0];current=current.replace(before+'\n',new+'\n');edits.append(dict(before=before+'\n',after=new+'\n'))
 reverse=current
 for e in reversed(edits):need(reverse.count(e['after'])==1,'one inverse identity hunk');reverse=reverse.replace(e['after'],e['before'])
 need(reverse==old,'whole worker inverse, all numerical and audit code identical');ast.parse(current)
 output=a.output;output.mkdir(parents=True,exist_ok=False);prepared=output/'prepared'
 worker=prepared/'CHECK_NATIVE_NONLEAF_SEED12.final.v1.py';put(worker,current.encode())
 new=json.loads(qr);new['worker']=dict(path=str(worker),content=pin(current.encode()));new['image_binding']=i['image_binding'];new['machine']=i['machine'];new['image_binding_schema']=i['image_binding_schema'];new['expected_image']=i['image'];new['checked_inputs_count']=i['checked_inputs_count']
 new['output']=str(output/'result');new['persistent_report']=str(output/'REPORT.json');new['worker_report_path']=str(output/'result/REPORT.json')
 for key in ('image_binding','machine'):
  index=new['control_inputs'].index(q[key]);new['control_inputs'][index]=new[key]
 nr=enc(new);put(output/'REQUEST.json',nr)
 put(output/'COMPLETE_WORKER_IDENTITY_RELATION.json',enc(dict(before_raw=old,after_raw=current,edits=edits,whole_inverse_equal=True)))
 put(output/'COMPLETE_REQUEST_IDENTITY_RELATION.json',enc(dict(before_raw=qr.decode(),after_raw=nr.decode(),only_changed_fields=[k for k in q if q[k]!=new[k]],plan_reference_run_case_audit_limits_unchanged=True)))
 elapsed=time.monotonic()-wall;cpu=time.process_time()-start;need(cpu<=10 and elapsed<=15,'original preparation bounds')
 report=dict(status='PASS_NEW_IDENTITY_ONLY_REQUEST_PREPARATION',worker=pin(current.encode()),request=pin(nr),identities=pin(raw),CPU_seconds=cpu,wall_seconds=elapsed,native_executed=False,Torch_executed=False,source_VM_executed=False,original_baseline_replayed=False,native_runtime_full_checked_inputs_deferred_to_unchanged_worker=True)
 put(output/'PREPARATION_REPORT.json',enc(report));print(json.dumps(report),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())
