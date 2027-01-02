"""Prepare exact240d source/native65/MACHINE64 once controls; no native stage executes."""
import ast,hashlib,json
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
HERE=B/"source/integrated240d4341-formal-ci-v1"
CAPTURE=Path("/tmp/heptatorch-integrated240d4341-formal-ci-v1")
T=CAPTURE/"control-prepared-v2"
REPO=T/"checkout";PREFIX="tools/current_runtime/integrated240d4341_formal_ci_v1";P=REPO/PREFIX
BASE=B/"root-lowp-typed-ci-v1/prepared-e157-v2/checkout"
OLDPREFIX="tools/current_runtime/typed_lowprecision_optimizers_ci_v1";OLD=BASE/OLDPREFIX
WF=".github/workflows/heptatorch-integrated240d4341-native65-machine64-once-v1.yml"
OLDWF=".github/workflows/heptatorch-typed-lowprecision-optimizers-full65-once-v1.yml"
OLDV6="tools/current_runtime/adam_lowp96c6_native65_machine64_v1"
SOURCE={"bytes":16237479,"sha256":"240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7"}
PROFILE={"bytes":86249,"sha256":"c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314"}
IMAGE={"bytes":16384000,"sha256":"dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4"}
COUNTS={"functions":4671,"blocks":45335,"instructions":215204,"units_planned":64};RELATIONS=[]
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 if type(b)is not bytes:b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,"existing frozen byte identity");return pin(b)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only prepared input")
 need(p.read_bytes()==b,"whole prepared readback");return pin(b)
def replace_one(t,a,b,edits):
 need(a!=b and t.count(a)==1,"one complete derivation edit")
 pos=t.index(a);edits.append({"before":a,"after":b,"offset":pos,"count":1})
 return t[:pos]+b+t[pos+len(a):]
def replace_all(t,a,b,edits):
 need(a and a!=b and t.count(a)>0,"nonempty complete binding edit")
 positions=[];start=0
 while True:
  i=t.find(a,start)
  if i<0:break
  positions.append(i);start=i+len(a)
 for i in reversed(positions):
  need(t[i:i+len(a)]==a,"exact global edit occurrence")
  t=t[:i]+b+t[i+len(a):];edits.append({"before":a,"after":b,"offset":i,"count":1})
 return t
def global_bind(t,name,value,edits):
 nodes=[n for n in ast.parse(t).body if isinstance(n,ast.Assign)and any(isinstance(a,ast.Name)and a.id==name for a in n.targets)]
 need(len(nodes)==1,"one fixed global role");return replace_one(t,ast.get_source_segment(t,nodes[0]),name+"="+value,edits)
def finish(name,old,t,edits):
 inv=t
 for e in reversed(edits):
  i=e["offset"];need(inv[i:i+len(e["after"])]==e["after"],"exact positioned inverse "+name)
  inv=inv[:i]+e["before"]+inv[i+len(e["after"]):]
 need(inv==old,"whole original source inverse "+name)
 if name.endswith(".py"):compile(t,str(P/name),"exec",dont_inherit=True,optimize=0)
 pp=put(P/name,t.encode())
 RELATIONS.append({"name":name,"before":{"text":old,"content":pin(old.encode())},"after":{"text":t,"content":pp},"edits":edits,"edit_rule":"apply ordered exact offsets; invert in reverse order","complete_inverse_equal":True})
 return t
def standard(name):
 old=(OLD/name).read_text();t=old;ed=[]
 for a,b in [(OLDPREFIX,PREFIX),("alpha-source","source"),("v6-restore","tool-restore"),("heptatorch-typed-lowprecision-","heptatorch-integrated240d4341-"),("heptatorch.composed-alpha","heptatorch.integrated240d4341")]:
  if a in t:t=replace_all(t,a,b,ed)
 line='assert len(_RAW)==8926 and hashlib.sha256(_RAW).hexdigest()=="d91a163c78196b708f5d7240392ec19b14d06d6ab02f8a3739bbe7a19adc4887"'
 if line in t:t=replace_one(t,line,'assert len(_RAW)=='+str(len(common.encode()))+' and hashlib.sha256(_RAW).hexdigest()=='+repr(pin(common.encode())["sha256"]),ed)
 return old,t,ed
