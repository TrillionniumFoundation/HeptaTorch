#!/usr/bin/env python3
"""Install and compile recovery controllers without executing their source or numerical gates."""
import ast,hashlib,json,stat,sys
from pathlib import Path
PAYLOAD=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/exact1247-rsqrt-rrelu-recovery-controller-payload-v2.json")
PIN="5b0c35764fa6f8522dff277b5e92b18308ff5f318bd4a9d8019fc372b4f411b9"
O=Path("/home/qq/heptatorch-work/20261210-96be4b2d/exact1247-rsqrt-rrelu-recovery-controller-static-v2")
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p,pin=None):
 a=p.lstat();b=p.read_bytes();z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 assert p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1 and key(a)==key(z) and (pin is None or sha(b)==pin)
 return b
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
bundle=json.loads(read(PAYLOAD,PIN));assert len(bundle["files"])==4 and len(bundle["derivations"])==2
files={x["path"]:x for x in bundle["files"]};proof=[]
for row in bundle["derivations"]:
 d=json.loads(files[row["path"]]["text"]);original=read(Path(d["old_path"]),d["old_sha256"]);new=files[d["new_path"]]["text"].encode()
 assert original==d["old_complete_text"].encode() and new==d["new_complete_text"].encode() and sha(new)==d["new_sha256"]
 forward=original.decode()
 for e in d["edits"]:
  assert forward.count(e["before"])==e["count"];forward=forward.replace(e["before"],e["after"],e["count"])
 assert forward.encode()==new
 inverse=new.decode()
 for e in reversed(d["edits"]):
  assert inverse.count(e["after"])==e["count"];inverse=inverse.replace(e["after"],e["before"],e["count"])
 assert inverse.encode()==original
 ast.parse(new,filename=d["new_path"]);compile(new,d["new_path"],"exec",dont_inherit=True,optimize=0)
 proof.append(dict(old_path=d["old_path"],old_sha256=d["old_sha256"],new_path=d["new_path"],new_sha256=d["new_sha256"],whole_file_inverse=True,edits=len(d["edits"])))
for path,row in files.items():
 p=Path(path);raw=row["text"].encode();assert sha(raw)==row["sha256"] and p.parent==PAYLOAD.parent and not p.exists()
O.mkdir(parents=True,exist_ok=False)
for path,row in files.items():
 with Path(path).open("xb") as f:f.write(row["text"].encode())
 assert read(Path(path),row["sha256"])==row["text"].encode()
assert read(PAYLOAD,PIN)
result=dict(status="PASS_COMPLETE_RSQRT_RRELU_RECOVERY_CONTROLLER_INVERSE_AND_SYNTAX_ONLY",source_job="1a2658f0f51-10ced-9794",source_success_not_claimed=True,bridge_project_sha256="7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a",files=[dict(path=p,bytes=len(x["text"].encode()),sha256=x["sha256"])for p,x in files.items()],derivations=proof,budgets_and_original_predicates_unchanged=True,source_binding_executed=False,native_executed=False,cold_started=False)
with (O/"report.json").open("xb") as f:f.write((json.dumps(result,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(result,sort_keys=True),flush=True)
