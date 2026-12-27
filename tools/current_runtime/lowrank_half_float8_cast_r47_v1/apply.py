"""Apply the half17-to-Float8 ToCopy increment to the exact published half17 assembly.
Reconstructs all82 source files and both14 clients; verifies recorded evidence only.
No compiler, native executable, or Torch is run by this entry.
"""
import argparse,ast,hashlib,json,os,pathlib,stat,sys,types
def need(value,message):
 if not value: raise ValueError(message)
def pin(body):
 return {"bytes":len(body),"sha256":hashlib.sha256(body).hexdigest()}
def ident(row):
 return {k:row[k] for k in ("bytes","sha256")}
def unique(pairs):
 result={}
 for key,value in pairs:
  need(key not in result,"duplicate JSON key")
  result[key]=value
 return result
def parse(body):
 return json.loads(body,object_pairs_hook=unique)
def encode(value):
 return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def relative(name):
 p=pathlib.PurePosixPath(name)
 need(name and str(p)==name and not p.is_absolute() and ".." not in p.parts,"normalized relative member")
 return p
def read(path):
 p=pathlib.Path(path)
 need(not any(x.is_symlink() for x in (p,*p.parents)),"symbolic link")
 with p.open("rb") as f:
  first=os.fstat(f.fileno())
  need(stat.S_ISREG(first.st_mode) and first.st_nlink==1,"regular single-link input")
  body=f.read()
  last=os.fstat(f.fileno())
 need(all(getattr(first,k)==getattr(last,k)==getattr(p.lstat(),k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable read")
 return body
def write(path,body):
 p=pathlib.Path(path)
 need(not any(x.is_symlink() for x in (p,*p.parents)),"output symbolic link")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:
  f.write(body)
  f.flush()
  os.fsync(f.fileno())
 need(read(p)==body,"complete write readback")
 return {"path":str(p),**pin(body)}
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--base-assembly",required=True,type=pathlib.Path)
 ap.add_argument("--output",required=True,type=pathlib.Path)
 a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B")
 here=pathlib.Path(__file__).absolute().parent;base=a.base_assembly.absolute();out=a.output.absolute()
 need(base.is_dir() and not any(x.is_symlink()for x in(base,*base.parents)),"real parent assembly")
 need(not out.exists() and out!=base and base not in out.parents and out!=here and here not in out.parents,"fresh separate output")
 lock=parse(read(here/"LOCK.json"));mb=read(here/"PACKAGE_MANIFEST.json")
 need(pin(mb)==lock["manifest"],"whole package manifest");M=parse(mb)
 physical={p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}
 need(physical==set(M["files"])|{"PACKAGE_MANIFEST.json","LOCK.json"},"complete exact package membership")
 for name,e in M["files"].items():need(pin(read(here/relative(name)))==e,"package member "+name)
 def module(name,filename):
  m=types.ModuleType(name);m.__file__=str(here/filename);sys.modules[name]=m
  exec(compile(read(here/filename),m.__file__,"exec"),m.__dict__);return m
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source and recorded-evidence verification only")
 sys.addaudithook(audit)
 P=parse(read(here/"PATCH_SPEC.json"));I=parse(read(here/"PARENT_SOURCE_INDEX.json"));E=parse(read(here/"EXPECTED_SOURCE_INDEX.json"))
 need(I["unit_count"]==E["unit_count"]==64 and I["limits"]==E["limits"]==P["limits"] and len(P["limits"])==14,"original64 and14 limits")
 groups=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
 source={};before={}
 for group,directory,count in groups:
  need(len(I[group])==len(E[group])==count and set(I[group])==set(E[group]),"exact group membership")
  root=base/directory;need(root.is_dir(),"base group directory")
  need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(I[group]),"base whole directory")
  before[group]={}
  for name,e in I[group].items():
   data=read(root/relative(name));need(pin(data)==ident(e),"parent complete bytes "+group+"/"+name);before[group][name]=data
 source=before["source82"];prefix="tools/current_runtime/source/";rp=prefix+"runtime.hepta";mp=prefix+"manifest.json";bp="tools/current_runtime/build.py"
 builder=types.ModuleType("fixed_typed_builder");builder.__file__=str(base/"source82"/bp);exec(compile(source[bp],builder.__file__,"exec"),builder.__dict__)
 need(builder.LIMITS==P["limits"],"pinned original builder limits")
 old=builder.parse_source(source[rp]);after=dict(source);T=module("exact_half_float8_transform","TRANSFORM.py");V=module("independent_half_float8_verifier","INDEPENDENT_VERIFIER.py")
 need(set(P["functions"])==set(["capacity_graph_classification_shared_r46_v1","cast_public_to_copy_r48_v1","native_f32_graph_external_owner_r46_v1","native_f32_graph_lease_r46_v1","native_f32_owned_graph_query_r46_v1","normalization_cast_allocate_r46_v1","normalization_cast_copy_into_r46_v1","normalization_cast_dense_header_r46_v1","normalization_cast_local_r46_v1","normalization_cast_seed_r46_v1","normalization_cast_selected_r46_v1"]),"exact eleven immediate changed functions")
 proof=V.verify(P["functions"])
 for name,row in P["functions"].items():
  b=row["before_utf8"].encode();z=row["after_utf8"].encode();owner=row["owner"]
  need(old["definitions"][name]==b and builder.parse_source(source[owner],unit=True)["definitions"][name]==b,"complete parent function")
  need(T.transform(b,row)==z and T.inverse(z,row)==b,"whole exact function forward and reverse")
  for rel in(rp,owner):
   need(after[rel].count(b)==1,"unique whole function");after[rel]=after[rel].replace(b,z,1)
 for owner,decls in P["added_imports"].items():
  if decls:
   pos=after[owner].index(b"\nfn ")+1;after[owner]=after[owner][:pos]+"".join(decls).encode()+after[owner][pos:]
  b=builder.parse_source(source[owner],unit=True);z=builder.parse_source(after[owner],unit=True)
  need(z["exports"]==b["exports"] and all(z["signatures"][n]==s for n,s in b["signatures"].items()),"owner ABI and existing imports")
  need(set(z["imports"])-set(b["imports"])==set(P["added_import_names"][owner]),"exact required added imports")
 new=builder.parse_source(after[rp]);need(new["signatures"]==old["signatures"],"complete runtime ABI")
 need({n for n in old["definitions"]if old["definitions"][n]!=new["definitions"][n]}==set(P["functions"]),"all unrelated full functions unchanged")
 need(source[mp]==P["manifest_before_utf8"].encode(),"full parent manifest")
 manifest=parse(source[mp]);manifest["name"]+="_lowrank_half_float8_tocopy_r47_v1";manifest["runtime"].update(sha256=pin(after[rp])["sha256"],**{k:new[k]for k in("functions","blocks","instructions")})
 for row in manifest["units"]:row["sha256"]=pin(after[prefix+row["path"]])["sha256"]
 after[mp]=encode(manifest);need(after[mp]==P["manifest_after_utf8"].encode(),"derived complete manifest")
 inverse=dict(after);inverse[mp]=source[mp]
 for owner,decls in P["added_imports"].items():
  for decl in decls:
   raw=decl.encode();need(inverse[owner].count(raw)==1,"unique import inverse");inverse[owner]=inverse[owner].replace(raw,b"",1)
 for name,row in reversed(list(P["functions"].items())):
  b=row["before_utf8"].encode();z=row["after_utf8"].encode()
  for rel in(rp,row["owner"]):
   need(inverse[rel].count(z)==1,"unique whole inverse");inverse[rel]=inverse[rel].replace(z,b,1)
 need(inverse==source,"full82 source inverse")
 changed=sorted(k for k in source if source[k]!=after[k]);need(changed==P["changed_source_members"],"exact changed member set")
 matching_after=dict(before["client14"]);client_spec=P["matching_client"]
 need(client_spec["relative_path"]=="heptatorch/_tensor.py"and len(P["matching_fragments"])==2,"exact owned graph transport scope")
 cb=matching_after[client_spec["relative_path"]];ca=client_spec["after_utf8"].encode()
 need(cb==client_spec["before_utf8"].encode()and pin(cb)==client_spec["before"]and pin(ca)==client_spec["after"],"complete matching client endpoints")
 ct=cb.decode()
 for change in P["matching_fragments"]:
  need(ct.count(change["before"])==1,"unique transport forward");ct=ct.replace(change["before"],change["after"],1)
 need(ct.encode()==ca,"whole matching forward")
 for change in reversed(P["matching_fragments"]):
  need(ct.count(change["after"])==1,"unique transport inverse");ct=ct.replace(change["after"],change["before"],1)
 need(ct.encode()==cb,"whole matching inverse")
 matching_after[client_spec["relative_path"]]=ca
 complete={"source82":after,"client14":matching_after,"canonical_client14":before["canonical_client14"]}
 out.mkdir(parents=True);indices={}
 for group,directory,count in groups:
  indices[group]={}
  for name,data in complete[group].items():
   need(pin(data)==ident(E[group][name]),"exact final bytes "+group+"/"+name)
   if group!="source82":
    ast.parse(data)
    if group=="canonical_client14"or name!=client_spec["relative_path"]:need(data==before[group][name],"canonical14 and other13 matching bytes unchanged")
   indices[group][name]=write(out/"assembly"/directory/relative(name),data)
 def bind(path,digest):
  data=read(path);need(pin(data)["sha256"]==digest,"whole typed source bind");return data
 _,units,checked=builder.check_sources(manifest,out/"assembly"/"source82"/prefix,bind)
 need(checked["units_planned"]==64,"complete64 planned")
 import re
 external=sum(sum(n.decode()not in unit["definitions"]for n in re.findall(rb'"function"\s*:\s*"([^"]+)"',raw))for _,raw,unit in units)
 counts={k:new[k]for k in("functions","blocks","instructions")};counts.update(unit_count=64,external_calls=external)
 need(counts==P["counts"],"exact candidate counts")
 for group,directory,count in groups:
  for name,e in I[group].items():need(pin(read(base/directory/relative(name)))==ident(e),"parent remains unchanged")
 evidence=module("recorded_half_float8_evidence","records.py").verify(here)
 need(evidence["counts"]==P["actual318"]and evidence["regressions"]==[],"same recorded full318 comparison and no inherited result")
 need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"Torch not imported")
 inverse_report=write(out/"COMPLETE_SOURCE82_CLIENT28_FORWARD_INVERSE.json",encode({"before":I,"after":E,"actual_after":indices,"functions":P["functions"],"added_imports":P["added_imports"],"manifest_before_utf8":P["manifest_before_utf8"],"manifest_after_utf8":P["manifest_after_utf8"],"changed_members":changed,"all82_forward_reverse":True,"matching_client":client_spec,"matching_fragments":P["matching_fragments"],"canonical14_and_other13_matching_unchanged":True,"all28_forward_reverse":True}))
 report={"status":"PASS_HALF17_TO_FLOAT8_SOURCE_AND_RECORDED318","counts":counts,"source_files":82,"client_files":28,"whole_inverse":inverse_report,"independent_body_verification":proof,"recorded_evidence":evidence,"compiler_executed":False,"native_executed":False,"Torch_executed":False,"full_SOURCE_admission":None,"full_PyTorch_qualification":False}
 r=write(out/"REPORT.json",encode(report));print(json.dumps({"status":report["status"],"report":r,"counts":counts},sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
