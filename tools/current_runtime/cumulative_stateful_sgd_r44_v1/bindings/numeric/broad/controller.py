import ast,concurrent.futures,copy,hashlib,json,os,sys,types,traceback
from pathlib import Path
def bind_stateful_source(reader,source_pin,candidate,client,limits):
 U=json.loads(reader(source_pin["path"],source_pin));assert U["status"]=="PASS_SOURCE_ONLY"and U["schema"]=="heptatorch.cumulative-complex-sum-stateful-sgd.full-source-inverse.r44.v1"and U["summary"]["functions"]==4065 and U["source_external_calls"]==20560 and U["unit_count"]==42
 assert U["complete60_inverse"]and U["whole_function_inverse"]and U["whole_runtime_inverse"]and U["all14_limits_unchanged"]and U["all_other4047_function_bodies_and_owners_unchanged"]and U["all_original_global_exports_retained"]and U["all_original_monolithic_positions_unchanged"]and U["all_unmoved_relative_positions_unchanged"]and U["all13_source_ACK_modules_unchanged"]and U["limits"]==limits
 assert U["changed_functions"]==["sgd_scalar64_command_v1"]and U["owner_moves"]=={"sgd_scalar64_command_v1":{"before":"scan3920v1_28","after":"scan3920v1_24"}}and len(U["new_helpers"])==17 and all(e["owner"]=="scan3920v1_24"for e in U["new_helpers"].values())
 P=json.loads(reader(U["parent_source"]["path"],U["parent_source"]));assert P["status"]=="PASS_CUMULATIVE_COMPLEX_QUERY_AND_F32_SUM_SOURCE"and P["functions"]==4048 and P["source_external_calls"]==20487 and P["complete60_inverse"]and P["capacity_parent60_inverse"]and P["direct60_inverse"]and P["whole_function_inverse"]and P["all_owner_positions_retained"]and P["original934_positions_retained"]and P["all_exports_and_imports_unchanged"]and P["limits"]==limits
 A=json.loads(reader(P["capacity_parent_source"]["path"],P["capacity_parent_source"]));assert A["status"]=="PASS_SOURCE_ONLY"and A["functions"]==4048 and A["external_calls_after"]==20484 and A["complete60_inverse"]and A["whole_function_inverse"]and A["all_original_owner_positions_unchanged"]and A["all_original_exports_unchanged"]and A["only_new_helper_exports"]and len(A["new_helpers"])==32 and A["all14_limits_unchanged"]
 parent_files={n:{k:v[k]for k in("bytes","sha256")}for n,v in P["source60"].items()};assert U["before"]==parent_files
 for root,expected in((Path(U["physical_reverse60"]),parent_files),(Path(P["source_inverse_directory"]),A["after"])):
  assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(expected)and len(expected)==60
  for rel,e in expected.items():reader(root/rel,e)
 files=U["after"];candidate=Path(candidate);assert len(files)==60 and {p.relative_to(candidate).as_posix()for p in candidate.rglob("*")if p.is_file()}==set(files)
 for rel,e in files.items():reader(candidate/rel,e)
 cp=json.loads(reader(U["client14_proof"]["path"],U["client14_proof"]));assert cp["status"]=="PASS_SINGLE_OPTIM_MODULE_EXACT14_INVERSE"and cp["whole14_inverse"]and cp["other13_modules_unchanged"]and cp["changed_modules"]==["heptatorch/optim.py"]and U["client14_changed_modules"]==["heptatorch/optim.py"]and U["all_other13_client_modules_unchanged"]
 previous_cp=json.loads(reader(cp["parent_client14_proof"]["path"],cp["parent_client14_proof"]));assert cp["parent_client14_proof"]==P["client14_proof"]and previous_cp["status"]=="PASS_EXACT14_INVERSE"and previous_cp["whole14_inverse"]
 assert cp["modules_before"]=={n:{k:v[k]for k in("bytes","sha256")}for n,v in previous_cp["modules"].items()}
 assert set(cp["modules_after"])==set(cp["modules_before"])and len(cp["modules_after"])==14 and [n for n in cp["modules_before"]if cp["modules_before"][n]!=cp["modules_after"][n]]==["heptatorch/optim.py"]
 client=Path(client);assert {p.relative_to(client).as_posix()for p in client.rglob("*")if p.is_file()}==set(cp["modules_after"])
 for rel,e in cp["modules_after"].items():reader(client/rel,e)
 reader(cp["optimizer_derivation"]["path"],cp["optimizer_derivation"])
 return U,P,cp,files
