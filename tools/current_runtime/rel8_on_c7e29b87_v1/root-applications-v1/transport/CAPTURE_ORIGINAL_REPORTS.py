import base64,hashlib,json,os,stat,zlib,time,resource,signal
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
q=json.loads("{\"output\":\"/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/root-original-applications-transfer-v1\",\"files\":[{\"label\":\"seed12-report\",\"path\":\"/home/qq/HeptaTorch-work/precision-f64-seed-bridge-r69-v1/actual-native12-rel8-v1/result/REPORT.json\",\"want\":null},{\"label\":\"seed12-terminal\",\"path\":\"/home/qq/HeptaTorch-work/precision-f64-seed-bridge-r69-v1/actual-native12-rel8-v1/process/TERMINAL.json\",\"want\":null},{\"label\":\"v1-backward12-report\",\"path\":\"/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/regressions-v1/backward12/result/REPORT.json\",\"want\":null},{\"label\":\"v1-backward12-terminal\",\"path\":\"/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/regressions-v1/backward12/process/TERMINAL.json\",\"want\":null},{\"label\":\"v1-f64cast56-report\",\"path\":\"/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/regressions-v1/f64cast56/result/REPORT.json\",\"want\":null},{\"label\":\"v1-f64cast56-terminal\",\"path\":\"/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/regressions-v1/f64cast56/process/TERMINAL.json\",\"want\":null},{\"label\":\"v2-backward12-report\",\"path\":\"/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/regressions-v2/backward12/result/REPORT.json\",\"want\":null},{\"label\":\"v2-backward12-terminal\",\"path\":\"/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/regressions-v2/backward12/process/TERMINAL.json\",\"want\":null},{\"label\":\"v2-f64cast56-report\",\"path\":\"/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/regressions-v2/f64cast56/result/REPORT.json\",\"want\":null},{\"label\":\"v2-f64cast56-terminal\",\"path\":\"/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/regressions-v2/f64cast56/process/TERMINAL.json\",\"want\":null}]}");R=Path(q['output']);R.mkdir();start=time.monotonic();cpu=time.process_time()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open('rb')as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and s.st_size<16777216;b=f.read();assert physical(os.fstat(f.fileno()))==physical(s)
 assert physical(p.stat())==physical(s)and len(b)==s.st_size
 return b,[str(x)for x in physical(s)]
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
files=[]
for row in q['files']:
 b,physical_before=read(Path(row['path']));p=pin(b)
 if row['want']is not None:assert p==row['want'],row['label']
 compressor=zlib.compressobj(9,zlib.DEFLATED,-15);packed=compressor.compress(b)+compressor.flush();dec=zlib.decompressobj(-15);back=dec.decompress(packed);assert back==b and dec.eof and not dec.unused_data and not dec.unconsumed_tail and dec.flush()==b''
 again,physical_after=read(Path(row['path']));assert again==b and physical_before==physical_after
 files.append(dict(label=row['label'],original_path=row['path'],original_content=p,physical_decimal_strings=physical_before,codec='raw-DEFLATE-base64',compressed=pin(packed),data_base64=base64.b64encode(packed).decode(),full_inverse_equal=True))
capsule=dict(schema='heptatorch.complete-original-utf8-transfer.v1',files=files,all_originals_unchanged=True,native_or_Torch_reexecuted=False)
b=enc(capsule)
with(R/'CAPSULE.json').open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
assert(R/'CAPSULE.json').read_bytes()==b
report=dict(status='PASS_COMPLETE_ORIGINAL_REPORTS_TRANSPORT_CAPTURE',capsule=pin(b),files=[dict(label=x['label'],path=x['original_path'],content=x['original_content'],compressed=x['compressed'])for x in files],CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,native_or_Torch_executed=False)
with(R/'REPORT.json').open('xb')as f:f.write(enc(report))
print(json.dumps(report,sort_keys=True),flush=True)
