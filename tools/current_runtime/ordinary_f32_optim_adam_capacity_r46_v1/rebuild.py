#!/usr/bin/env python3
"""Materialize and cold-build the complete Adam capacity candidate from its published parent."""
import argparse,copy,hashlib,json,os,re,stat,struct,subprocess,sys,types
from pathlib import Path
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError("duplicate JSON key")
  d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",required=True);ap.add_argument("--parent-package");a=ap.parse_args()
 N=Path(__file__).resolve().parent;O=Path(a.output).absolute();P=Path(a.parent_package).absolute()if a.parent_package else N.parent/"ordinary_f32_optim_adam_r46_v1";watched={}
 def rd(p,e=None):
  p=Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
  with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
   st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1;state=tuple(getattr(st,k)for k in FIELDS);b=f.read();assert state==tuple(getattr(os.fstat(f.fileno()),k)for k in FIELDS)
  assert state==tuple(getattr(p.lstat(),k)for k in FIELDS)
  if isinstance(e,str):assert pin(b)["sha256"]==e
  elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")}
  assert str(p)not in watched or watched[str(p)]==(state,pin(b));watched[str(p)]=(state,pin(b));return b
 def put(p,b,mode=0o600):
  p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b);os.fchmod(f.fileno(),mode);f.flush();os.fsync(f.fileno())
  assert rd(p)==b;return {"path":p.relative_to(O).as_posix(),**pin(b)}
 L=parse(rd(N/"LOCK.json"));assert L["schema"]=="heptatorch.adam-capacity.delta-lock.r46.v1"
 names={p.relative_to(N).as_posix()for p in N.rglob("*")if p.is_file()};assert set(L["files"])|{"LOCK.json"}<=names<=set(L["files"])|{"LOCK.json","LOCAL_VALIDATION.json"}
 for name,e in L["files"].items():assert not Path(name).is_absolute()and ".."not in Path(name).parts;rd(N/name,e)
 parent_namespace=rd(P/"NAMESPACE.json",L["parent"]["namespace"]);PN=parse(parent_namespace)
 assert {p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()}==set(PN["files"])|{"NAMESPACE.json"}
 for name,e in PN["files"].items():rd(P/name,e);assert stat.S_IMODE((P/name).stat().st_mode)==e["mode"]
 for name,e in L["parent"]["entry_files"].items():rd(P/name,e)
 assert not O.exists()and not any(p.is_symlink()for p in O.parents);O.mkdir(parents=True)
 processes=[]
 def run(label,argv):
  p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""},timeout=900)
  rec={"label":label,"exit_code":p.returncode,"stdout":put(O/"processes"/(label+".stdout"),p.stdout),"stderr":put(O/"processes"/(label+".stderr"),p.stderr),"stdout_EOF":True,"stderr_EOF":True}
  processes.append(rec);put(O/"processes"/(label+".json"),enc(rec))
  if p.returncode!=0 or p.stderr:raise RuntimeError(label+" failed: "+p.stderr.decode(errors="replace"))
  return parse(p.stdout)
 restore=run("restore_parent",[sys.executable,"-I","-B","-S",str(P/"restore_source.py"),"--output",str(O/"parent")]);assert restore["status"]=="PASS_EXACT_MEMBERS_BYTES_MODES"
 parent_source=run("verify_parent",[sys.executable,"-I","-B","-S",str(P/"verify_source.py"),"--package",str(O/"parent"),"--inverse-output",str(O/"parent-inverse")]);assert parent_source["status"]=="PASS_COMPLETE_SOURCE_AND_BOTH_PARENT_INVERSES"
 R=O/"parent";I=parse(rd(R/"SOURCE_INDEX.json"));PQ=parse(rd(R/"PACKAGE.json"))
 assert PQ["native"]==L["parent"]["native"]and PQ["limits"]==L["limits"]and PQ["functions"]==4359 and PQ["external_calls"]==23950
 before={n:rd(R/e["path"],L["source_before"][n])for n,e in I["candidate"]["source"].items()};client={n:rd(R/e["path"],L["client14"][n])for n,e in I["candidate"]["client"].items()}
 assert len(before)==82 and set(before)==set(L["source_before"])==set(L["source_after"])and len(client)==14 and set(client)==set(L["client14"])
 rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";br="tools/current_runtime/build.py"
 M=types.ModuleType("frozen_builder");M.__file__=str(R/"candidate"/br);exec(compile(before[br],M.__file__,"exec"),M.__dict__);assert M.LIMITS==L["limits"]and len(M.LIMITS)==14
 manifest=parse(before[mr]);raw,units,summary=M.check_sources(manifest,R/"candidate/tools/current_runtime/source",rd);assert raw==before[rr]and summary["functions"]==4359 and summary["units_planned"]==64
 old=M.parse_source(raw);defs=old["definitions"];owners={n:e["name"]for e,b,p in units if e["name"]not in M.SUPPORT for n in p["definitions"]}
 originals={n:rd(N/e["file"],e)for n,e in L["originals"].items()};replacements={n:rd(N/e["file"],e)for n,e in L["replacements"].items()};added={n:rd(N/e["file"],e)for n,e in L["new_functions"].items()}
 assert set(replacements)=={"adam_f32_rsqrt_correction_r46_v1","adam_scalar66_f32_element","adam_scalar66_f32_amsgrad_element"}and set(added)=={"adam_f32_element_capacity_r46_v1"}
 for n,b in originals.items():assert defs[n]==b
 for n,b in replacements.items():assert b.splitlines()[0]==defs[n].splitlines()[0]and owners[n]==L["owner"]
 assert not(set(added)&set(defs));after=dict(before);newraw=raw
 for n,b in sorted(replacements.items()):assert newraw.count(defs[n])==1;newraw=newraw.replace(defs[n],b,1)
 for n,b in sorted(added.items()):newraw+=b
 after[rr]=newraw
 for entry,body,unit in units:
  b=body
  for n in sorted(set(unit["definitions"])&set(replacements)):assert b.count(defs[n])==1;b=b.replace(defs[n],replacements[n],1)
  if entry["name"]==L["owner"]:
   m=re.search(rb"^exports\(([^)]*)\)\n",b,re.M);assert m
   b=b[:m.start()]+b"exports("+m[1]+b","+b",".join(n.encode()for n in sorted(added))+b")\n"+b[m.end():]+b"".join(added[n]for n in sorted(added))
  rel="tools/current_runtime/source/"+entry["path"];after[rel]=b
  if b!=body:assert entry["name"]==L["owner"]and "expected_object_sha256"not in entry;entry["sha256"]=pin(b)["sha256"]
 new=M.parse_source(newraw);assert new["definitions"]=={**defs,**replacements,**added}
 assert "expected_native_sha256"not in manifest;manifest["name"]+="_adam_capacity_r46_v1";manifest["runtime"].update({k:new[k]for k in("functions","blocks","instructions")});manifest["runtime"]["sha256"]=pin(newraw)["sha256"];after[mr]=enc(manifest)
 assert {n:pin(b)for n,b in after.items()}==L["source_after"]
 for n,b in after.items():put(O/"candidate"/n,b)
 for n,b in client.items():compile(b,n,"exec");put(O/"client14"/n,b)
 nr,nu,ns=M.check_sources(manifest,O/"candidate/tools/current_runtime/source",rd);assert nr==newraw and ns["functions"]==4360 and ns["units_planned"]==64 and ns["module_dependencies"]==summary["module_dependencies"]
 newowners={n:e["name"]for e,b,p in nu if e["name"]not in M.SUPPORT for n in p["definitions"]};assert newowners=={**owners,**{n:L["owner"]for n in added}}
 oldunits={e["name"]:p for e,b,p in units}
 for e,b,p in nu:
  op=oldunits[e["name"]];assert p["imports"]==op["imports"]
  for n,sig in op["signatures"].items():assert p["signatures"][n]==sig
  for n,body in op["definitions"].items():assert p["definitions"][n]==replacements.get(n,body)
 external=sum(t.decode()in p["imports"]for e,b,p in nu for body in p["definitions"].values()for t in M.CALL.findall(body));assert external==L["external_calls"]==23923
 inverse=dict(after);b=inverse[rr]
 for n,body in added.items():assert b.endswith(body);b=b[:-len(body)]
 for n,body in replacements.items():assert b.count(body)==1;b=b.replace(body,defs[n],1)
 assert b==before[rr];inverse[rr]=b
 for e,body,p in nu:
  if e["name"]!=L["owner"]:continue
  for n,newbody in added.items():assert body.endswith(newbody);body=body[:-len(newbody)]
  for n,newbody in replacements.items():assert body.count(newbody)==1;body=body.replace(newbody,defs[n],1)
  m=re.search(rb"^exports\(([^)]*)\)\n",body,re.M);assert m
  names=m[1].split(b",");assert names[-len(added):]==[n.encode()for n in sorted(added)]
  body=body[:m.start()]+b"exports("+b",".join(names[:-len(added)])+b")\n"+body[m.end():]
  rel="tools/current_runtime/source/"+e["path"];assert body==before[rel];inverse[rel]=body
 inverse[mr]=before[mr];assert inverse==before
 for n,b in inverse.items():put(O/"parent-reconstructed/source82"/n,b)
 for n,b in client.items():put(O/"parent-reconstructed/client14"/n,b)
 for e in PQ["toolchain"].values():rd(R/e["path"],e)
 argv=[sys.executable,"-I","-B","-S",str(O/"candidate"/br),"--manifest",str(O/"candidate"/mr),"--source-root",str(O/"candidate/tools/current_runtime/source"),"--compiler",str(R/PQ["toolchain"]["compiler"]["path"]),"--linker",str(R/PQ["toolchain"]["linker"]["path"]),"--output",str(O/"cold")]
 run("cold65",argv);B=parse(rd(O/"cold/build.json"));assert B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["functions"]==B["complete_core_bodies_matched"]==4360 and len(B["units"])==64 and len(B["processes"])==65 and not B["objects_reused"]and B["limits"]==L["limits"]
 objects=[];relas=0;entries={e["name"]:e for e in manifest["units"]};procs={p["name"]:p for p in B["processes"]}
 assert rd(O/"cold/runtime.hepta")==after[rr]and rd(O/"cold/manifest.json")==after[mr]
 for unit in B["units"]:
  n=unit["name"];obj=rd(O/"cold"/(n+".o"),L["cold_products"][n+".o"]);src=after["tools/current_runtime/source/"+entries[n]["path"]];assert rd(O/"cold"/(n+".hepta"))==src and rd(O/"cold"/(n+".stderr"))==b""
  rec=procs[n];assert rec["started"]and rec["exit_code"]==0 and rec["stdout_EOF"]and rec["stderr_EOF"]and rec["stderr_bytes"]==0 and rec["input_bytes"]==len(src)and rec["input_sha256"]==pin(src)["sha256"]and rec["stdout_bytes"]==len(obj)and rec["stdout_sha256"]==pin(obj)["sha256"]
  at=struct.unpack_from("<Q",obj,40)[0];size,count=struct.unpack_from("<HH",obj,58);assert size==64 and at+size*count<=len(obj)
  for i in range(count):
   h=struct.unpack_from("<IIQQQQIIQQ",obj,at+i*size)
   if h[1]==4:assert h[9]==24 and h[5]%24==0;relas+=h[5]//24
  objects.append(obj)
 request=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects);assert rd(O/"cold/link.request.bin")==request and relas==23923 and rd(O/"cold/link.stderr")==b""
 image=rd(O/"cold/heptatorch",L["native"]);assert pin(image)==L["cold_products"]["heptatorch"]and len(image)<=L["limits"]["image_bytes"];p=procs["link"]
 assert p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 and p["input_bytes"]==len(request)and p["input_sha256"]==pin(request)["sha256"]and p["stdout_bytes"]==len(image)and p["stdout_sha256"]==pin(image)["sha256"]
 for path,(state,e)in list(watched.items()):rd(path,e)
 report={"schema":"heptatorch.adam-capacity.portable-cold.r46.v1","status":"PASS_COMPLETE_PARENT_INVERSE_AND_EXACT_COLD65","native":L["native"],"functions":4360,"units":64,"external_calls":23923,"source_files":82,"client_files":14,"processes":processes,"cold_products":L["cold_products"],"limits":L["limits"],"image_headroom":L["limits"]["image_bytes"]-len(image),"whole_parent82_client14_inverse":True,"all_existing_ABIs_owners_imports_and_module_edges_unchanged":True,"all64_fresh_objects_and_native_exact":True,"lock":pin(rd(N/"LOCK.json")),"native_behavior_executed":False,"stored96_behavior_reexecuted":False,"full_pytorch_rewrite_complete":False}
 rp=put(O/"REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":rp,"native":L["native"],"cold_processes":65},sort_keys=True))
if __name__=="__main__":main()
