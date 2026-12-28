"""Materialize the fixed real-source high-rank120 increment.
The original source-only controller is executed unchanged. Physical locations
of complete pinned parent/model inputs are mapped explicitly. No native runs.
"""
import argparse,copy,hashlib,json,pathlib,runpy,sys,traceback,types,zlib,base64
P=pathlib.Path
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
STATUS="PASS_PORTABLE_REAL_HIGH120_THREE_BODY_SOURCE_ONLY"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(x):return{k:x[k]for k in("bytes","sha256")}
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON member");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def relative(n):
 p=P(n);need(n and str(p)==n and not p.is_absolute()and ".."not in p.parts,"normalized relative member");return p
def read(path,expected=None):
 p=P(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymbolic input")
 with p.open("rb")as f:
  import os,stat
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");b=f.read();c=os.fstat(f.fileno())
 d=p.lstat();need(all(getattr(a,k)==getattr(c,k)==getattr(d,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 if expected is not None:need(pin(b)==ident(expected),"complete fixed identity "+str(p))
 return b
def put(path,b):
 if not isinstance(b,bytes):b=enc(b)
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(b)
 need(read(path)==b,"whole output readback");return dict(path=str(path),**pin(b))
def project_index(index,frozen):
 x=copy.deepcopy(index);rows=[]
 for g,d,count in GROUPS:
  need(len(x[g])==count and set(x[g])==set(frozen[g]),"complete110 index member identities")
  for n in x[g]:
   need(set(x[g][n])=={"path","bytes","sha256"}and ident(x[g][n])==ident(frozen[g][n]),"whole index identity "+n)
   rows.append(dict(group=g,member=n,provided=x[g][n]["path"],recorded=frozen[g][n]["path"],identity=ident(x[g][n])))
   x[g][n]["path"]=frozen[g][n]["path"]
 need(set(x["parent_index"])=={"path","bytes","sha256"}and ident(x["parent_index"])==ident(frozen["parent_index"]),"same complete parent provenance identity")
 rows.append(dict(role="parent_index",provided=x["parent_index"]["path"],recorded=frozen["parent_index"]["path"],identity=ident(x["parent_index"])))
 x["parent_index"]["path"]=frozen["parent_index"]["path"]
 need(x==frozen,"every non-locator index field unchanged")
 return rows
def recover_data(here,row):
 encoded=b""
 for p in row["parts"]:
  t=read(here/relative(p["file"]),p);need(t.endswith(b"\n")and b"\n"not in t[:-1],"single complete base64 line")
  encoded+=t[:-1]
 raw=base64.b64decode(encoded,validate=True);need(pin(raw)==row["compressed"],"whole compressed original data")
 d=zlib.decompressobj();decoded=d.decompress(raw,row["decoded"]["bytes"]+1);need(len(decoded)==row["decoded"]["bytes"]and d.eof and not d.unused_data and not d.unconsumed_tail,"bounded complete zlib stream")
 need(pin(decoded)==row["decoded"],"whole original data hash");parse(decoded);return decoded
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--repository",type=P,required=True);ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--parent41fa-runtime",type=P,required=True);ap.add_argument("--output",type=P,required=True)
 a=ap.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated Python -I -S -B without -O")
 here=P(__file__).absolute().parent;repo=a.repository.absolute();base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 need(not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"fresh independent output")
 lock=parse(read(here/"LOCK.json"));manifest_raw=read(here/"MANIFEST.json",lock["manifest"]);manifest=parse(manifest_raw)
 expected=set(manifest["files"])|{"MANIFEST.json","LOCK.json"}
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==expected,"complete source package membership")
 package={n:read(here/relative(n),e)for n,e in manifest["files"].items()}
 need("materialize.py"in package and package["materialize.py"]==read(P(__file__).absolute()),"complete entry identity")
 contract=parse(package["ENTRY_CONTRACT.json"]);cfg=parse(package["controls/INPUTS.json"]);expected_parent=parse(package["controls/PARENT_SOURCE_INDEX.json"]);expected_after=parse(package["records/STATIC_SOURCE_INDEX.json"])
 need(pin(package["controls/PARENT_SOURCE_INDEX.json"])==cfg["parent_index"]and cfg["parent_index"]==contract["parent_index"],"fixed original22c parent")
 provided_raw=read(ip);provided=parse(provided_raw);parent_map=project_index(provided,expected_parent)
 whole_parent={}
 for g,d,count in GROUPS:
  root=base/d;need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(expected_parent[g]),"all110 physical parent members")
  whole_parent[g]={n:read(root/relative(n),e)for n,e in expected_parent[g].items()}
 deps=parse(package["DEPENDENCIES.json"]);models={}
 need(set(deps["repository_model_inputs"])=={"inner_spec_raw","outer_spec_raw","inner_model_raw","outer_model_raw","read_vm_raw","client_spec_raw"},"complete six original model donors")
 for key,e in deps["repository_model_inputs"].items():
  need(ident(e)==ident(cfg["model_inputs"][key]),"donor identity already bound by original controller")
  p=repo/relative(e["repository_path"]);read(p,e);models[key]=str(p)
 parent_runtime=a.parent41fa_runtime.absolute();read(parent_runtime,cfg["model_inputs"]["parent41fa_raw"]);models["parent41fa_raw"]=str(parent_runtime)
 out.mkdir(parents=True)
 R=dict(schema="r47.real-high120.portable-materializer-report.v1",status="STARTING",original_source_controller=manifest["files"]["controls/APPLY_SOURCE.py"],provided_parent_index=dict(path=str(ip),**pin(provided_raw)),recorded_parent_index=cfg["parent_index"],parent_locator_projection=parent_map,all_original110_parent_content_verified=True,compiler_executed=False,native_executed=False,Torch_executed=False,old_native_qualification_transferred=False,actual_cold=None,actual_native=None)
 try:
  refmeta=parse(package["DATA_INDEX.json"])["files"]["COMPLETE_ORIGINAL120.json"];ref=recover_data(here,refmeta)
  need(pin(ref)==ident(cfg["model_inputs"]["reference_raw"]),"same exact reference120")
  refp=put(out/"inputs"/"COMPLETE_ORIGINAL120.json",ref);models["reference_raw"]=refp["path"]
  pop=package["data/ORIGINAL120_CASES.json"];need(pin(pop)==ident(cfg["model_inputs"]["population_raw"]),"all original120 cases")
  models["population_raw"]=str(here/"data"/"ORIGINAL120_CASES.json")
  mp=put(out/"EXPLICIT_MODEL_INPUT_MAP.json",models)
  need(set(models)==set(cfg["model_inputs"])-{"base22c_raw","spec_raw"},"complete explicit model input relocation")
  original_argv=list(sys.argv)
  sys.argv=[str(here/"controls"/"APPLY_SOURCE.py"),"--base-assembly",str(base),"--base-index",str(here/"controls"/"PARENT_SOURCE_INDEX.json"),"--output",str(out/"source"),"--input-map",mp["path"]]
  original_command=list(sys.argv);code=0
  try:runpy.run_path(sys.argv[0],run_name="__main__")
  except SystemExit as e:code=e.code
  finally:sys.argv=original_argv
  need(code in(None,0),"original complete source controller succeeded")
  hr=read(out/"source"/"HANDOFF.json");H=parse(hr);need(H["status"]==contract["source_status"],"original source status")
  ir=read(H["source_index"]["path"],H["source_index"]);I=parse(ir);after_map=project_index(I,expected_after)
  for g,d,count in GROUPS:
   for n,e in I[g].items():
    need(P(e["path"])==out/"source"/"candidate"/d/relative(n),"explicit current output path")
    read(e["path"],expected_after[g][n])
  for g,d,count in GROUPS:
   for n,b in whole_parent[g].items():need(read(base/d/relative(n))==b,"complete110 parent unchanged")
  rr=read(H["report"]["path"],H["report"]);SR=parse(rr);need(SR["all28_clients_unchanged"]and SR["all_original64_14_passed"]and SR["all_original_DAG_ABI_unchanged"]and SR["original120_cases"]==120 and SR["original_backward_count"]==360 and SR["model_controls"]==4733,"all original source/model predicates retained")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch")
  R.update(status=STATUS,source_handoff=dict(path=str(out/"source"/"HANDOFF.json"),**pin(hr)),source_index=H["source_index"],assembly=H["assembly"],original_source_report=H["report"],original_source_command=original_command,after_locator_projection=after_map,explicit_model_inputs=mp,full_source_inverse=H["full_source_inverse"],bounded_model=H["bounded_model"],low224_compatibility=H["low224_compatibility"],all110_output_content_equals_frozen_source=True,actual_source=True)
 except BaseException as e:R.update(status="FAIL_PORTABLE_REAL_HIGH120_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 rp=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(status=R["status"],report=rp,source_index=R.get("source_index"),assembly=R.get("assembly"),source_handoff=R.get("source_handoff"),actual_cold=None,actual_native=None))
 print(json.dumps(dict(status=R["status"],handoff=hp,error=R.get("error")),sort_keys=True),flush=True);return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
