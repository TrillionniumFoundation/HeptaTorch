import hashlib,json,os,stat,sys
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink();b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"));return b
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
R=Path("/data/heptatorch-ng6-singlelinear160-native-r156-v4")
raw=read(R/"frozen-package.json");assert pin(raw)==dict(bytes=1083853,sha256="743552088c0fd3b18a291b3dc6fc8f2e36d6f56837a0fc2b70f95b6857c610b4")
C=json.loads(raw);assert C["root"]==str(R) and len(C["files"])==74
for name,row in C["files"].items():
 rel=Path(name);assert not rel.is_absolute() and ".." not in rel.parts and str(rel)==name
 b=read(R/rel);assert b==row["text"].encode() and pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"])
proof_raw=read(R/"stage-report.json");assert pin(proof_raw)==dict(bytes=34730,sha256="c627f8f6d63741ff22e9d355f032677edc9894f0d3815545d90b403d2b08022d")
proof=json.loads(proof_raw);assert proof["status"]=="PASS_COMPLETE74_AST_ALL_INVERSES_FULL_COLD_AND_REFERENCE_BINDINGS" and proof["files"]==74 and not proof["native_executed"] and not proof["Torch_executed"]
for name,want in proof["bound_inputs"].items():assert pin(read(name))==want
assert read(R/"frozen-package.json")==raw and read(R/"stage-report.json")==proof_raw
os.execv("/usr/bin/python3.12",["/usr/bin/python3.12","-I","-S","-B",str(R/"controller.py"),"--root",str(R)])
