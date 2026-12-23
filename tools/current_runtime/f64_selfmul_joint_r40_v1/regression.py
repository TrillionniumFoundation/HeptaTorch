import ast,concurrent.futures,copy,hashlib,json,os,sys,types,traceback
from pathlib import Path
q=json.load(sys.stdin)
def digest(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
pkg=Path(q["basis_package"]);O=Path(q["output"]);base=Path(q["basis_source"]);candidate=Path(q["candidate"]);coldpath=Path(q["cold_report"])
common_raw=(pkg/"public_common.py").read_bytes()
assert digest(common_raw)==q["common"]
c=types.ModuleType("selfmul_regression_binding_io");c.__file__=str(pkg/"public_common.py");exec(compile(common_raw,c.__file__,"exec"),c.__dict__)
c.read(pkg/"public_common.py",q["common"])
c.need(not O.exists() and O.parent.is_dir(),"fresh complete regression directory")
idx_raw,idx_pin=c.read(pkg/"INPUTS.json",q["inputs"]);oldidx=c.parse(idx_raw);idx=copy.deepcopy(oldidx)
payload={name:c.read(pkg/c.relative(name),pin)[0]for name,pin in idx["files"].items()}
cold_raw,cold_pin=c.read(coldpath,q["cold_pin"]);cold=c.parse(cold_raw)
c.need(cold["status"]=="PASS_ONE_COLD_BUILD" and cold["actual_elf_external_calls"]==32707 and cold["native_compiler_and_linker_processes"]==43 and cold["limits"]==idx["limits"],"qualified combined native products")
buildroot=Path(cold["products"]["cold1"]["directory"]);buildraw,buildpin=c.read(buildroot/"build.json",cold["products"]["cold1"]["build"]);build=c.parse(buildraw)
c.need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==3963 and len(build["units"])==42 and len(build["processes"])==43 and build["objects_reused"]is False,"exact combined actual source census")
products={"build":buildpin}
for key,name in (("image","heptatorch"),("runtime","runtime.hepta"),("manifest","manifest.json")):
 products[key]=c.read(buildroot/name,cold["products"]["cold1"]["whole_products"][name])[1]
O.mkdir(mode=0o700);newpkg=O/"package";source=O/"candidate";newpkg.mkdir();source.mkdir()
c.put(O/"controller.py",q["controller"].encode());c.put(O/"request.json",c.encoded(q));c.put(O/"basis/INPUTS.json",idx_raw)
source_rows=[]
for name,oldpin in oldidx["source_outputs"].items():
 oldraw,_=c.read(base/c.relative(name),oldpin)
 origin=candidate/c.relative(name) if name.startswith("tools/") else base/c.relative(name)
 raw,newpin=c.read(origin)
 if not name.startswith("tools/current_runtime/source/"):c.need(raw==oldraw,"unchanged full helper/frontend")
 target=c.put(source/c.relative(name),raw);idx["source_outputs"][name]={k:target[k]for k in("bytes","sha256")}
 source_rows.append({"name":name,"old":oldpin,"new":idx["source_outputs"][name],"source":newpin,"changed":raw!=oldraw})
for key in idx["products"]:idx["products"][key]={k:products[key][k]for k in("bytes","sha256")}
idx["external_calls"]=32707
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
edit_file("run_focused.py",[( 'build["functions"]==3950','build["functions"]==3963')])
edit_file("original2130/original2130.py",[
 ('exact joint-v6 cold image.','exact savedmul joint cold image.'),
 ('cold["actual_elf_external_calls"]==32767','cold["actual_elf_external_calls"]==32707'),
 ('build["functions"]==3950','build["functions"]==3963'),
 ('prep["functions"]==3950','prep["functions"]==3963'),
 ('prep["actual_elf_external_calls"]==32767','prep["actual_elf_external_calls"]==32707'),
 ('heptatorch.joint-v6.original2130-public.report.r40.v1','heptatorch.selfmul-joint.original2130-public.report.r40.v1'),
 ('PASS_PUBLIC_ORIGINAL2130_AND14_ON_JOINT_V6','PASS_PUBLIC_ORIGINAL2130_AND14_ON_SELFMUL_JOINT')])
fp=c.parse(payload["fill16-profile-template.json"]);fpold=copy.deepcopy(fp);fp["products"]=products
c.need({k:v for k,v in fp.items()if k!="products"}=={k:v for k,v in fpold.items()if k!="products"},"fill16 product binding only")
payload["fill16-profile-template.json"]=c.encoded(fp)
oi=c.parse(payload["original2130/ORIGINAL2130_INPUTS.json"]);oldoi=copy.deepcopy(oi);oi["products"]=idx["products"]
for row in oi["census_edits"]:
 row["new"]=row["new"].replace("==32767","==32707").replace(":32767",":32707").replace("==3950","==3963").replace(":3950",":3963")
