import hashlib,json,re,stat,sys
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
src=Path("/tmp/HeptaTorch-combined-core3700-native-H-v1/native-sampled-v1/build/source/aggregate.hepta")
out=Path("/tmp/HeptaTorch-adam-addcdiv-order3700-diagnostic-H-v1")
before=src.lstat();raw=src.read_bytes();after=src.lstat()
keys=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
assert stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not src.is_symlink()
assert all(getattr(before,k)==getattr(after,k) for k in keys)
assert len(raw)==11900763 and hashlib.sha256(raw).hexdigest()=="e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"
text=raw.decode();starts=list(re.finditer(r"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(",text))
bodies={m.group(1):text[m.start():starts[i+1].start() if i+1<len(starts) else len(text)] for i,m in enumerate(starts)}
assert len(bodies)==len(starts)==3700 and all(body.endswith("end\n") for body in bodies.values())
wanted=("owned_adam_element","owned_amsgrad_element4","powuf","divf","sqrtf","mulf","negf","addf","subf")
selected={name:bodies[name] for name in wanted}
candidates=[name for name in bodies if re.search(r"((to|from|wide|narrow|cast).*(f32|f64))|(^divd$)|(^sqrtd$)|(^pow)",name)]
out.mkdir(parents=True,exist_ok=False)
payload={"schema":"heptatorch-pinned-full-parent-diagnostic-v1","status":"PASS_READ_ONLY_EXTRACTION","source":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},"functions":3700,"bodies":selected,"helper_candidates":candidates,"Torch_executed":False,"native_executed":False,"numerical_qualification":False}
data=(json.dumps(payload,sort_keys=True,indent=2)+"\n").encode()
p=out/"original-bodies.json"
with p.open("xb") as f:f.write(data)
p.chmod(0o644)
assert src.read_bytes()==raw and all(getattr(before,k)==getattr(src.lstat(),k) for k in keys)
print(json.dumps({"status":payload["status"],"output":str(p),"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}),flush=True)
