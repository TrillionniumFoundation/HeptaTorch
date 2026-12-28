import base64,hashlib,json,os,stat,zlib
from pathlib import Path
p=Path("/home/qq/HeptaTorch-work/r47-query96-unroll-original128-paired-numeric-v1/prefix-proof-v1/REPORT.json")
with p.open("rb")as f:a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
assert len(b)==392585and hashlib.sha256(b).hexdigest()=="bbb01ce43f97bab525ef08f048b04b9ca4747a0727c864d7bad42172c0dd9396"
r=json.loads(b);f=r["source_cold_fact"];assert r["status"]=="PASS_COMPLETE_ORIGINAL128_DIAGNOSTIC_PREFIX_ONLY"and f["all65_record_bytes_checked"]and f["all_stack_paths_recomputed"]
assert r["selected128_ids"]==list(range(512,640))and r["original3043_ids"]==list(range(3043))
c=zlib.compress(b,9)
print("UNROLL128_PREFIX_FULL_BEGIN",flush=True)
print(json.dumps(dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),compressed_bytes=len(c),compressed_sha256=hashlib.sha256(c).hexdigest(),zlib_b64=base64.b64encode(c).decode()),sort_keys=True),flush=True)
print("UNROLL128_PREFIX_FACT="+json.dumps(dict(status=r["status"],inputs=len(r["read_inputs"]),stack=f["stack"],all64_elf_stack_recomputed=f["all_stack_paths_recomputed"],whole65_records=f["all65_record_bytes_checked"],new_native=r["native"]),sort_keys=True),flush=True)
print("UNROLL128_PREFIX_FULL_END",flush=True)
