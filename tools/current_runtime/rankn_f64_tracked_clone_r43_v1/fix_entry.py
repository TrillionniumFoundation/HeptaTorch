#!/usr/bin/env python3
"""Give the iterative validator a predecessor-free function entry; preserve the loop body."""
import argparse,copy,hashlib,json,os,types
from pathlib import Path
P=Path(__file__).resolve().parent
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode("ascii")
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 p=argparse.ArgumentParser();p.add_argument("--basis",type=Path,required=True);a=p.parse_args()
 raw=(P/"PATCH_V3.json").read_bytes();assert pin(raw)["sha256"]=="6c4b7af70c1a7b49effc7a3d1aa91a1adcee8a6b04301f611af2d91b0c9b2b7c"
 patch=json.loads(raw);name="r43_f64_clone_source_valid";item=patch["functions"][name];old=(P/item["after"]["path"]).read_bytes()
 assert pin(old)["sha256"]=="8cfdc23a3f4ba85b045d11ca1665bda95a82215caaa2aafac8f703b8da0b7ea3"
 before="fn r43_f64_clone_source_valid(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(walk)\nblock walk(s:mutbuf,node:u64)\n  header:u64 = call(s,node) {\"function\":\"r43_f64_clone_header\"}\n  one:u64 = const() {\"value\":1}\n  correct:bool = compare.eq(header,one)\n  branch correct kind(s,node) no()\n".encode("ascii");after="fn r43_f64_clone_source_valid(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,node:u64)\n  jump walk(s,node)\nblock walk(ws:mutbuf,wn:u64)\n  header:u64 = call(ws,wn) {\"function\":\"r43_f64_clone_header\"}\n  one:u64 = const() {\"value\":1}\n  correct:bool = compare.eq(header,one)\n  branch correct kind(ws,wn) no()\n".encode("ascii")
 assert old.count(before)==1;new=old.replace(before,after,1);assert new.replace(after,before,1)==old
 rel="patch/new-v4/"+name+".hepta";put(P/rel,new);item["after"]={"path":rel,**pin(new)}
 bp=a.basis/"tools/current_runtime/build.py";br=bp.read_bytes();assert pin(br)["sha256"]=="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46";B=types.ModuleType("B");B.__file__=str(bp);exec(compile(br,str(bp),"exec"),B.__dict__)
 sr=a.basis/"tools/current_runtime/source";manifest=json.loads((sr/"manifest.json").read_bytes())
 def read(p,h):
  b=p.read_bytes();assert pin(b)["sha256"]==h;return b
 runtime,_,_=B.check_sources(manifest,sr,read);defs=B.parse_source(runtime)["definitions"];first=next(iter(defs.values()));head=runtime[:runtime.index(first)];combined=dict(defs)
 for n,x in patch["functions"].items():combined[n]=(P/x["after"]["path"]).read_bytes()
 aggregate=head+b"".join(combined[n]for n in list(defs)+patch["added_functions"]);patch["expected_target_runtime"]=pin(aggregate)
 put(P/"PATCH_V4.json",enc(patch));put(P/"ENTRY_DERIVATION.json",enc({"before_patch":pin(raw),"after_patch":pin((P/"PATCH_V4.json").read_bytes()),"before_function":pin(old),"after_function":pin(new),"before":before.decode(),"after":after.decode(),"whole_function_inverse":True,"loop_body_and_guards_unchanged":True,"compiler_diagnostic":"build/f64-clone-compiler-diagnostic-v2","complete_native_qualification_required":True}))
 print(json.dumps({"patch":pin((P/"PATCH_V4.json").read_bytes()),"target":pin(aggregate)},sort_keys=True))
if __name__=="__main__":main()
