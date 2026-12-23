#!/usr/bin/env python3
"""Remove only the six empty lines rejected by the native source parser; retain prior inputs."""
import argparse,copy,hashlib,json,os,types
from pathlib import Path
P=Path(__file__).resolve().parent
NAMES={"clone","backward_command","retained_enable","gradient_get_public","gradient_assign","scanad3845_previous_tensor_row_release"}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 p=argparse.ArgumentParser();p.add_argument("--basis",type=Path,required=True);a=p.parse_args();assert a.basis.is_absolute()
 raw=(P/"PATCH_PLACED.json").read_bytes();assert pin(raw)["sha256"]=="fe84308cf7ac751eadda1f973e68ad3564a90e4ccd1fb852866f6cd259af88ff"
 old=json.loads(raw);new=copy.deepcopy(old);changes={}
 for name,item in new["functions"].items():
  before=(P/item["after"]["path"]).read_bytes();assert pin(before)=={k:item["after"][k]for k in("bytes","sha256")}
  count=before.count(b"\n\nend\n")
  assert count==(1 if name in NAMES else 0),(name,count)
  if not count:continue
  after=before.replace(b"\n\nend\n",b"\nend\n",1);assert after.replace(b"\nend\n",b"\n\nend\n",1)==before
  rel="patch/after-v3/"+name+".hepta";put(P/rel,after);item["after"]={"path":rel,**pin(after)};changes[name]={"before":pin(before),"after":pin(after),"only_empty_line_before_end_removed":True,"whole_function_inverse":True}
 b=a.basis/"tools/current_runtime/build.py";br=b.read_bytes();assert pin(br)["sha256"]=="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46";B=types.ModuleType("B");B.__file__=str(b);exec(compile(br,str(b),"exec"),B.__dict__)
 sr=a.basis/"tools/current_runtime/source";m=json.loads((sr/"manifest.json").read_bytes())
 def read(p,h):
  b=p.read_bytes();assert pin(b)["sha256"]==h;return b
 runtime,_,_=B.check_sources(m,sr,read);defs=B.parse_source(runtime)["definitions"];first=next(iter(defs.values()));head=runtime[:runtime.index(first)]
 combined=dict(defs)
 for n,item in new["functions"].items():combined[n]=(P/item["after"]["path"]).read_bytes()
 order=list(defs)+new["added_functions"];aggregate=head+b"".join(combined[n]for n in order);new["expected_target_runtime"]=pin(aggregate)
 put(P/"PATCH_V3.json",enc(new));put(P/"SYNTAX_DERIVATION.json",enc({"status":"PASS_EXACT_SIX_EMPTY_LINE_DERIVATION","before_patch":pin(raw),"after_patch":pin((P/"PATCH_V3.json").read_bytes()),"changes":changes,"all_instructions_unchanged":True,"native_diagnostic":"build/f64-clone-compiler-diagnostic-v1","full_cold_build_required":True}));print(json.dumps({"patch":pin((P/"PATCH_V3.json").read_bytes()),"target":pin(aggregate),"changed":sorted(changes)},sort_keys=True))
if __name__=="__main__":main()
