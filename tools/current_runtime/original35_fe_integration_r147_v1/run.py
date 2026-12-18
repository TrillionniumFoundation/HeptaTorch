import ast,copy,gzip,hashlib,importlib.util,json,os,shutil,stat,sys,textwrap,time,traceback,types
from pathlib import Path
H=Path(__file__).resolve().parent
S=json.loads((H/"spec.json").read_text())
P=json.loads((H/"package.json").read_bytes())
SOURCE=Path(S["source"])
ROOT=H/"candidate"
SUFFIX=Path("tools/current_runtime/successor_admission")
HERE=ROOT/SUFFIX
inputs_log={}
result=dict(schema="heptatorch.original35.FE99-complete29-gate-integration.r147.v1",status="RUNNING",stages=[],native_executed=False,Torch_executed=False,original35_numerically_qualified=False,full_pytorch_rewrite_complete=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(enc(v))
def bind(p,expected=None):
 p=Path(p);a=p.lstat();need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode),"ordinary physical input "+str(p))
 raw=p.read_bytes();z=p.lstat();fields=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
 need(all(getattr(a,k)==getattr(z,k) for k in fields),"stable complete input")
 row=dict(**pin(raw),mode=stat.S_IMODE(z.st_mode))
 need(expected is None or pin(raw)==expected,"entire frozen input "+str(p))
 need(str(p) not in inputs_log or inputs_log[str(p)]==row,"same bound bytes")
 inputs_log[str(p)]=row;return raw
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def persist():save(H/"report.json",result)
def record(name,value):
 raw=enc(value);path=H/(name+".json");path.write_bytes(raw)
 result["stages"].append(dict(name=name,status="PASS_SOURCE_ADMISSION_ONLY",result=pin(raw)));persist()
 print(json.dumps(dict(stage=name,status="PASS_SOURCE_ADMISSION_ONLY",result=pin(raw))),flush=True)
