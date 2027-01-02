#!/usr/bin/env python3
"""Read-only complete mean12 originals and independent typed36-stage/wire comparison."""
import hashlib,json,os,resource,signal,stat,struct,time,zipfile
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
R=Path('/home/qq/HeptaTorch-work/source-f32-rankn-mean-native12-on4dcf-r72-v1')
O=R/'complete-native12-custody-v1'
IMAGE=dict(bytes=16482304,sha256='be5e355ac40e6ef6328b2bad329f9e7aa1ff29d399a5e78bcfeb371e8e64249c')
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only result');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole result readback')
def version(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'regular original')
 return [str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
def equality(a,b):
 pending=[('$',a,b)];bad=[]
 while pending:
  path,x,y=pending.pop()
  if type(x)is not type(y):bad.append(dict(path=path,reason='different types',actual=type(x).__name__,expected=type(y).__name__));continue
  if isinstance(x,dict):
   if x.keys()!=y.keys():bad.append(dict(path=path,reason='different complete keys',actual=sorted(x),expected=sorted(y)));continue
   pending.extend((path+'.'+k,x[k],y[k])for k in x)
  elif isinstance(x,list):
   if len(x)!=len(y):bad.append(dict(path=path,reason='different lengths',actual=len(x),expected=len(y)));continue
   pending.extend((path+'['+str(i)+']',u,v)for i,(u,v)in enumerate(zip(x,y)))
  elif isinstance(x,float):
   if struct.pack('>d',x)!=struct.pack('>d',y):bad.append(dict(path=path,reason='different binary64 fields',actual=x,expected=y))
  elif x!=y:bad.append(dict(path=path,reason='different scalar',actual=x,expected=y))
 return bad
def frames(raw,magic):
 out=[];at=0
 while at<len(raw):
  need(at+16<=len(raw),'complete frame header');m,n=struct.unpack_from('<8sQ',raw,at);need(m==magic and n<=len(raw)-at-16,'complete frame extent')
  out.append((raw[at+16:at+16+n],raw[at:at+16+n]));at+=16+n
 need(at==len(raw),'frame stream EOF');return out
def wire(path,row):
 qraw=(path/'requests.frames.bin').read_bytes();rraw=(path/'responses.frames.bin').read_bytes()
 qs=frames(qraw,b'HTOWNR01');rs=frames(rraw,b'HTOWNS01');events=[json.loads(s)for s in(path/'frames.jsonl').read_text().splitlines()]
 need(len(qs)==len(rs)==len(events),'one original event per frame')
 means=[];audits=[];commands=0
 for i,((q,qw),(r,rw),event)in enumerate(zip(qs,rs,events)):
  need(event['frame']==i+1 and event['request']=={k:pin(qw)[k]for k in('bytes','sha256')}and event['response']=={k:pin(rw)[k]for k in('bytes','sha256')},'complete original event hash binding')
  need(len(q)>=32 and q[:8]in(b'HTORCH03',b'HTINSP01',b'HTSTOR01',b'HTOPT066',b'HTOPT067'),'request header magic')
  n=struct.unpack_from('<Q',q,8)[0];need(struct.unpack_from('<Q',q,16)[0]==len(q)and 32+64*n<=len(q),'whole request command and payload extent')
  need(len(r)>=32 and struct.unpack_from('<8s3Q',r)==(b'HTORSP03',3,n,0),'whole response header')
  at=32
  for k in range(n):
   w=struct.unpack_from('<8Q',q,32+64*k);need(at+32<=len(r),'whole response record')
   op,error,value,size=struct.unpack_from('<4Q',r,at);at+=32;need(op==w[0]and error==0 and size<=len(r)-at,'matching successful actual response')
   payload=r[at:at+size];at+=size;commands+=1
   if op==53:need(value==1 and not payload,'full public53 success');audits.append(i+1)
   if op==63328:
    need(list(w)==[63328,3,row['input_handle'],0,0,0,0,0]and not payload,'mean public opcode/version/fullwords');means.append(dict(frame=i+1,handle=value))
   need(op not in(57,58),'no backward execution')
  need(at==len(r),'response payload EOF')
 need(len(means)==2 and len(audits)==3,'two means/three real public53')
 need(len(row['output_handles'])==2 and len(set(row['output_handles']))==2,'two retained outputs')
 for z,h,v,label in zip(means,row['output_handles'],row['mean_call_intervals'],('mean_omitted','mean_dim_none')):
  need(z['handle']==h and v['label']==label and v['before']<z['frame']<=v['after'],'actual mean interval')
 for a,v,label in zip(audits,row['public53'],('initial','mean_omitted','mean_dim_none')):
  need(v['label']==label and v['before']<a<=v['after']and v['actual_frame']==a,'actual public53 interval')
  for k in range(a,v['after']):
   q=qs[k][0];need(struct.unpack_from('<Q',q,8)[0]==1 and struct.unpack_from('<Q',q,32)[0]==96 and struct.unpack_from('<Q',q,48)[0]==2,'only original trailing read-only classification')
 t=json.loads((path/'transport.json').read_bytes());need(t['binary_before']==t['binary_after']==IMAGE and t['automatic_request_retry']is False,'exact image and no retry')
 return dict(frames=len(qs),commands=commands,means=means,public53=audits,requests=pin(qraw),responses=pin(rraw),events=pin((path/'frames.jsonl').read_bytes()))
need(not O.exists(),'new capture directory')
start=time.monotonic();rows=[]
for p in sorted(R.rglob('*')):
 if not p.is_file():continue
 v=version(p);b=p.read_bytes();need(version(p)==v,'stable original before capture')
 rows.append(dict(path=str(p.relative_to(R)),content=pin(b),mode=stat.S_IMODE(p.stat().st_mode),physical_version_decimal=v))
O.mkdir()
manifest=enc(dict(schema='heptatorch.mean12.complete-original-root-manifest.v1',root=str(R),all_files=rows,scope='all raw files in this independent mean12 execution root; shared source/native toolchain objects remain independently bound original inputs and are not duplicated here',native_or_reference_reexecuted=False))
put(O/'MANIFEST.json',manifest)
comparison=dict(schema='heptatorch.mean12.independent-original-stage-wire-comparison.v1',status='FAIL',checks=[],native_or_reference_executed=False)
try:
 qraw=(R/'REQUEST_MEAN12_NATIVE.v1.json').read_bytes();need(pin(qraw)['sha256']=='2605a0fed6c33fed1fff609157c2d9f0789f571506e83364299af8ebd1e70d57','exact requested identity');q=json.loads(qraw)
 refraw=(R/'basis/REFERENCE_REPORT.json').read_bytes();need(pin(refraw)['sha256']=='cdb7cf082b9c271fde912d0b37c41e10e4b089d87f2200ddcc571ce4b1d82f41','original fixed Torch12')
 ref=json.loads(refraw);actualraw=(R/'actual-native12-v1/result/REPORT.json').read_bytes();actual=json.loads(actualraw);termraw=(R/'actual-native12-v1/process/TERMINAL.json').read_bytes();term=json.loads(termraw)
 need(ref['status']=='PASS_COMPLETE_FIXED_TORCH_MEAN_COHORT'and actual['status']=='PASS_COMPLETE_NATIVE_MEAN_COHORT','both original outcomes')
 need(term['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and term['exit_code']==0 and term['stdout_EOF']is True and term['stderr_EOF']is True and term['cleanup_complete']is True and term['protocol_pass']is True,'original process terminal')
 need(actual['completed_cases']==actual['passed_cases']==12 and actual['completed_stages']==36 and len(actual['cases'])==len(ref['cases'])==12,'all original12/36')
 for a,e in zip(actual['cases'],ref['cases']):
  need(a['case']==e['case']and not equality(a['spec'],e['spec']),'whole fixed case')
  need(a['status']=='PASS_COMPLETE_NATIVE_CASE'and len(a['stages'])==len(e['stages'])==3,'all three stage records')
  for i,(u,v)in enumerate(zip(a['stages'],e['stages'])):
   dif=equality(u,v);comparison['checks'].append(dict(case=a['case'],stage=i,label=u['label'],differences=dif,actual=pin(enc(u)),reference=pin(enc(v))));need(not dif,'full typed original stage')
  one=wire(R/'actual-native12-v1/result'/('case-%02d'%a['case']),a);comparison.setdefault('wire',[]).append(dict(case=a['case'],**one))
  saved=json.loads((R/'actual-native12-v1/result'/('case-%02d.RESULT.json'%a['case'])).read_bytes());need(not equality(saved,a),'full per-case file matches report')
 comparison.update(status='PASS_ALL36_TYPED_STAGES_AND_FULL12_ORIGINAL_WIRE',native_report=pin(actualraw),native_terminal=pin(termraw),fixed_reference=pin(refraw),request=pin(qraw),cases=12,stages=36,frames=sum(x['frames']for x in comparison['wire']),actual_public53=sum(len(x['public53'])for x in comparison['wire']),actual_means=sum(len(x['means'])for x in comparison['wire']),image=IMAGE,original_limits=q['limits'])
except BaseException as e:
 comparison['failure']=dict(type=type(e).__name__,message=str(e))
comp=enc(comparison);put(O/'INDEPENDENT_COMPARISON.json',comp)
with zipfile.ZipFile(O/'complete.zip','x',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for row in rows+[dict(path='CAPTURE_MANIFEST.json',mode=0o644),dict(path='INDEPENDENT_COMPARISON.json',mode=0o644)]:
  b=manifest if row['path']=='CAPTURE_MANIFEST.json'else comp if row['path']=='INDEPENDENT_COMPARISON.json'else(R/row['path']).read_bytes()
  i=zipfile.ZipInfo(row['path'],(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|row['mode'])<<16;i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
members=[]
with zipfile.ZipFile(O/'complete.zip')as z:
 for i in z.infolist():
  b=z.read(i);want=pin(manifest)if i.filename=='CAPTURE_MANIFEST.json'else pin(comp)if i.filename=='INDEPENDENT_COMPARISON.json'else next(x['content']for x in rows if x['path']==i.filename)
  need(pin(b)==want,'whole complete ZIP member');members.append(dict(path=i.filename,content=pin(b),mode=(i.external_attr>>16)&0o777,CRC32=f'{i.CRC:08x}'))
for row in rows:
 p=R/row['path'];need(version(p)==row['physical_version_decimal']and pin(p.read_bytes())==row['content'],'all originals unchanged after complete capture')
report=dict(schema='heptatorch.mean12.complete-original-capture.v1',status='PASS_COMPLETE_CAPTURE',original_files=len(rows),ZIP_members=len(members),expanded_bytes=sum(x['content']['bytes']for x in members),ZIP=pin((O/'complete.zip').read_bytes()),members=members,independent_comparison=pin(comp),comparison_status=comparison['status'],CPU_seconds=time.process_time(),wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19),no_native_or_Torch_or_VM_reexecution=True)
put(O/'REPORT.json',enc(report));print(json.dumps({k:report[k]for k in('status','original_files','ZIP_members','expanded_bytes','ZIP','independent_comparison','comparison_status','CPU_seconds','wall_seconds')},sort_keys=True),flush=True)
