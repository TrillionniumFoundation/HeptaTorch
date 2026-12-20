"""Read-only complete source, projection, native product and original resource admission."""
import ast,gc,hashlib,importlib.util,json,re,stat,struct,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12576479,sha256="59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec")
ORIGINAL_PROJECTED=dict(bytes=11428116,sha256="91559e7eebfa014951a5babdb5d6e796a2896d26eb4cd766e8f40c800e2b5904")
PROJECTED=dict(bytes=11435500,sha256="d7e537a577afff8a7f5db8cbcfaf6f0a58dd0837db45d9656b14530e625df7ee")
PROJECTION_LOCK=dict(bytes=2889,sha256="8d13ac2cbea9993c80e0f601d2afb78adc29f7d22e1e6851fddf7c1c3f8c2600")
CANONICAL=dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
NATIVE=dict(bytes=13365248,sha256="616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff")
SOURCE_EVIDENCE={'bytes': 30304, 'sha256': '646316f949a9c2f1e079327fee394dd63f8f9e834eb873c6f317d33378da18b6'}
LINKER_DERIVATION={"all_original_compiler_object_module_stack_abi_and_process_predicates_preserved":True,"complete_original_source_inverse":True,"derived_sha256":"f0511f74fb857c0485cd30de6a97bc0218629177191c5ea4cce324f864f5281e","new_image_size_check_tightens_old_outer_input_size_check":True,"original_sha256":"1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e","schema":"heptatorch.linker-image16.portable-derivation.v1","selected_image_bytes":16777216,"selected_linker_sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68","unchanged_input_bytes":33554432,"unchanged_stack_bytes":8388608}
COMPOSER=dict(bytes=15823,sha256="c7a6bd1987cbe86df4c37e7ce496498f7b72c960b1ced9cf8e8702fb493f6375")
SOURCE_LOCK=dict(bytes=5904,sha256="12550ccb9bbef4db531eec58fd4ccba32768e89adbcb3fc910224ea849bcbaea")
BASIS_LOCK=dict(bytes=18272,sha256="4477e4713ad03130216bf253cf2a51e093073f1d8bba8d11b198608fc136fb65")
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
CONTROLLERS={'source-lock.json': {'bytes': 583, 'sha256': '2be393e564bfe3679d9265057f8d5256a5b153b8232e637b232df091cb79ada2'}, 'build-inverse.json': {'bytes': 1373, 'sha256': '185604439412c0e0d47e55353ab9639bcaca45ea8ddae8de94b125fd8cea7772'}, 'build.py': {'bytes': 6835, 'sha256': 'a86096f7332f54073b8ee26b57c3fb26638f78a27af60f8af7601128b6b243d8'}, 'basis-build.py': {'bytes': 6835, 'sha256': 'cb9503b2cfc919ed3314e4f5a542028c549e66d613dafc00fbeff8856f163c6a'}}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def explicit_functions(raw,source_package,read):
 tree=ast.parse(raw);names={"need","pin","inverse","exact_definitions","checked_math","ad_original_controls","verify_joint","joint_controls"};constants={"PARENT","METADATA","AD","STEP","HEADER"}
 selected=[];function_pins={}
 for n in tree.body:
  if isinstance(n,ast.FunctionDef)and n.name in names:
   selected.append(n);function_pins[n.name]=pin(ast.get_source_segment(raw,n).encode())
  elif isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id in constants:selected.append(n)
 need(set(function_pins)==names and len(selected)==13,"whole exact eight source verifier functions and five fixed constants")
 env=dict(hashlib=hashlib,re=re,sys=sys,ast=ast,HERE=source_package,read=read)
 exec(compile(ast.fix_missing_locations(ast.Module(body=selected,type_ignores=[])),"<whole-frozen3836-source-verifier-functions>","exec"),env)
 return types.SimpleNamespace(**env),function_pins
def original_adapter_controls(adapter,raw,P,B,parent,original,candidate,owners,rng,removed,canonical,roots,added):
 tree=ast.parse(raw);fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="project")
 start=next(i for i,n in enumerate(fn.body)if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="refused")
 stop=next(i for i,n in enumerate(fn.body)if i>start and isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Attribute)and n.value.func.attr=="write_bytes"and isinstance(n.value.func.value,ast.BinOp)and isinstance(n.value.func.value.right,ast.Constant)and n.value.func.value.right.value=="aggregate.hepta")
 nodes=fn.body[start:stop];need(len(nodes)>=10 and isinstance(nodes[1],ast.FunctionDef)and nodes[1].name=="negative","complete original adapter refusal block")
 core,_,_,_,reached,_,augmented=adapter.augmented_closure(P,B,parent,owners,rng,roots)
 names={name for module,name in augmented if module=="core"}
 env=dict(adapter.__dict__,P=P,B=B,inputs=dict(source=parent,owners=owners,rng03=rng,canonical=canonical),original=original,candidate=candidate,removed=removed,policy=dict(additional_roots=roots),added=added,core=core,names=names)
 exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),"<complete-original-retain800-refusal-block>","exec"),env)
 block="\n".join(raw.splitlines()[nodes[0].lineno-1:nodes[-1].end_lineno])+"\n"
 return dict(controls=env["refused"],whole_original_AST_block=pin(block.encode()),unchanged_original_control_code=True)