for f in sorted((CAPTURE/"checkout"/PREFIX/"frozen").iterdir()):
 need(f.is_file() and not f.is_symlink(),"frozen current original control");put(P/"frozen"/f.name,f.read_bytes())
for origin in(CAPTURE/"source-capture-v1",CAPTURE/"tool-capture-v1"):
 for folder in("source-capsule","tool-capsule","frozen"):
  d=origin/folder
  if d.exists():
   for f in sorted(d.iterdir()):
    need(f.is_file()and not f.is_symlink(),"ordinary capture payload");put(P/folder/f.name,f.read_bytes())
put(P/"RUN_BOUNDED.py",(HERE/"RUN_BOUNDED.py").read_bytes())
fixed={f.name:pin(f.read_bytes())for f in sorted((P/"frozen").iterdir())if f.is_file()}
need(set(fixed)=={"ORIGINAL_NATIVE65.py","ORIGINAL_LOCAL_MACHINE64.py","ORIGINAL_MACHINE64_CONTROLLER.py","ORIGINAL_SUPERVISED65.py","CHECK_COMPLETE_ORIGINAL_HEADER.py","RESTORE_CURRENT_SOURCE.py","RESTORE_FIXED_TOOL_INPUTS.py","ENTRY.py","PROFILE.json","SOURCE_CAPSULE_INDEX.json","TOOL_INPUTS_INDEX.json"},"entire frozen control population")
si=json.loads((P/"frozen/SOURCE_CAPSULE_INDEX.json").read_bytes());ti=json.loads((P/"frozen/TOOL_INPUTS_INDEX.json").read_bytes())
need(si["source"]==SOURCE and si["profile"]==PROFILE and len(si["files"])==114,"complete source capsule binding")
need(json.loads((CAPTURE/"source-capture-v1/COMPLETE_SOURCE_IMPORT_CENSUS.json").read_bytes())["imported_calls"]==27476,"actual all64 imported calls")
need(ti["tool_files"]==len(ti["files"])==5,"all original five consumed tool/header bodies")
old=(OLD/"COMMON.py").read_text();t=old;ed=[]
for n,v in [("PREFIX",repr(PREFIX)),("FIXED",repr(fixed)),("SOURCE",repr(SOURCE)),("PROFILE",repr(PROFILE)),("COUNTS",repr(COUNTS))]:t=global_bind(t,n,v,ed)
t=replace_one(t,"WATCH={}","EXPECTED_IMAGE="+repr(IMAGE)+"\nEXPECTED_IMPORTED_CALLS=27476\nWATCH={}",ed)
for a,b in [("alpha-source","source"),("complete4634 source population","complete4671 source population"),("heptatorch.composed-alpha","heptatorch.integrated240d4341")]:t=replace_all(t,a,b,ed)
common=finish("COMMON.py",old,t,ed)
old,t,ed=standard("PREPARE_CONTROLS.py")
t=replace_one(t,'base=a.root/"tool-restore/restored";toolroot=base/"input/toolchain"','base=a.root/"tool-restore";toolroot=base/"input/toolchain"',ed)
def branch_of(t):
 main=next(n for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)and n.name=="main");tr=next(n for n in main.body if isinstance(n,ast.Try))
 return next(n for n in tr.body if isinstance(n,ast.If)and isinstance(n.test,ast.Compare)and isinstance(n.test.left,ast.Attribute)and n.test.left.attr=="mode")
branch=branch_of(t);node=next(n for n in branch.body if isinstance(n,ast.Assign)and any(isinstance(a,ast.Name)and a.id=="changes"for a in n.targets))
replacement='''changes=[assignment(before,"PACKAGE","Path("+repr(str(package_path))+")"),assignment(before,"TOOLS","Path("+repr(str(toolroot))+")"),assignment(before,"OUT","Path("+repr(str(native))+")"),
    ('heptatorch.integrated240d4341-sum-mean-constant.new-local-original65-diagnostic.v1','heptatorch.integrated240d4341.new-ci-original65-observer.v1',1),
    ('RLIMIT_AS per-process; actual cgroup unavailable','RLIMIT_AS per-process; separate CI_STAGE_REPORT records actual aggregate cgroup',1)]'''
