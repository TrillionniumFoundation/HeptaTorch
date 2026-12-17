#!/usr/bin/env python3
"""Run the entire original3147 paired builder with one explicit source-scope layer."""
import hashlib,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ORIGINAL=ROOT/"tools/current_runtime/current_f64_sgd_nan_v1/build.py"
def need(v,m):
 if not v:raise ValueError(m)
def read(path):
 p=Path(path);a=p.lstat()
 need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary fixed producer")
 b=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"unchanged whole producer")
 return b
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def derive(raw,steps):
 text=raw.decode()
 for e in steps:
  need(text.count(e["before"])==e["count"] and e["after"] not in text,"exact whole forward")
  text=text.replace(e["before"],e["after"])
 restored=text
 for e in reversed(steps):
  need(restored.count(e["after"])==e["count"],"exact whole inverse occurrence")
  restored=restored.replace(e["after"],e["before"])
 need(restored.encode()==raw,"entire original file inverse")
 return text
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated full paired build")
 proof_raw=read(HERE/"paired-build-inverse.json");proof=json.loads(proof_raw)
 original=read(ORIGINAL)
 need(pin(original)=={k:proof["original_launcher"][k] for k in ("bytes","sha256")},"entire original3147 launcher")
 launcher=derive(original,proof["launcher_edits"])
 need(pin(launcher.encode())==proof["derived_launcher"],"whole explicit launcher")
 def adapt(current):
  basis=read(HERE/"basis-paired3147.py")
  need(current.encode()==basis and pin(basis)=={k:proof["basis"][k] for k in ("bytes","sha256")},
       "all original five whole-builder inverses passed before new source layer")
  body=derive(basis,proof["edits"])
  need(body.encode()==read(HERE/"paired-build-derived.py") and pin(body.encode())=={k:proof["derived"][k] for k in ("bytes","sha256")},
       "whole new paired source scope")
  need(read(HERE/"paired-build-inverse.json")==proof_raw,"derivation unchanged")
  return body,proof
 namespace={"__name__":"__main__","__file__":str(ORIGINAL),"BINARY_PACKAGE":HERE,"BINARY_ADAPTER":adapt}
 exec(compile(launcher,str(HERE/"complete-original-launcher-derived.py"),"exec"),namespace)
if __name__=="__main__":main()
