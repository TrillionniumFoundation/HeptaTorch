#!/usr/bin/env python3
"""Materialize and verify the exact GELU HIA source delta from its pinned parent."""
import argparse,hashlib,json,os,pathlib,subprocess,sys
PHYSICAL=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def digest(b):return hashlib.sha256(b).hexdigest()
def metadata(p):return {k:str(getattr(p.stat(),k)) for k in PHYSICAL}
def read(p,pin=None):
 before=metadata(p);assert not p.is_symlink() and p.stat().st_nlink==1,str(p)
 b=p.read_bytes();assert metadata(p)==before,("changed during read",str(p))
 if pin:assert len(b)==pin["bytes"] and digest(b)==pin["sha256"],str(p)
 return b,{"bytes":len(b),"sha256":digest(b),"physical":before}
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--parent",type=pathlib.Path,required=True)
 parser.add_argument("--output",type=pathlib.Path,required=True)
 args=parser.parse_args();here=pathlib.Path(__file__).resolve().parent
 parent=args.parent.resolve();out=args.output.absolute()
 assert not out.exists(),("output must be absent",str(out))
 index=json.loads((here/"SOURCE_INPUTS.json").read_bytes())
 capsule={};original={}
 for e in index["files"]:
  rel=pathlib.PurePosixPath(e["path"]);assert not rel.is_absolute() and ".." not in rel.parts
  b,s=read(here/str(rel),e);capsule[str(rel)]=b;original[str(rel)]=s
 assert "apply.py" in capsule
 patch=json.loads(capsule["patch.json"]);contract=json.loads(capsule["contract.json"])
 a={k:v for k,v in patch.items() if k!="schema"}
 a["replacements"]={k:capsule[v].decode("utf-8") for k,v in a["replacements"].items()}
 a["additions"]={k:capsule[v].decode("utf-8") for k,v in a["additions"].items()}
 a.update(root=str(out),parent=str(parent),source_materializer=capsule["materialize.py"].decode("utf-8"))
 src=parent/"tools/current_runtime/source"
 oldmraw,oldmstat=read(src/"manifest.json",contract["parent_manifest"])
 oldm=json.loads(oldmraw);oldraw,oldstat=read(src/oldm["runtime"]["path"],contract["parent_runtime"])
 builder,bst=read(parent/"tools/current_runtime/build.py",contract["builder"])
 scope={"__name__":"gelu_source_inverse","__file__":str(parent/"tools/current_runtime/build.py")}
 exec(compile(builder,scope["__file__"],"exec"),scope)
 assert scope["LIMITS"]==contract["limits"]
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1")
 child=subprocess.run([sys.executable,"-B",str(here/"materialize.py")],input=json.dumps(a,sort_keys=True,allow_nan=False).encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=120)
 assert child.returncode==0,(child.returncode,child.stdout.decode(errors="replace"),child.stderr.decode(errors="replace"))
 bsrc=out/"basis/tools/current_runtime/source"
 newraw,newstat=read(bsrc/"runtime.hepta",contract["runtime"])
 newmraw,newmstat=read(bsrc/"manifest.json",contract["manifest"]);newm=json.loads(newmraw)
 old=scope["parse_source"](oldraw)["definitions"];new=scope["parse_source"](newraw)["definitions"]
 changed=set(a["replacements"]);added=set(a["additions"])
 assert len(old)==3847 and len(new)==3853
 assert set(new)==set(old)|added and not set(old)&added
 assert all(new[k]==v.encode() for k,v in a["replacements"].items())
 assert all(new[k]==v.encode() for k,v in a["additions"].items())
 assert all(new[k]==v for k,v in old.items() if k not in changed)
 inverse=newraw.split(b"\n",1)[0]+b"\n"+b"".join(old[k] if k in changed else new[k] for k in old)
 assert inverse==oldraw,"complete aggregate inverse differs"
 for name,pin in contract["source_files"].items():read(bsrc/name,pin)
 def bind(p,want):
  b,_=read(p);assert digest(b)==want;return b
 _,_,summary=scope["check_sources"](newm,bsrc,bind)
 assert summary["units_planned"]==31 and len(newm["units"])==31
 assert read(src/"manifest.json")[1]==oldmstat
 assert read(src/oldm["runtime"]["path"])[1]==oldstat
 assert read(parent/"tools/current_runtime/build.py")[1]==bst
 for rel,st in original.items():assert read(here/rel)[1]==st,("capsule changed",rel)
 report={"schema":"heptatorch.gelu-onednn-source-capsule.v1","status":"PASS_EXACT_QUALIFIED_SOURCE_AND_COMPLETE_PARENT_INVERSE","runtime":newstat,"manifest":newmstat,"whole_parent_inverse":{"bytes":len(inverse),"sha256":digest(inverse),"equal":True},"changed_functions":sorted(changed),"added_functions":sorted(added),"whole_original_functions_unchanged":len(old)-len(changed),"units":31,"all_source_files_equal_to_qualified_candidate":True,"all_capsule_inputs_bytes_and_physical_fields_unchanged":True,"limits":scope["LIMITS"],"child":{"exit_code":child.returncode,"stdout":{"bytes":len(child.stdout),"sha256":digest(child.stdout)},"stderr":{"bytes":len(child.stderr),"sha256":digest(child.stderr)},"stdout_eof":True,"stderr_eof":True},"native_Torch_compiler_executed":False,"historical_qualification_report":"evidence/qualification-v3.json","full_public_frozen_2944_replay_included":False,"source33_original35_default_promoted":False,"whole_pytorch_rewrite_complete":False}
 save(out/"materialize.stdout",child.stdout);save(out/"materialize.stderr",child.stderr)
 save(out/"capsule-verification.json",(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
 print(json.dumps(report,sort_keys=True,allow_nan=False))
if __name__=="__main__":main()
