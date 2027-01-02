import base64,hashlib,io,json,os,resource,signal,stat,time,zipfile
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15)
start=(time.monotonic(),time.process_time());src=Path('/workspace/library-files/heptatorch-execution-cp175/owner/lowp-contiguous-public-v1/actual-reference-v1');out=src.parent/'custody-reference-v1';out.mkdir(exist_ok=False)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole new record')
 need(p.read_bytes()==b,'whole readback')
def physical(p):
 s=p.lstat();return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
paths=sorted(p for p in src.rglob('*')if p.is_file());rows=[];zip_path=out/'COMPLETE_ORIGINALS.zip'
need(not any(p.is_symlink()for p in src.rglob('*')),'no symlink source')
with zipfile.ZipFile(zip_path,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for p in paths:
  ph=physical(p);b=p.read_bytes();need(physical(p)==ph,'whole original stable');name=p.relative_to(src).as_posix();info=zipfile.ZipInfo('original/'+name,(2026,12,16,0,0,0));info.create_system=3;info.external_attr=(int(ph[2])&65535)<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,b)
  rows.append(dict(path=name,content=pin(b),physical_decimal_strings=ph))
zb=zip_path.read_bytes();restored=0
with zipfile.ZipFile(io.BytesIO(zb),'r')as z:
 need(len(z.infolist())==len(rows)and z.testzip()is None,'all complete ZIP members CRC')
 for r,info in zip(rows,z.infolist()):
  b=z.read(info);need(info.filename=='original/'+r['path']and pin(b)==r['content'],'all whole members exact inverse');need(b==(src/r['path']).read_bytes()and physical(src/r['path'])==r['physical_decimal_strings'],'every original unchanged');restored+=len(b)
index=dict(schema='heptatorch.lowp-contiguous32.reference-complete-index.v1',source=str(src),member_count=len(rows),decoded_bytes=restored,archive=pin(zb),files=rows)
put(out/'INDEX.json',enc(index));put(out/'COMPLETE_ORIGINALS.zip.base64.json',enc(dict(schema='heptatorch.complete-original-zip.base64.v1',content=pin(zb),base64=base64.b64encode(zb).decode())))
rr=json.loads((src/'result/REPORT.json').read_bytes());tt=json.loads((src/'process/TERMINAL.json').read_bytes())
need(rr['completed_cases']==rr['passed_cases']==32 and rr['completed_stages']==96 and tt['exit_code']==0 and tt['protocol_pass']and tt['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL','actual strict reference terminal')
report=dict(status='PASS_COMPLETE_ORIGINAL_REFERENCE_CUSTODY',member_count=len(rows),decoded_bytes=restored,archive=pin(zb),index=pin((out/'INDEX.json').read_bytes()),carrier=pin((out/'COMPLETE_ORIGINALS.zip.base64.json').read_bytes()),complete_originals_unchanged=True,full_ZIP_CRC_and_member_SHA_and_Git=True,reference_original_report=pin((src/'result/REPORT.json').read_bytes()),reference_original_terminal=pin((src/'process/TERMINAL.json').read_bytes()),no_new_Torch_or_native_execution=True,CPU_seconds=time.process_time()-start[1],wall_seconds=time.monotonic()-start[0])
put(out/'REPORT.json',enc(report));print(json.dumps(report),flush=True)
