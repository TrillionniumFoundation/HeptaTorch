import ast,copy,hashlib,json,os,stat,tempfile,types
from pathlib import Path

P=Path("/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge")
O=P/"owner-adjoint-materialization-v1"
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
TARGET=H+"/r54-unified-owner134-relation-controls-v1"
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def sha(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,"existing exact output "+n)
 else:
  with p.open("xb")as f:f.write(b)
 return dict(name=n,local_path=str(p),**pin(b),git_sha=sha(b))
contract_raw=(P/"precision/FINAL_COMPONENT_CONTRACT.json").read_bytes()
need(pin(contract_raw)==dict(bytes=18425,sha256="47ddd776ff84ea3b9eaad7a57194f967c673db69ab32b5fc770713ed3b83dc1b54"),"complete frozen component contract")
contract=json.loads(contract_raw)
modules=[]
for r in contract["exact_external_module_rows"]:
 r={k:r[k]for k in("path","bytes","sha256")}
 b=(P/"precision/prepared"/Path(r["path"]).name).read_bytes()
 need(pin(b)=={k:r[k]for k in("bytes","sha256")},"whole fixed module")
 ast.parse(b);compile(b,r["path"],"exec",dont_inherit=True)
 modules.append(dict(name=Path(r["path"]).name,row=r,utf8=b.decode()))
need(len(modules)==2 and {x["name"]for x in modules}=={"OWNER134_CHAIN_RELATION.py","ADJOINT_CURRENT_RELATION.py"},"two exact modules")
q=dict(schema="r54.unified.owner134-adjoint.complete-module-materialization.v1",
 parent=H,directory=TARGET,expected_version="absent",create_only=True,no_overwrite_or_delete=True,
 model_executed=False,H_executed=False,full_SOURCE_admission=None,
 component_contract=dict(path="immutable-git:4ddae3d4bb2a358b12277cfa74a58568a30ae7a5",**pin(contract_raw)),
 files=modules,file_count=2,complete_bytes=sum(x["row"]["bytes"]for x in modules),
 closed_names=sorted(x["name"]for x in modules))
request=enc(q)
old=(P/"source-parent-v5/PRELOAD_V5.py").read_text()
need(pin(old.encode())==dict(bytes=8326,sha256="9b565dbb807da8be243e329b1c563ea220ad5f939e20c2ce5464c3bd6ac3dbe2"),"original complete atomic preloader")
fixed_rows={x["name"]:x["row"]for x in modules}
validation='''def validate_preload(q):
 need(type(q)is dict and set(q)=={"schema","parent","directory","expected_version","create_only","no_overwrite_or_delete","model_executed","H_executed","full_SOURCE_admission","component_contract","files","file_count","complete_bytes","closed_names"},"complete exact two-module contract fields")
 need(q["schema"]=="r54.unified.owner134-adjoint.complete-module-materialization.v1"
  and q["expected_version"]=="absent"and q["create_only"]is True
  and q["no_overwrite_or_delete"]is True,"exact create-only complete modules")
 need(q["model_executed"]is False and q["H_executed"]is False and q["full_SOURCE_admission"]is None,"unqualified complete source modules only")
 need(q["component_contract"]==COMPONENT_CONTRACT,"exact complete already-frozen component contract")
 parent=ordinary(q["parent"]);target=ordinary(q["directory"]);staging=ordinary(str(target)+".staging");audit=ordinary(str(target)+"-materialization")
 need(parent.is_dir()and target.parent==staging.parent==audit.parent==parent
  and len({parent,target,staging,audit})==4,"one ordinary parent and three independent new directories")
 need(all(not os.path.lexists(p)for p in(target,staging,audit)),"fresh create-only input/staging/audit paths")
 files={};rows={}
 for value in q["files"]:
  need(set(value)=={"name","row","utf8"},"complete exact module payload")
  name=relative(value["name"]);need("/"not in name and name not in files,"unique simple module filename")
  b=value["utf8"].encode();r=row(value["row"])
  need(r==MODULE_ROWS.get(name)==dict(path=str(target/name),**pin(b))and b.decode()==value["utf8"],"whole fixed module identity")
  import ast
  ast.parse(b,filename=str(target/name));compile(b,str(target/name),"exec",dont_inherit=True)
  files[name]=b;rows[name]=r
 need(len(files)==q["file_count"]==2 and sum(len(b)for b in files.values())==q["complete_bytes"]==53594
  and sorted(files)==q["closed_names"]==sorted(MODULE_ROWS),"both complete fixed source modules and AST")
 return parent,target,staging,audit,files,rows
'''
def function(s,name):
 tree=ast.parse(s);n=next(x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))and x.name==name)
 return "".join(s.splitlines(keepends=True)[n.lineno-1:n.end_lineno])+"\n"
# Preserve original create-only writes, fsync, complete staged/readback validation, atomic rename and durable failure state.
new=old;edits=[]
def edit(before,after):
 global new
 need(new.count(before)==1,"one exact complete replacement")
 original=new
 new=new.replace(before,after,1)
 edits.append(dict(before=before,after=after,input=pin(original.encode()),output=pin(new.encode()),occurrences=1))
