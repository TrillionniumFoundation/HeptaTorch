"""Read every selected original report byte and retain the exact completed scope."""
import hashlib,json,stat,datetime
from pathlib import Path
OUT=Path('/data/heptatorch-26f138-original35-common2662-matrix-observation-r3-v3-observer2')
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
specs={}
a='/data/heptatorch-26f138-f64-arithmetic-alias4-unified2662-v1/preflight/'
for name,family in [('public2541','public_f64_arithmetic'),('same5088','same_f64_arithmetic')]:
 for stage,suffix in [('suite','report.json'),('native','native/report.json'),('pure','pure/report.json')]:specs[name+'/'+stage]=a+family+'/execution-v1/'+suffix
for stage,suffix in [('suite','report.json'),('native','native/report.json'),('strict','strict/report.json')]:
 specs['original76/'+stage]='/data/heptatorch-26f138-unified-sqrt-l9-2662-original76-qualification-v1/'+suffix
for stage,suffix in [('suite','suite-report.json'),('native','execution-v1/qualification/native/report.json'),('qualify','execution-v1/qualification/report.json'),('pure','pure-v1/report.json')]:
 specs['public192/'+stage]='/data/heptatorch-26f138-public-f64-logical192-unified2662-v3/'+suffix
for stage,suffix in [('suite','execution-v1/suite-report.json'),('native','execution-v1/native/report.json'),('pure','pure-v1/report.json')]:
 specs['f64_48/'+stage]='/data/heptatorch-26f138-f6448-unified2662-v5/'+suffix
for variant in ['u64max-successor','original-opcodes']:
 for stage,suffix in [('suite','report.json'),('native','native/report.json'),('pure','pure/report.json')]:
  specs['signbit97/'+variant+'/'+stage]='/data/heptatorch-26f138-signbit97-unified2662-v1/preflight/'+variant+'/execution-v1/'+suffix
specs.update({
 'half264/pure':'/data/heptatorch-26f138-unified-sqrt-l9-2662-half276-qualification-v1/half_logical264-pure/report.json',
 'half1196/pure':'/data/heptatorch-26f138-unified-sqrt-l9-2662-half2514-qualification-v1/pure/half_div/report.json',
 'bool27/pure':'/data/heptatorch-26f138-unified-sqrt-l9-2662-historical51-qualification-v1/bool27-pure/report.json',
 'resource7/source-v3-failed':'/data/heptatorch-26f138-original9-unified2662-v2/complete-original-libraries-preflight-v3/report.json',
 'resource7/source-v4-pass':'/data/heptatorch-26f138-original9-unified2662-v2/resource7-source-paths-preflight-v4/report.json'
})
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def scalars(j):return {k:v for k,v in j.items() if not isinstance(v,(dict,list))}
def summarize(j):
 small={};large={}
 for key,value in j.items():
  if not isinstance(value,(dict,list)):continue
  raw=enc(value)
  if len(raw)<=28000:small[key]=value
  else:
   shape=dict(type=type(value).__name__,items=len(value),canonical_json=pin(raw))
   if isinstance(value,dict):
    shape['scalars']=scalars(value)
    shape['nested_counts']={k:len(v) for k,v in value.items() if isinstance(v,(dict,list))}
    if len(value)<=100:shape['keys']=list(value)
   large[key]=shape
 return dict(summary=scalars(j),small_objects=small,large_objects=large)
def whole(path):
 p=Path(path);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,str(p)
 raw=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink'))
 assert len(raw)==a.st_size
 return raw,dict(path=str(p),**pin(raw),mode=stat.S_IMODE(a.st_mode))
def main():
 OUT.mkdir();rows={}
 for name,path in specs.items():
  raw,identity=whole(path);j=json.loads(raw)
  image_binding=None
  if name=='bool27/pure':
   base='/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/paired-v1/native-first/'
   pins={'runtime.hepta':SOURCE,'heptatorch':IMAGE,'build.json':'c86c1ce1324a3ba4d39aade55c161b157aa3df47392c52a8fe7df6245fdfb93b'}
   image_binding={base+n:j['inputs'][base+n] for n in pins}
   assert all(image_binding[base+n]['sha256']==sha for n,sha in pins.items()) and j['whole_build_before_and_after_equal']
  elif not name.startswith('resource7/'):
   assert j['source_sha256']==SOURCE and j['native_sha256']==IMAGE
  row=dict(**identity,keys=list(j),**summarize(j),whole_original_file_read=True,explicit_current_image_input_binding=image_binding)
  rows[name]=row
  print(json.dumps(dict(event='COMPLETE_REPORT_READ',name=name,bytes=len(raw),sha256=identity['sha256'],status=j.get('status'))),flush=True)
 # Reopen every full report, including the pending-parent pure reports, to bind a stable observation.
 for name,path in specs.items():
  raw,identity=whole(path);assert identity=={k:rows[name][k] for k in ('path','bytes','sha256','mode')}
 result=dict(schema='heptatorch.common2662.original35.matrix-complete-report-observation.r3.v3',
  status='PASS_ALL_SELECTED_REPORT_BYTES_READ_AND_RECHECKED_ONLY',source_sha256=SOURCE,native_sha256=IMAGE,
  observed_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reports=rows,
  complete_report_files=len(rows),complete_original_report_bytes=sum(r['bytes'] for r in rows.values()),
  numerical_qualification_executed_by_this_observer=False,old_failures_modified=False,
  pending_outer_controllers_not_promoted=True,full_project_status='HOLD')
 raw=enc(result);(OUT/'observations.json').write_bytes(raw)
 print(json.dumps(dict(status=result['status'],files=len(rows),bytes=result['complete_original_report_bytes'],observation=pin(raw))),flush=True)
if __name__=='__main__':main()

