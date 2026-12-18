import hashlib,json,os,sys
from pathlib import Path
P=json.loads(sys.stdin.buffer.read())
root=Path(P["root"])
if not root.is_absolute() or root.exists():raise RuntimeError("new archive root required")
for name,row in P["files"].items():
 raw=row["text"].encode()
 if "/" in name or len(raw)!=row["pin"]["bytes"] or hashlib.sha256(raw).hexdigest()!=row["pin"]["sha256"]:raise RuntimeError("whole frozen data-copy input")
root.mkdir(mode=0o700)
for name,row in P["files"].items():
 with (root/name).open("xb") as stream:stream.write(row["text"].encode())
 os.chmod(root/name,0o600)
code=(root/"copy.py").read_bytes()
config=(root/"config.json").read_bytes()
sys.argv=[str(root/"copy.py"),"--config",str(root/"config.json"),"--sha256",hashlib.sha256(config).hexdigest()]
exec(compile(code,str(root/"copy.py"),"exec"),{"__name__":"__main__","__file__":str(root/"copy.py")})
