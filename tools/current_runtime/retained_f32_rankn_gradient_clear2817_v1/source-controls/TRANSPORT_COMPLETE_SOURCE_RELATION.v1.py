import base64,hashlib,json,os,resource,signal,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45)
root=Path("/home/qq/HeptaTorch-work/precision-nonleaf-f64-seed-r70-v1/gradient-clear-v1")
p=root/"complete113-v1/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def physical(p):
 s=p.stat();return [str(s.st_dev),str(s.st_ino),str(s.st_size),str(s.st_mtime_ns),str(s.st_ctime_ns)]
start=time.monotonic();cpu=time.process_time();before=physical(p);raw=p.read_bytes()
assert pin(raw)["bytes"]==2101630 and pin(raw)["sha256"]=="c459748b37a29db1b54495798bf791981f8d13f81fa4aa357748aef3495d0230"
packed=zlib.compress(raw,9);assert zlib.decompress(packed)==raw
j=dict(schema="heptatorch.exact-complete-source113-inverse.lossless-carrier.v1",original_path=str(p),install_relative_path="source/COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",original=pin(raw),encoding="zlib+base64",compressed=pin(packed),data_base64=base64.b64encode(packed).decode(),original_physical_decimal_strings=before,complete_decode_equal=True,native_executed=False,source_VM_executed=False)
body=(json.dumps(j,sort_keys=True,indent=2)+"\n").encode()
out=root/"COMPLETE_SOURCE_RELATION_CARRIER.v1.json"
with out.open("xb")as f:assert f.write(body)==len(body);f.flush();os.fsync(f.fileno())
check=out.read_bytes();r=json.loads(check);assert check==body and zlib.decompress(base64.b64decode(r["data_base64"],validate=True))==raw
assert p.read_bytes()==raw and physical(p)==before
assert time.process_time()-cpu<=30 and time.monotonic()-start<=45
print(json.dumps(dict(status="PASS_WHOLE_SOURCE_INVERSE_LOSSLESS_READBACK",carrier=pin(body),raw=pin(raw),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)),flush=True)
