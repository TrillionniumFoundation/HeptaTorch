import base64,hashlib,json,os,resource,signal,stat,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
q=json.loads("{\"output\":\"/home/qq/HeptaTorch-work/root-2817d436-native-r70-v1/proof-transfer-v1\",\"files\":[{\"label\":\"native-report\",\"path\":\"/home/qq/HeptaTorch-work/root-2817d436-native-r70-v1/native65/REPORT.json\",\"format\":\"utf8\",\"expected\":{\"bytes\":212251,\"sha256\":\"cab3ad24ad8426d7c1be4d5a575cabcc9947e8b8d1aa3dcefb924b945f4053d7\"}},{\"label\":\"native-build\",\"path\":\"/home/qq/HeptaTorch-work/root-2817d436-native-r70-v1/native65/cold/build.json\",\"format\":\"utf8\",\"expected\":{\"bytes\":109092,\"sha256\":\"62651378acd143235886945da616952bf51eda3d1c9c37b21744b970489104ac\"}},{\"label\":\"binding-report\",\"path\":\"/home/qq/HeptaTorch-work/root-2817d436-native-r70-v1/native-binding-v1/REPORT.json\",\"format\":\"utf8\",\"expected\":{\"bytes\":158614,\"sha256\":\"a49c3bbcb1ccf63dab57bfee7789aee004ebed55c6ad78f048ca24bf87195f65\"}},{\"label\":\"image-binding\",\"path\":\"/home/qq/HeptaTorch-work/root-2817d436-native-r70-v1/native-binding-v1/NATIVE_IMAGE_BINDING.json\",\"format\":\"utf8\",\"expected\":{\"bytes\":265776,\"sha256\":\"4ecb878b6dbef6ab5b6650f6649804a8ff4bd2408cc2752d78fdcae37cf97d10\"}},{\"label\":\"machine-report\",\"path\":\"/home/qq/HeptaTorch-work/root-2817d436-native-r70-v1/machine-controls-v1/result/REPORT.json\",\"format\":\"utf8\",\"expected\":{\"bytes\":154621,\"sha256\":\"9cd6b6d7477c1238f7bb013363618c43ed9c1e689f86d5be4f3ccc3fa0a8f9f4\"}},{\"label\":\"machine-proof-zlib\",\"path\":\"/home/qq/HeptaTorch-work/root-2817d436-native-r70-v1/machine-controls-v1/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib\",\"format\":\"zlib\",\"expected\":{\"bytes\":431409,\"sha256\":\"02dd0732aff18348e1dbb01c6704dc1baaa6ead0801573607ef36c877a343288\"}}]}")
start=time.monotonic();cpu=time.process_time();out=Path(q['output']);out.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def identity(p):
 s=p.stat();return [str(s.st_dev),str(s.st_ino),str(s.st_mode),str(s.st_nlink),str(s.st_size),str(s.st_mtime_ns),str(s.st_ctime_ns)]
files=[];summary=[]
for row in q['files']:
 p=Path(row['path']);assert not any(x.is_symlink()for x in(p,*p.parents));before=identity(p);b=p.read_bytes();assert identity(p)==before and stat.S_ISREG(p.stat().st_mode)and int(before[3])==1 and len(b)==int(before[4]);content=pin(b)
 if 'expected'in row:assert all(content[k]==v for k,v in row['expected'].items())
 z=zlib.compressobj(9,zlib.DEFLATED,-15);packed=z.compress(b)+z.flush();d=zlib.decompressobj(-15);assert d.decompress(packed)==b and d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b''
 item=dict(label=row['label'],original_path=str(p),original_format=row['format'],physical_decimal_strings=before,original_content=content,codec='raw-DEFLATE-base64',compressed=pin(packed),data_base64=base64.b64encode(packed).decode());files.append(item)
 j=json.loads(b)if row['format']=='utf8'else {};summary.append(dict(label=row['label'],path=str(p),content=content,status=j.get('status'),complete_machine_proof=j.get('complete_machine_proof'),image_binding=j.get('image_binding')))
for row in files:
 p=Path(row['original_path']);assert identity(p)==row['physical_decimal_strings']and pin(p.read_bytes())==row['original_content']
raw=(json.dumps(dict(schema='heptatorch.root.2817d436.original-proof-transfer.v1',files=files,all_original_bytes_unchanged=True,no_native_reexecution=True),sort_keys=True,indent=2)+'\n').encode();target=out/'COMPLETE_ORIGINALS_CAPSULE.json'
with target.open('xb')as f:assert f.write(raw)==len(raw)
assert target.read_bytes()==raw and time.monotonic()-start<15 and time.process_time()-cpu<10
print(json.dumps(dict(status='PASS_COMPLETE_SIX_ORIGINAL_BUILD_AND_MACHINE_PROOFS',files=summary,capsule=dict(path=str(target),content=pin(raw)),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start),sort_keys=True),flush=True)
