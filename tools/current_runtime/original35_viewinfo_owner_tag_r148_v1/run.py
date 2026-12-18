import ast,copy,gzip,hashlib,importlib.util,json,os,shutil,stat,sys,textwrap,time,traceback,types
from pathlib import Path
H=Path(__file__).resolve().parent
S=json.loads((H/"spec.json").read_text())
SOURCE=Path(S["source"])
ROOT=H/"candidate"
SUFFIX=Path("tools/current_runtime/successor_admission")
HERE=ROOT/SUFFIX
inputs_log={}
result=dict(schema="heptatorch.original35.viewinfo-and-owner-tag-admission.r148.v1",status="RUNNING",stages=[],native_executed=False,Torch_executed=False,original35_numerically_qualified=False,full_pytorch_rewrite_complete=False)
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
 append=bind(H/"constructor-append.py",S["append"])
 new_constructor=original_constructor+append
 new_observer=original_observer
 for edit in S["observer_edits"]:
  before,after=edit["before"].encode(),edit["after"].encode()
  need(edit["count"]==1 and new_observer.count(before)==1 and after not in new_observer,"unique frozen observer adaptation")
  new_observer=new_observer.replace(before,after,1)
 need(pin(new_constructor)==S["derived_constructor"] and pin(new_observer)==S["derived_observer"],"entire predeclared derived code")
 restored=new_observer
 for edit in reversed(S["observer_edits"]):restored=restored.replace(edit["after"].encode(),edit["before"].encode(),1)
 need(restored==original_observer and new_constructor[:-len(append)]==original_constructor,"both whole source inverses")
 for path,raw in ((HERE/"constructor.py",new_constructor),(ROOT/"tests/current_runtime_original35/observer.py",new_observer)):
  ast.parse(raw,filename=str(path));path.write_bytes(raw)
 relative="tests/current_runtime_original35/observer.py"
 derivations=copy.deepcopy(old_derivations)
 row=derivations["files"][relative]
 need(row["derived_sha256"]==S["original_observer"]["sha256"]
      and row["original_sha256"]=="b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509","entire previously registered constructor observer chain")
 extra_stage=dict(schema="heptatorch.original35.viewinfo-root-admission-exact-edit.v1",original_sha256=S["original_observer"]["sha256"],derived_sha256=S["derived_observer"]["sha256"],replacements=S["observer_edits"],whole_file_inverse_exact=True,changed_definitions=["configure"],numeric_or_owner_predicates_changed=False)
 row["stages"].append(extra_stage);row["derived_sha256"]=S["derived_observer"]["sha256"]
 derivation_raw=enc(derivations);(HERE/"derivations.json").write_bytes(derivation_raw)
 reverse=copy.deepcopy(derivations);last=reverse["files"][relative]["stages"].pop()
 reverse["files"][relative]["derived_sha256"]=last["original_sha256"]
 need(reverse==old_derivations,"every previous derivation and all other observer records preserved")
 config=copy.deepcopy(old_config)
 helper="tools/current_runtime/successor_admission/constructor.py"
 need(config["helper_inputs"][helper]==S["original_constructor"]["sha256"],"original complete helper registered")
 config["helper_inputs"][helper]=S["derived_constructor"]["sha256"]
 config["derivations_sha256"]=pin(derivation_raw)["sha256"]
 configuration_raw=enc(config);(HERE/"run-config.json").write_bytes(configuration_raw)
 config_inverse=copy.deepcopy(config);config_inverse["helper_inputs"][helper]=old_config["helper_inputs"][helper];config_inverse["derivations_sha256"]=old_config["derivations_sha256"]
 need(config_inverse==old_config,"only helper identity and explicit observer inverse journal changed")
 save(H/"source-adaptation.json",dict(original_constructor=S["original_constructor"],derived_constructor=S["derived_constructor"],original_observer=S["original_observer"],derived_observer=S["derived_observer"],whole_constructor_append_inverse_exact=True,whole_observer_inverse_exact=True,original_derivations=pin(old_derivation_raw),derived_derivations=pin(derivation_raw),all_previous_derivations_preserved=True,one_added_stage=extra_stage,original_configuration=pin(old_config_raw),derived_configuration=pin(configuration_raw),all_other_configuration_fields_unchanged=True))
 raw=bind(HERE/"preflight_original.py",S["preflight"])
 tree=ast.parse(raw);main=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="main")
 wanted=("all_observer_inverses","original35_constructor","all_bound_inputs_unchanged")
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
 admission=ns["original35_constructor"]()
 record("unchanged-original35-constructor-gate",admission)
 original_binding=sys.modules["binding"]
 actual_build,bodies=original_binding.bind_build(build,digest,inputs)
 module=load(HERE/"constructor.py","viewinfo_r147_negative_controls")
 proof=admission["adaptation"]["owner800_constructor_transition"]
 names=("to_view_root_retain","to_view_base_node","to_view_base_release","node_retain","node_release","graph_reset")
 published=admission["adaptation"]["viewinfo_accounting"]["published_HIA_root_body_pins"]
 module.checked_viewinfo_roots(actual_build,bodies,published,names,proof)
 controls=[]
 def reject(label,mutate):
  arguments=[copy.deepcopy(actual_build),dict(bodies),dict(published),tuple(names),copy.deepcopy(proof)]
  mutate(arguments)
  try:module.checked_viewinfo_roots(*arguments)
  except (ValueError,AssertionError,KeyError) as error:controls.append(dict(name=label,rejected=True,error=str(error)));return
  raise ValueError("corruption accepted: "+label)
 reject("different-complete-root-body",lambda a:a[1].__setitem__("to_view_base_node",a[1]["to_view_base_node"]+b"\n"))
 reject("different-original-published-root",lambda a:a[2].__setitem__("to_view_base_node","0"*64))
 reject("different-native-build",lambda a:a[4].__setitem__("actual_native_sha256","0"*64))
 reject("incomplete-ViewInfo-inverse",lambda a:a[4]["actual_constructor_domain"]["ViewInfo_body_inverses"]["to_view_base_node"].__setitem__("whole_body_inverse_exact",False))
 reject("discarded-private-domain-branch",lambda a:a[4]["actual_constructor_domain"]["private_base_domain"].__setitem__("discarded_branches",1))
 reject("unproved-graph-reset-length",lambda a:a[4]["actual_constructor_domain"]["graph_reset_domain"].__setitem__("all_lengths_proved_by_induction",False))
 reject("changed-old-reset-alias",lambda a:a[1].__setitem__("softmin_protocol_previous_graph_reset",a[1]["softmin_protocol_previous_graph_reset"]+b"\n"))
 reject("missing-root-function",lambda a:a.__setitem__(3,a[3][:-1]))
 need(len(controls)==8,"all independent rejection controls")
 record("eight-root-admission-corruption-controls",dict(controls=controls,all_rejected=True,native_executed=False))
 observer=sys.modules["canonical_preflight_actual_original35_observer"]
 tag,tag_proof=module.checked_owner_source_tag(bodies,observer.source_tag)
 need(tag.decode()=="HTSINT02" and tag_proof["state_writes_in_complete_reader_closure"]==0,"actual tag and pure closure")
 tag_controls=[]
 for name in ("state_header","ua2019_state_header","getw","init_state"):
  corrupted=dict(bodies);corrupted[name]+=b"\n"
  try:module.checked_owner_source_tag(corrupted,observer.source_tag)
  except (ValueError,AssertionError,KeyError) as error:tag_controls.append(dict(changed_body=name,rejected=True,error=str(error)))
  else:raise ValueError("header corruption accepted: "+name)
 need(len(tag_controls)==4,"all four header-body rejection controls")
 record("four-owner-header-corruption-controls",dict(controls=tag_controls,all_rejected=True,header_source_proof=tag_proof,native_executed=False))
 record("all-bound-original-inputs-unchanged",ns["all_bound_inputs_unchanged"]())
 result.update(status="PASS_ORIGINAL206_INVERSES_AND_VIEWINFO_CONSTRUCTOR_SOURCE_GATE",source_sha256=profile["source_sha256"],native_sha256=profile["native_sha256"],original_observers=206,original_derived_inverse_chains=52,corruption_controls=8,header_corruption_controls=4,all_original_observer_equations_unchanged=True,all_original84_word_predicates_unchanged=True)
except BaseException:
 failed=True;result.update(status="FAIL_VIEWINFO_SOURCE_ADMISSION_RETAINED",error=traceback.format_exc());print(result["error"],file=sys.stderr,flush=True)
finally:
 result["frozen_inputs"]=inputs_log
 persist()
 files=[]
 for p in sorted(H.glob("*.json")):
  if p.name in ("spec.json",):continue
  raw=p.read_bytes();files.append(dict(name=p.name,pin=pin(raw),text=raw.decode()))
 payload=enc(files);packed=gzip.compress(payload,compresslevel=9,mtime=0);(H/"complete-readback.json.gz").write_bytes(packed)
 meta=dict(status=result["status"],payload=pin(payload),gzip=pin(packed),path=str(H/"complete-readback.json.gz"),files=len(files),native_executed=False,Torch_executed=False);save(H/"readback-index.json",meta)
 print(json.dumps(meta,sort_keys=True),flush=True)
raise SystemExit(int(failed))
