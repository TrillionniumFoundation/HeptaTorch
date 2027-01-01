#!/usr/bin/env python3
"""Read-only minimal original17/producer custody; raw remaining process bodies stay at their fixed paths."""
from pathlib import Path
import base64,gzip,hashlib,json,os,resource,signal,stat,time,zlib
D=Path('/workspace/library-files/heptatorch-execution-cp175/source/frame-disp8-compiler-v1')
N=D/'native-bootstrap-v1';O=D/'native17-core-transport-v1'
F=('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
WATCH={}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,w=None):
 assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open('rb')as f:
  s=os.fstat(f.fileno());a={k:getattr(s,k)for k in F};assert stat.S_ISREG(s.st_mode);b=f.read();z={k:getattr(os.fstat(f.fileno()),k)for k in F}
 assert a==z=={k:getattr(p.lstat(),k)for k in F} and len(b)==s.st_size
 if w:
  for k in('bytes','sha256','git_blob_sha'):
   if k in w:assert pin(b)[k]==w[k],(str(p),k)
  if 'nine_fields'in w:assert a==w['nine_fields']
 row={'path':str(p),**pin(b),'nine_fields':a};WATCH[str(p)]=row;return b,row
def put(name,b):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b;return {'name':name,**pin(b)}
def main():
 assert resource.getrlimit(resource.RLIMIT_CPU)==(60,60) and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912) and os.getpriority(os.PRIO_PROCESS,0)==19
 signal.alarm(90);start=time.monotonic();cpu=time.process_time();O.mkdir(parents=True,exist_ok=False)
 rb,rp=read(N/'REPORT.json',{'bytes':48076,'sha256':'601f969aa872220ebf8a83a9f816b57976e6712530af0d0b6d8728cce8a10d08'});r=json.loads(rb)
 assert r['status']=='PASS_NATIVE_MOV32_DISP8_BOOTSTRAP_COMPONENT' and r['actual_native_processes']==r['native_process_budget']==17 and r['all_fixed_inputs_physically_unchanged']is True and r['self_hosted_generation1_equals_generation2']is True
 assert r['all_actual_CPU_seconds_including_parent']<=600 and r['elapsed_seconds']<=600 and r['RLIMIT_AS_bytes']==4294967296
 payloads=[put('original/REPORT.json',rb)];all_processes=[];remaining=[]
 for i,t in enumerate(r['processes']):
  folder=Path(t['directory']);assert folder.parent==N/'processes' and folder.name.startswith(str(i+1).zfill(2)+'-')
  tr,tp=read(folder/'TERMINAL.json',t.get('terminal'));terminal=json.loads(tr);assert terminal==t
  assert t['status']=='PASS' and t['exit_code']==0 and t['wait_returned']is True and t['stdout_EOF']is True and t['stderr_EOF']is True and t['process_group_observed_absent']is True and t['actual_resource_pass']is True and t['total_CPU_seconds']<=60 and t['elapsed_seconds']<=60 and t['resource_or_capture_failure']is None
  qr,qp=read(folder/'REQUEST.json',t['request']);q=json.loads(qr);sr,sp=read(folder/'START.json');s=json.loads(sr)
  assert q['CPU_seconds']==q['wall_seconds']==60 and q['RLIMIT_AS_bytes']==4294967296 and q['outer_total_seconds']==600 and q['RLIMIT_FSIZE_bytes']==16777216 and q['nice']==19
  assert q['argv']==[str(folder/'actual-exe.bin')] and s['pid']==t['pid']==s['owned_process_group'] and s['executable']==q['actual_executable'] and s['stdin']==q['stdin']
  for role,path,w in [('actual_executable',folder/'actual-exe.bin',q['actual_executable']),('stdin',folder/'stdin.bin',q['stdin']),('stdout',folder/'stdout.bin',t['streams']['stdout']),('stderr',folder/'stderr.bin',t['streams']['stderr'])]:
   body,row=read(path,w);remaining.append({'process':i+1,'role':role,'original':row,'body_in_this_minimal_payload':False})
   if role=='stderr':assert not body
  read(Path(q['tool_original']['path']),q['tool_original'])
  for name,b in [('REQUEST.json',qr),('START.json',sr),('TERMINAL.json',tr)]:payloads.append(put('original/processes/'+folder.name+'/'+name,b))
  all_processes.append({'ordinal':i+1,'request':qp,'start':sp,'terminal':tp,'exact_terminal_equals_original_report':True})
 for name,row in r['inputs_before_after'].items():read(Path(row['path']),row)
 generations=r['generations'];assert len(generations)==4
 b1,p1=read(Path(generations[-2]['image']['path']),generations[-2]['image'])
 b2,p2=read(Path(generations[-1]['image']['path']),generations[-1]['image'])
 assert b1==b2 and pin(b2)=={k:r['new_compiler'][k]for k in('bytes','sha256','git_blob_sha')}
 assert len(b2)==704512 and pin(b2)['sha256']=='4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337'
 compressed=gzip.compress(b2,mtime=0);transport={'schema':'heptatorch.disp8.complete-producer.gzip.v1','encoding':'single-gzip-base64','compressed':pin(compressed),'decoded':pin(b2),'base64':base64.b64encode(compressed).decode(),'original_generation1':p1,'original_generation2':p2,'whole_generations_equal':True,'native_executed_by_custody':False}
 tb=enc(transport);payloads.append(put('PRODUCER_TRANSPORT.json',tb))
 parsed=json.loads(tb);z=base64.b64decode(parsed['base64'],validate=True);assert base64.b64encode(z).decode()==parsed['base64'] and pin(z)==parsed['compressed']
 dec=zlib.decompressobj(31);decoded=dec.decompress(z,704513);assert dec.eof and not dec.unused_data and not dec.unconsumed_tail and decoded==b2 and pin(decoded)==parsed['decoded']
 for path,row in list(WATCH.items()):assert read(Path(path),row)[1]==row
 report={'schema':'heptatorch.disp8.native17-minimal-custody.v1','status':'PASS_ORIGINAL17_TERMINALS_AND_COMPLETE_NEW_PRODUCER','original_report':rp,'original17':all_processes,'all_inputs':WATCH,'payloads':payloads,'complete_producer':pin(b2),'compressed_producer':pin(compressed),'all17_original_requests_starts_terminals_retained':True,'all17_full_binary_inputs_and_streams_read':True,'original_binary_process_bodies_not_yet_in_this_minimal_custody':remaining,'full_bootstrap_archive_pending':True,'native_or_model_reexecuted':False,'runtime_qualified':False,'compiler_whole_runtime_qualified':False,'limits':{'CPU':60,'wall':90,'AS':536870912,'nice':19},'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start}
 assert report['CPU_seconds']<=60 and report['wall_seconds']<=90
 p=put('REPORT.json',enc(report));signal.alarm(0);print(json.dumps({'status':report['status'],'report':p,'producer':pin(b2),'payloads':len(payloads)},sort_keys=True))
if __name__=='__main__':main()