edit('PRELOAD_PACKET_PIN='+old.split('PRELOAD_PACKET_PIN=',1)[1].split("\n",1)[0],
     'PRELOAD_PACKET_PIN='+json.dumps(pin(request),sort_keys=True,separators=(",",":")))
edit('PRELOAD_ROOT='+old.split('PRELOAD_ROOT=',1)[1].split("\n",1)[0],
     'PRELOAD_ROOT='+json.dumps(TARGET)+'\nMODULE_ROWS='+json.dumps(fixed_rows,sort_keys=True,separators=(",",":"))+'\nCOMPONENT_CONTRACT='+json.dumps(q["component_contract"],sort_keys=True,separators=(",",":")))
edit(function(new,"validate_preload"),validation+"\n")
edit("schema='r54.matching-inspection.exact-source-preload-materialization.v5',status='PASS_FOURTEEN_EXACT_PRELOAD_INPUTS_ONLY',directory=str(target),file_count=14",
     "schema='r54.unified.owner134-adjoint.complete-module-materialization-report.v1',status='PASS_TWO_COMPLETE_OWNER_ADJOINT_MODULES_MATERIALIZED_ONLY',directory=str(target),file_count=2")
edit("all14_complete_readbacks=readbacks","all2_complete_readbacks=readbacks")
edit("all_original_MCP_utf8_bytes_preserved=True","all_complete_source_utf8_bytes_preserved=True,all2_AST_compiled_without_execution=True,component_contract=q['component_contract']")
edit("file_count=14,full_SOURCE_admission=None","file_count=2,full_SOURCE_admission=None")
ast.parse(new);compile(new,"<complete-owner-adjoint-materializer>","exec")
x=old
for e in edits:
 need(pin(x.encode())==e["input"]and x.count(e["before"])==1,"forward complete stage")
 x=x.replace(e["before"],e["after"],1);need(pin(x.encode())==e["output"],"forward complete bytes")
need(x==new,"complete forward")
for e in edits[::-1]:
 need(pin(x.encode())==e["output"]and x.count(e["after"])==1,"inverse complete stage")
 x=x.replace(e["after"],e["before"],1);need(pin(x.encode())==e["input"],"inverse complete bytes")
need(x==old,"complete inverse")
unchanged={}
for n in ("need","pin","unique","parse","ordinary","fsync_dir","ident","encoded","row","relative","write","publish","closed_tree","preload_main"):
 a=function(old,n);b=function(new,n);need(a==b,"unchanged original helper "+n);unchanged[n]=pin(a.encode())
inverse=dict(schema="r54.complete-source-whole-forward-inverse.v1",before=pin(old.encode()),after=pin(new.encode()),before_utf8=old,after_utf8=new,edits=edits,complete_inverse_replayed=True,original_helpers=unchanged,original_write_publish_failure_boundary_preserved=True)
args=dict(host="ai395",executable="/usr/bin/python3",args=["-I","-S","-B","-c",new],cwd=H,env={"PYTHONHASHSEED":"0"},stdin_utf8=request.decode(),timeout_seconds=35,memory_max_bytes=268435456,nice=19,idempotency_key="r54-unified-owner134-adjoint-two-whole-modules-v1")
launch=enc(args)
need(len(request)<1048576 and len(new.encode())<131072,"original single-argument and stdin boundaries")

