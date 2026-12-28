"""Materialize fixed0aac + real224 + high120 + narrow complex admission.
The complete SOURCE controller runs unchanged with explicit input locators.
Every original344 identity, all model predicates and all110 inverses remain.
No compiler, native execution or earlier native qualification is transferred.
"""
import argparse,copy,hashlib,json,pathlib,runpy,sys,traceback,types,zlib,base64
P=pathlib.Path
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
STATUS="PASS_PORTABLE_REAL344_COMPLEX_THREE_ORDER_SOURCE_ONLY"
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
 lock=parse(read(here/"LOCK.json"));manifest=parse(read(here/"MANIFEST.json",lock["manifest"]));expected=set(manifest["files"])|{"MANIFEST.json","LOCK.json"}
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==expected,"complete package membership")
 package={n:read(here/relative(n),e)for n,e in manifest["files"].items()};need(package["materialize.py"]==read(P(__file__).absolute()),"whole entry")
 contract=parse(package["ENTRY_CONTRACT.json"]);cfgraw=package["controls/INPUTS.json"];cfg=parse(cfgraw);frozen=parse(package["controls/PARENT_SOURCE_INDEX.json"]);frozen_after=parse(package["records/STATIC_SOURCE_INDEX.json"])
 need(pin(package["controls/PARENT_SOURCE_INDEX.json"])==cfg["parent_index"]==contract["parent_index"],"complete fixed0aac parent")
 provided_raw=read(ip);provided=parse(provided_raw);parent_map=project_index(provided,frozen);whole_parent={}
 for g,d,count in GROUPS:
  root=base/d;need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(frozen[g]),"whole110 physical input membership")
  whole_parent[g]={n:read(root/relative(n),e)for n,e in frozen[g].items()}
 deps=parse(package["DEPENDENCIES.json"]);models={}
 need(set(deps["repository_model_inputs"])=={"inner_spec_raw","outer_spec_raw","inner_model_raw","outer_model_raw","read_vm_raw","client_spec_raw"},"complete six model donors")
 for key,e in deps["repository_model_inputs"].items():
  need(ident(e)==ident(cfg["model_inputs"][key]),"fixed donor identity");path=repo/relative(e["repository_path"]);read(path,e);models[key]=str(path)
 parent_runtime=a.parent41fa_runtime.absolute();read(parent_runtime,cfg["model_inputs"]["parent41fa_raw"]);models["parent41fa_raw"]=str(parent_runtime)
 out.mkdir(parents=True);R=dict(schema="r47.real344.complex.portable-materializer-report.v1",status="STARTING",provided_parent_index=dict(path=str(ip),**pin(provided_raw)),recorded_parent_index=cfg["parent_index"],parent_locator_projection=parent_map,original_source_controller=manifest["files"]["controls/SOURCE.py"],compiler_executed=False,native_executed=False,Torch_executed=False,old_native_qualification_transferred=False,actual_cold=None,actual_native=None)
 try:
  data_index=parse(package["DATA_INDEX.json"])["files"]
  ref344=recover_data(here,data_index["COMPLETE_ORIGINAL344.json"]);need(pin(ref344)==ident(cfg["reference"]),"whole original344 reference")
  p344=put(out/"inputs"/"COMPLETE_ORIGINAL344.json",ref344)
  ref120=recover_data(here,data_index["COMPLETE_ORIGINAL120.json"]);need(pin(ref120)==ident(cfg["model_inputs"]["reference_raw"]),"whole original120 reference")
  p120=put(out/"inputs"/"COMPLETE_ORIGINAL120.json",ref120);models["reference_raw"]=p120["path"]
  need(pin(package["data/ORIGINAL344_CASES.json"])==ident(cfg["population"]),"whole original344 cases")
  need(pin(package["data/ORIGINAL120_CASES.json"])==ident(cfg["model_inputs"]["population_raw"]),"whole original120 cases")
  models["population_raw"]=str(here/"data"/"ORIGINAL120_CASES.json")
  mp=put(out/"EXPLICIT_MODEL_INPUT_MAP.json",models);need(set(models)==set(cfg["model_inputs"])-{"base22c_raw","spec_raw"},"every auxiliary model input explicitly mapped")
  projected=copy.deepcopy(cfg);projected["population"]["path"]=str(here/"data"/"ORIGINAL344_CASES.json");projected["reference"]["path"]=p344["path"]
  local_cfg=cfgraw;edits=[]
  for key in("population","reference"):
   prior=json.dumps(cfg[key]["path"]).encode();after=json.dumps(projected[key]["path"]).encode();need(local_cfg.count(prior)==1,"unique original locator");local_cfg=local_cfg.replace(prior,after,1);edits.append(dict(field=key,before=prior.decode(),after=after.decode()))
  need(parse(local_cfg)==projected,"only two declared locator fields changed")
  back=local_cfg
  for e in reversed(edits):
   x=e["after"].encode();y=e["before"].encode();need(back.count(x)==1,"unique locator inverse");back=back.replace(x,y,1)
  need(back==cfgraw,"whole config byte inverse")
  cfgproof=put(out/"INPUT_LOCATOR_PROJECTION.json",dict(whole_before_utf8=cfgraw.decode(),whole_after_utf8=local_cfg.decode(),before=pin(cfgraw),after=pin(local_cfg),edits=edits,whole_inverse=True,only_population_and_reference_paths_changed=True))
  controls=out/"controls";control_rows={}
  for n,b in package.items():
   if n.startswith("controls/"):
    relative_name=n[len("controls/"):];raw=local_cfg if relative_name=="INPUTS.json"else b
    control_rows[relative_name]=put(controls/relative(relative_name),raw)
  need(read(controls/"SOURCE.py")==package["controls/SOURCE.py"],"whole original SOURCE byte identity")
  cp=put(out/"MATERIALIZED_CONTROL_INPUTS.json",dict(original={n:manifest["files"][n]for n in package if n.startswith("controls/")},physical=control_rows,config_projection=cfgproof))
  saved=list(sys.argv);sys.argv=[str(controls/"SOURCE.py"),"--base-assembly",str(base),"--base-index",str(controls/"PARENT_SOURCE_INDEX.json"),"--output",str(out/"source"),"--input-map",mp["path"]];command=list(sys.argv);code=0
  try:runpy.run_path(sys.argv[0],run_name="__main__")
  except SystemExit as e:code=e.code
  finally:sys.argv=saved
  need(code in(None,0),"whole original SOURCE passed")
  hr=read(out/"source"/"HANDOFF.json");H=parse(hr);need(H["status"]==contract["source_status"],"original source status")
  ir=read(H["source_index"]["path"],H["source_index"]);I=parse(ir);after_map=project_index(I,frozen_after)
  for g,d,count in GROUPS:
   for n,e in I[g].items():
    need(P(e["path"])==out/"source"/"candidate"/d/relative(n),"explicit complete current output path");read(e["path"],frozen_after[g][n])
   for n,b in whole_parent[g].items():need(read(base/d/relative(n))==b,"all110 parent bytes preserved")
  sr=read(H["report"]["path"],H["report"]);S=parse(sr)
  need(S["all_original64_14_passed"]and S["all_original_DAG_ABI_unchanged"]and S["all28_clients_unchanged"]and S["all110_three_orders_equal"]and S["all110_three_inverses_equal"],"all original whole-source predicates")
  need(S["original344_cases"]==344 and S["low224_dispatch_cases"]==224 and S["high120_backward_model_count"]==360 and S["high120_model_controls"]==4733,"complete original344/scoped models")
  need(S["root_release_unchanged"]==contract["unchanged_root_release"],"exact root release preserved")
  cb=parse(read(H["complex_model"]["path"],H["complex_model"]));cm=cb["model"];need(cm["dispatch"]["states"]==29800 and cm["audit_states"]==13644 and not cb["numeric_conversion_executed"]and cb["actual_original302_cases_executed"]==0,"exact original complex synthetic controls and scope")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch")
  R.update(status=STATUS,source_handoff=dict(path=str(out/"source"/"HANDOFF.json"),**pin(hr)),source_index=H["source_index"],assembly=H["assembly"],original_source_report=H["report"],original_source_command=command,after_locator_projection=after_map,explicit_model_inputs=mp,config_locator_projection=cfgproof,materialized_controls=cp,full_source_inverse=H["full_source_inverse"],bounded_models=H["bounded_models"],complex_model=H["complex_model"],all110_output_content_equals_frozen_source=True,all344_original_identities_preserved=True,actual_source=True)
 except BaseException as e:R.update(status="FAIL_PORTABLE_REAL344_COMPLEX_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 rp=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(status=R["status"],report=rp,source_handoff=R.get("source_handoff"),source_index=R.get("source_index"),assembly=R.get("assembly"),actual_cold=None,actual_native=None))
 print(json.dumps(dict(status=R["status"],handoff=hp,error=R.get("error")),sort_keys=True),flush=True);return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
