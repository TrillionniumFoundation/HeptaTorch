import hashlib,json,re,sys
from pathlib import Path
p=Path("/data/heptatorch-native-lowrank-half-clone2833-candidate-v1/paired/composed/aggregate.hepta")
b=p.read_bytes()
assert len(b)==9396091 and hashlib.sha256(b).hexdigest()=="ca86627659a2c36802e6a163635e74c3cf6ddcbaeeb4057262376588c161a820"
rows={m[1]:m[0] for m in re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",b.decode(),re.M)}
assert len(rows)==2833
names=["typed_load","typed_store","get2","put2","saved_copy","matmul_saved_get"]
out=dict(parent=dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()),functions={n:rows[n] for n in names if n in rows},absent=[n for n in names if n not in rows],HIA_modified=False,native_or_Torch_executed=False)
r=Path("/data/heptatorch-halfmatmul2873-saved-width-source-read-v1");r.mkdir(exist_ok=False)
(r/"source.py").write_text(sys.orig_argv[-1]);raw=(json.dumps(out,sort_keys=True,indent=2)+"\n").encode();(r/"complete-functions.json").write_bytes(raw)
print(json.dumps(dict(status="PASS_WHOLE_PARENT_AND_COMPLETE_SAVED_WIDTH_FUNCTION_READ",bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),found=list(out["functions"]),absent=out["absent"])),flush=True)