t=replace_one(t,ast.get_source_segment(t,node),replacement,ed)
for a,b in [
 ('need(s["schema"]=="heptatorch.typede157e693.new-ci-original65-observer.v1"','need(s["schema"]=="heptatorch.integrated240d4341.new-ci-original65-observer.v1"'),
 ('build["complete_core_bodies_matched"]==4634','build["complete_core_bodies_matched"]==4671'),
 ('need(imported==27263,','need(imported==EXPECTED_IMPORTED_CALLS,'),
 ('expected_counts={"functions":4634,"blocks":45030,"instructions":213070,"external_calls":imported,"unit_count":64}','expected_counts={"functions":4671,"blocks":45335,"instructions":215204,"external_calls":imported,"unit_count":64}'),
 ('same(build["limits"],LIMITS,"all original14 limits")','same(build["limits"],LIMITS,"all original14 limits")\n   same(short(pin(image)),EXPECTED_IMAGE,"whole deterministic new240d image identity")')]:t=replace_one(t,a,b,ed)
branch=branch_of(t);node=next(n for n in branch.orelse if isinstance(n,ast.Assign)and any(isinstance(a,ast.Name)and a.id=="changes"for a in n.targets))
replacement='''changes=[assignment(before,"PACKAGE","Path("+repr(str(package_path))+")"),assignment(before,"BUILD_ROOT","Path("+repr(str(native))+")"),assignment(before,"ARTIFACT","Path("+repr(str(base))+")"),
    assignment(before,"EXPECTED_REPORT",json.dumps(short(pin(nr)),separators=(",",":"))),assignment(before,"EXPECTED_BUILD",json.dumps(short(pin(br)),separators=(",",":"))),
    ('heptatorch.integrated240d4341-sum-mean-constant.new-local-original65-diagnostic.v1','heptatorch.integrated240d4341.new-ci-original65-observer.v1',1),
    ('Path("/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/compact-native-v3/toolchain")','Path('+repr(str(toolroot))+')',1),
    ('"aggregate_cgroup_unavailable":True','"aggregate_cgroup_verified_by_this_observer":False',1)]'''
t=replace_one(t,ast.get_source_segment(t,node),replacement,ed)
a='   before=f["ORIGINAL_LOCAL_MACHINE64.py"].decode()\n'
b='''   before=f["ORIGINAL_LOCAL_MACHINE64.py"].decode()
   assignments={n.targets[0].id:n.value for n in ast.parse(before).body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)}
   same(ast.literal_eval(assignments["EXPECTED_COUNTS"]),expected_counts,"whole frozen current machine counts")
   same(ast.literal_eval(assignments["EXPECTED_PROFILE"]),PROFILE,"whole frozen machine profile")
   same(ast.literal_eval(assignments["EXPECTED_ENTRY"]),short(FIXED["ENTRY.py"]),"whole frozen machine ENTRY")
   same(ast.literal_eval(assignments["EXPECTED_IMAGE"]),EXPECTED_IMAGE,"whole frozen machine image")
'''
t=replace_one(t,a,b,ed);finish("PREPARE_CONTROLS.py",old,t,ed)
old,t,ed=standard("RUN_STAGE.py");finish("RUN_STAGE.py",old,t,ed)
old,t,ed=standard("CHECK_FINAL.py")
line=next(x for x in t.splitlines()if 'checks["v6"]='in x)
newline='  checks["tools"]=preceding_process(a,"tool-restore-process",["/usr/bin/python3","-I","-S","-B",str(a.repo/PREFIX/"frozen/RESTORE_FIXED_TOOL_INPUTS.py"),"--capsule",str(a.repo/PREFIX/"tool-capsule"),"--index",str(a.repo/PREFIX/"frozen/TOOL_INPUTS_INDEX.json"),"--index-bytes",str(FIXED["TOOL_INPUTS_INDEX.json"]["bytes"]),"--index-sha256",FIXED["TOOL_INPUTS_INDEX.json"]["sha256"],"--output",str(a.root/"tool-restore")],60,90,536870912,"PASS_FIVE_FIXED_TOOL_AND_HEADER_INPUTS_BYTE_EXACT")'
t=replace_one(t,line,newline,ed)
for a,b in [
 ('("v6","tool-restore/REPORT.json","PASS_ALL123_PARTS_AND375_MEMBERS_COMPLETE_INVERSE")','("tools","tool-restore/RESTORE_REPORT.json","PASS_FIVE_FIXED_TOOL_AND_HEADER_INPUTS_BYTE_EXACT")'),
 ('b["complete_core_bodies_matched"]==4634','b["complete_core_bodies_matched"]==4671'),
 ('same(b["limits"],LIMITS,"unchanged original build limits")','same(b["limits"],LIMITS,"unchanged original build limits")\n  same(short(ip),EXPECTED_IMAGE,"entire deterministic240d fresh image")'),
 ('same(mo["original_limits"],LIMITS,"complete machine original caps")','same(mo["original_limits"],LIMITS,"complete machine original caps")\n  need(mo["imported_call_occurrences"]==EXPECTED_IMPORTED_CALLS,"all27476 actual imported calls")')]:t=replace_one(t,a,b,ed)
