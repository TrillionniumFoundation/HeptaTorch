"""Read-only complete source, projection, native product and original resource admission."""
import ast,gc,hashlib,importlib.util,json,re,stat,struct,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12572609,sha256="e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323")
ORIGINAL_PROJECTED=dict(bytes=11424246,sha256="52d14ff69ab1d4a8299d34e725817eadb8dd0652c82e34b5f39416ea480bab04")
PROJECTED=dict(bytes=11431630,sha256="3b92675823e87e04cac74fa1f1c321ee29563876efff8f685ff4a814d0381899")
PROJECTION_LOCK=dict(bytes=2889,sha256="ce9c7e1a07ddec2c76938a8e411bae20f69f79ef32130e3d2d674e635687bf25")
CANONICAL=dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
NATIVE=dict(bytes=13361152,sha256="c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25")
SOURCE_EVIDENCE={'bytes': 19034, 'sha256': 'b6f076bc2ab69fdd0968442eea6bb0936f8f90a6a0e1b23994660e7e5f002d19'}
LINKER_DERIVATION={"all_original_compiler_object_module_stack_abi_and_process_predicates_preserved":True,"complete_original_source_inverse":True,"derived_sha256":"f0511f74fb857c0485cd30de6a97bc0218629177191c5ea4cce324f864f5281e","new_image_size_check_tightens_old_outer_input_size_check":True,"original_sha256":"1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e","schema":"heptatorch.linker-image16.portable-derivation.v1","selected_image_bytes":16777216,"selected_linker_sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68","unchanged_input_bytes":33554432,"unchanged_stack_bytes":8388608}
COMPOSER=dict(bytes=15823,sha256="c7a6bd1987cbe86df4c37e7ce496498f7b72c960b1ced9cf8e8702fb493f6375")
SOURCE_LOCK=dict(bytes=5904,sha256="12550ccb9bbef4db531eec58fd4ccba32768e89adbcb3fc910224ea849bcbaea")
BASIS_LOCK=dict(bytes=18272,sha256="4477e4713ad03130216bf253cf2a51e093073f1d8bba8d11b198608fc136fb65")
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
CONTROLLERS={'basis-current-guard.py': {'bytes': 7357, 'sha256': 'bfc0b5e473b70bab7128551b6d57b74ba8ed34380809530548a557e28fbab993'}, 'basis-current-source-lock.json': {'bytes': 1594, 'sha256': '6dc4d2d0aa66c2d624ac3aa73393851a3b87c9230c87a581ea1875b41dc7efd6'}, 'basis-current-source_check.py': {'bytes': 6117, 'sha256': '3eae3efa7650cc2182fa8e3d4983fac6251507761dc0534ede966b96a12d0bad'}, 'basis-current-source_evidence.py': {'bytes': 17931, 'sha256': 'c9ef8fcec0e9d7a5b5847cad20619a2bea792b3d6ec21733a16f2c9709b45bc4'}, 'basis-lock.json': {'bytes': 18272, 'sha256': '4477e4713ad03130216bf253cf2a51e093073f1d8bba8d11b198608fc136fb65'}, 'basis-process.py': {'bytes': 9586, 'sha256': '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'}, 'basis-retain800-build.py': {'bytes': 6835, 'sha256': '048ca5bfae8b288e0f7c8e2ee667e05894396245149a7f7119f69870c9469643'}, 'basis-retain800-guard.py': {'bytes': 7059, 'sha256': '2db0815f12b04427ea5fedb2faa0f8ffc2a6d25d5ba5cd1abd7549141ff17b97'}, 'build-inverse.json': {'bytes': 1066, 'sha256': '1ac5d69b99f67af881348fd990ee71fa45f7627a5a5c5228f333f20173a70ba9'}, 'build.py': {'bytes': 6835, 'sha256': 'cb9503b2cfc919ed3314e4f5a542028c549e66d613dafc00fbeff8856f163c6a'}, 'guard-inverse.json': {'bytes': 4825, 'sha256': '29fb270e9844ce0d78f81727e084e75a2a16f3795c23ed2f4a69b0852550a0de'}, 'guard-portable-inverse.json': {'bytes': 3165, 'sha256': '7dbf8c3ce33e61a5977fdc3dc4599d1e3200b049878831be5cc1dc436d9ce420'}, 'guard.py': {'bytes': 8480, 'sha256': '17452125c608e08d7efc019870699b34fc704e090d0c60478eb461b5832439c5'}, 'portable_binding.py': {'bytes': 13040, 'sha256': 'd31b9538cb2afcdc075c17508ec0d82c36ee7aea5b6e690a46bd0acbcd258e32'}, 'source-check-portable-inverse.json': {'bytes': 6935, 'sha256': '92827c20b3d630ea925cb491c0260b808e544793711b13990c31ad48258175e8'}, 'source-evidence-portable-inverse.json': {'bytes': 5085, 'sha256': 'da6d2f9a776761d88bd089b3fff758c623931b670014da39c77fc25d62a85e8e'}, 'source-lock.json': {'bytes': 3257, 'sha256': 'e13b227e0b01a1e21b67d4aadfe20aa6e856828cd0ddc9cdea5044485274c1ef'}, 'source_check.py': {'bytes': 9093, 'sha256': '21215327279ea85ce5abb67dc4945eea07913202d001c0548d4d0229472dcf06'}, 'source_evidence.py': {'bytes': 19034, 'sha256': 'b6f076bc2ab69fdd0968442eea6bb0936f8f90a6a0e1b23994660e7e5f002d19'}}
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
 need(NATIVE is not None,"actual3837 native pin must be frozen before admission")
 package_checker=module(HERE/"source_check.py","joint3837_portable_admission_source_check");package_info=package_checker.validate()
 for name,want in package_info["files"].items():R(HERE/name,want)
 head=json.loads(R(build_root.parent/"report.json"));head_argv=head["process"]["argv"]
 need(len(head_argv)==19 and head_argv[15]=="--projection-package" and head_argv[17]=="--canonical-source","entire portable paired argv")
 controller_root=Path(head_argv[4]).parent
 need(R(controller_root/"source_evidence.py",SOURCE_EVIDENCE)==R(HERE/"source_evidence.py",SOURCE_EVIDENCE),"entire same source/capacity verifier used by actual cold")
 need(R(controller_root/"portable_binding.py")==R(HERE/"portable_binding.py"),"entire same explicit physical binding verifier")
 E=module(controller_root/"source_evidence.py","joint3837_complete_source_capacity_reader",SOURCE_EVIDENCE)
 binding_raw=R(build_root.parent/"portable-inputs.json",head["portable_binding"]);binding=json.loads(binding_raw)
 if source_package is None:source_package=Path(binding["roots"]["source_package"]).resolve(strict=True)
 phase_request=json.loads(R(Path(binding["roots"]["source_control"])/"request-intent.json",binding["reports"]["source_phase_request"]))
 phase_argv=phase_request["argv"]
 need(len(phase_argv)==17 and phase_argv[1:4]==["-I","-S","-B"] and Path(phase_argv[0]).is_absolute() and phase_argv[5::2]==["--parent-source-root","--parent-build-root","--parent-source-package","--basis","--current-body-capture","--output"],"entire actual3837 source invocation")
 source_args=dict(zip(phase_argv[5::2],phase_argv[6::2]))
 need(Path(phase_argv[4])==source_package/"source_stage.py" and Path(source_args["--output"])==source_root and Path(source_args["--basis"])==basis,"whole source package/root/basis binding")
 def ordinary_callback(path):
  mode=stat.S_IMODE(Path(path).lstat().st_mode);need(mode in(0o644,0o500),"original ordinary/executable callback modes");return R(Path(path),mode=mode)
 parent_admission_source=source_package/"parent-admission-retain800/admission.py"
 need(R(parent_admission_source,dict(bytes=38153,sha256="19e9fdda94b88c90e520b731ca095af41b651f8c494ca2566050f1719c12c40c"))==R(HERE/"basis-original/basis-admission-v4/admission.py"),"complete original v4 parent reader body at the actual stage path")
 L=module(parent_admission_source,"joint3837_unchanged_complete_parent_retained_admission",dict(bytes=38153,sha256="19e9fdda94b88c90e520b731ca095af41b651f8c494ca2566050f1719c12c40c"))
 legacy=L.admit(Path(source_args["--parent-source-root"]),Path(source_args["--parent-build-root"]),basis,ordinary_callback,source_package=Path(source_args["--parent-source-package"]))
 gc.collect()
 need(legacy["source"]==E.PARENT and legacy["native"]==L.NATIVE and legacy["units"]==31 and legacy["products_per_side"]==66 and legacy["processes"]==64 and legacy["original_limits"]==LIMITS,"complete unchanged original parent admission remains required")
 head=json.loads(R(build_root.parent/"report.json"));head_argv=head["process"]["argv"]
 need(len(head_argv)==19 and head_argv[15]=="--projection-package" and head_argv[17]=="--canonical-source","complete current paired arguments")
 actual_projection_root=Path(head_argv[16]).resolve(strict=True);actual_canonical=Path(head_argv[18]).resolve(strict=True)
 preflight_path=Path(binding["roots"]["preflight"]);need(preflight_path==actual_projection_root.parent/"actual-preflight/preflight/report.json","actual bound preflight layout")
 evidence=E.admit(source_root,source_package,actual_projection_root,preflight_path,basis,actual_canonical,ordinary_callback,binding=binding)
 gc.collect()
 evidence_raw=R(build_root.parent/"source-capacity-admission.json",head["source_capacity_admission"])
 need(json.loads(evidence_raw)==evidence and (json.dumps(evidence,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()==evidence_raw,"entire cold3837 source/capacity report independently regenerated")
 source_report=json.loads(R(source_root/"source-admission.json",evidence["source_proof"]));candidate=R(source_root/"grafted/aggregate.hepta",SOURCE)
 legacy_raw=R(source_root/"parent-admission.json",source_report["parent_original_admission"])
 need(json.loads(legacy_raw)==legacy and (json.dumps(legacy,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()==legacy_raw,"entire original parent admission independently regenerated without physical identity normalization")
 parent_source_package=Path(source_args["--parent-source-package"]).resolve(strict=True)
 G,g_functions=explicit_functions(R(parent_source_package/"compose.py",COMPOSER).decode(),parent_source_package,R)
 checkers=parent_source_package/"basis/metadata3815/checkers"
 D=module(checkers/"basis-dense-builder.py","joint3837_original_dense",dict(bytes=18770,sha256="46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"))
 C=module(checkers/"basis-source-checker.py","joint3837_original_grammar")
 S=module(checkers/"basis-ssa-slot-checker.py","joint3837_original_ssa")
 current_checks=G.checked_math(candidate,D,C,S)
 need(current_checks==source_report["source_checks"] and g_functions==source_report["original_source_function_pins"],"complete3837 grammar/SSA/ABI/DAG and original verifier bodies")
 source_projections=dict(source=SOURCE,parent=E.PARENT,both_component_projections_whole_equal=evidence["whole_component_and_parent_inverses"],whole_parent_source_inverse=True,original_parent_projections=legacy["source_projections"])
 metadata_inverse=legacy["original_metadata_composer_inverse"];step_effect_inverse=legacy["original_step_effect_inverse"];fixed_semantics=legacy["original_fixed_Torch_AST_semantics"];ad_controls=legacy["original_AD_controls"];joint_controls=legacy["joint_controls"]
 basis_record=json.loads(R(HERE/"basis-lock.json",BASIS_LOCK))
 need(len(basis_record["files"])==88 and basis_record["package_files"]==86 and basis_record["toolchain_files"]==2,"complete original88 basis")
 for row in basis_record["files"]:R(basis/row["path"],row,row["mode"])
 need({p.relative_to(basis).as_posix()for p in(basis/"package").rglob("*")if p.is_file()}=={r["path"]for r in basis_record["files"]if r["path"].startswith("package/")},"whole original86 package population")
 need({p.relative_to(basis).as_posix()for p in(basis/"inputs/toolchain").rglob("*")if p.is_file()}=={r["path"]for r in basis_record["files"]if r["path"].startswith("inputs/toolchain/")},"whole original two tools")
 outer=json.loads(R(build_root.parent/"report.json"));receipt(outer["process"],3600)
 need(outer["schema"]=="heptatorch.joint3837-retain800.original-supervised-paired-build.v1"and outer["status"]=="PASS_COMPLETE_PAIRED_NATIVE_BUILD_ONLY"and outer["source"]==SOURCE and outer["outer_timeout_seconds"]==3600 and outer["child_phase_timeout_seconds"]==1200 and outer["all_inputs_unchanged"],"original outer3600 and phase1200 limits")
 outer_argv=outer["process"]["argv"];need(outer_argv[1:4]==["-I","-S","-B"]and len(outer_argv)==19,"full paired-builder argv")
 controller_root=Path(outer_argv[4]).parent
 for name,want in CONTROLLERS.items():R(controller_root/name,want)
 need(not any(p.is_symlink()for p in controller_root.rglob("*"))and {p.relative_to(controller_root).as_posix()for p in controller_root.rglob("*")if p.is_file()}==set(CONTROLLERS),"complete19 portable cold sources")
 for name in("build","guard"):
  actual_name="basis-current-guard.py"if name=="guard"else"build.py"
  whole_inverse(R(controller_root/("basis-retain800-"+name+".py")),R(controller_root/actual_name),json.loads(R(controller_root/(name+"-inverse.json"))))
 for name,record in(("guard","guard-portable-inverse.json"),("source_evidence","source-evidence-portable-inverse.json"),("source_check","source-check-portable-inverse.json")):
  whole_inverse(R(controller_root/("basis-current-"+name+".py")),R(controller_root/(name+".py")),json.loads(R(controller_root/record)))
 need(head["native_controller_source_lock"]==CONTROLLERS["source-lock.json"],"actual cold freezes the complete portable controller lock")
 need(R(controller_root/"source_evidence.py")==R(HERE/"source_evidence.py"),"whole cold source/capacity reader preserved")
 compiler=basis/"inputs/toolchain/stack-module-compiler";linker=basis/"inputs/toolchain/stack-linker-session"
 need(outer_argv[15]=="--projection-package"and outer_argv[17]=="--canonical-source","two explicit retained-projection argv fields")
 projection_root=Path(outer_argv[16]).resolve(strict=True);canonical_path=Path(outer_argv[18]).resolve(strict=True)
 need(outer_argv==[outer_argv[0],"-I","-S","-B",str(controller_root/"build.py"),"--source",str(source_root/"grafted/aggregate.hepta"),"--base",str(basis),"--output",str(build_root),"--compiler",str(compiler),"--linker",str(linker),"--projection-package",str(projection_root),"--canonical-source",str(canonical_path)],"exact full dynamic builder invocation")
 control=build_root.parent/"control";need(json.loads(R(control/"runner.json"))==outer["process"],"complete original supervision record")
 for channel in("stdout","stderr"):R(control/("runner."+channel),dict(bytes=outer["process"][channel+"_bytes"],sha256=outer["process"][channel+"_sha256"]))
 intent=json.loads(R(control/"request-intent.json"));need(intent==dict(argv=outer_argv,cwd=str(build_root.parent),timeout_seconds=3600),"complete original outer intent")
 for name,want in outer["inputs"].items():R(Path(name),want,evidence["physical_inputs"][name]["mode"]if name in evidence["physical_inputs"]else (0o500 if Path(name)in(compiler,linker)else 0o644))
 pair=json.loads(R(build_root/"paired.json",outer["paired_report"]))
 need(pair["schema"]=="heptatorch.joint3837-retain800.paired-native.v1"and pair["status"]=="PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY"and pair["source"]==SOURCE and pair["projected_source"]==PROJECTED and pair["native"]==outer["native"]==NATIVE,"exact same source and native pair")
 need(pair["projection_package"]==outer["projection_package"]==PROJECTION_LOCK and pair["canonical"]==outer["canonical"]==CANONICAL,"complete retained projection package and canonical identities")
 need(pair["products_count"]==len(pair["products"])==66 and pair["all_products_whole_bytes_and_modes_identical"]and pair["original_phase_timeout_seconds"]==1200 and pair["original_native_image_limit_bytes"]==16777216 and pair["all_inputs_unchanged"],"all original pair predicates")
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
 need(retained["original800_functions"]==800 and retained["original800_missing"]==[]and retained["candidate_functions"]==3633 and retained["original_projector_reinsertion_refusal"]=="retain exactly the complete reachable core closure","original800 membership plus unchanged original reinsertion refusal")
 retained_controls=original_adapter_controls(adapter,R(projection_root/"project.py").decode(),project,D,candidate,original_projected,projected,owners,rng,removed,canonical,policy["additional_roots"],added)
 need(project_report["schema"]=="heptatorch.original800.explicit-retained-projection.v1"and project_report["status"]=="PASS_ORIGINAL_PROJECT_AND_EXPLICIT800_CLOSURE_SOURCE_ONLY"and project_report["source"]==SOURCE and project_report["original_projection"]==ORIGINAL_PROJECTED and project_report["projected"]==PROJECTED and project_report["source_lock"]==PROJECTION_LOCK and project_report["policy"]==pin(R(projection_root/"policy.json"))and project_report["proof"]==retained,"complete actual retained original800 source report")
 need(project_report["original_project_report"]==pin(R(old_root/"report.json"))and project_report["original_negative_controls"]==old_report["negative_controls"]and project_report["adapter_negative_controls"]==retained_controls["controls"]and len(retained_controls["controls"])==6,"whole original5 and exact adapter6 controls")
 execution=project_report["original_project_execution"]
 need(execution==dict(mode="complete_original_main_in_same_checked_process",argv=[str(projection_root/"basis-project.py"),"--source",str(source_root/"grafted/aggregate.hepta"),"--source-sha256",SOURCE["sha256"],"--output",str(old_root),"--builder",str(support/"build_portable.py")],exit_code=0,stdout=pin(R(reachable/"original-project.stdout")),stderr=pin(R(reachable/"original-project.stderr")),original_source_rewritten=False,original_globals_patched=False)and execution["stderr"]["bytes"]==0,"entire unchanged original main invocation and complete streams")
 named_inputs=dict(source=source_root/"grafted/aggregate.hepta",builder=support/"build_portable.py",canonical=canonical_path,project=projection_root/"basis-project.py",policy=projection_root/"policy.json",owners=support/"owners.hepta",rng03=support/"rng03.hepta")
 need(project_report["inputs"]=={n:dict(path=str(p),**pin(R(p)))for n,p in named_inputs.items()},"every whole explicitly bound adapter input")
 expected_pair_inputs={source_root/"grafted/aggregate.hepta",projection_root/"project.py",basis/"package/capacity/partition.py",support/"build_portable.py",frozen/"linker_image16_v1/portable.py",compiler,linker,support/"rng03.hepta",support/"owners.hepta",canonical_path,projection_root/"source-lock.json"}|{projection_root/r["path"]for r in adapter_lock["files"]}
 need(set(pair["inputs"])==set(map(str,expected_pair_inputs))and len(expected_pair_inputs)==23,"all23 complete paired producer inputs")
 expected_outer_inputs={basis/r["path"]for r in basis_record["files"]}|{source_root/"grafted/aggregate.hepta",source_root/"source-admission.json",controller_root/"build.py",controller_root/"basis-process.py",controller_root/"basis-lock.json",controller_root/"source_evidence.py",canonical_path,projection_root/"source-lock.json",preflight_path}|{projection_root/r["path"]for r in adapter_lock["files"]}|{Path(path)for path in evidence["physical_inputs"]}|{controller_root/name for name in CONTROLLERS}
 need(set(outer["inputs"])==set(map(str,expected_outer_inputs)),"exact complete3837 source and old outer dependency union")
 preflight_raw=R(preflight_path,evidence["preflight"]);preflight=json.loads(preflight_raw)
 supervised_preflight_raw=R(preflight_path.parent.parent/"report.json",evidence["supervised_preflight"]);supervised_preflight=json.loads(supervised_preflight_raw)
 E.validate_preflight(preflight,supervised_preflight,expected_preflight=evidence["preflight"])
 need(evidence["all_inputs_unchanged"]and evidence["all_original800_in_actual_partition"]and evidence["old_admit_status_proof_reexecuted"]and evidence["whole_source_checks_reexecuted"],"complete3837 source/readonly/retained800 controls executed")

 gc.collect()
 partition_root=build_root/"partition";partition_raw=R(partition_root/"partition.json");partition_record=json.loads(partition_raw);manifest_raw=R(partition_root/"manifest.json");manifest=json.loads(manifest_raw)
 need(manifest["name"]=="original35_joint3836_retain800_v1"and len(manifest["units"])==31,"original31 source units")
 X=module(basis/"package/capacity/partition.py","admit3836_original_capacity");O=module(support/"partition_portable.py","admit3836_original_partition")
 _,derivation=X.derive(R(support/"partition_portable.py"));need(derivation==json.loads(R(basis/"package/capacity/partition-inverse.json")),"entire original partition source inverse")
 complete_units,capacity=X.pack(projected,rng,owners,"retain800v1",D,O.partition)
 capacity["complete_original_partition_source_inverse"]=True;capacity["partition_derivation"]=derivation
 need(all(type(row)is tuple and len(row)==2 and all(type(n)is int for n in row)for row in capacity["boundaries"]),"original planner returns integer tuple boundaries")
 capacity["boundaries"]=[list(row)for row in capacity["boundaries"]]
 need(capacity==partition_record["partition_capacity"]and capacity["external_call_sites"]==31560 and capacity["global_patch_capacity"]==32768 and capacity["conservative_instruction_ceiling"]==7000 and len(complete_units)==31,"whole current packing under all original capacity limits")
 for (name,raw),entry in zip(complete_units,manifest["units"],strict=True):
  need(entry["name"]==name and R(partition_root/entry["path"],entry["sha256"])==raw,"every complete unit regenerated")
 P=module(frozen/"linker_input32_v1/portable.py","admit3836_original_portable_source")
 runtime,units,summary=P.check_sources(manifest,partition_root,R)
 need(runtime==projected and summary["units_planned"]==31 and summary["complete_core_bodies_matched"]==3633,"complete original runtime/unit/ABI/DAG checks")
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
   "project":[projection_root/"project.py","--source",source_root/"grafted/aggregate.hepta","--source-sha256",SOURCE["sha256"],"--builder",support/"build_portable.py","--output",destination/"reachable","--canonical-source",canonical_path,"--expected-source-lock-sha256",PROJECTION_LOCK["sha256"]],
   "partition":[basis/"package/capacity/partition.py","--runtime",destination/"reachable/aggregate.hepta","--rng",support/"rng03.hepta","--owners",support/"owners.hepta","--name","original35_joint3836_retain800_v1","--prefix","retain800v1","--output",destination/"partition"]}
  for side in("native-first","native-second"):args[side]=[frozen/"linker_image16_v1/portable.py","--manifest",destination/"partition/manifest.json","--source-root",destination/"partition","--compiler",compiler,"--linker",linker,"--output",destination/side]
  return args
 phase_args=phase_arguments(build_root)
 preflight_phases=[supervised_preflight["terminal"]];preflight_root=preflight_path.parent;supervised_root=preflight_root.parent;supervised_control=supervised_root/"control"
 preflight_argv=[outer_argv[0],"-I","-S","-B",str(projection_root/"preflight.py"),"--source",str(source_root/"grafted/aggregate.hepta"),"--basis",str(basis),"--canonical-source",str(canonical_path),"--expected-source-lock-sha256",PROJECTION_LOCK["sha256"],"--output",str(preflight_root)]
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
 return dict(schema="heptatorch.joint3837-retain800.complete-read-only-portable-native-admission.v1",status="PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION",source=SOURCE,projected_source=PROJECTED,native=pair["native"],source_projections=source_projections,source_checks=current_checks,original_metadata_composer_inverse=metadata_inverse,original_step_effect_inverse=step_effect_inverse,original_fixed_Torch_AST_semantics=fixed_semantics,original_AD_controls=ad_controls,joint_controls=joint_controls,frozen_source_functions=g_functions,whole_reachability_projection=projection,retained_original800_projection=retained,retained_projection_inverse=pin(inverse_raw),complete_preflight=pin(preflight_raw),original_preflight_phases=preflight_phases,original_retained_adapter_controls=retained_controls,external_call_sites=31560,original_global_patch_capacity=32768,units=31,products_per_side=66,processes=64,original_limits=LIMITS,original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600,all_actual_modes_and_executable_bits_verified=True,full_original_linker_frames_reconstructed=True,whole_object_stack_recomputed=True,all_inputs_whole_bytes_and_identity_rechecked=True,sides=sides,inputs=ledger,complete3837_source_capacity_evidence=evidence,original_parent_admission=legacy,complete_source_capacity_evidence_pin=pin(evidence_raw),portable_input_binding=pin(binding_raw),complete_portable_source_package=package_info,original_parent_admission_raw=pin(legacy_raw),complete_byte_cache_statistics=dict(paths=len(cache),unique_contents=len(complete_content),path_bytes=sum(len(b)for b in cache.values()),unique_bytes=sum(len(b)for b in complete_content.values()),all_sharing_required_whole_byte_equality=True),new_native_executed=False,Torch_executed=False,new_numeric_qualification_granted=False,original14_qualified=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
