#!/usr/bin/env python3
"""Complete lossless custody of the completed D5 MultiStepLR native application."""
import base64,hashlib,json,os,resource,signal,stat,time,zipfile
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175/root-integrated-runtime-v5')
OUT=Path('/tmp/heptatorch-D5-multistep24-complete-custody-v1')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def version(s):return[str(x)for x in(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)]
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'regular original file');b=p.read_bytes();need(version(p.lstat())==version(s),'whole stable read');return b,version(s)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole new file');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole new output readback');return pin(b)
def main():
 start,cpu=time.monotonic(),time.process_time();need(not OUT.exists(),'new custody identity');OUT.mkdir()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('original 15 second custody wall bound')));signal.alarm(15);need(os.getpriority(os.PRIO_PROCESS,0)>=19,'nice19')
 report=dict(schema='heptatorch.D5.multistep24.complete-original-custody.v1',status='FAIL',native_executed=False,Torch_executed=False,source_VM_executed=False,original_application_repeated=False)
 try:
  rqraw,_=read(B/'multistep-controls-v2/REQUEST.v1.json');need(pin(rqraw)['sha256']=='2ee0e56e9c1532dfe1c5e52b384e450fa706dafdc47492180c4b9d95032cd384','fixed completed application request');q=json.loads(rqraw);args=dict(zip(q['arguments'][::2],q['arguments'][1::2]))
  rr,_=read(B/'actual-multistep-native24-v1/result/REPORT.json');tr,_=read(B/'actual-multistep-native24-v1/process/TERMINAL.json');r=json.loads(rr);t=json.loads(tr)
  need(pin(rr)['sha256']=='63dc2465d4606fc5c70cb9ed9cccabcff99e4e8cffdf98b075c7754bee8bdd05'and pin(tr)['sha256']=='dfdc8a710374846fa3881ce3ef39049bf6e54e95bb267781fdb3908a5f5bf96e','whole original report/terminal')
  need(r['status']=='PASS_ACTUAL_NATIVE_MULTISTEP24_ALL204_FIXED_TORCH_STAGES'and r['completed_cases']==r['passed_cases']==24 and r['completed_stages']==r['public53_successes']==204 and r['frames']==5967 and r['scheduler_commands']==347 and r['SGD_updates']==87,'complete actual original population')
  need(t['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and t['exit_code']==0 and t['stdout_EOF']is True and t['stderr_EOF']is True and t['cleanup_complete']is True and t['protocol_pass']is True,'whole actual successful terminal')
  sources={};path_names={}
  def add(name,p):
   p=p.absolute();need(name not in sources and not name.startswith('/')and'..'not in Path(name).parts,'unique safe archive name')
   if str(p)in path_names:return path_names[str(p)]
   sources[name]=p;path_names[str(p)]=name;return name
  for name in ('PREPARE_MULTISTEP24_D5.py','PREPARE_MULTISTEP24_D5.v2.py','MULTISTEP_PREPARER_V1_V2_RELATION.json'):add(name,B/name)
  for folder in ('multistep-controls-v1','multistep-controls-v2','multistep-client16-v1','multistep-client16-v2','multistep-prepare-process-v1','multistep-prepare-process-v2','fixed-multistep-reference-v2','actual-multistep-native24-v1'):
   for p in sorted((B/folder).rglob('*')):
    need(not p.is_symlink(),'no original symbolic links')
    if p.is_file():add(p.relative_to(B).as_posix(),p)
  roles=[]
  for i,row in enumerate(q['control_inputs']+[q['worker']]):
   p=Path(row['path']);raw,_=read(p);need(pin(raw)==row['content'],'every complete original request control');name=add('fixed-inputs/role-%02d-%s'%(i,p.name),p);roles.append(dict(role=i,member=name,content=row['content']))
  cmraw,_=read(Path(args['--client-manifest']));cm=json.loads(cmraw);cp=Path(args['--client'])/'heptatorch';need(len(cm)==16 and set(cm)=={p.relative_to(cp).as_posix()for p in cp.rglob('*.py')},'whole current16 client population')
  for name,w in cm.items():need(pin(read(cp/name)[0])==w,'whole current client body')
  rows=[];total=0
  for name,p in sorted(sources.items()):
   raw,v=read(p);total+=len(raw);rows.append(dict(member=name,path=str(p),physical_decimal_strings=v,**pin(raw)))
  need(total<=32*1024*1024,'explicit complete-original byte cap')
  members=enc(dict(schema='heptatorch.D5.multistep24.complete-originals-manifest.v1',rows=rows,original_count=len(rows),original_bytes=total,request_roles=roles,image_external=dict(path=args['--image'],content=dict(bytes=16359424,sha256='f7c09dba7f30bfdb654ab9da2accd2fe8513bb1861d6a03f0e34d50337cf25e4',git_blob_sha='5bb6cc705bd042d0e4213b0a124aaf6e4092a3e9')),external_source_and_native_closure='Root preserves full D5 source/native65/MACHINE artifacts; complete binding reports included here without repeated binary/source objects. All historical physical identities remain raw originals.'))
  put(OUT/'MEMBERS.json',members);zp=OUT/'COMPLETE_ORIGINALS.zip'
  with zipfile.ZipFile(zp,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
   for name,raw in [('MEMBERS.json',members)]+[(x['member'],read(Path(x['path']))[0])for x in rows]:
    zi=zipfile.ZipInfo(name,(2020,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|0o644)<<16;z.writestr(zi,raw)
  with zipfile.ZipFile(zp)as z:
   need(z.namelist()==['MEMBERS.json']+[x['member']for x in rows]and z.testzip()is None,'exact archive population/order/all CRCs');need(z.read('MEMBERS.json')==members,'whole archive census')
   for x in rows:
    raw=z.read(x['member']);current,v=read(Path(x['path']));need(pin(raw)=={k:x[k]for k in('bytes','sha256','git_blob_sha')}and raw==current and v==x['physical_decimal_strings'],'complete archive member/original final byte and identity')
  raw,_=read(zp);need(len(raw)<=32*1024*1024,'compressed cap');parts=[]
  for offset in range(0,len(raw),131072):
   d=raw[offset:offset+131072];part=dict(schema='heptatorch.complete-binary-custody-part.v1',offset=offset,**pin(d),base64=base64.b64encode(d).decode());name='parts/part-%04d.json'%len(parts);pp=put(OUT/name,enc(part));parts.append(dict(path=name,offset=offset,decoded_bytes=len(d),decoded_sha256=part['sha256'],**pp))
  rebuilt=b''.join(base64.b64decode(json.loads((OUT/x['path']).read_bytes())['base64'],validate=True)for x in parts);need(rebuilt==raw,'complete transport forward/reverse')
  index=dict(schema='heptatorch.D5.multistep24.complete-custody-index.v1',zip=pin(raw),members=pin(members),original_count=len(rows),original_bytes=total,ZIP_members=len(rows)+1,parts=parts,original_report=pin(rr),original_terminal=pin(tr),all_originals_CRC_byte_exact=True);put(OUT/'INDEX.json',enc(index))
  used=time.process_time()-cpu;elapsed=time.monotonic()-start;need(used<=10 and elapsed<=15,'original custody resource bounds')
  report.update(status='PASS_COMPLETE_ORIGINAL_MULTISTEP24_CUSTODY',index=pin(enc(index)),ZIP=pin(raw),original_count=len(rows),original_bytes=total,parts=len(parts),all_archived_originals_and_final_input_reads_equal=True,all_parts_reconstructed_equal=True,CPU_seconds=used,wall_seconds=elapsed,frames=5967,cases=24,stages=204,actual_public53=204,scheduler_commands=347,SGD_updates=87);signal.alarm(0)
 except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);raise
 finally:
  out=enc(report);put(OUT/'REPORT.json',out);put(B/'multistep-custody-v1/REPORT.json',out);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
