"""Install four frozen original3043 supervised-locator controls; syntax only."""
import ast,hashlib,json,os,resource,signal,stat,sys
from pathlib import Path,PurePosixPath
FIXED=json.loads("{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original3043-supervised-controls-v1\",\"bundle\":{\"bytes\":75754,\"sha256\":\"880efc88835e42ce4a13ee0f3de9c52c0536aa520fec0eb5e5d4dd1923b09571\"},\"files\":{\"PREPARE_ORIGINAL3043_C8FD.v1.py\":{\"bytes\":30725,\"sha256\":\"30d6cdfd22469fe0f546c92c1e064b4e0029d017c93cc2c1c9748a66684bb885\",\"git_blob\":\"ee3e22497e3827ef33518b476ab26fd2e6ad0697\"},\"CONTROL_INPUTS.json\":{\"bytes\":6902,\"sha256\":\"8b825ad642d1974ff9bad713921cd3afd1c03078e237ab3864e283d60d6ed2af\",\"git_blob\":\"3fb7847897913b6b7b857704bc681df9e6afda43\"},\"EXACT_TARGET.json\":{\"bytes\":4560,\"sha256\":\"44ccf7c74ebed8abc255e0379a3c1e86bb4aa9a05dc08affc2ab8844f5c11faa\",\"git_blob\":\"5d93939df0ba6fd0b3eecf5baea7c5d66575befe\"},\"SUPERVISED_LOCATOR_WHOLE_INVERSE.json\":{\"bytes\":25545,\"sha256\":\"84094156c1e032f930c33876179aaa12d11e78da574f0b7bdf3ba6b3421b6d1a\",\"git_blob\":\"71b13e2f8ff5388d8952cfb9dc5ac7ad36058770\"}}}")
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:
  need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def ordinary(p):
 p=Path(p);need(p.is_absolute() and ".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path");return p
def fsync_dir(p):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def put(root,name,b):
 need(str(PurePosixPath(name))==name and "/"not in name and name not in(".",".."),"fixed filename")
 p=ordinary(root/name)
 with p.open("xb")as f:f.write(b);f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 need(p.read_bytes()==b and p.lstat().st_nlink==1,"whole new control")
 return dict(path=str(p),**pin(b))
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated installer")
raw=sys.stdin.buffer.read(1048577);need(pin(raw)==FIXED["bundle"],"entire frozen bundle")
q=parse(raw);need(len(q["files"])==4,"all four")
files={};syntax=[]
for row in q["files"]:
 name=row["name"];need(name in FIXED["files"]and name not in files,"exact unique file")
 b=row["whole_utf8"].encode("utf-8");f=FIXED["files"][name]
 need(pin(b)=={k:f[k]for k in("bytes","sha256")}=={k:row[k]for k in("bytes","sha256")},"whole file pin")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==f["git_blob"]==row["git_blob"],"exact Git blob identity")
 need(row["path"]==FIXED["root"]+"/"+name,"fixed complete path");files[name]=b
 if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec");syntax.append(name)
 else:parse(b)
need(set(files)==set(FIXED["files"]),"closed four files")
candidate=files["PREPARE_ORIGINAL3043_C8FD.v1.py"].decode("utf-8")
inv=parse(files["SUPERVISED_LOCATOR_WHOLE_INVERSE.json"])
controls=parse(files["CONTROL_INPUTS.json"]);target=parse(files["EXACT_TARGET.json"])
need(pin(candidate.encode())==inv["after_controller"],"complete current preparer")
restored=candidate
for e in reversed(inv["edits"]):
 need(restored.count(e["after_utf8"])==1,"unique inverse block")
 restored=restored.replace(e["after_utf8"],e["before_utf8"])
need(pin(restored.encode())=={k:inv["before_controller"][k]for k in("bytes","sha256")},"complete original preparer restored")
forward=restored
for e in inv["edits"]:
 need(forward.count(e["before_utf8"])==1,"unique forward block")
 forward=forward.replace(e["before_utf8"],e["after_utf8"])
need(forward==candidate,"complete preparer forward equality")
need(inv["current_control_utf8"].encode()==files["CONTROL_INPUTS.json"],"complete current controls")
oldcontrols=parse(inv["original_control_utf8"])
need(oldcontrols["target_native"]["bytes"]==controls["target_native"]["bytes"]and oldcontrols["target_native"]["sha256"]==controls["target_native"]["sha256"],"same native bytes")
oldcontrols["target_native"]["path"]=controls["target_native"]["path"]
need(oldcontrols==controls,"only native control locator changes")
def frozen_target(source):
 found=[n for n in ast.parse(source).body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="FROZEN_CURRENT"]
 need(len(found)==1,"one frozen target")
 call=found[0].value
 need(isinstance(call,ast.Call)and isinstance(call.func,ast.Attribute)and isinstance(call.func.value,ast.Name)and call.func.value.id=="json"and call.func.attr=="loads"and len(call.args)==1 and not call.keywords and isinstance(call.args[0],ast.Constant)and isinstance(call.args[0].value,str),"literal target only")
 return parse(call.args[0].value)
need(frozen_target(candidate)==target,"complete current target literal")
oldtarget=frozen_target(restored);oldtarget["native"]["path"]=target["native"]["path"]
need(oldtarget==target and target["native"]==controls["target_native"],"only target native locator changes")
need(inv["only_data_paths"]==["FROZEN_CURRENT.native.path","control_inputs.target_native.path"],"exact two data paths")
need(all(inv[k]is True for k in("original_numeric_worker_unchanged","original_functions_unchanged","original_two_prior_cold_builds_preserved","original14_limits_preserved","resources_unchanged")),"unchanged original execution contract")
need(controls["current_candidate_ready"]is False and controls["full_SOURCE_admission"]is None,"no admission from materialization")
root=ordinary(FIXED["root"]);need(not os.path.lexists(root),"fresh create-only root");root.mkdir(mode=0o700)
written={n:put(root,n,files[n])for n in sorted(files)};bundle=put(root,"ORIGINAL_BUNDLE.json",raw)
report=dict(schema="r54.c8fd.original3043.supervised-controls-materialization.v1",status="PASS_EXACT_FOUR_CONTROLS_SYNTAX_AND_DATA_ONLY_INVERSE",files=written,original_bundle=bundle,python_AST_and_compile=syntax,full_preparer_forward_inverse=True,only_native_locator_changed=True,original_execution_contract_unchanged=True,materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),candidate_python_executed=False,compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False,original32_qualified=False,original3043_qualified=False)
report_raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();rr=put(root,"MATERIALIZATION_REPORT.json",report_raw)
need({x.name for x in root.iterdir()}==set(files)|{"ORIGINAL_BUNDLE.json","MATERIALIZATION_REPORT.json"},"closed six-file root");fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True),flush=True)
