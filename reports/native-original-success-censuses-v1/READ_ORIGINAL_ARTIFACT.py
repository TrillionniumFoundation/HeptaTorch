#!/usr/bin/env python3
"""Read a fixed original native CI ZIP completely; execute no source or native program."""
import hashlib,json,os,resource,signal,stat,sys,time,traceback,urllib.request,zipfile
from pathlib import Path,PurePosixPath
I=json.loads(os.environ.pop('HEPTATORCH_ORIGINAL_ARTIFACT_METADATA'))
URL=os.environ.pop('HEPTATORCH_ORIGINAL_ARTIFACT_URL')
R=Path(I['root']);R.mkdir(parents=True,exist_ok=False)
began=time.monotonic();resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(300)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'complete output readback')
report={'schema':'heptatorch.original-successful-native-CI.complete-ZIP-read.v1','status':'RUNNING','origin':I,'native_executed':False,'model_executed':False,'original_process_identity_inherited':False,'members':[]}
try:
 put(R/'READER.py',Path(__file__).read_bytes())
 path=R/'original.zip';h=hashlib.sha256();n=0
 with urllib.request.urlopen(urllib.request.Request(URL,headers={'User-Agent':'HeptaTorch-fixed-original-custody'}),timeout=60)as response,path.open('xb')as f:
  while True:
   b=response.read(1048576)
   if not b:break
   n+=len(b);need(n<=I['ZIP']['bytes'],'fixed maximum original bytes');h.update(b);f.write(b)
  f.flush();os.fsync(f.fileno())
 need({'bytes':n,'sha256':h.hexdigest()}==I['ZIP'],'whole official original ZIP')
 original=path.read_bytes();need(pin(original)['sha256']==I['ZIP']['sha256'],'whole original ZIP readback')
 summaries=[];total=0;unique={};groups={}
 with zipfile.ZipFile(path)as z:
  infos=z.infolist();need(len(infos)==len({x.filename for x in infos}),'unique original ZIP inventory')
  for info in infos:
   name=info.filename;p=PurePosixPath(name.rstrip('/'))
   need(name and not p.is_absolute()and '..'not in p.parts and '\\'not in name and str(p)==name.rstrip('/'),'safe original ZIP member')
   mode=info.external_attr>>16;need(not stat.S_ISLNK(mode),'no original member symlink')
   if info.is_dir():continue
   b=z.read(info);need(len(b)==info.file_size,'whole original member/CRC EOF')
   q=pin(b);row={'path':name,**q,'CRC':info.CRC,'compressed_bytes':info.compress_size}
   put(R/'restored'/p,b);report['members'].append(row);total+=len(b);unique.setdefault(q['sha256'],len(b))
   group=p.parts[0];g=groups.setdefault(group,{'files':0,'bytes':0});g['files']+=1;g['bytes']+=len(b)
   if name.endswith('.json')and ('REPORT' in p.name or p.name in ('PROFILE.json','RESULT.json')):
    try:d=json.loads(b)
    except (UnicodeDecodeError,json.JSONDecodeError):d=None
    if isinstance(d,dict):
     selected={k:d[k]for k in('schema','status','source_counts','cpu_seconds','CPU_seconds','elapsed_seconds','runtime_qualified','native_executed','native_application_executed','source','source_profile','expected_native_sha256')if k in d and not isinstance(d[k],(list,dict))}
     if 'source_counts'in d:selected['source_counts']=d['source_counts']
     summaries.append({'path':name,**selected})
 need(pin(path.read_bytes())==pin(original),'whole original ZIP unchanged after complete read')
 report.update(status='PASS_COMPLETE_ORIGINAL_ZIP_CRC_SHA_EOF',ZIP=pin(original),member_count=len(report['members']),decoded_file_bytes=total,unique_bodies=len(unique),unique_decoded_bytes=sum(unique.values()),all_original_members_preserved=True,report_summaries=summaries,groups=groups)
except BaseException as e:
 report['status']='FAIL';report['exception']={'type':type(e).__name__,'message':str(e).replace(URL,'<download URL>'),'traceback':traceback.format_exc().replace(URL,'<download URL>')}
finally:
 report['elapsed_seconds']=time.monotonic()-began;body=enc(report);put(R/'COMPLETE_ORIGINAL_CENSUS.json',body)
 print(json.dumps({'status':report['status'],'root':str(R),'census':pin(body),'files':report.get('member_count'),'decoded_bytes':report.get('decoded_file_bytes'),'unique_bytes':report.get('unique_decoded_bytes'),'groups':report.get('groups'),'report_summaries':report.get('report_summaries'),'exception':report.get('exception')},sort_keys=True),flush=True)
if report['status']!='PASS_COMPLETE_ORIGINAL_ZIP_CRC_SHA_EOF':raise SystemExit(1)