def admit(source_root,build_root,basis,read,*,source_package=None):
 source_root=Path(source_root).resolve(strict=True);build_root=Path(build_root).resolve(strict=True);basis=Path(basis).resolve(strict=True)
 source_package=Path(source_package).resolve(strict=True)if source_package is not None else None
 ledger={};cache={};complete_content={}
 def R(path,want=None,mode=0o644):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,"regular single-link exact-mode input "+str(path))
  b=read(path);need(type(b)is bytes and ident(s)==ident(path.lstat())and len(b)==s.st_size,"whole stable callback read "+str(path))
  if isinstance(want,str):need(pin(b)["sha256"]==want,"whole expected SHA")
  elif want is not None:need(pin(b)=={k:want[k]for k in("bytes","sha256")},"whole expected input "+str(path))
  row=dict(**pin(b),mode=mode,physical=ident(s));key=str(path.resolve())
  if key in ledger:need(ledger[key]==row and cache[key]==b,"same whole input throughout")
  content_key=(row["bytes"],row["sha256"])
  if content_key in complete_content:
   previous=complete_content[content_key];need(previous==b,"complete bytes equal before immutable-object sharing");b=previous
  else:complete_content[content_key]=b
  ledger[key]=row;cache[key]=b;return b
 def module(path,name,want=None):
  R(path,want);return load(path,name)
 def receipt(record,seconds):
  need(record["started"]and record["exit_code"]==0 and record["stdout_EOF"]and record["stderr_EOF"]and record["stderr_bytes"]==0 and record["timeout_seconds"]==seconds and not any(record.get(k)for k in BAD),"complete original process terminal and budget")
 def whole_inverse(before,after,d):
  need(pin(before)==d["original"]and pin(after)==d["derived"],"whole native inverse identities")
  current=before
  for e in d["changes"]:
   a=e["before"].encode();b=e["after"].encode();need(current.count(a)==e["count"],"whole native forward count");current=current.replace(a,b)
  need(current==after,"whole native forward equality")
  for e in reversed(d["changes"]):
   a=e["before"].encode();b=e["after"].encode();need(current.count(b)==e["count"],"whole native reverse count");current=current.replace(b,a)
  need(current==before,"whole original native controller recovered")
 need(NATIVE is not None,"actual3838 native pin must be frozen before admission")
 package_checker=module(HERE/"source_check.py","joint3838_complete_admission_source_check");package_info=package_checker.validate()
 for name,want in package_info["files"].items():R(HERE/name,want)
 binding_raw=R(build_root.parent/"portable-admission-inputs.json");binding=json.loads(binding_raw)
 if source_package is None:source_package=Path(binding["roots"]["source_package"]).resolve(strict=True)
 E=module(HERE/"source_evidence.py","joint3838_complete_source_capacity_reader",SOURCE_EVIDENCE)
 roots=E.context(binding,source_root,build_root,basis,source_package)
 def ordinary_callback(path):
  mode=stat.S_IMODE(Path(path).lstat().st_mode);need(mode in(0o644,0o500),"original ordinary/executable callback modes");return R(Path(path),mode=mode)
 parent_admission_source=roots["previous_admission_package"]/"admission.py"
 need(R(parent_admission_source,dict(bytes=41767,sha256="36de226adaf5ee76c4299099d112ce4ee4bbf982d58ebdbc33b6720234756a28"))==R(HERE/"basis3837/admission.py"),"entire frozen portable3837 parent reader at its actual source path")
 L=module(parent_admission_source,"joint3838_complete_original3837_reader")
 legacy=L.admit(roots["previous_source_root"],roots["previous_build_root"],basis,ordinary_callback,source_package=roots["previous_source_package"])
 gc.collect()
 need(legacy["source"]==E.PREVIOUS and legacy["native"]==L.NATIVE and legacy["units"]==31 and legacy["products_per_side"]==66 and legacy["processes"]==64 and legacy["original_limits"]==LIMITS,"entire actual3837 parent source/cold admission")
 legacy_raw=R(roots["previous_admission_report"],binding["reports"]["previous_admission"])
 need(json.loads(legacy_raw)==dict(legacy,audit=dict(process_attempts=0,Torch_import_attempts=0))and(json.dumps(dict(legacy,audit=dict(process_attempts=0,Torch_import_attempts=0)),sort_keys=True,indent=2,allow_nan=False)+"\n").encode()==legacy_raw,"entire standalone parent report and explicit original CLI audit field")
 source_request=json.loads(R(roots["source_request"],binding["reports"]["source_request"]));source_argv=source_request["argv"]
 need(len(source_argv)==19 and source_argv[5::2]==["--parent","--parent-source-package","--joint-package","--incoming-package","--verifier-package","--parent-admission-original","--output"],"entire current source producer arguments")
 source_args=dict(zip(source_argv[5::2],source_argv[6::2],strict=True));parent_source_package=Path(source_args["--parent-source-package"]).resolve(strict=True)
 G,g_functions=explicit_functions(R(parent_source_package/"compose.py",COMPOSER).decode(),parent_source_package,R)
 need(g_functions==legacy["frozen_source_functions"],"complete unchanged original source verifier functions")
 checkers=parent_source_package/"basis/metadata3815/checkers"
 D=module(checkers/"basis-dense-builder.py","joint3838_original_dense",dict(bytes=18770,sha256="46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"))
 C=module(checkers/"basis-source-checker.py","joint3838_original_grammar");S=module(checkers/"basis-ssa-slot-checker.py","joint3838_original_ssa")
 projection_root=roots["projection_package"].resolve(strict=True);canonical_path=roots["canonical"].resolve(strict=True);preflight_path=roots["preflight"]
 evidence=E.admit(source_root,source_package,projection_root,preflight_path,basis,canonical_path,ordinary_callback,binding=binding,previous=legacy,math=(G,g_functions,D,C,S))
 evidence_raw=(json.dumps(evidence,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();gc.collect()
 candidate=R(source_root/"joint3838/aggregate.hepta",SOURCE);current_checks=evidence["source_checks"]
 source_projections=dict(source=SOURCE,previous=E.PREVIOUS,parent=E.PARENT,both_component_projections_whole_equal=evidence["whole_component_and_parent_inverses"],whole_parent_source_inverse=True,original_parent_projections=legacy["source_projections"])
 metadata_inverse=legacy["original_metadata_composer_inverse"];step_effect_inverse=legacy["original_step_effect_inverse"];fixed_semantics=legacy["original_fixed_Torch_AST_semantics"];ad_controls=legacy["original_AD_controls"];joint_controls=legacy["joint_controls"]
 basis_record=json.loads(R(HERE/"basis3837/basis-lock.json",BASIS_LOCK))
 need(len(basis_record["files"])==88 and basis_record["package_files"]==86 and basis_record["toolchain_files"]==2,"complete original88 basis")
 for row in basis_record["files"]:R(basis/row["path"],row,row["mode"])
 need({p.relative_to(basis).as_posix()for p in(basis/"package").rglob("*")if p.is_file()}=={r["path"]for r in basis_record["files"]if r["path"].startswith("package/")},"whole original86 package population")
 need({p.relative_to(basis).as_posix()for p in(basis/"inputs/toolchain").rglob("*")if p.is_file()}=={r["path"]for r in basis_record["files"]if r["path"].startswith("inputs/toolchain/")},"whole original two tools")
 control=build_root.parent/"control";intent=json.loads(R(control/"request-intent.json",binding["reports"]["native_request"]));terminal=json.loads(R(control/"terminal.json",binding["reports"]["native_terminal"]));receipt(terminal,1200)
 need(json.loads(R(control/"runner.json"))==terminal,"entire actual original direct-builder supervision record")
 outer_argv=terminal["argv"];need(len(outer_argv)==19 and outer_argv[1:4]==["-I","-S","-B"]and Path(outer_argv[0]).is_absolute(),"entire original paired-builder argv")
 controller_root=Path(outer_argv[4]).parent;compiler=basis/"inputs/toolchain/stack-module-compiler";linker=basis/"inputs/toolchain/stack-linker-session"
 for name,want in CONTROLLERS.items():R(controller_root/name,want)
 need(not any(p.is_symlink()for p in controller_root.rglob("*"))and{p.relative_to(controller_root).as_posix()for p in controller_root.rglob("*")if p.is_file()}==set(CONTROLLERS),"complete four actual3838 builder sources")
 native_lock=json.loads(R(controller_root/"source-lock.json"))
 need(native_lock["schema"]=="heptatorch.joint3838.native-builder-source.v1"and{r["path"]for r in native_lock["files"]}==set(CONTROLLERS)-{"source-lock.json"}and len(native_lock["files"])==3,"entire actual builder source lock")
 for row in native_lock["files"]:need({k:row[k]for k in("bytes","sha256")}==CONTROLLERS[row["path"]]and row["mode"]==0o644,"entire actual native source row")
 whole_inverse(R(controller_root/"basis-build.py"),R(controller_root/"build.py"),json.loads(R(controller_root/"build-inverse.json")))
 previous_outer=json.loads(R(roots["previous_build_root"].parent/"report.json"));previous_builder=Path(previous_outer["process"]["argv"][4])
 need(R(controller_root/"basis-build.py")==R(previous_builder),"whole original3837 paired builder preserved")
 expected_argv=[outer_argv[0],"-I","-S","-B",str(controller_root/"build.py"),"--source",str(source_root/"joint3838/aggregate.hepta"),"--base",str(basis),"--projection-package",str(projection_root),"--canonical-source",str(canonical_path),"--compiler",str(compiler),"--linker",str(linker),"--output",str(build_root)]
 need(outer_argv==expected_argv,"exact entire direct paired-builder invocation")
 need(intent==dict(argv=outer_argv,cwd=str(build_root.parent),timeout_seconds=1200,original_supervisor=dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")),"entire actual tighter1200 outer request under original3600 ceiling")
 R(parent_source_package/"basis-process.py",intent["original_supervisor"])
 for channel in("stdout","stderr"):R(control/("runner."+channel),dict(bytes=terminal[channel+"_bytes"],sha256=terminal[channel+"_sha256"]))
 pair=json.loads(R(build_root/"paired.json",binding["reports"]["paired"]))
 need(pair["schema"]=="heptatorch.joint3838-retain800.paired-native.v1"and pair["status"]=="PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY"and pair["source"]==SOURCE and pair["projected_source"]==PROJECTED and pair["native"]==NATIVE,"exact actual source and paired image")
 need(pair["projection_package"]==PROJECTION_LOCK and pair["canonical"]==CANONICAL,"whole projection and original800 identities")
 need(pair["products_count"]==len(pair["products"])==66 and pair["all_products_whole_bytes_and_modes_identical"]and pair["original_phase_timeout_seconds"]==1200 and pair["original_native_image_limit_bytes"]==16777216 and pair["all_inputs_unchanged"],"all original paired build predicates")
 for name,want in pair["inputs"].items():R(Path(name),want,0o500 if Path(name)in(compiler,linker)else 0o644)
 adapter_lock=json.loads(R(projection_root/"source-lock.json",PROJECTION_LOCK))
 need(len(adapter_lock["files"])==13 and {p.relative_to(projection_root).as_posix()for p in projection_root.rglob("*")if p.is_file()}=={r["path"]for r in adapter_lock["files"]}|{"source-lock.json"} and not any(p.is_symlink()for p in projection_root.rglob("*")),"closed14 retained projection package")
 for row in adapter_lock["files"]:R(projection_root/row["path"],row)
 canonical=R(canonical_path,CANONICAL)
 adapter=module(projection_root/"project.py","admit3836_retained_original800")
 need(adapter.check_package(PROJECTION_LOCK["sha256"])==PROJECTION_LOCK,"complete unchanged retained-projection source gate")
 policy=json.loads(R(projection_root/"policy.json"))
 frozen=basis/"package/capacity/frozen-builder/tools/current_runtime";support=frozen/"integrated_is_set_to1317_v1"
 rng=R(support/"rng03.hepta");owners=R(support/"owners.hepta");project=module(basis/"package/project.py","admit3836_original_project")
 need(R(projection_root/"basis-project.py")==R(basis/"package/project.py"),"whole preserved original projector")
 reachable=build_root/"reachable";old_root=reachable/"original-project"
 original_projected=R(old_root/"aggregate.hepta",ORIGINAL_PROJECTED);old_report=json.loads(R(old_root/"report.json"))
 removed={name:R(old_root/"removed"/(name+".hepta"),w)for name,w in old_report["removed"].items()}
 need({p.name for p in(old_root/"removed").iterdir()}=={n+".hepta"for n in removed},"all original206 removed complete bodies")
 projection=project.verify(D,candidate,original_projected,owners,rng,removed)
 need(old_report["source"]==SOURCE and old_report["projected"]==ORIGINAL_PROJECTED and old_report["proof"]==projection and old_report["negative_controls"]==["remove-publicly-reachable-body","discard-missing-original","alter-retained-body","reinsert-unreachable-body","mutate-removal-body"],"entire unchanged original projection and all five refusals")
 projected=R(reachable/"aggregate.hepta",PROJECTED);project_report=json.loads(R(reachable/"report.json"));inverse_raw=R(reachable/"inverse.json",project_report["inverse"]);inverse=json.loads(inverse_raw)
 added={name:R(reachable/"added"/(name+".hepta"),row)for name,row in inverse["added"].items()}
 need(set(added)=={"conv_no_grad_forward","conv_term_forward"}and {p.name for p in(reachable/"added").iterdir()}=={n+".hepta"for n in added},"exact two original800 retained definitions")
 retained=adapter.verify(project,D,candidate,original_projected,projected,owners,rng,removed,canonical,policy["additional_roots"],added)
 core=D.parse_source(candidate)["definitions"];expected_inverse=dict(schema="heptatorch.original800.two-layer-projection-inverse.v1",parent=SOURCE,original_projection=ORIGINAL_PROJECTED,candidate=PROJECTED,original_order=list(core),candidate_order=list(D.parse_source(projected)["definitions"]),added={n:dict(**pin(b),body=b.decode("ascii"))for n,b in added.items()},original_removed={n:pin(b)for n,b in removed.items()},original_removed_files_directory="original-project/removed",original_projection_file="original-project/aggregate.hepta",first_whole_inverse=True,second_whole_inverse=True,proof=retained)
 need(inverse==expected_inverse,"entire recorded two-layer projection inverse and all original bodies")
 need(retained["original800_functions"]==800 and retained["original800_missing"]==[]and retained["candidate_functions"]==3634 and retained["original_projector_reinsertion_refusal"]=="retain exactly the complete reachable core closure","original800 membership plus unchanged original reinsertion refusal")
 retained_controls=original_adapter_controls(adapter,R(projection_root/"project.py").decode(),project,D,candidate,original_projected,projected,owners,rng,removed,canonical,policy["additional_roots"],added)
 need(project_report["schema"]=="heptatorch.original800.explicit-retained-projection.v1"and project_report["status"]=="PASS_ORIGINAL_PROJECT_AND_EXPLICIT800_CLOSURE_SOURCE_ONLY"and project_report["source"]==SOURCE and project_report["original_projection"]==ORIGINAL_PROJECTED and project_report["projected"]==PROJECTED and project_report["source_lock"]==PROJECTION_LOCK and project_report["policy"]==pin(R(projection_root/"policy.json"))and project_report["proof"]==retained,"complete actual retained original800 source report")
 need(project_report["original_project_report"]==pin(R(old_root/"report.json"))and project_report["original_negative_controls"]==old_report["negative_controls"]and project_report["adapter_negative_controls"]==retained_controls["controls"]and len(retained_controls["controls"])==6,"whole original5 and exact adapter6 controls")
 execution=project_report["original_project_execution"]
 need(execution==dict(mode="complete_original_main_in_same_checked_process",argv=[str(projection_root/"basis-project.py"),"--source",str(source_root/"joint3838/aggregate.hepta"),"--source-sha256",SOURCE["sha256"],"--output",str(old_root),"--builder",str(support/"build_portable.py")],exit_code=0,stdout=pin(R(reachable/"original-project.stdout")),stderr=pin(R(reachable/"original-project.stderr")),original_source_rewritten=False,original_globals_patched=False)and execution["stderr"]["bytes"]==0,"entire unchanged original main invocation and complete streams")
 named_inputs=dict(source=source_root/"joint3838/aggregate.hepta",builder=support/"build_portable.py",canonical=canonical_path,project=projection_root/"basis-project.py",policy=projection_root/"policy.json",owners=support/"owners.hepta",rng03=support/"rng03.hepta")
 need(project_report["inputs"]=={n:dict(path=str(p),**pin(R(p)))for n,p in named_inputs.items()},"every whole explicitly bound adapter input")
 expected_pair_inputs={source_root/"joint3838/aggregate.hepta",projection_root/"project.py",basis/"package/capacity/partition.py",support/"build_portable.py",frozen/"linker_image16_v1/portable.py",compiler,linker,support/"rng03.hepta",support/"owners.hepta",canonical_path,projection_root/"source-lock.json"}|{projection_root/r["path"]for r in adapter_lock["files"]}
 need(set(pair["inputs"])==set(map(str,expected_pair_inputs))and len(expected_pair_inputs)==23,"all23 complete paired producer inputs")
 current_input_union=set(pair["inputs"])|{str(controller_root/n)for n in CONTROLLERS}|{str(basis/r["path"])for r in basis_record["files"]}|set(evidence["physical_inputs"])
 need(current_input_union<=set(ledger),"all complete current direct producer/source/capacity inputs actually read")
 preflight_raw=R(preflight_path,evidence["preflight"]);preflight=json.loads(preflight_raw)
 supervised_preflight_raw=R(preflight_path.parent.parent/"report.json",evidence["supervised_preflight"]);supervised_preflight=json.loads(supervised_preflight_raw)
 E.validate_preflight(preflight,supervised_preflight,expected_preflight=evidence["preflight"])
 need(evidence["all_inputs_unchanged"]and evidence["all_original800_in_actual_partition"]and evidence["old_admit_status_proof_reexecuted"]and evidence["whole_source_checks_reexecuted"],"complete3838 source/readonly/retained800 controls executed")

 gc.collect()
 partition_root=build_root/"partition";partition_raw=R(partition_root/"partition.json");partition_record=json.loads(partition_raw);manifest_raw=R(partition_root/"manifest.json");manifest=json.loads(manifest_raw)
 need(manifest["name"]=="original35_joint3836_retain800_v1"and len(manifest["units"])==31,"original31 source units")
 X=module(basis/"package/capacity/partition.py","admit3836_original_capacity");O=module(support/"partition_portable.py","admit3836_original_partition")
 _,derivation=X.derive(R(support/"partition_portable.py"));need(derivation==json.loads(R(basis/"package/capacity/partition-inverse.json")),"entire original partition source inverse")
 complete_units,capacity=X.pack(projected,rng,owners,"retain800v1",D,O.partition)
 capacity["complete_original_partition_source_inverse"]=True;capacity["partition_derivation"]=derivation
 need(all(type(row)is tuple and len(row)==2 and all(type(n)is int for n in row)for row in capacity["boundaries"]),"original planner returns integer tuple boundaries")
 capacity["boundaries"]=[list(row)for row in capacity["boundaries"]]
 need(capacity==partition_record["partition_capacity"]and capacity["external_call_sites"]==31568 and capacity["global_patch_capacity"]==32768 and capacity["conservative_instruction_ceiling"]==7000 and len(complete_units)==31,"whole current packing under all original capacity limits")
 for (name,raw),entry in zip(complete_units,manifest["units"],strict=True):
  need(entry["name"]==name and R(partition_root/entry["path"],entry["sha256"])==raw,"every complete unit regenerated")
 P=module(frozen/"linker_input32_v1/portable.py","admit3836_original_portable_source")
 runtime,units,summary=P.check_sources(manifest,partition_root,R)
 need(runtime==projected and summary["units_planned"]==31 and summary["complete_core_bodies_matched"]==3634,"complete original runtime/unit/ABI/DAG checks")
 I=module(basis/"package/capacity/frozen-builder/tools/stack_budget/inspect_stack.py","admit3836_original_stack")
 expected_products={"runtime.hepta","heptatorch","link.request.bin","manifest.json"}|{entry["name"]+ext for entry,_,_ in units for ext in(".hepta",".o")}
 product_rows={r["path"]:r for r in pair["products"]};need(set(product_rows)==expected_products and len(expected_products)==66,"closed all66 native products")
 for name,row in product_rows.items():
  mode=0o500 if name=="heptatorch"else 0o644;need(row["mode"]==mode,"original executable and data product modes")
  first=R(build_root/"native-first"/name,row,mode);second=R(build_root/"native-second"/name,row,mode)
  need(first==second,"whole paired native product bytes")
 need({r["path"]for r in pair["build_reports"]}=={"native-first/build.json","native-second/build.json"}and len(pair["build_reports"])==2,"two complete build reports")
 sides=[]
 for side in("native-first","native-second"):
  directory=build_root/side;build_raw=R(directory/"build.json");report=json.loads(build_raw)
  actual_names={p.relative_to(directory).as_posix()for p in directory.rglob("*")if p.is_file()}
  expected_names=expected_products|{"build.json","link.stderr","toolchain/stack-module-compiler","toolchain/stack-linker-session"}|{entry["name"]+".stderr"for entry,_,_ in units}
  need(actual_names==expected_names and len(actual_names)==101 and not any(p.is_symlink()for p in directory.rglob("*")),"all101 original native files and no extra members")
  need(R(directory/"runtime.hepta")==projected and R(directory/"manifest.json")==manifest_raw,"entire native copies of original source and manifest")
  expected_inputs={partition_root/"manifest.json",partition_root/"runtime.hepta",compiler,linker,frozen/"linker_image16_v1/native-lock.json",frozen/"linker_image16_v1/portable.py",frozen/"linker_input32_v1/portable.py",basis/"package/capacity/frozen-builder/tools/stack_budget/inspect_stack.py"}|{partition_root/entry["path"]for entry,_,_ in units}
  need(set(report["inputs"])==set(map(str,expected_inputs))and len(expected_inputs)==39 and report["manifest_sha256"]==pin(manifest_raw)["sha256"],"complete39 original build inputs")
  need(report["status"]=="PASS_NATIVE_BUILD_ONLY"and report["link_exit"]==0 and report["all_inputs_unchanged"]and report["objects_reused"]is False and report["limits"]==LIMITS,"all14 exact original build limits")
  need(report["units_planned"]==len(report["units"])==31 and len(report["processes"])==32 and dict(bytes=report["native_bytes"],sha256=report["native_sha256"])==NATIVE and report["native_bytes"]<=LIMITS["image_bytes"],"all compiler/linker process and image counts")
  for name,value in summary.items():need(report[name]==value,"complete original source summary field "+name)
  objects=[];views=[]
  for (entry,unit,parsed),observed,proc in zip(units,report["units"],report["processes"][:-1],strict=True):
   name=entry["name"];obj=R(directory/(name+".o"),dict(bytes=observed["object_bytes"],sha256=observed["object_sha256"]))
   need(len(obj)<=LIMITS["object_bytes"]and len(obj)>=64 and obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",obj,16)[0]==1 and struct.unpack_from("<H",obj,18)[0]==62,"whole original x86-64 object limits")
   need(R(directory/(name+".hepta"))==unit,"whole compiled unit input")
   need(observed==dict(name=name,source_sha256=pin(unit)["sha256"],object_sha256=pin(obj)["sha256"],object_bytes=len(obj),functions=parsed["functions"],blocks=parsed["blocks"],instructions=parsed["instructions"],compiler_exit=0,compiler_stderr_bytes=0),"whole compiled unit receipt")
   need(proc["name"]==name and proc["started"]and proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]and proc["stderr_bytes"]==0 and proc["stderr_sha256"]==hashlib.sha256(b"").hexdigest()and not proc.get("timed_out")and proc["input_bytes"]==len(unit)and proc["input_sha256"]==pin(unit)["sha256"]and proc["stdout_bytes"]==len(obj)and proc["stdout_sha256"]==pin(obj)["sha256"],"complete actual compiler terminal")
   need(R(directory/(name+".stderr"),dict(bytes=0,sha256=hashlib.sha256(b"").hexdigest()))==b"","complete empty compiler stderr")
   objects.append(obj);views.append(I.inspect(unit,obj))
  budget=I.longest(views);need(report["stack"]=={k:v for k,v in budget.items()if k!="per_function_path_bytes"}and budget["maximum_path_bytes"]<=LIMITS["stack_path_bytes"]and budget["required_stack_bytes"]<=LIMITS["stack_bytes"]and budget["reserved_helper_and_startup_bytes"]==4096,"whole original object-derived stack budget")
  link_request=b"HIACGS01"+struct.pack("<3Q",31,4,0)+b"step"+b"".join(struct.pack("<Q",len(obj))+obj for obj in objects)
  need(len(link_request)<=LIMITS["link_bytes"]and R(directory/"link.request.bin")==link_request,"whole original linker frame and every original object")
  image=R(directory/"heptatorch",pair["native"],0o500);need(image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",image,16)[0]==2 and struct.unpack_from("<H",image,18)[0]==62 and len(image)<=LIMITS["image_bytes"],"whole executable and original image limit")
  proc=report["processes"][-1];need(proc["name"]=="link"and proc["started"]and proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]and proc["stderr_bytes"]==0 and proc["stderr_sha256"]==hashlib.sha256(b"").hexdigest()and not proc.get("timed_out")and proc["input_bytes"]==len(link_request)and proc["input_sha256"]==pin(link_request)["sha256"]and proc["stdout_bytes"]==len(image)and proc["stdout_sha256"]==pin(image)["sha256"],"complete actual link terminal")
  need(R(directory/"link.stderr")==b"","whole empty link stderr")
  for tool in("stack-module-compiler","stack-linker-session"):need(R(directory/"toolchain"/tool,mode=0o500)==R(basis/"inputs/toolchain"/tool,mode=0o500),"entire copied native tool identity and mode")
  for name,want in report["inputs"].items():R(Path(name),want,0o500 if Path(name)in(compiler,linker)else 0o644)
  need(report["compiler_sha256"]==pin(R(compiler,mode=0o500))["sha256"]and report["linker_sha256"]==pin(R(linker,mode=0o500))["sha256"],"fixed original tool receipt pins")
  need(report["linker_image16_derivation"]==LINKER_DERIVATION and report["stack_inspector_sha256"]=="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92","entire original linker image16 derivation and stack inspector")
  need(any(r["path"]==side+"/build.json"and {k:r[k]for k in("bytes","sha256")}==pin(build_raw)for r in pair["build_reports"]),"whole build report joined to pair")
  sides.append(dict(side=side,units=31,products=66,processes=32,stack=report["stack"],native=pin(image),report=pin(build_raw)))
 phases=[]
 def phase_arguments(destination):
  args={
   "project":[projection_root/"project.py","--source",source_root/"joint3838/aggregate.hepta","--source-sha256",SOURCE["sha256"],"--builder",support/"build_portable.py","--output",destination/"reachable","--canonical-source",canonical_path,"--expected-source-lock-sha256",PROJECTION_LOCK["sha256"]],
   "partition":[basis/"package/capacity/partition.py","--runtime",destination/"reachable/aggregate.hepta","--rng",support/"rng03.hepta","--owners",support/"owners.hepta","--name","original35_joint3836_retain800_v1","--prefix","retain800v1","--output",destination/"partition"]}
  for side in("native-first","native-second"):args[side]=[frozen/"linker_image16_v1/portable.py","--manifest",destination/"partition/manifest.json","--source-root",destination/"partition","--compiler",compiler,"--linker",linker,"--output",destination/side]
  return args
 phase_args=phase_arguments(build_root)
 preflight_phases=[supervised_preflight["terminal"]];preflight_root=preflight_path.parent;supervised_root=preflight_root.parent;supervised_control=supervised_root/"control"
 original_preflight_request=json.loads(R(projection_root.parent/"original-supervisor-request.json",binding["reports"]["projection_supervisor_request"]))
 original_preflight_argv=original_preflight_request["argv"]
 need(len(original_preflight_argv)==15 and original_preflight_argv[1:4]==["-I","-S","-B"]and original_preflight_argv[5::2]==["--source","--basis","--canonical-source","--expected-source-lock-sha256","--output"],"entire actual preflight wrapper invocation")
 preflight_canonical=Path(original_preflight_argv[10]);need(R(preflight_canonical,CANONICAL)==R(canonical_path,CANONICAL),"entire separately identified original800 preflight/native files")
 expected_preflight_wrapper=[original_preflight_argv[0],"-I","-S","-B",str(projection_root/"run_supervised.py"),"--source",str(source_root/"joint3838/aggregate.hepta"),"--basis",str(basis),"--canonical-source",str(preflight_canonical),"--expected-source-lock-sha256",PROJECTION_LOCK["sha256"],"--output",str(supervised_root)]
 need(original_preflight_request==dict(argv=expected_preflight_wrapper,outer_timeout_seconds=3600,original_phase_seconds=1200),"complete original supervised preflight request")
 preflight_argv=[original_preflight_argv[0],"-I","-S","-B",str(projection_root/"preflight.py"),"--source",str(source_root/"joint3838/aggregate.hepta"),"--basis",str(basis),"--canonical-source",str(preflight_canonical),"--expected-source-lock-sha256",PROJECTION_LOCK["sha256"],"--output",str(preflight_root)]
 receipt(supervised_preflight["terminal"],1200)
 need(supervised_preflight["terminal"]["argv"]==preflight_argv,"whole actual source/capacity supervisor argv")
 intent=json.loads(R(supervised_control/"request-intent.json"))
 need(intent==dict(argv=preflight_argv,cwd=str(supervised_root),timeout_seconds=1200,source_lock=PROJECTION_LOCK),"entire original source supervisor request")
 need(json.loads(R(supervised_control/"terminal.json"))==supervised_preflight["terminal"]==json.loads(R(supervised_control/"runner.json")),"two complete source supervisor terminal records")
 for channel in("stdout","stderr"):R(supervised_control/("runner."+channel),dict(bytes=supervised_preflight["terminal"][channel+"_bytes"],sha256=supervised_preflight["terminal"][channel+"_sha256"]))
 need(supervised_preflight["terminal"]["stderr_bytes"]==0,"complete original source supervisor stderr")
 for name in("project","partition","native-first","native-second"):
  folder=build_root/(name+"-control");request=json.loads(R(folder/"request.json"));terminal=json.loads(R(folder/"terminal.json"))
  need(request["timeout_seconds"]==terminal["timeout_seconds"]==1200 and request["env"]=={"PATH":""}and terminal["name"]==name and terminal["returncode"]==0 and terminal["both_eof"]and terminal["args"]==request["argv"],"whole original phase request and budget")
  need(request["argv"]==[outer_argv[0],"-I","-S","-B",*map(str,phase_args[name])],"whole original phase argv and actual inputs")
  for channel in("stdout","stderr"):R(folder/(channel+".bin"),terminal[channel])
  need(terminal["stderr"]["bytes"]==0,"complete clean original phase stderr")
  phases.append(terminal);need(json.loads(R(build_root/("phases-through-"+name+".json")))==phases,"complete phase prefix chain")
 expected_stdout=b"".join((json.dumps(t,sort_keys=True)+"\n").encode()for t in phases)+(json.dumps({k:v for k,v in pair.items()if k not in("products","inputs")},sort_keys=True)+"\n").encode()
 need(R(control/"runner.stdout")==expected_stdout,"entire original paired controller stdout")
 for path,want in list(ledger.items()):R(Path(path),want,want["mode"])
 return dict(schema="heptatorch.joint3838-retain800.complete-read-only-portable-native-admission.v1",status="PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION",source=SOURCE,projected_source=PROJECTED,native=pair["native"],source_projections=source_projections,source_checks=current_checks,original_metadata_composer_inverse=metadata_inverse,original_step_effect_inverse=step_effect_inverse,original_fixed_Torch_AST_semantics=fixed_semantics,original_AD_controls=ad_controls,joint_controls=joint_controls,frozen_source_functions=g_functions,whole_reachability_projection=projection,retained_original800_projection=retained,retained_projection_inverse=pin(inverse_raw),complete_preflight=pin(preflight_raw),original_preflight_phases=preflight_phases,original_retained_adapter_controls=retained_controls,external_call_sites=31568,original_global_patch_capacity=32768,units=31,products_per_side=66,processes=64,original_limits=LIMITS,original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600,actual_outer_timeout_seconds=1200,actual_outer_profile="original-phase-supervised-direct-paired-builder",all_actual_modes_and_executable_bits_verified=True,full_original_linker_frames_reconstructed=True,whole_object_stack_recomputed=True,all_inputs_whole_bytes_and_identity_rechecked=True,sides=sides,inputs=ledger,complete3838_source_capacity_evidence=evidence,original_parent_admission=legacy,complete_source_capacity_evidence_pin=pin(evidence_raw),source_capacity_evidence_origin="computed_by_current_pure_admission_no_prebuild_evidence_file",portable_input_binding=pin(binding_raw),complete_portable_source_package=package_info,original_parent_admission_raw=pin(legacy_raw),complete_byte_cache_statistics=dict(paths=len(cache),unique_contents=len(complete_content),path_bytes=sum(len(b)for b in cache.values()),unique_bytes=sum(len(b)for b in complete_content.values()),all_sharing_required_whole_byte_equality=True),new_native_executed=False,Torch_executed=False,new_numeric_qualification_granted=False,original14_qualified=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
