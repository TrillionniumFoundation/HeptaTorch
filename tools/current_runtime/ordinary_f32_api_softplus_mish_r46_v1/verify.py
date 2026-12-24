"""Verify complete public namespace membership, bytes and SHA-256."""
import hashlib,json
from pathlib import Path,PurePosixPath
R=Path(__file__).resolve().parent
M=json.loads((R/"PUBLIC_FILES.json").read_bytes());expected=M["files"]
actual={p.relative_to(R).as_posix()for p in R.rglob("*")if p.is_file()}
if actual!=set(expected)|{"PUBLIC_FILES.json"}:raise ValueError("namespace membership")
for name,row in expected.items():
 rel=PurePosixPath(name)
 if rel.is_absolute()or ".."in rel.parts or str(rel)!=name:raise ValueError("unsafe member")
 p=R/name
 if p.is_symlink():raise ValueError("symlink member")
 b=p.read_bytes()
 if {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}!=row:raise ValueError("member bytes: "+name)
print(json.dumps({"status":"PASS_PUBLIC_NAMESPACE","files":len(actual),"manifest_self_excluded":True},sort_keys=True))