finish("CHECK_FINAL.py",old,t,ed)
old,t,ed=standard("CHECK_PREFLIGHT.py")
t=replace_one(t,'{"functions":4634,"blocks":45030,"instructions":213070,"external_calls":1,"unit_count":64}','{"functions":4671,"blocks":45335,"instructions":215204,"external_calls":27476,"unit_count":64}',ed)
t=replace_one(t,OLDWF.replace("heptatorch-typed-lowprecision-","heptatorch-integrated240d4341-"),WF,ed)
a='  python=[]\n'
b='''  tool_index=parse(f["TOOL_INPUTS_INDEX.json"]);need(tool_index["tool_files"]==len(tool_index["files"])==5,"whole fixed five tools and header source roles")
  tool_rows={r["path"]:r for r in tool_index["files"]};need(len(tool_rows)==5,"unique fixed tool roles")
  profile=parse(f["PROFILE.json"])
  for role,name in(("compiler","stack-module-compiler"),("linker","stack-linker-session")):same(short(tool_rows["input/toolchain/"+name]),profile["toolchain"][role],"whole original tool/profile equality")
  need(sum(r["bytes"]for r in tool_rows.values())==tool_index["decoded_bytes"],"entire five-body byte extent")
  python=[]
'''
t=replace_one(t,a,b,ed);finish("CHECK_PREFLIGHT.py",old,t,ed)
for name in("EMIT_RESULT_LOG.py","READ_PACKED_RESULT_LOG.py"):
 old,t,ed=standard(name)
 if "'tool-restore/REPORT.json'"in t:t=replace_one(t,"'tool-restore/REPORT.json'","'tool-restore/RESTORE_REPORT.json'",ed)
 finish(name,old,t,ed)
oldwf=(BASE/OLDWF).read_text();w=json.loads(oldwf)
w["name"]="Integrated 240d complete SOURCE native65 and MACHINE64 once"
w["concurrency"]={"group":"heptatorch-integrated240d4341-full65-once-v1","cancel-in-progress":False}
w["on"]={"push":{"branches":["main"],"paths":[PREFIX+"/TRIGGER.json"]}}
for step in w["jobs"]["full65"]["steps"]:
 if "run"in step:
  v=step["run"]
  for a,b in [(OLDPREFIX,PREFIX),(OLDV6,PREFIX),("TYPED_CI_ROOT","INTEGRATED_CI_ROOT"),("heptatorch-typed-lowprecision-full65-v1-","heptatorch-integrated240d4341-full65-v1-"),("heptatorch-typed-lowprecision-","heptatorch-integrated240d4341-"),("alpha-source","source"),("v6-restore","tool-restore"),("46250","__MANIFEST_BYTES__"),("41ee1122037c810e5b5d01c8a7aa20528258969ded1b1c45b3d7c2b55e98bb61","__MANIFEST_SHA256__")]:v=v.replace(a,b)
  v=v.replace("--index-bytes 37541","--index-bytes "+str(fixed["SOURCE_CAPSULE_INDEX.json"]["bytes"])).replace("1aefbd098a91c02a6e95d889847b7dbf225c399c5586dd4b8e739b54d5c8ac01",fixed["SOURCE_CAPSULE_INDEX.json"]["sha256"])
  if "custody-controls-v2/RESTORE_COMPLETE_ORIGINALS.py"in v:
   step["name"]="Restore the complete five fixed compiler linker and header bodies"
   v='set -euo pipefail\n/usr/bin/python3 -I -S -B "$GITHUB_WORKSPACE/'+PREFIX+'/RUN_BOUNDED.py" --cpu 60 --wall 90 --as-bytes 536870912 --output "$INTEGRATED_CI_ROOT/tool-restore-process" -- /usr/bin/python3 -I -S -B "$GITHUB_WORKSPACE/'+PREFIX+'/frozen/RESTORE_FIXED_TOOL_INPUTS.py" --capsule "$GITHUB_WORKSPACE/'+PREFIX+'/tool-capsule" --index "$GITHUB_WORKSPACE/'+PREFIX+'/frozen/TOOL_INPUTS_INDEX.json" --index-bytes '+str(fixed["TOOL_INPUTS_INDEX.json"]["bytes"])+' --index-sha256 '+fixed["TOOL_INPUTS_INDEX.json"]["sha256"]+' --output "$INTEGRATED_CI_ROOT/tool-restore"\n'
  step["run"]=v
 if "uses"in step and step["uses"].startswith("actions/checkout@"):step["with"]["sparse-checkout"]="/"+PREFIX+"/\n/"+WF+"\n"
 if "uses"in step and step["uses"].startswith("actions/upload-artifact@"):
  step["with"]["name"]="integrated240d4341-full65-machine64-v1-complete-"+"$"+"{{ github.run_id }}-"+"$"+"{{ github.run_attempt }}"
  step["with"]["path"]="$"+"{{ env.INTEGRATED_CI_ROOT }}"
