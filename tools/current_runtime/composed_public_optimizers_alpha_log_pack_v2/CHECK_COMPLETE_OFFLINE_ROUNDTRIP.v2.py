#!/usr/bin/env python3
"""Whole-file and reverse-byte-range join, independent of compression output."""
import argparse,ast,base64,hashlib,json,math,os,resource,signal,stat,time,zlib
from pathlib import Path
D=Path('/workspace/library-files/heptatorch-execution-cp175/precision/composed-full65-lossless-log-v2')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(s):return [str(getattr(s,x))for x in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
def whole(p,limit):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and 0<=s.st_size<=limit,'ordinary bounded join input')
 fd=os.open(p,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb')as f:
  need(physical(os.fstat(f.fileno()))==physical(s),'same opened input');b=f.read(s.st_size+1)
  need(len(b)==s.st_size and f.read(1)==b''and physical(os.fstat(f.fileno()))==physical(s),'exact input EOF')
 need(physical(p.lstat())==physical(s),'stable named input');return b,physical(s)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'exclusive full join output');f.flush();os.fsync(f.fileno())
 need(whole(p,len(b))[0]==b,'complete output reread')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 start=time.monotonic();c0=resource.getrusage(resource.RUSAGE_SELF)
 need(resource.getrlimit(resource.RLIMIT_CPU)==(30,30)and resource.getrlimit(resource.RLIMIT_AS)==(268435456,268435456)and os.getpriority(os.PRIO_PROCESS,0)==19,'original bounded offline30/45/256MiB')
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('join45wall')));signal.alarm(45)
 fraw,fp=whole(D/'EXACT_OFFLINE_INPUTS.v2.json',32015);need(pin(fraw)['git_blob_sha']=='cfd9c314fa38a7875755321d0d89693aa86e211e','exact new prepared inputs');f=json.loads(fraw)
 records=[]
 def read(p,limit):
  b,pid=whole(p,limit);records.append((p,b,pid));return b
 original=read(Path(f['roles']['original_stdout']['path']),3138396)
 inner=read(D/'readback-v1/INNER_STDOUT.bin',3138396);need(original==inner,'entire original stdout preserved')
 packed=read(D/'packed-v2/PACKED_LOG.txt',1176715)
 indexraw=read(D/'readback-v1/COMPLETE_REVERSE_INDEX.json',262144);index=json.loads(indexraw)
 need(index['pack']['inner_stdout']==pin(inner)and index['pack']['input_log']==pin(packed),'complete reverse-index roots')
 compressed=[]
 for row in index['pack']['pack_chunks']:
  body=base64.b64decode(packed[row['base64_begin']:row['base64_end']],validate=True)
  need(pin(body)=={k:row[k]for k in('bytes','sha256','git_blob_sha')},'reverse exact packed chunk')
  need(row['compressed_begin']==sum(map(len,compressed))and row['compressed_end']==row['compressed_begin']+len(body),'reverse complete compressed byte interval')
  compressed.append(body)
 comp=b''.join(compressed);need(pin(comp)==index['pack']['compressed'],'reverse exact full compressed bytes')
 dec=zlib.decompressobj();result=dec.decompress(comp,len(inner)+1)
 need(result==inner and dec.eof and not dec.unused_data and not dec.unconsumed_tail,'whole independent zlib reverse exact EOF')
 expected={x['role']:x for x in f['originals']};actual={x['path']:x for x in index['original_transport']['files']}
 need(set(expected)==set(actual)and len(actual)==67,'all67 independent expected roles')
 outputs=[];chunks=0
 for name,row in expected.items():
  before=read(Path(row['path']),row['bytes']);after=read(D/'readback-v1/originals'/name,row['bytes']);need(before==after,'whole unchanged original '+name)
  need(pin(after)=={k:row[k]for k in('bytes','sha256','git_blob_sha')},'external fixed original bytes')
  mapping=actual[name];offset=0;rebuilt=[]
  for part in mapping['chunks']:
   b=base64.b64decode(inner[part['base64_begin']:part['base64_end']],validate=True)
   need(pin(b)=={k:part[k]for k in('bytes','sha256','git_blob_sha')},'reverse whole original chunk')
   need(part['file_begin']==offset and part['file_end']==offset+len(b)and b==before[offset:offset+len(b)],'exact original chunk placement');offset+=len(b);rebuilt.append(b);chunks+=1
  need(b''.join(rebuilt)==before and offset==len(before),'full independent file reconstruction, including empty files')
  outputs.append({'path':name,**pin(before),'original_source':str(Path(row['path'])),'new_restored_file':str(D/'readback-v1/originals'/name),'reverse_chunks':len(mapping['chunks']),'byte_equal':True})
 job=read(Path(f['roles']['original_job_log']['path']),3195707)
 bom=[];offset=0
 for line_number,line in enumerate(job.splitlines(keepends=True),1):
  if line.startswith(b'\xef\xbb\xbf'):bom.append({'line':line_number,'byte_offset':offset,'bytes_hex':line[:3].hex()})
  offset+=len(line)
 need(bom==[{'line':1,'byte_offset':0,'bytes_hex':'efbbbf'},{'line':615,'byte_offset':2099137,'bytes_hex':'efbbbf'}],'actual one-based lines and exact initial/embedded BOM byte offsets preserved')
 for name,row in f['roles'].items():
  raw=read(Path(row['path']),row['bytes']);need(pin(raw)=={k:row[k]for k in('bytes','sha256','git_blob_sha')},'all fixed controls and original inputs intact')
 relation=json.loads(read(D/'COMPLETE_EMITTER_V1_V2_INVERSE.json',65536));text=relation['after_text']
 for e in reversed(relation['edits']):need(text.count(e['after'])==1,'unique complete emitter inverse');text=text.replace(e['after'],e['before'],1)
 need(text==relation['before_text'],'entire original emitter reconstructed')
 original_functions={n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
 new_functions={n.name:ast.get_source_segment(relation['after_text'],n)for n in ast.parse(relation['after_text']).body if isinstance(n,ast.FunctionDef)}
 need({n for n in original_functions if original_functions[n]!=new_functions[n]}=={'main','record'},'all original file/census/allowlist helper bodies unchanged')
 terminals=[]
 for name in ('pack-process-v2','reader-process-v1'):
  t=read(D/name/'TERMINAL.json',4096);v=json.loads(t)
  need(v['status']=='PASS'and v['exit_code']==0 and v['stdout_EOF']is True and v['stderr_EOF']is True and v['wait_returned']is True and not v['timed_out']and v['actual_resources_pass']is True,'true bounded codec/reader terminal')
  need(v['total_child_CPU_seconds']<=30 and v['elapsed_seconds']<=45 and v['stderr']['bytes']==0,'whole outer CPU/wall/stderr')
  terminals.append({'role':name,**pin(t),'total_child_CPU_seconds':v['total_child_CPU_seconds'],'elapsed_seconds':v['elapsed_seconds']})
 for p,b,pid in records:need(whole(p,len(b))==(b,pid),'final same complete source/output input')
 need(whole(D/'EXACT_OFFLINE_INPUTS.v2.json',32015)==(fraw,fp),'final manifest whole physical identity')
 c1=resource.getrusage(resource.RUSAGE_SELF);cpu=(c1.ru_utime-c0.ru_utime)+(c1.ru_stime-c0.ru_stime);wall=time.monotonic()-start
 need(cpu<=30 and wall<=45,'actual full join budget')
 report={'schema':'heptatorch.full65.lossless-log.offline-complete-byte-join.v2','status':'PASS_COMPLETE_67_ORIGINALS_AND_ALL_REVERSE_INTERVALS',
         'original_stdout':pin(original),'packed_log':pin(packed),'compressed_payload':pin(comp),'reverse_index':pin(indexraw),
         'originals':outputs,'original_chunks':chunks,'packed_chunks':len(compressed),'decoded_total':sum(x['bytes']for x in outputs),
         'JOB_log':pin(job),'BOM_positions':bom,'limits':f['declared_limits'],'terminals':terminals,
         'CPU_seconds':cpu,'wall_seconds':wall,'old_failure_terminal':pin((D/'pack-process-v1/TERMINAL.json').read_bytes()),
         'old_CI_log_print_timeout_preserved':True,'original_workflow_manifest_TRIGGER_unchanged':True,
         'future_emitter_main_not_executed':True,'GitHub_cat_not_retested':True,'native_Torch_CI_reexecuted':False}
 a.output.mkdir(parents=True,exist_ok=False);put(a.output/'REPORT.json',enc(report));signal.alarm(0)
 print(json.dumps({'status':report['status'],'files':len(outputs),'original_chunks':chunks,'packed_chunks':len(compressed),'decoded_bytes':report['decoded_total'],'CPU_seconds':cpu,'wall_seconds':wall},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