q=json.load(sys.stdin)
def digest(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
pkg=Path(q["basis_package"]);O=Path(q["output"]);base=Path(q["basis_run"]);candidate=Path(q["candidate"]);coldpath=Path(q["cold_report"])
common_raw=(pkg/"public_common.py").read_bytes()
assert digest(common_raw)==q["common"]
c=types.ModuleType("v7_regression_binding_io");c.__file__=str(pkg/"public_common.py");exec(compile(common_raw,c.__file__,"exec"),c.__dict__)
c.read(pkg/"public_common.py",q["common"])
c.need(not O.exists() and O.parent.is_dir(),"fresh complete regression directory")
idx_raw,idx_pin=c.read(pkg/"INPUTS.json",q["inputs"]);oldidx=c.parse(idx_raw);idx=copy.deepcopy(oldidx)
source_basis=Path(q["basis_source"]);restored=c.parse(c.read(q["basis_source_report"]["path"],q["basis_source_report"])[0]);c.need(restored["status"]=="PASS_EXACT_60_FILE_JOINT_RECONSTRUCTION" and restored["restored_files"]==60 and restored["functions"]==3950 and not restored["compiler_executed"],"exact original source restored outside retired directory")
c.need({n:{k:v[k]for k in("bytes","sha256")}for n,v in restored["outputs"].items()}==oldidx["source_outputs"],"all original60 restored source pins")
payload={name:c.read(pkg/c.relative(name),pin)[0]for name,pin in idx["files"].items()}
cold_raw,cold_pin=c.read(coldpath,q["cold_pin"]);cold=c.parse(cold_raw)
c.need(cold["status"]=="PASS_ONE_COLD_BUILD" and cold["actual_elf_external_calls"]==20560 and cold["native_compiler_and_linker_processes"]==43 and cold["limits"]==idx["limits"],"qualified combined native products")
buildroot=Path(cold["products"]["cold1"]["directory"]);buildraw,buildpin=c.read(buildroot/"build.json",cold["products"]["cold1"]["build"]);build=c.parse(buildraw)
c.need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==4065 and len(build["units"])==42 and len(build["processes"])==43 and build["objects_reused"]is False,"exact combined actual source census")
products={"build":buildpin}
for key,name in (("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):
 products[key]=c.read(buildroot/name,cold["products"]["cold1"]["whole_products"][name])[1]
O.mkdir(mode=0o700);newpkg=O/"package";source=O/"candidate";newpkg.mkdir();source.mkdir()
c.put(O/"controller.py",q["controller"].encode());c.put(O/"request.json",c.encoded(q));c.put(O/"CONTROLLER_DERIVATION.json",c.encoded(q["current_binding_derivation"]));c.put(O/"basis/INPUTS.json",idx_raw)
front=q["frontend"];front_modules=front["modules"]
source_proof,parent4,front_index,source_files=bind_stateful_source(lambda p,e=None:c.read(p,e)[0],q["source_proof"],candidate,Path(front["client"]).parent,q["expected_limits"])
parent_source=c.parse(c.read(q["parent_source"]["path"],q["parent_source"])[0]);c.need(parent_source["status"]=="PASS_COMPLETE_SOURCE_AND_DUAL60_INVERSE"and parent_source["original934_positions_retained"],"parent original934 source lineage")
capacity_lineage=c.parse(c.read(parent4["capacity_parent_source"]["path"],parent4["capacity_parent_source"])[0]);c.need(capacity_lineage["before"]=={n:{k:v[k]for k in("bytes","sha256")}for n,v in parent_source["source60"].items()},"complete60 original parent binding")
c.need(source_proof["client14_proof"]==front["client_index"],"exact stateful optimizer client proof")
selected={Path(name).name:{k:pin[k]for k in("bytes","sha256")}for name,pin in front_index["modules_after"].items()}
c.need(selected==front_modules and len(front_modules)==14 and set(front_modules)==set(oldidx["modules"])|{"_functional_partition.py"},"exact complete current14 membership")
c.need({p.name for p in Path(front["client"]).iterdir()if p.is_file()}==set(front_modules),"no omitted current module")
changed_modules=[name for name in front_modules if front_modules[name]!=oldidx["modules"].get(name)]
c.need(set(changed_modules)=={"__init__.py","_functional.py","_functional_partition.py","_tensor.py","optim.py"},"exact cumulative frontend changed modules")
module_derivations={}
def functions_of(raw):
 tree=ast.parse(raw.decode());out={}
 for node in tree.body:
  if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):out[node.name]=ast.get_source_segment(raw.decode(),node)
  elif isinstance(node,ast.ClassDef):
   for sub in node.body:
    if isinstance(sub,(ast.FunctionDef,ast.AsyncFunctionDef)):out[node.name+"."+sub.name]=ast.get_source_segment(raw.decode(),sub)
 return out
for name,pin in front_modules.items():
 raw,newpin=c.read(Path(front["client"])/name,pin);ast.parse(raw.decode());oldraw=c.read(source_basis/"client/heptatorch"/name,oldidx["modules"][name])[0]if name in oldidx["modules"]else b""
 oldtext=oldraw.decode();newtext=raw.decode();oldlines=oldtext.splitlines(keepends=True);newlines=newtext.splitlines(keepends=True);changes=[]
 import difflib
 for tag,a0,a1,b0,b1 in difflib.SequenceMatcher(a=oldlines,b=newlines,autojunk=False).get_opcodes():
  if tag!="equal":changes.append(dict(old_start=a0,old_end=a1,new_start=b0,new_end=b1,before="".join(oldlines[a0:a1]),after="".join(newlines[b0:b1])))
 reconstructed=list(oldlines)
 for r in reversed(changes):c.need("".join(reconstructed[r["old_start"]:r["old_end"]])==r["before"],"whole module forward segment");reconstructed[r["old_start"]:r["old_end"]]=r["after"].splitlines(keepends=True)
 c.need("".join(reconstructed)==newtext,"complete selected module forward")
 inverse=list(newlines)
 for r in reversed(changes):c.need("".join(inverse[r["new_start"]:r["new_end"]])==r["after"],"whole module inverse segment");inverse[r["new_start"]:r["new_end"]]=r["before"].splitlines(keepends=True)
 c.need("".join(inverse)==oldtext,"complete selected module inverse")
 of=functions_of(oldraw);nf=functions_of(raw)
 module_derivations[name]=dict(before=c.put(O/"frontend-before"/name,oldraw),after=c.put(O/"frontend-after"/name,raw),added=name not in oldidx["modules"],changed=raw!=oldraw,line_edits=changes,changed_functions=[k for k in of if k in nf and of[k]!=nf[k]],added_functions=[k for k in nf if k not in of],removed_functions=[k for k in of if k not in nf],whole_forward_inverse=True)
frontend_derivation=dict(status="PASS_COMPLETE14_SOURCE_LINEAGE_AND_WHOLE_MODULE_INVERSE",source_proof=q["source_proof"],qualified_current14_proof=front["client_index"],original13=oldidx["modules"],current14=front_modules,modules=module_derivations,all_original_numeric_inputs_unchanged=True)
idx["modules"]=copy.deepcopy(front_modules)
source_rows=[]
for name,oldpin in oldidx["source_outputs"].items():
 oldraw,_=c.read(source_basis/c.relative(name),oldpin)
 if name=="CLIENT_INPUTS.json":
  raw=c.encoded(front_modules);newpin={"derived_from":front["client_index"],**digest(raw)}
 elif name.startswith("client/heptatorch/"):
  module=Path(name).name;raw,newpin=c.read(Path(front["client"])/module,front_modules[module])
  d=module_derivations[module];c.need(c.read(Path(d["before"]["path"]),d["before"])[0]==oldraw and c.read(Path(d["after"]["path"]),d["after"])[0]==raw and d["whole_forward_inverse"],"complete current14 module derivation bound to original13")
 else:
  origin=candidate/c.relative(name) if name.startswith("tools/") else source_basis/c.relative(name)
  raw,newpin=c.read(origin)
  if not name.startswith("tools/current_runtime/source/"):c.need(raw==oldraw,"unchanged full helper")
 target=c.put(source/c.relative(name),raw);idx["source_outputs"][name]={k:target[k]for k in("bytes","sha256")}
 source_rows.append({"name":name,"old":oldpin,"new":idx["source_outputs"][name],"source":newpin,"changed":raw!=oldraw})
for module in sorted(set(front_modules)-set(oldidx["modules"])):
 name="client/heptatorch/"+module;raw,newpin=c.read(Path(front["client"])/module,front_modules[module]);target=c.put(source/c.relative(name),raw);idx["source_outputs"][name]={k:target[k]for k in("bytes","sha256")};source_rows.append(dict(name=name,old=None,new=idx["source_outputs"][name],source=newpin,changed=True,added=True))
c.need(len(idx["source_outputs"])==61 and len([name for name in idx["source_outputs"]if name.startswith("client/heptatorch/")])==14,"complete46 native source/helper files plus14 modules and one manifest")
for key in idx["products"]:idx["products"][key]={k:products[key][k]for k in("bytes","sha256")}
idx["external_calls"]=20560
for name in idx["objects"]:
 pin=cold["products"]["cold1"]["whole_products"][name];c.read(buildroot/c.relative(name),pin);idx["objects"][name]=pin
deltas=[]
def edit_file(name,edits):
 old=payload[name].decode();new=old
 for a,b in edits:
  c.need(new.count(a)==1,"unique exact physical census binding "+name+" "+a);new=new.replace(a,b,1)
 inv=new
 for a,b in reversed(edits):
  c.need(inv.count(b)==1,"unique complete binding inverse");inv=inv.replace(b,a,1)
 c.need(inv==old,"complete original program inverse");ast.parse(new);payload[name]=new.encode()
 deltas.append({"file":name,"old":digest(old.encode()),"new":digest(new.encode()),"edits":[{"old":a,"new":b}for a,b in edits],"whole_inverse":True})
edit_file("run_focused.py",[( 'build["functions"]==3950','build["functions"]==4065')])
edit_file("original2130/original2130.py",[
 ('exact joint-v6 cold image.','exact joint-v7 cold image.'),
 ('cold["actual_elf_external_calls"]==32767','cold["actual_elf_external_calls"]==20560'),
 ('build["functions"]==3950','build["functions"]==4065'),
 ('prep["functions"]==3950','prep["functions"]==4065'),
 ('prep["actual_elf_external_calls"]==32767','prep["actual_elf_external_calls"]==20560'),
 ('heptatorch.joint-v6.original2130-public.report.r40.v1','heptatorch.joint-v7.original2130-public.report.r40.v1'),
 ('PASS_PUBLIC_ORIGINAL2130_AND14_ON_JOINT_V6','PASS_PUBLIC_ORIGINAL2130_AND14_ON_JOINT_V7')])
for row in q["focused_evidence_edits"]:edit_file("run_focused.py",[(row["before"],row["after"])])
frozen_raw,_=c.read(Path(q["frozen_fill72"]["path"]),q["frozen_fill72"]);c.need(digest(frozen_raw)=={k:oldidx["fill72"]["native72_observations"][k]for k in("bytes","sha256")},"exact previously published frozen fill72 archive member")
restored_evidence=c.parse(c.read(Path(q["frozen_restore_report"]["path"]),q["frozen_restore_report"])[0]);c.need(restored_evidence["status"]=="PASS_ORIGINAL192_COMPLETED_EXECUTION_WITH_FULL_FROZEN_BYTES"and restored_evidence["only_missing_frozen_path_rebound"]["restored_member_pin"]==digest(frozen_raw),"complete restored original archive identity")
edit_file("native_alias64.py",[('len(q["modules"])==13','len(q["modules"])==14')])
edit_file("fixture/source/runner.py",[('len(profile["modules"])==13,"complete 13 module pins"','len(profile["modules"])==14,"complete 14 module pins"')])
for rel in("fill16/source/runner.py","fill72/source/runner.py"):edit_file(rel,[('len(profile["modules"])==13','len(profile["modules"])==14')])
edit_file("run_focused.py",[('"all_original_runners_observers_comparators_unchanged":True','"all_original_numerical_observers_comparators_unchanged":True,"frontend_membership_guards_13_to14":True')])
edit_file("run_fill16.py",[('"original_runner_and_comparison_unchanged":True','"original_numerical_observer_and_comparison_unchanged":True,"frontend_membership_guard_13_to14":True')])
fixture_bindings=[]
for folder in("fixture","fill16","fill72"):
 name=folder+"/FIXTURE_INPUTS.json";oldraw=payload[name];fi=c.parse(oldraw);oldfi=copy.deepcopy(fi);fi["files"]["source/runner.py"].update(digest(payload[folder+"/source/runner.py"]))
 inverse=copy.deepcopy(fi);inverse["files"]["source/runner.py"]=oldfi["files"]["source/runner.py"];c.need(c.encoded(inverse)==oldraw,"whole fixture index inverse; all cases/observers/reference unchanged")
 payload[name]=c.encoded(fi);fixture_bindings.append(dict(file=name,before=oldfi,after=fi,only_runner_pin_updated=True,whole_inverse=True))
idx["fixture_sha256"]=digest(payload["fixture/FIXTURE_INPUTS.json"])["sha256"];idx["fill16"]["fixture_sha256"]=digest(payload["fill16/FIXTURE_INPUTS.json"])["sha256"];idx["fill72"]["fixture_index"]=digest(payload["fill72/FIXTURE_INPUTS.json"])
fp=c.parse(payload["fill16-profile-template.json"]);fpold=copy.deepcopy(fp);fp["products"]=products;fp["modules"]=copy.deepcopy(front_modules);fp["fixture"].update(digest(payload["fill16/FIXTURE_INPUTS.json"]))

c.need({k:v for k,v in fp.items()if k not in("products","modules","fixture")}=={k:v for k,v in fpold.items()if k not in("products","modules","fixture")},"fill16 exact product, qualified client and reversible runner-index binding only")
payload["fill16-profile-template.json"]=c.encoded(fp)
oi=c.parse(payload["original2130/ORIGINAL2130_INPUTS.json"]);oldoi=copy.deepcopy(oi);oi["products"]=idx["products"];oi["modules"]=copy.deepcopy(front_modules)
for row in oi["census_edits"]:
 row["new"]=row["new"].replace("==32767","==20560").replace(":32767",":20560").replace("==3950","==4065").replace(":3950",":4065")
oi["census_edits"].append({"file":"prepare.py","old":'"modules":13',"new":'"modules":14'})
oi["census_edits"].append(q["original2130_member_edit"])
evidence=base/"evidence";alias_evidence=c.direct(Path(q["frozen_alias"]));c.read(alias_evidence/"alias64/reference-v1/actual/reference.jsonl",q["frozen_alias_reference"]);prefix="v5/original2130-binding-v1/"
for name,member in (("prepare.py","before.prepare.py"),("native-driver.py","before.native-driver.py")):
 raw,_=c.read(alias_evidence/(prefix+member),oi["evidence_members"][prefix+member]);old=raw.decode();new=old
 for row in oi["census_edits"]:
  if row["file"]==name:c.need(new.count(row["old"])==1,"unique original observer census");new=new.replace(row["old"],row["new"],1)
 inv=new
 for row in reversed(oi["census_edits"]):
  if row["file"]==name:c.need(inv.count(row["new"])==1,"unique observer inverse");inv=inv.replace(row["new"],row["old"],1)
 c.need(inv==old,"complete original numerical observer inverse");ast.parse(new);oi["adapted_source"][name]=digest(new.encode())
 c.put(O/("basis/original."+name),raw);c.put(O/("binding/after."+name),new.encode())
for name in oi["files"]:oi["files"][name]=digest(payload["original2130/"+name])
c.need({k:v for k,v in oi.items()if k not in("products","census_edits","adapted_source","files","modules")}=={k:v for k,v in oldoi.items()if k not in("products","census_edits","adapted_source","files","modules")},"frozen original2130 semantic inputs unchanged")
payload["original2130/ORIGINAL2130_INPUTS.json"]=c.encoded(oi);idx["original2130"]=digest(payload["original2130/ORIGINAL2130_INPUTS.json"])
changed=[name for name in payload if digest(payload[name])!=oldidx["files"][name]]
c.need(set(changed)=={"run_focused.py","run_fill16.py","original2130/original2130.py","original2130/ORIGINAL2130_INPUTS.json","fill16-profile-template.json","native_alias64.py","fixture/source/runner.py","fill16/source/runner.py","fill72/source/runner.py","fixture/FIXTURE_INPUTS.json","fill16/FIXTURE_INPUTS.json","fill72/FIXTURE_INPUTS.json"},"only twelve explicit source, frontend-member and input-index bindings")
for name,raw in payload.items():
 pin=c.put(newpkg/c.relative(name),raw);idx["files"][name]={k:pin[k]for k in("bytes","sha256")}
indexpin=c.put(newpkg/"INPUTS.json",c.encoded(idx))
bindings={"schema":"heptatorch.joint-v7.original-regression-bindings.r40.v1","status":"PASS_BINDINGS_ONLY","basis_index":idx_pin,"current_index":indexpin,"changed_package_files":changed,"whole_program_deltas":deltas,"all_other_package_files_identical":len(payload)-len(changed),"source_rows":source_rows,"original2130_before_index":oldoi,"original2130_after_index":oi,"fill16_before":fpold,"fill16_after":fp,"products":products,"actual_elf_external_calls":20560,"full_pytorch_rewrite_complete":False}
bindings["frontend_before"]=oldidx["modules"];bindings["frontend_after"]=front_modules;bindings["frontend_whole_module_derivation"]=frontend_derivation;bindings["client_index_normalized_to_plain14_schema"]=True;bindings["fixture_input_indexes"]=fixture_bindings;bindings["native_source60_and_runtime_client14_explicit"]=True
bindings["frozen_alias_binding"]=dict(path=str(alias_evidence),reference=q["frozen_alias_reference"],original_published_reference_bytes_unchanged=True,root_binding_derivation=q["root_alias_binding_derivation"])
c.put(O/"BINDINGS.json",c.encoded(bindings));c.unchanged()
python=[sys.executable,"-I","-S","-B"]
jobs=[
("focused192",[newpkg/"run_focused.py","--source",source,"--build",buildroot,"--evidence",evidence,"--output",O/"focused","--inputs-sha256",indexpin["sha256"],"--frozen-fill72",q["frozen_fill72"]["path"],"--alias-evidence",alias_evidence],1200),
("original2130",[newpkg/"original2130/original2130.py","--evidence",alias_evidence,"--cold-report",coldpath,"--cold-report-sha256",cold_pin["sha256"],"--client",source/"client/heptatorch","--output",O/"original2130","--inputs-sha256",idx["original2130"]["sha256"],"--timeout","600"],1800)]
print(json.dumps({"status":"PASS_BINDINGS_ONLY","package":str(newpkg),"inputs":indexpin,"populations":[192,2130,14],"changed_bindings":changed}),flush=True)
results=[]
def phase(t):
 name,args,timeout=t
 try:return {"name":name,"status":"PASS","phase":c.phase(O,name,python+args,timeout)}
 except BaseException as error:return {"name":name,"status":"FAIL","error":str(error),"traceback":traceback.format_exc()}
with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
 for row in pool.map(phase,jobs):results.append(row);print(json.dumps({k:row[k]for k in("name","status")}),flush=True)
reports={}
for name in("focused","original2130"):
 path=O/name/"report.json"
 if path.is_file():
  raw,pin=c.read(path);reports[name]={"pin":pin,"value":c.parse(raw)}
passed=all(row["status"]=="PASS"for row in results)
if passed:
 f=reports["focused"]["value"];r=reports["original2130"]["value"]
 c.need(f["status"]=="PASS_ALL192_FOCUSED_CASES_ON_ONE_JOINT_IMAGE"and f["cases"]==192,"all focused checks")
 c.need(r["status"]=="PASS_PUBLIC_ORIGINAL2130_AND14_ON_JOINT_V7"and r["original_numerical_cases"]==2130 and r["declared_protocol_cases"]==14 and r["native_sessions"]==2134 and r["numerical_fields"]==358756,"all original checks")
 for key in("image","runtime","manifest"):
  for rr in(f,r):c.need({k:rr["products"][key][k]for k in("bytes","sha256")}==idx["products"][key],"all populations same actual image")
c.unchanged()
report={"schema":"heptatorch.joint-v7.original-regression.execution.r40.v1","status":"PASS_ALL192_AND_ORIGINAL2130_PLUS14"if passed else"FAILURES_PRESERVED","phases":results,"reports":reports,"all_accepted_input_bytes_nine_fields_unchanged":True,"original_numerical_expectations_unchanged":True,"functions":4065,"units":42,"external_calls":20560,"products":products,"current_torch_executed":False,"full_pytorch_rewrite_complete":False}
report["frontend"]=front;report["changed_frontend_modules"]=changed_modules;report["unchanged_frontend_modules"]=[name for name in oldidx["modules"]if name not in changed_modules];report["all_other_frontend_modules_unchanged"]=True;report["runtime_client_modules"]=14;report["all_numerical_protocol_observers_and_expectations_unchanged"]=True
rp=c.put(O/"REPORT.json",c.encoded(report));print(json.dumps({"status":report["status"],"report":rp}),flush=True);raise SystemExit(0 if passed else 2)