template=enc(w);put(P/"WORKFLOW_TEMPLATE.json",template)
put(P/"TRIGGER.json",{"schema":"heptatorch.integrated240d4341.formal-once-trigger.v1","identity":"independent-final240d-source-native65-machine64-v1","source":SOURCE,"profile":PROFILE,"image":IMAGE,"counts":COUNTS,"imported_calls":27476,"original_budgets":{"source_CPU":10,"source_wall":15,"source_AS":268435456,"stage_wall":600,"per_tool_wall":120,"stage_memory":4294967296},"reuse_any_prior_native_or_CI_identity":False})
files=[]
for p in sorted(P.rglob("*")):
 if p.is_file():files.append({"path":p.relative_to(REPO).as_posix(),**pin(p.read_bytes())})
need(not any(x["path"].endswith("CHECKOUT_INPUTS.json")for x in files),"no circular self pin")
mb=enc({"schema":"heptatorch.integrated240d4341.full65-ci.checkout.v1","file_count":len(files),"files":files});mp=put(P/"CHECKOUT_INPUTS.json",mb)
wf=template.replace(b"__MANIFEST_BYTES__",str(len(mb)).encode()).replace(b"__MANIFEST_SHA256__",mp["sha256"].encode());put(REPO/WF,wf)
RELATIONS.append({"name":"WORKFLOW_TEMPLATE.json","before":{"content":pin(oldwf.encode()),"text":oldwf},"after":{"content":pin(template),"text":template.decode()},"complete_before_after_retained":True,"original_cgroup_limits_600_120_4GiB_preserved":True,"new_unique_workflow_and_trigger_only":True,"original_inputs_replaced_by_complete_current_source_and_same_five_tool_bodies":True})
rp=put(HERE/"COMPLETE_FORMAL_CONTROL_RELATIONS.v2.json",{"schema":"heptatorch.integrated240d4341.formal-complete-control-derivation.v1","source":SOURCE,"profile":PROFILE,"image":IMAGE,"source_counts":COUNTS,"imported_calls":27476,"original_algorithms_and14_caps_preserved":True,"controller_relations":RELATIONS,"workflow":{"path":WF,"template":pin(template),"final":pin(wf),"manifest":mp,"substitutions":[{"before":"__MANIFEST_BYTES__","after":str(len(mb))},{"before":"__MANIFEST_SHA256__","after":mp["sha256"]}]},"native_or_machine_executed":False,"new_CI_triggered":False})
ip=put(HERE/"PREPARED_FORMAL_INVENTORY.v2.json",{"schema":"heptatorch.integrated240d4341.prepared-formal-inventory.v1","checkout_root":str(REPO),"prefix":PREFIX,"workflow":WF,"manifest":mp,"files":files,"source":SOURCE,"profile":PROFILE,"image":IMAGE,"counts":COUNTS,"imported_calls":27476,"native_or_machine_executed":False})
print(json.dumps({"status":"PASS_PREPARED_COMPLETE_CURRENT113_AND_FIVE_TOOL_FORMAL_CONTROLS_ONLY","files":len(files),"manifest":mp,"relations":rp,"inventory":ip,"workflow":pin(wf)},sort_keys=True))
