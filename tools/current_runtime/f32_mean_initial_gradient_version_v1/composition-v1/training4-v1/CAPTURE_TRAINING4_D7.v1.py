#!/usr/bin/env python3
"""Read-only complete custody of the one completed D7 training execution."""
import base64,hashlib,json,os,resource,signal,stat,time,zipfile
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175/owner/f32-mean-initial-gradient-version-v1/composition-v1/training4-v1')
S=Path('/tmp/heptatorch-owner-d7-training4-v2/execution')
OUT=Path('/tmp/heptatorch-owner-D7-training4-complete-custody-v1')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(s):return [str(x)for x in(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'regular file');b=p.read_bytes();need(version(p.lstat())==version(s),'stable read');return b,version(s)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole write');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole output readback');return pin(b)
def main():
 started,cpu=time.monotonic(),time.process_time();need(not OUT.exists(),'fresh archive identity');OUT.mkdir()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('15wall')));signal.alarm(15);need(os.getpriority(os.PRIO_PROCESS,0)>=19,'nice19')
 report=dict(schema='heptatorch.D7.training4.complete-original-custody.v1',status='FAIL',native_executed=False,Torch_executed=False,source_VM_executed=False,original_application_repeated=False)
 try:
  request_raw,_=read(B/'controls-v2/NATIVE_REQUEST.json');q=json.loads(request_raw)
  need(pin(request_raw)['sha256']=='454b26f9bb1b1da821a4a3ba2324f92d772f17db113a74fb454eb0d372fbfff3','exact application request')
  observed_raw,_=read(S/'result/REPORT.json');observed=json.loads(observed_raw);terminal_raw,_=read(S/'TERMINAL.json');terminal=json.loads(terminal_raw)
  need(pin(observed_raw)['sha256']=='dcb6204d59170d62ee3016fb9804dd95ce1ed0b74258de294058fb32df83afee'and pin(terminal_raw)['sha256']=='d54d73296e2b4ee593919e7c288da2335512c4a3703fcf13ddd3dbee0abcd72a','actual original terminal/report')
  need(observed['completed_cases']==observed['passed_cases']==4 and observed['completed_stages']==52 and observed['frames']==22106 and observed['public53_successes']==52,'complete original application population')
  need(terminal['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and terminal['exit_code']==0 and terminal['stdout_EOF']is True and terminal['stderr_EOF']is True,'original terminal')
  sources={};paths={}
  def add(name,p):
   p=p.absolute();need(name not in sources and not name.startswith('/')and'..'not in Path(name).parts,'unique safe archive role')
   if str(p)in paths:return paths[str(p)]
   sources[name]=p;paths[str(p)]=name;return name
  add('PREPARE_D7_TRAINING4.v1.py',B.parent/'PREPARE_D7_TRAINING4.v1.py')
  add('PREPARE_D7_TRAINING4.v2.py',B.parent/'PREPARE_D7_TRAINING4.v2.py')
  for p in sorted(B.iterdir()):
   if p.is_file() and p.suffix in('.py','.json'):add('preparation-controls/'+p.name,p)
  for prefix,root in(('controls-v2',B/'controls-v2'),('preparation-v1-partial',B/'controls'),('actual-training-native4-v1',S)):
   for p in sorted(root.rglob('*')):
    need(not p.is_symlink(),'no original links')
    if p.is_file():add(prefix+'/'+p.relative_to(root).as_posix(),p)
  roles=[]
  for i,row in enumerate(q['control_inputs']+[q['worker'],q['plan'],q['reference'],q['client_manifest'],q['image_binding']]):
   p=Path(row['path']);raw,_=read(p);need(pin(raw)==row['content'],'whole actual bound input')
   name=add('fixed-inputs/role-%02d-%s'%(i,p.name),p);roles.append(dict(role=i,member=name,content=row['content']))
  cm=json.loads(read(Path(q['client_manifest']['path']))[0]);need(len(cm)==16,'whole16 client')
  cp=Path(q['client'])/'heptatorch';need(set(cm)=={p.relative_to(cp).as_posix()for p in cp.rglob('*.py')},'complete client population')
  for name,w in sorted(cm.items()):
   p=cp/name;raw,_=read(p);need(pin(raw)==w,'complete client content');add('fixed-client16/heptatorch/'+name,p)
  rows=[];total=0
  for name,p in sorted(sources.items()):
   raw,v=read(p);total+=len(raw);rows.append(dict(member=name,path=str(p),physical_decimal_strings=v,**pin(raw)))
  need(total<=32*1024*1024,'explicit original-byte cap')
  members=enc(dict(schema='heptatorch.D7.training4.complete-originals-manifest.v1',rows=rows,original_count=len(rows),original_bytes=total,request_roles=roles,image_external=q['image'],image_binding=q['image_binding'],external_source_and_native_closure='Root preserves the full D7 source/native65/MACHINE capsules; this archive contains their complete bound reports, not duplicate binary/source objects.'))
  put(OUT/'MEMBERS.json',members)
  zpath=OUT/'COMPLETE_ORIGINALS.zip'
  with zipfile.ZipFile(zpath,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
   for name,raw in [('MEMBERS.json',members)]+[(r['member'],read(Path(r['path']))[0])for r in rows]:
    info=zipfile.ZipInfo(name,(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=(stat.S_IFREG|0o644)<<16;z.writestr(info,raw)
  with zipfile.ZipFile(zpath)as z:
   infos=z.infolist();need([x.filename for x in infos]==['MEMBERS.json']+[r['member']for r in rows],'exact whole ZIP population/order');need(z.testzip()is None,'all CRCs')
   need(z.read('MEMBERS.json')==members,'complete inner manifest')
   for r in rows:
    raw=z.read(r['member']);now,nv=read(Path(r['path']));need(pin(raw)=={k:r[k]for k in('bytes','sha256','git_blob_sha')}and raw==now and nv==r['physical_decimal_strings'],'every original complete ZIP/final readback')
  zipraw,_=read(zpath);need(len(zipraw)<=32*1024*1024,'whole compressed cap');parts=[]
  for offset in range(0,len(zipraw),131072):
   data=zipraw[offset:offset+131072];part=dict(schema='heptatorch.complete-binary-custody-part.v1',offset=offset,**pin(data),base64=base64.b64encode(data).decode());name='parts/part-%04d.json'%len(parts);raw=enc(part);info=put(OUT/name,raw);parts.append(dict(path=name,offset=offset,decoded_bytes=len(data),decoded_sha256=part['sha256'],**info))
  reconstructed=b''.join(base64.b64decode(json.loads((OUT/r['path']).read_bytes())['base64'],validate=True)for r in parts);need(reconstructed==zipraw,'all complete transport parts forward/reverse')
  index=dict(schema='heptatorch.D7.training4.complete-custody-index.v1',zip=pin(zipraw),members=pin(members),original_count=len(rows),original_bytes=total,ZIP_members=len(rows)+1,parts=parts,original_report=pin(observed_raw),original_terminal=pin(terminal_raw),all_originals_CRC_byte_exact=True)
  put(OUT/'INDEX.json',enc(index));used=time.process_time()-cpu;elapsed=time.monotonic()-started;need(used<=10 and elapsed<=15,'actual archive CPU/wall')
  report.update(status='PASS_COMPLETE_ORIGINAL_TRAINING4_CUSTODY',index=pin(enc(index)),ZIP=pin(zipraw),original_count=len(rows),original_bytes=total,parts=len(parts),all_originals_and_final_input_reads_equal=True,all_parts_reconstructed_equal=True,CPU_seconds=used,wall_seconds=elapsed,frames=22106,cases=4,stages=52,actual_public53=52);signal.alarm(0)
 except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started);raise
 finally:
  raw=enc(report);put(OUT/'REPORT.json',raw);put(B/'training4-custody-v1/REPORT.json',raw);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