evidence=Path(q["evidence"]);prefix="v5/original2130-binding-v1/"
for name,member in (("prepare.py","before.prepare.py"),("native-driver.py","before.native-driver.py")):
 raw,_=c.read(evidence/"alias"/(prefix+member),oi["evidence_members"][prefix+member]);old=raw.decode();new=old
 for row in oi["census_edits"]:
  if row["file"]==name:c.need(new.count(row["old"])==1,"unique original observer census");new=new.replace(row["old"],row["new"],1)
 inv=new
 for row in reversed(oi["census_edits"]):
  if row["file"]==name:c.need(inv.count(row["new"])==1,"unique observer inverse");inv=inv.replace(row["new"],row["old"],1)
 c.need(inv==old,"complete original numerical observer inverse");ast.parse(new);oi["adapted_source"][name]=digest(new.encode())
 c.put(O/("basis/original."+name),raw);c.put(O/("binding/after."+name),new.encode())
for name in oi["files"]:oi["files"][name]=digest(payload["original2130/"+name])
c.need({k:v for k,v in oi.items()if k not in("products","census_edits","adapted_source","files")}=={k:v for k,v in oldoi.items()if k not in("products","census_edits","adapted_source","files")},"frozen original2130 semantic inputs unchanged")
payload["original2130/ORIGINAL2130_INPUTS.json"]=c.encoded(oi);idx["original2130"]=digest(payload["original2130/ORIGINAL2130_INPUTS.json"])
changed=[name for name in payload if digest(payload[name])!=oldidx["files"][name]]
c.need(set(changed)=={"run_focused.py","original2130/original2130.py","original2130/ORIGINAL2130_INPUTS.json","fill16-profile-template.json"},"only four explicit qualification bindings")
for name,raw in payload.items():
 pin=c.put(newpkg/c.relative(name),raw);idx["files"][name]={k:pin[k]for k in("bytes","sha256")}
indexpin=c.put(newpkg/"INPUTS.json",c.encoded(idx))
bindings={"schema":"heptatorch.selfmul-joint.original-regression-bindings.r40.v1","status":"PASS_BINDINGS_ONLY","basis_index":idx_pin,"current_index":indexpin,"changed_package_files":changed,"whole_program_deltas":deltas,"all_other_package_files_identical":len(payload)-len(changed),"source_rows":source_rows,"original2130_before_index":oldoi,"original2130_after_index":oi,"fill16_before":fpold,"fill16_after":fp,"products":products,"actual_elf_external_calls":32707,"full_pytorch_rewrite_complete":False}
c.put(O/"BINDINGS.json",c.encoded(bindings));c.unchanged()
python=[sys.executable,"-I","-S","-B"]
jobs=[
("focused192",[newpkg/"run_focused.py","--source",source,"--build",buildroot,"--evidence",evidence,"--output",O/"focused","--inputs-sha256",indexpin["sha256"]],1200),
("original2130",[newpkg/"original2130/original2130.py","--evidence",evidence/"alias","--cold-report",coldpath,"--cold-report-sha256",cold_pin["sha256"],"--client",source/"client/heptatorch","--output",O/"original2130","--inputs-sha256",idx["original2130"]["sha256"],"--timeout","600"],1800)]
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
 c.need(r["status"]=="PASS_PUBLIC_ORIGINAL2130_AND14_ON_SELFMUL_JOINT"and r["original_numerical_cases"]==2130 and r["declared_protocol_cases"]==14 and r["native_sessions"]==2134 and r["numerical_fields"]==358756,"all original checks")
 for key in("image","runtime","manifest"):
  for rr in(f,r):c.need({k:rr["products"][key][k]for k in("bytes","sha256")}==idx["products"][key],"all populations same actual image")
c.unchanged()
report={"schema":"heptatorch.selfmul-joint.original-regression.execution.r40.v1","status":"PASS_ALL192_AND_ORIGINAL2130_PLUS14"if passed else"FAILURES_PRESERVED","phases":results,"reports":reports,"all_accepted_input_bytes_nine_fields_unchanged":True,"original_numerical_expectations_unchanged":True,"functions":3963,"units":42,"external_calls":32707,"products":products,"current_torch_executed":False,"full_pytorch_rewrite_complete":False}
rp=c.put(O/"REPORT.json",c.encoded(report));print(json.dumps({"status":report["status"],"report":rp}),flush=True);raise SystemExit(0 if passed else 2)
