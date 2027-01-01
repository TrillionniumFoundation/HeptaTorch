#!/usr/bin/env python3
"""Preserve the complete actual machine proof as fixed canonical base64 pieces and verify its inverse."""
import base64,hashlib,json,os,stat,time,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
FIELDS=('st_dev','st_ino','st_mode','st_uid','st_gid','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p):
 a=p.lstat();v=tuple(getattr(a,k) for k in FIELDS);assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();assert v==tuple(getattr(p.lstat(),k) for k in FIELDS) and len(b)==v[6]
 return b,{'path':str(p),'physical_fields':v,**pin(b)}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {'path':str(p),**pin(b)}
def main():
 start=time.monotonic()
 p=ROOT/'controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib';compressed,row=read(p)
 assert pin(compressed)['bytes']==412061 and pin(compressed)['sha256']=='321af729936c3daed385c3f222dc2cb3a32f32410af6a6502331a3e10c692ace'
 d=zlib.decompressobj();decoded=d.decompress(compressed,4076565)
 assert d.eof and not d.unused_data and not d.unconsumed_tail
 assert pin(decoded)['bytes']==4076564 and pin(decoded)['sha256']=='59fbcce019d45bab04e7966830eb78d5d7815af9e53b0f4deff9611ec8ed6b21'
 proof=json.loads(decoded)
 report_raw,report_row=read(ROOT/'controls/result/REPORT.json');report=json.loads(report_raw)
 terminal_raw,terminal_row=read(ROOT/'machine-process-v1/TERMINAL.json');terminal=json.loads(terminal_raw)
 assert report['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY' and report['all_inputs_unchanged'] is True
 assert report['complete_machine_proof']['compressed']=={k:row[k] for k in ('path','bytes','sha256')}
 assert report['complete_machine_proof']['decoded']=={k:pin(decoded)[k] for k in ('bytes','sha256')}
 assert len(proof['units'])==64 and len(proof['original_processes'])==65 and proof['original_limits']==report['original14_limits']
 assert all(x['started'] is True and x['exit_code']==0 and x['stdout_EOF'] is True and x['stderr_EOF'] is True for x in proof['original_processes'])
 assert terminal['status']=='PASS' and terminal['exit_code']==0 and terminal['wait_returned'] is True and terminal['stdout_EOF'] is True and terminal['stderr_EOF'] is True and not terminal['timed_out']
 assert report['observed_RLIMIT_AS']==[4294967296,4294967296] and report['observed_RLIMIT_CPU']==[-1,-1] and report['observed_nice']==19
 assert report['full_SOURCE_admission'] is None and report['hard_resource_qualification'] is False and report['cgroup_qualification'] is None and report['Core'] is False
 out=ROOT/'proof-transport-v1';out.mkdir(exist_ok=False)
 rows=[]
 for number,offset in enumerate(range(0,len(compressed),131072)):
  body=compressed[offset:offset+131072]
  value={'schema':'heptatorch.complete.machine64-proof.transport-part.v1','index':number,'offset':offset,'compressed_file':pin(compressed),'piece':pin(body),'base64':base64.b64encode(body).decode()}
  r=put(out/('part-%04d.json'%number),enc(value));rows.append({'name':Path(r['path']).name,**{k:r[k] for k in ('bytes','sha256','git_blob_sha')},'piece':value['piece'],'offset':offset,'index':number})
 manifest={'schema':'heptatorch.fce3c16f-machine64.complete-proof-transport.v1','original':row,'decoded':pin(decoded),'parts':rows,'part_count':len(rows),'part_raw_cap':131072,'report':report_row,'terminal':terminal_row,'zlib_complete_single_stream_EOF':True,'whole_inverse_required':True,'native_reexecuted':False}
 mr=put(out/'MANIFEST.json',enc(manifest))
 # Independent inverse reads all serialized part files and rejects gaps/reordering/noncanonical base64.
 recovered=[]
 for i,r in enumerate(rows):
  raw=(out/r['name']).read_bytes();assert pin(raw)=={k:r[k] for k in ('bytes','sha256','git_blob_sha')}
  v=json.loads(raw);assert v['index']==i and v['offset']==sum(map(len,recovered)) and v['compressed_file']==pin(compressed)
  b=base64.b64decode(v['base64'],validate=True);assert base64.b64encode(b).decode()==v['base64']
  assert pin(b)==v['piece']==r['piece'] and len(b)<=131072;recovered.append(b)
 inverse=b''.join(recovered);assert inverse==compressed
 dd=zlib.decompressobj();raw=dd.decompress(inverse,4076565)
 assert dd.eof and not dd.unused_data and not dd.unconsumed_tail and raw==decoded
 assert read(p)==(compressed,row)
 record={'schema':'heptatorch.fce3c16f-machine64.complete-proof-inverse.v1','status':'PASS_COMPLETE_ORIGINAL_PROOF_INVERSE','manifest':mr,'original':row,'compressed':pin(inverse),'decoded':pin(raw),'parts':rows,'all64_original_objects_present':True,'original65_process_records_preserved':True,'complete_single_zlib_stream_EOF':True,'same_input_physical_identity':True,'time_seconds':time.monotonic()-start,'no_machine_checker_or_native_reexecution':True,'full_SOURCE_admission':None,'hard_resource_qualification':False}
 rr=put(ROOT/'PROOF_TRANSPORT_INVERSE_REPORT.json',enc(record))
 print(json.dumps({'status':record['status'],'report':rr,'manifest':mr,'parts':len(rows),'decoded':record['decoded']},sort_keys=True),flush=True)
if __name__=='__main__':main()
