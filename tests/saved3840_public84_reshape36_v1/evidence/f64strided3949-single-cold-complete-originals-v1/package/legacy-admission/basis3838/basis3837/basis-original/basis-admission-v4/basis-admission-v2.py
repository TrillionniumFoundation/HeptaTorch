"""Read-only complete source, projection, native product and original resource admission."""
import ast,hashlib,importlib.util,json,re,stat,struct,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12564779,sha256="1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0")
PROJECTED=dict(bytes=11416416,sha256="640663eeba7134096daf50e620e2367bbc0251678c4f81d22cab8714d4430b7e")
NATIVE={"bytes":13344768,"sha256":"ce1fa6617e8ea57125aa5a3f014f0e08e4e08bb4b4294597bba4dfaf6ef9a108"}
LINKER_DERIVATION={"all_original_compiler_object_module_stack_abi_and_process_predicates_preserved":True,"complete_original_source_inverse":True,"derived_sha256":"f0511f74fb857c0485cd30de6a97bc0218629177191c5ea4cce324f864f5281e","new_image_size_check_tightens_old_outer_input_size_check":True,"original_sha256":"1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e","schema":"heptatorch.linker-image16.portable-derivation.v1","selected_image_bytes":16777216,"selected_linker_sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68","unchanged_input_bytes":33554432,"unchanged_stack_bytes":8388608}
COMPOSER=dict(bytes=15823,sha256="c7a6bd1987cbe86df4c37e7ce496498f7b72c960b1ced9cf8e8702fb493f6375")
SOURCE_LOCK=dict(bytes=6642,sha256="85669a995eb81f688ee532f1d162ae4d097ed92978286a71a53db399d60c95bd")
BASIS_LOCK=dict(bytes=18272,sha256="4477e4713ad03130216bf253cf2a51e093073f1d8bba8d11b198608fc136fb65")
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
CONTROLLERS={"build.py":{"bytes":5228,"sha256":"c72930653fa8c3d1b89d2ffd6a4f9351991e202c3a58f9b0581b5bd3dcc00964"},"preflight.py":{"bytes":3116,"sha256":"5d4b184d3a70dcf2fc40cc9bfb2301d1c1c37dfd16f191f2cf9b4af178eb35d4"},"guard.py":{"bytes":5012,"sha256":"4bfc7f61d0650bfae042ed7a4af13e46bf7a59d85f646569be1683e78f0ce22f"},"basis-build.py":{"bytes":5220,"sha256":"f33f2b7811974a153be70acb362337e6e5f740815e04462f13848c045754121f"},"basis-preflight.py":{"bytes":3006,"sha256":"9a061bdd1e17fd1641c55d132083223a7de5557f4b02809e9854f839a6df837d"},"basis-guard.py":{"bytes":3648,"sha256":"d7e195cf5d46ad3c5cb1312f7208757510a883ef9e9cb57ae9f23ef30449087e"},"build-inverse.json":{"bytes":905,"sha256":"9f7efc4352b4215043d1fbfec9d9e9ea1452754a0b4e88419e05b49c67143b46"},"preflight-inverse.json":{"bytes":2151,"sha256":"371e7035210c08ba2cdd7f3675535eb3e9fffd093affd55b6b5c217a3710bc93"},"guard-inverse.json":{"bytes":4453,"sha256":"4e801c067de828a0f86459630a5d5eace75535fb9c043ac99c3cdce636acbd8c"},"basis-process.py":{"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"basis-lock.json":{"bytes":18272,"sha256":"4477e4713ad03130216bf253cf2a51e093073f1d8bba8d11b198608fc136fb65"}}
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
def admit(source_root,build_root,basis,read,*,source_package=None):
 source_root=Path(source_root).resolve(strict=True);build_root=Path(build_root).resolve(strict=True);basis=Path(basis).resolve(strict=True)
 source_package=Path(source_package).resolve(strict=True)if source_package is not None else source_root.parent/"package"
 ledger={};cache={}
 def R(path,want=None,mode=0o644):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,"regular single-link exact-mode input "+str(path))
  b=read(path);need(type(b)is bytes and ident(s)==ident(path.lstat())and len(b)==s.st_size,"whole stable callback read "+str(path))
  if isinstance(want,str):need(pin(b)["sha256"]==want,"whole expected SHA")
  elif want is not None:need(pin(b)=={k:want[k]for k in("bytes","sha256")},"whole expected input "+str(path))
  row=dict(**pin(b),mode=mode,physical=ident(s));key=str(path.resolve())
  if key in ledger:need(ledger[key]==row and cache[key]==b,"same whole input throughout")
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
 lock=json.loads(R(source_package/"source-lock.json",SOURCE_LOCK))
 need(not any(p.is_symlink()for p in source_package.rglob("*")),"no source package symlinks")
 need({p.relative_to(source_package).as_posix()for p in source_package.rglob("*")if p.is_file()}=={r["path"]for r in lock["files"]}|{"source-lock.json"} and len(lock["files"])==35,"all36 frozen source members")
 for row in lock["files"]:R(source_package/row["path"],row)
 G,g_functions=explicit_functions(R(source_package/"compose.py",COMPOSER).decode(),source_package,R)
 metadata_inverse=G.inverse(R(source_package/"basis/metadata3815/basis-compose.py"),R(source_package/"basis/metadata3815/compose.py"),json.loads(R(source_package/"basis/metadata3815/composer-inverse.json")),"basis","derived","edits")
 step_effect_inverse=G.inverse(R(source_package/"basis/step67/previous-compose.py"),R(source_package/"basis/step67/compose.py"),json.loads(R(source_package/"basis/step67/compose-effect-inverse.json")))
 M=module(source_package/"basis/metadata3815/compose.py","admit3836_metadata")
 A=module(source_package/"basis/ad3822/compose.py","admit3836_AD")
 T=module(source_package/"basis/step67/compose.py","admit3836_step")
 checkers=source_package/"basis/metadata3815/checkers"
 D=module(checkers/"basis-dense-builder.py","admit3836_dense",M.CHECKERS["basis-dense-builder.py"])
 C=module(checkers/"basis-source-checker.py","admit3836_source",M.CHECKERS["basis-source-checker.py"])
 S=module(checkers/"basis-ssa-slot-checker.py","admit3836_ssa",M.CHECKERS["basis-ssa-slot-checker.py"])
 candidate=R(source_root/"aggregate.hepta",SOURCE);metadata=R(source_root/"metadata3815/aggregate.hepta",G.METADATA);ad=R(source_root/"ad3822/aggregate.hepta",G.AD);step=R(source_root/"step3825/aggregate.hepta",G.STEP)
 meta,hmeta=G.exact_definitions(metadata,D);meta_added=set(M.DELTA_AFTER)-set(M.DELTA_BEFORE)
 originals={n:R(source_root/"metadata3815/originals"/(n+".hepta"),w)for n,w in M.DELTA_BEFORE.items()}
 parent=hmeta+b"".join(originals.get(n,b)for n,b in meta.items()if n not in meta_added)
 need(pin(parent)==G.PARENT,"complete3811 recovered from original metadata bodies")
 pdefs,_=G.exact_definitions(parent,D);added,changed,_=M.derive(pdefs)
 need(hmeta+b"".join(changed.get(n,b)for n,b in pdefs.items())+b"".join(added.values())==metadata,"complete metadata source regenerated")
 A.closed();kernels=R(source_package/"basis/ad3822/kernels.hepta");adlock=json.loads(R(source_package/"basis/ad3822/graft-lock.json"))
 regenerated_ad,_,ad_defs=A.derive(metadata,kernels,adlock);need(regenerated_ad==ad,"whole original AD source and3821 inverse")
 ad_controls=G.ad_original_controls(A,metadata,kernels,ad_defs,adlock)
 generated_step,_,_,step_inverse=T.build(parent.decode());need(generated_step.encode()==step,"whole original step source regenerated")
 need(step_inverse==json.loads(R(source_package/"basis/step67/function-inverses.json")),"all original step body inverses")
 fixed_semantics=T.fixed_semantics(source_package/"basis/step67/fixed-torch")
 need(fixed_semantics==json.loads(R(source_package/"basis/step67/source-proof.json"))["fixed_torch_semantics"],"entire original fixed Torch AST semantics")
 joint_controls=G.joint_controls(candidate,parent,ad,step,D)
 source_projections=G.verify_joint(candidate,parent,ad,step,D)
 need(json.loads(R(source_root/"whole-projections.json"))==source_projections,"whole recorded dual source projections")
 current_checks=G.checked_math(candidate,D,C,S)
 source_report=json.loads(R(source_root/"source-admission.json"))
 need(source_report["status"]=="PASS_BOTH_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_GRAMMAR_ONLY"and source_report["source"]==SOURCE and source_report["functions"]==3836 and source_report["whole_projections"]==source_projections and source_report["original_checks"]==current_checks,"complete current source admission")
 need(source_report["original_AD_eight_negative_controls"]==ad_controls and source_report["joint_negative_controls"]==joint_controls and len(joint_controls)==10 and all(r["rejected"]for r in joint_controls),"all unchanged original and joint source rejection records")
 need(source_report["original_metadata_composer_whole_file_inverse"]==metadata_inverse and source_report["original_step_composer_effect_inverse"]==step_effect_inverse,"entire original source composer inverses")
 need(source_report["audit"]==dict(process_attempts=0,Torch_import_attempts=0)and source_report["all_inputs_whole_bytes_mode_and_identity_rechecked"],"actual pure source execution")
 for name,want in source_report["source_inputs"].items():
  R(Path(name),want,want["mode"]);need(ledger[str(Path(name).resolve())]["physical"]==want["physical"],"current complete original source physical binding")
 basis_record=json.loads(R(HERE/"basis-lock.json",BASIS_LOCK))
 need(len(basis_record["files"])==88 and basis_record["package_files"]==86 and basis_record["toolchain_files"]==2,"complete original88 basis")
 for row in basis_record["files"]:R(basis/row["path"],row,row["mode"])
 need({p.relative_to(basis).as_posix()for p in(basis/"package").rglob("*")if p.is_file()}=={r["path"]for r in basis_record["files"]if r["path"].startswith("package/")},"whole original86 package population")
 need({p.relative_to(basis).as_posix()for p in(basis/"inputs/toolchain").rglob("*")if p.is_file()}=={r["path"]for r in basis_record["files"]if r["path"].startswith("inputs/toolchain/")},"whole original two tools")
 outer=json.loads(R(build_root.parent/"report.json"));receipt(outer["process"],3600)
 need(outer["schema"]=="heptatorch.joint3836.original-supervised-paired-build.v1"and outer["status"]=="PASS_COMPLETE_PAIRED_NATIVE_BUILD_ONLY"and outer["source"]==SOURCE and outer["outer_timeout_seconds"]==3600 and outer["child_phase_timeout_seconds"]==1200 and outer["all_inputs_unchanged"],"original outer3600 and phase1200 limits")
 outer_argv=outer["process"]["argv"];need(outer_argv[1:4]==["-I","-S","-B"]and len(outer_argv)==15,"full paired-builder argv")
 controller_root=Path(outer_argv[4]).parent
 for name,want in CONTROLLERS.items():R(controller_root/name,want)
 for name in("build","preflight","guard"):whole_inverse(R(controller_root/("basis-"+name+".py")),R(controller_root/(name+".py")),json.loads(R(controller_root/(name+"-inverse.json"))))
 compiler=basis/"inputs/toolchain/stack-module-compiler";linker=basis/"inputs/toolchain/stack-linker-session"
 need(outer_argv==[outer_argv[0],"-I","-S","-B",str(controller_root/"build.py"),"--source",str(source_root/"aggregate.hepta"),"--base",str(basis),"--output",str(build_root),"--compiler",str(compiler),"--linker",str(linker)],"exact full dynamic builder invocation")
 control=build_root.parent/"control";need(json.loads(R(control/"runner.json"))==outer["process"],"complete original supervision record")
 for channel in("stdout","stderr"):R(control/("runner."+channel),dict(bytes=outer["process"][channel+"_bytes"],sha256=outer["process"][channel+"_sha256"]))
 intent=json.loads(R(control/"request-intent.json"));need(intent==dict(argv=outer_argv,cwd=str(build_root.parent),timeout_seconds=3600),"complete original outer intent")
 for name,want in outer["inputs"].items():R(Path(name),want,0o500 if Path(name)in(compiler,linker)else 0o644)
 pair=json.loads(R(build_root/"paired.json",outer["paired_report"]))
 need(pair["schema"]=="heptatorch.joint3836.paired-native.v1"and pair["status"]=="PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY"and pair["source"]==SOURCE and pair["projected_source"]==PROJECTED and pair["native"]==outer["native"]==NATIVE,"exact same source and native pair")
 need(pair["products_count"]==len(pair["products"])==66 and pair["all_products_whole_bytes_and_modes_identical"]and pair["original_phase_timeout_seconds"]==1200 and pair["original_native_image_limit_bytes"]==16777216 and pair["all_inputs_unchanged"],"all original pair predicates")
 for name,want in pair["inputs"].items():R(Path(name),want,0o500 if Path(name)in(compiler,linker)else 0o644)
 frozen=basis/"package/capacity/frozen-builder/tools/current_runtime";support=frozen/"integrated_is_set_to1317_v1"
 rng=R(support/"rng03.hepta");owners=R(support/"owners.hepta");project=module(basis/"package/project.py","admit3836_original_project")
 projected=R(build_root/"reachable/aggregate.hepta",PROJECTED);project_report=json.loads(R(build_root/"reachable/report.json"))
 removed={name:R(build_root/"reachable/removed"/(name+".hepta"),w)for name,w in project_report["removed"].items()}
 need({p.name for p in(build_root/"reachable/removed").iterdir()}=={n+".hepta"for n in removed},"complete unreachable source population")
 projection=project.verify(D,candidate,projected,owners,rng,removed)
 need(project_report["source"]==SOURCE and project_report["projected"]==PROJECTED and project_report["proof"]==projection and project_report["negative_controls"]==["remove-publicly-reachable-body","discard-missing-original","alter-retained-body","reinsert-unreachable-body","mutate-removal-body"],"whole unchanged reachability projection and controls")
 partition_root=build_root/"partition";partition_raw=R(partition_root/"partition.json");partition_record=json.loads(partition_raw);manifest_raw=R(partition_root/"manifest.json");manifest=json.loads(manifest_raw)
 need(manifest["name"]=="scalar67-leafview-ad3836"and len(manifest["units"])==31,"original31 source units")
 X=module(basis/"package/capacity/partition.py","admit3836_original_capacity");O=module(support/"partition_portable.py","admit3836_original_partition")
 _,derivation=X.derive(R(support/"partition_portable.py"));need(derivation==json.loads(R(basis/"package/capacity/partition-inverse.json")),"entire original partition source inverse")
 complete_units,capacity=X.pack(projected,rng,owners,"joint3836v1",D,O.partition)
 capacity["complete_original_partition_source_inverse"]=True;capacity["partition_derivation"]=derivation
 need(all(type(row)is tuple and len(row)==2 and all(type(n)is int for n in row)for row in capacity["boundaries"]),"original planner returns integer tuple boundaries")
 capacity["boundaries"]=[list(row)for row in capacity["boundaries"]]
 need(capacity==partition_record["partition_capacity"]and capacity["external_call_sites"]==31499 and capacity["global_patch_capacity"]==32768 and capacity["conservative_instruction_ceiling"]==7000 and len(complete_units)==31,"whole current packing under all original capacity limits")
 for (name,raw),entry in zip(complete_units,manifest["units"],strict=True):
  need(entry["name"]==name and R(partition_root/entry["path"],entry["sha256"])==raw,"every complete unit regenerated")
 P=module(frozen/"linker_input32_v1/portable.py","admit3836_original_portable_source")
 runtime,units,summary=P.check_sources(manifest,partition_root,R)
 need(runtime==projected and summary["units_planned"]==31 and summary["complete_core_bodies_matched"]==3630,"complete original runtime/unit/ABI/DAG checks")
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
 phase_args={
  "project":[basis/"package/project.py","--source",source_root/"aggregate.hepta","--source-sha256",SOURCE["sha256"],"--builder",support/"build_portable.py","--output",build_root/"reachable"],
  "partition":[basis/"package/capacity/partition.py","--runtime",build_root/"reachable/aggregate.hepta","--rng",support/"rng03.hepta","--owners",support/"owners.hepta","--name","scalar67-leafview-ad3836","--prefix","joint3836v1","--output",partition_root]}
 for side in("native-first","native-second"):phase_args[side]=[frozen/"linker_image16_v1/portable.py","--manifest",partition_root/"manifest.json","--source-root",partition_root,"--compiler",compiler,"--linker",linker,"--output",build_root/side]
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
 return dict(schema="heptatorch.joint3836.complete-read-only-native-admission.v1",status="PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION",source=SOURCE,projected_source=PROJECTED,native=pair["native"],source_projections=source_projections,source_checks=current_checks,original_metadata_composer_inverse=metadata_inverse,original_step_effect_inverse=step_effect_inverse,original_fixed_Torch_AST_semantics=fixed_semantics,original_AD_controls=ad_controls,joint_controls=joint_controls,frozen_source_functions=g_functions,whole_reachability_projection=projection,external_call_sites=31499,original_global_patch_capacity=32768,units=31,products_per_side=66,processes=64,original_limits=LIMITS,original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600,all_actual_modes_and_executable_bits_verified=True,full_original_linker_frames_reconstructed=True,whole_object_stack_recomputed=True,all_inputs_whole_bytes_and_identity_rechecked=True,sides=sides,inputs=ledger,new_native_executed=False,Torch_executed=False,new_numeric_qualification_granted=False,original14_qualified=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)
