import base64,hashlib,json,os,stat,zlib,time,resource,signal
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
q=json.loads("{\"output\":\"/home/qq/HeptaTorch-work/root-r70-view-original-reports-transfer-v1\",\"files\":[{\"label\":\"view-native-report\",\"path\":\"/home/qq/HeptaTorch-work/root-3c6fc5a6-native-r69-v1/native65/REPORT.json\",\"want\":{\"bytes\":211391,\"sha256\":\"143b815f240d8b1bd861913e98c34db5690b0121d181ac4b112e16cb2cd1019d\",\"git_blob_sha\":\"71d200873985d1e8deecea1a83dc564725ba5d1f\"}},{\"label\":\"view-native-build\",\"path\":\"/home/qq/HeptaTorch-work/root-3c6fc5a6-native-r69-v1/native65/cold/build.json\",\"want\":{\"bytes\":108578,\"sha256\":\"c5909c35016d645eee8d6d42de3220fa50be285043e7979d032d079cac0dea31\",\"git_blob_sha\":\"de55ebb4a54741530418db79b115473afae14f96\"}},{\"label\":\"view-native-binding\",\"path\":\"/home/qq/HeptaTorch-work/root-3c6fc5a6-native-r69-v1/native-binding-v1/NATIVE_IMAGE_BINDING.json\",\"want\":{\"bytes\":265333,\"sha256\":\"686cfc665a873a7e81502bd21675cb8ca65f4588c11aebc97ff1688e21af6ce2\",\"git_blob_sha\":\"4e91d9b9d1e61658d0f5234fe15e1c30eb3adda2\"}},{\"label\":\"view-machine-report\",\"path\":\"/home/qq/HeptaTorch-work/root-3c6fc5a6-native-r69-v1/machine-v1/controls/result/REPORT.json\",\"want\":{\"bytes\":152370,\"sha256\":\"ab04a74085d248737a3f60ee3a8ff6b1132e6bb5bce9b6ba343c8fc884f7f2ae\",\"git_blob_sha\":\"15d16446d5152aae4c75bee6756c73dc14a0d5e9\"}},{\"label\":\"view-backward12-report\",\"path\":\"/home/qq/HeptaTorch-work/root-3c6fc5a6-native-r69-v1/backward12-native-v2/result/REPORT.json\",\"want\":null},{\"label\":\"view-backward12-terminal\",\"path\":\"/home/qq/HeptaTorch-work/root-3c6fc5a6-native-r69-v1/backward12-native-v2/process/TERMINAL.json\",\"want\":null},{\"label\":\"view-f64cast56-report\",\"path\":\"/home/qq/HeptaTorch-work/owner-cast14-f64-parent-r69-v1/prepared-native-R5-v1/run-v1/result/REPORT.json\",\"want\":null},{\"label\":\"view-f64cast56-terminal\",\"path\":\"/home/qq/HeptaTorch-work/owner-cast14-f64-parent-r69-v1/prepared-native-R5-v1/run-v1/process/TERMINAL.json\",\"want\":null}]}");R=Path(q['output']);R.mkdir();start=time.monotonic();cpu=time.process_time()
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
