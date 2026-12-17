"""Read every selected original report byte and retain the exact completed scope."""
import hashlib,json,stat,datetime
from pathlib import Path
OUT=Path('/data/heptatorch-26f138-original35-common2662-matrix-observation-r3-v3-hist51-sum17-addendum')
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
specs={}
h='/data/heptatorch-26f138-unified-sqrt-l9-2662-historical51-qualification-v1/'
for name,path in [('historical51/suite','report.json'),('bool27/wrapper','bool27/report.json'),('bool27/original','bool27/original/report.json'),('integral24/wrapper','integral24/report.json'),('integral24/original','integral24/original/report.json'),('integral24/pure','integral24-pure/report.json')]:specs[name]=h+path
h='/data/heptatorch-26f138-unified-sqrt-l9-2662-sum17-qualification-v1/'
for stage,path in [('suite','report.json'),('native','native/report.json'),('pure','pure/report.json'),('original','native/fusion/original/report.json')]:specs['sum17/'+stage]=h+path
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
    if len(value)<=100:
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
  # The original failure reports retain their actual schema. Their current image
  # is joined by the complete wrapper/supervisor in build_matrix.py, not inferred.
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
 import base64,lzma
 print('COMPLETE_OBSERVATION_XZ_BASE64 '+base64.b64encode(lzma.compress(raw)).decode(),flush=True)
if __name__=='__main__':main()

