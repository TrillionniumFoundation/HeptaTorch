from pathlib import Path
import collections,hashlib,json,os,struct
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch")
B=R/'build/leaf-view-legacy2130-memory14-v2-seed-joint'
O=R/'build/public-memory-format-error-status-audit-r45-v1'
O.mkdir(mode=0o700)
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def phys(p):
 s=p.stat();return {k:str(getattr(s,k)) for k in ('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')}
inputs={}
def read(p):
 s=phys(p);b=p.read_bytes();need(s==phys(p),'stable read');inputs[str(p)]={**pin(b),'physical':s};return b
def put(n,x):
 b=x if isinstance(x,bytes)else(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
 with (O/n).open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 return pin(b)
def frames(raw,magic):
 out=[];off=0
 while off<len(raw):
  need(off+16<=len(raw),'envelope');m,n=struct.unpack_from('<8sQ',raw,off);need(m==magic and off+16+n<=len(raw),'extent')
  out.append(raw[off:off+16+n]);off+=16+n
 need(off==len(raw),'complete streams');return out
cases=[json.loads(x)for x in read(B/'runs/fill34/case-results.jsonl').splitlines()]
differences=json.loads(read(B/'runs/fill34-comparison/differences.json'))
rows=[];status=collections.Counter();messages=collections.Counter()
for trace in sorted((B/'runs/fill34/traces').iterdir()):
 tr=json.loads(read(trace/'transport.json'))
 need(tr['clean_eof'] and tr['exit_code']==0 and not tr['cleanup_errors'] and tr['attempted_frames']==tr['completed_frames'],'clean transport')
 req=frames(read(trace/'requests.frames.bin'),b'HTOWNR01');rsp=frames(read(trace/'responses.frames.bin'),b'HTOWNS01')
 events=[json.loads(x)for x in read(trace/'frames.jsonl').splitlines()]
 need(len(req)==len(rsp)==len(events)==tr['completed_frames'],'complete frame count')
 errors=[]
 for i,(a,b,e)in enumerate(zip(req,rsp,events),1):
  need(e['frame']==i and e['request']==pin(a)and e['response']==pin(b),'exact all event bindings')
  magic,count,extent,flags=struct.unpack_from('<8s3Q',a,16)
  need(extent==len(a)-16,'request extent')
  words=[struct.unpack_from('<8Q',a,48+64*j)for j in range(count)]
  rm,ver,rc,st=struct.unpack_from('<8s3Q',b,16)
  need(rm==b'HTORSP03'and ver==3 and e['status']==st,'response status')
  if st:
   need(rc==0 and len(b)==48,'atomic refusal')
   errors.append({'frame':i,'commands':[list(x)for x in words],'status':st,'request':pin(a),'response':pin(b)})
   status.update((str((x[0],st))for x in words))
 rows.append({'case':trace.name,'frames':len(req),'errors':errors})
def walk(v,path=()):
 if isinstance(v,dict):
  if v.get('type')=='NativeError':messages.update([json.dumps(v,sort_keys=True)])
  for k,x in v.items():walk(x,path+(k,))
 elif isinstance(v,list):
  for i,x in enumerate(v):walk(x,path+(i,))
walk(cases)
for p,e in inputs.items():need(phys(Path(p))==e['physical']and pin(Path(p).read_bytes())=={k:e[k]for k in('bytes','sha256')},'unchanged input')
backward=[{'case':x['case'],'error':y}for x in rows for y in x['errors']if any(z[0]==57 for z in y['commands'])]
need(len(backward)==30 and all(x['error']['status']==6 for x in backward),'exact original thirty backward refusals')
ip=put('inputs.json',inputs)
report={'status':'PASS_READONLY_ORIGINAL_FILL34_STATUS_AUDIT','cases':len(rows),'original_failed_comparison_cases':30,'backward_refusals':backward,'all_backward_refusals_status6':True,'all_original_raw_events_verified':True,'all_inputs_unchanged':True,'status_histogram':dict(status),'public_error_objects':dict(messages),'rows':rows,'inputs':ip,'comparison_differences':differences}
rp=put('report.json',report)
print(json.dumps({'status':report['status'],'report':rp,'status_histogram':dict(status),'error_objects':dict(messages),'backward_refusals':len(backward)},sort_keys=True),flush=True)