failed=False
try:
 os.umask(0o022);need(sys.flags.isolated and not sys.flags.optimize and __debug__,"original Python assertions enabled")
 persist();need(SOURCE.is_dir() and SOURCE.resolve()==SOURCE and not ROOT.exists(),"new independent candidate")
 need(shutil.disk_usage(H).free>4*(1<<30),"fourGiB source-copy reserve")
 original_constructor=bind(SOURCE/SUFFIX/"constructor.py",S["original_constructor"])
 original_observer=bind(SOURCE/"tests/current_runtime_original35/observer.py",S["original_observer"])
 old_config_raw=bind(SOURCE/SUFFIX/"run-config.json",S["original_config"])
 old_config=json.loads(old_config_raw)
 old_derivation_raw=bind(SOURCE/SUFFIX/"derivations.json",S["original_derivations"])
 old_derivations=json.loads(old_derivation_raw)
 need(old_config["derivations_sha256"]==pin(old_derivation_raw)["sha256"],"entire old journal declared by old configuration")
 source_inventory={};total=0
 ROOT.mkdir()
 for origin in sorted(SOURCE.rglob("*")):
  relative=origin.relative_to(SOURCE);meta=origin.lstat();dest=ROOT/relative
  if stat.S_ISDIR(meta.st_mode):dest.mkdir(exist_ok=True);continue
  need(stat.S_ISREG(meta.st_mode) and not origin.is_symlink(),"all candidate inputs regular; no symbolic links")
  total+=meta.st_size;need(total<2*(1<<30),"bounded complete candidate copy")
  raw=bind(origin);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw);dest.chmod(stat.S_IMODE(meta.st_mode))
  need(dest.stat().st_nlink==1 and dest.read_bytes()==raw,"independent whole byte and mode copy")
  source_inventory[relative.as_posix()]=dict(**pin(raw),mode=stat.S_IMODE(meta.st_mode))
 save(H/"source-copy-inventory.json",source_inventory)
 record("independent-candidate-copy",dict(files=len(source_inventory),bytes=total,all_bytes_modes_exact=True,all_destinations_single_link=True,original_candidate_modified=False,inventory=pin(enc(source_inventory))))
 old_route=bind(SOURCE/SUFFIX/"fe_routes.py",S["original_fe_route"])
 need(set(P["files"])==set(P["pins"]),"complete FE source package")
 inverse=json.loads(P["files"]["fe-routes-inverse.json"]);restored=P["files"]["fe_routes.py"]
 for edit in reversed(inverse["edits"]):
  off=edit["offset"];need(restored[off:off+len(edit["after"])]==edit["after"],"entire FE route inverse")
  restored=restored[:off]+edit["before"]+restored[off+len(edit["after"]):]
 need(restored.encode()==old_route==P["files"]["basis-fe_routes.py"].encode(),"whole original FE route restored")
 config=copy.deepcopy(old_config);changed={}
 for name,content in P["files"].items():
  need(Path(name).name==name and pin(content.encode())==P["pins"][name],"entire fixed FE helper")
  path=HERE/name;relative=(SUFFIX/name).as_posix();raw=content.encode()
  if path.exists() and name!="fe_routes.py":need(path.read_bytes()==raw,"existing dependency unchanged")
  if name.endswith(".py"):ast.parse(raw,filename=str(path))
  path.write_bytes(raw);path.chmod(0o644)
  changed[relative]=config["helper_inputs"].get(relative)
  config["helper_inputs"][relative]=pin(raw)["sha256"]
 config_inverse=copy.deepcopy(config)
 for relative,prior in changed.items():
  if prior is None:del config_inverse["helper_inputs"][relative]
  else:config_inverse["helper_inputs"][relative]=prior
 need(config_inverse==old_config,"only exact FE helper inventory changed")
 config_raw=enc(config);(HERE/"run-config.json").write_bytes(config_raw)
 need((HERE/"derivations.json").read_bytes()==old_derivation_raw,"all206 and52 observer inverse chains unchanged")
 need((HERE/"constructor.py").read_bytes()==original_constructor and (ROOT/"tests/current_runtime_original35/observer.py").read_bytes()==original_observer,"whole passing constructor inputs unchanged")
 record("FE-helper-integration-whole-inverse",dict(original_route=pin(old_route),derived_route=P["pins"]["fe_routes.py"],whole_route_inverse_exact=True,original_configuration=pin(old_config_raw),derived_configuration=pin(config_raw),only_helper_inputs_changed=changed,all_observer_derivations_unchanged=True,constructor_and_observer_unchanged=True))
 raw=bind(HERE/"preflight_original.py",S["preflight"])
 tree=ast.parse(raw);main=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="main")
 wanted=("all_observer_inverses","fe_owner_paths","all_bound_inputs_unchanged")
 nodes={x.name:x for x in main.body if isinstance(x,ast.FunctionDef) and x.name in wanted}
 need(set(nodes)==set(wanted),"all three complete original gate definitions")
 sys.path.insert(0,str(ROOT/"tests"))
 runtime=load(HERE/"runtime.py","viewinfo_r147_runtime")
 original_inputs=load(ROOT/"tests/numeric_predicates/run.py","viewinfo_r147_inputs")
 inputs=original_inputs.Inputs()
 inputs.bind(HERE/"preflight_original.py",S["preflight"]["sha256"])
 profile=runtime.profile(inputs.bind);build,digest=Path(profile["build_directory"]),profile["build_sha256"]
 need(profile["source_sha256"]=="07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad" and profile["functions"]==3335,"same physically admitted3335 source")
 ns=dict(ROOT=ROOT,HERE=HERE,Path=Path,sys=sys,hashlib=hashlib,json=json,load=load,runtime=runtime,inputs=inputs,profile=profile,build=build,digest=digest)
 for name in wanted:
  source=textwrap.dedent(ast.get_source_segment(raw.decode(),nodes[name]))
  parsed=ast.parse(source)
  need(ast.dump(parsed.body[0],include_attributes=False)==ast.dump(nodes[name],include_attributes=False),"entire original gate AST "+name)
  exec(compile(source,str(HERE/"preflight_original.py")+"::<unchanged-"+name+">","exec",dont_inherit=True,optimize=0),ns)
 original_inverse=ns["all_observer_inverses"]();need(original_inverse["total_original_files_verified"]==206 and original_inverse["derived_files"]==52,"all original206 and all52 reverse chains")
 record("all-original206-and52-inverse-chains",original_inverse)
 proof=ns["fe_owner_paths"]()
 need(proof["support_unit_binding"]["actual_object_count"]==29 and proof["support_unit_binding"]["complete_current_build_and_link_admitted"],"entire actual29 object and link population")
 need(proof["actual_FE_domain"]["complete_guard_cases"]==1172 and proof["actual_FE_domain"]["total_completed_leaves"]==1460,"every complete FE branch retained")
 record("unchanged-original-FE99-gate",proof)
 record("all-bound-original-inputs-unchanged",ns["all_bound_inputs_unchanged"]())
 result.update(status="PASS_ORIGINAL_FE99_GATE_WITH_COMPLETE29_OBJECT_LINK_BINDING",source_sha256=profile["source_sha256"],native_sha256=profile["native_sha256"],original_observers=206,original_derived_inverse_chains=52,selected_functions=99,guard_cases=1172,completed_leaves=1460,constructor_inputs_unchanged=True)
except BaseException:
 failed=True;result.update(status="FAIL_ORIGINAL_FE99_INTEGRATION_RETAINED",error=traceback.format_exc());print(result["error"],file=sys.stderr,flush=True)
finally:
 result["frozen_inputs"]=inputs_log
 persist()
 artifacts=[]
 for name in ("report.json","source-copy-inventory.json","FE-helper-integration-whole-inverse.json","all-original206-and52-inverse-chains.json","unchanged-original-FE99-gate.json","all-bound-original-inputs-unchanged.json"):
  p=H/name
  if p.is_file():
   raw=p.read_bytes();packed=gzip.compress(raw,compresslevel=9,mtime=0);out=H/(name+".gz");out.write_bytes(packed)
   artifacts.append(dict(name=name,raw=pin(raw),gzip=pin(packed),path=str(out)))
 save(H/"complete-artifacts.json",artifacts)
 print(json.dumps(dict(status=result["status"],artifacts=artifacts,native_executed=False,Torch_executed=False),sort_keys=True),flush=True)
raise SystemExit(int(failed))