# Execute the actual production materialization function on an isolated filesystem.
# Only its explicit fixed root/row constants are mapped to the test's temporary root.
module=types.ModuleType("two_module_materializer_fixture");module.__dict__["__name__"]="fixture";exec(compile(new,"<complete-owner-adjoint-materializer>","exec"),module.__dict__)
checks=[]; failures=[]
with tempfile.TemporaryDirectory(prefix="heptatorch-owner-adjoint-fs-")as td:
 parent=Path(td);target=parent/"modules"
 fixture=copy.deepcopy(q);fixture["parent"]=str(parent);fixture["directory"]=str(target)
 for v in fixture["files"]:v["row"]["path"]=str(target/v["name"])
 module.MODULE_ROWS={v["name"]:v["row"]for v in fixture["files"]}
 module.PRELOAD_ROOT=str(target);module.PRELOAD_PARENT=str(parent)
 def absent():
  return all(not os.path.lexists(x)for x in(target,Path(str(target)+".staging"),Path(str(target)+"-materialization")))
 def refuse(label,change):
  need(absent(),"negative fixture begins absent")
  mutated=copy.deepcopy(fixture);change(mutated)
  try:module.validate_preload(mutated)
  except (ValueError,TypeError,KeyError,SyntaxError)as e:
   need(absent(),"negative rejected before any directory create");checks.append(dict(name=label,rejected=True,error_type=type(e).__name__,error=str(e),all_directories_absent=True));return
  raise AssertionError("accepted negative "+label)
 refuse("one source byte changed",lambda x:x["files"][0].__setitem__("utf8",x["files"][0]["utf8"]+"\n"))
 refuse("one source identity changed",lambda x:x["files"][1]["row"].__setitem__("sha256","0"*64))
 refuse("missing module",lambda x:x["files"].pop())
 refuse("duplicate module",lambda x:x["files"].append(copy.deepcopy(x["files"][0])))
 refuse("extra closed member",lambda x:x["closed_names"].append("extra.py"))
 refuse("escape member",lambda x:x["files"][0].__setitem__("name","../escape.py"))
 refuse("false contract pin",lambda x:x["component_contract"].__setitem__("sha256","0"*64))
 refuse("false prior qualification",lambda x:x.__setitem__("full_SOURCE_admission","PASS"))
 refuse("overwrite allowed",lambda x:x.__setitem__("expected_version","any"))
 for suffix in ("",".staging","-materialization"):
  blocked=Path(str(target)+suffix);blocked.mkdir()
  try:
   try:module.validate_preload(copy.deepcopy(fixture))
   except ValueError as e:checks.append(dict(name="existing path "+suffix,rejected=True,error=str(e)))
   else:raise AssertionError("existing path accepted")
  finally:blocked.rmdir()
 fixture_raw=enc(fixture);result=module.materialize_preload(fixture,fixture_raw)
 actual=json.loads(Path(result["report"]["path"]).read_bytes())
 need(result["file_count"]==2 and actual["file_count"]==2 and actual["atomic_directory_publish"]is True,"actual atomic publish result")
 need(sorted(x.name for x in target.iterdir())==fixture["closed_names"],"actual target closure")
 for v in fixture["files"]:need((target/v["name"]).read_bytes()==v["utf8"].encode(),"every complete module byte")
 need(not Path(str(target)+".staging").exists(),"atomic staging removed only through successful rename")
 checks.append(dict(name="real production function atomic two-file publish",passed=True,report=actual))
 # A second actual call rejects before overwriting the previously published bytes.
 before={p.name:p.read_bytes()for p in target.iterdir()}
 try:module.materialize_preload(fixture,fixture_raw)
 except ValueError as e:checks.append(dict(name="actual repeat refuses without modification",rejected=True,error=str(e)))
 else:raise AssertionError("repeat unexpectedly succeeded")
 need(before=={p.name:p.read_bytes()for p in target.iterdir()},"repeat preserved every published byte")
 # Failure after audit/staging creation is durable; original function keeps its unmodified try/except.
 second=parent/"failure-modules";fq=copy.deepcopy(fixture);fq["directory"]=str(second)
 for v in fq["files"]:v["row"]["path"]=str(second/v["name"])
 module.MODULE_ROWS={v["name"]:v["row"]for v in fq["files"]}
 original_publish=module.publish
 def blocked_publish(staging,target):raise OSError("injected pre-rename filesystem failure")
 module.publish=blocked_publish
 try:module.materialize_preload(fq,enc(fq))
 except OSError:pass
 else:raise AssertionError("injected failure unexpectedly passed")
 finally:module.publish=original_publish
 failure=json.loads(Path(str(second)+"-materialization/FAILURE.json").read_bytes())
 need(not second.exists()and Path(str(second)+".staging").is_dir()and failure["publish_completed"]is False and failure["no_overwrite_or_delete"]is True,"durable original failure boundary")
 for v in fq["files"]:need((Path(str(second)+".staging")/v["name"]).read_bytes()==v["utf8"].encode(),"failed stage whole bytes retained")
 checks.append(dict(name="actual pre-rename failure retains complete staged source and durable failure",passed=True,failure=failure))

review=dict(schema="r54.unified.owner-adjoint-materializer.local-controls.v1",status="PASS_ALL_COMPLETE_SOURCE_AND_REAL_FILESYSTEM_CONTROLS",controller=pin(new.encode()),request=pin(request),launch=pin(launch),full_inverse_edit_count=len(edits),original_helpers_unchanged=unchanged,checks=checks,negative_count=sum(x.get("rejected",False)for x in checks),actual_module_code_executed=False,H_process_executed=False,full_SOURCE_admission=None,resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456))
rows=[put("MATERIALIZE_OWNER_ADJOINT.v1.py",new.encode()),put("REQUEST.json",request),put("LAUNCH.json",launch),put("WHOLE_SOURCE_INVERSE.json",enc(inverse)),put("LOCAL_FILESYSTEM_CONTROLS.json",enc(review)),put("COMPONENT_CONTRACT.original.json",contract_raw),put("PRELOAD_V5.original.py",old.encode())]
delivery=dict(schema="r54.unified.owner-adjoint-materialization.delivery.v1",status="PREPARED_NOT_H_EXECUTED",target=TARGET,files=rows,exact_modules=[v["row"]for v in modules],source_request_semantics_unchanged=True,resource=review["resource"],full_SOURCE_admission=None)
put("DELIVERY_LEDGER.prepared.json",enc(delivery))
print(json.dumps(dict(status=review["status"],checks=len(checks),negative_count=review["negative_count"],files=rows),sort_keys=True))
