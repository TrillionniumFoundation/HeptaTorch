"""Install frozen unbound CLIENT factory controls; no factory or model execution."""
import ast,hashlib,json,os,resource,signal,stat,sys
from pathlib import Path,PurePosixPath
FIXED=json.loads("{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1\",\"roots\":[\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1\",\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1\"],\"bundle\":{\"bytes\":315862,\"sha256\":\"fefb2d7218cacb22459e5b715956f53c00e965bea90fe0ebb25cbf0ceefd1e0a\"},\"files\":{\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/ORIGINAL_SOURCE_COLD_CLIENT_BINDING.py\":{\"bytes\":5788,\"sha256\":\"7703507643e97851b363bb487b6a4b1f6d5dfc23dc199204835d0ffd1f3363c1\",\"git_blob\":\"8ba4eb18f7665f773bb37261c5ec132639efd8e8\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/ORIGINAL_SOURCE_COLD_CLIENT_ENDPOINT.json\":{\"bytes\":1868,\"sha256\":\"e06ea7b6663398908908f8657753efe033ed117dc3b23bf04d3d93a0bc7aebc5\",\"git_blob\":\"872b5abad88a6b58ad74923c89d9f4cf2000b778\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/CLIENT_BINDING.template.py\":{\"bytes\":9052,\"sha256\":\"10f80f8d0d91452e81249dba5c0c92056812156c1653c32d4d4358637e028cfd\",\"git_blob\":\"a16ffb106f0a033c3f1f18d4424623fda2027334\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/CLIENT_BINDING_TEMPLATE_WHOLE_INVERSE.json\":{\"bytes\":31389,\"sha256\":\"73ca632d5e698f2a993b54310bb42415c7eececa04de823e63195367d96ccc35\",\"git_blob\":\"b3ed343a4fe7dc98a6bc3870febae7ba10f7d814\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/CLIENT_ENDPOINT.unbound.json\":{\"bytes\":1633,\"sha256\":\"27e043e3e70aa9b0337ac1f24fbbe80f17768893f10a35c970ce05372c8d5d6f\",\"git_blob\":\"bc14b0ad76b5b9cd26179d6c0a17603910964746\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/CLIENT_BINDING_FACTORY.py\":{\"bytes\":23142,\"sha256\":\"f636ed5c95d4d20e6bfcc17d8919c395ede1e149ee87f7804d58e75201a3dea1\",\"git_blob\":\"157148fc3c4bafb01f6608194b0004bc0a36c371\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/FACTORY_REQUEST.unbound.json\":{\"bytes\":3198,\"sha256\":\"af6b9d8887e06d349e7e757543082bc808444e02f4fde104f749d7bf14d07e40\",\"git_blob\":\"daf0d0bf5134572029a66b7ef06fc64b5bfd1e0f\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/RUN_CLIENT_FACTORY.py\":{\"bytes\":30353,\"sha256\":\"98cb057bc4850a9ac3ab042da28ae37fe607aae92134eff728b43d189a74837f\",\"git_blob\":\"565081685a2e4210eb1a3d9597b3394f25519d8f\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/RUN_CLIENT_FACTORY_WHOLE_INVERSE.json\":{\"bytes\":96608,\"sha256\":\"0453033cea798d40794563d40f0570ed9b4643f6fc2fdb89363e1929608c5329\",\"git_blob\":\"cca034cb7f4966b8b0aadfff89acb9b6f22181bb\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/CALLER_REQUEST.unbound.json\":{\"bytes\":3635,\"sha256\":\"35f13272802b6b1b4aad8639f368d735c1e288936d674e219349429283e72bd8\",\"git_blob\":\"affe8ec4f63a8c747e7555f0c44dc8190c0da123\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/LAUNCH.unbound.json\":{\"bytes\":4632,\"sha256\":\"0de542979e38d5d72c49b26e01040239118d125810fba778c20bac99cfad1363\",\"git_blob\":\"1c33885fe13b2ed380a7b80c5ece82a5dd0798bf\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/CLIENT_BINDING_INTERFACE.original.json\":{\"bytes\":8093,\"sha256\":\"02d7e4f5ed2cb4b5f2d8960c5c62e98efa88ccefca3a73fd0753e6921a5bf97b\",\"git_blob\":\"1036bef1647d1d37cb5bb37e8f88a6c872284d8f\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/ORIGINAL_RUN_GENUINE_COLLECTOR.py\":{\"bytes\":18446,\"sha256\":\"d0157aaf4889e4c9904cc4e6d9f0f92724d54e66d9fc82e7875464c4f87437d6\",\"git_blob\":\"ab8a3c1fb95a8fa1e4ddd226c88b7da8b9087261\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/ORIGINAL_NO_EFFECTS.py\":{\"bytes\":2346,\"sha256\":\"54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9\",\"git_blob\":\"4d5b053f852ed61a4fbd66b44f12dd860cfa9f01\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/ORIGINAL3043_QUALIFIED_COMMAND.unbound.json\":{\"bytes\":1584,\"sha256\":\"d4387d9e01778a75140bc8cb6e5e83096d77b84bf6fd8fd6cf4848da5ea859a4\",\"git_blob\":\"ec256733348391724e570db70bd96a6752685d17\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/BIND_READY_REQUESTS.py\":{\"bytes\":8560,\"sha256\":\"c31546131865f7890cd0a6049519d241d105c035f78dc8eed1261c6d4d898f21\",\"git_blob\":\"f9004d7c3837cde144c53e9a7828c3dbfe02cfb2\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/BIND_READY_REQUESTS_WHOLE_INVERSE.json\":{\"bytes\":19175,\"sha256\":\"b775b0690fafd9171e8c8aa075d1efe4e3be9eb3892577b4811e512bbd953467\",\"git_blob\":\"cc11ba3c7c25f90262e40d7218d09deee5710792\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/BIND_READY_REQUESTS.unbound.json\":{\"bytes\":138,\"sha256\":\"9e3eab2aa8b70cb9cad11e66ca36d893ebeb900c36d8dba88227b8c882968ae4\",\"git_blob\":\"71f8e58166583137fad1ddb0784b2439b1ad0b8d\"},\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/CONTROL_CONTRACT.json\":{\"bytes\":15294,\"sha256\":\"3bd03b516ffa3253acb2475f04461b2312392902d5e591922b940684aa2c61d4\",\"git_blob\":\"53d90e37236b0b6989a318f34e670ba9a0a9bd54\"}},\"numeric_controls\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1\",\"runner_controls\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1\",\"payload_files\":19}")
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
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def whole(r):
 b=r["whole_utf8"].encode();need(pin(b)==ident(r),"whole inverse side");return b
def inverse(x,expected):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"exact candidate")
 v=a;positions=[]
 for e in x["edits"]:
  f,t=e["before"].encode(),e["after"].encode()
  need(v.count(f)==1 and pin(v)==e["whole_before"],"unique whole forward")
  at=v.index(f);need(at==e["offset"],"exact offset");positions.append(at)
  v=v[:at]+t+v[at+len(f):];need(pin(v)==e["whole_after"],"whole forward output")
 need(v==b,"whole forward")
 for e,at in reversed(list(zip(x["edits"],positions))):
  f,t=e["before"].encode(),e["after"].encode();need(v[at:at+len(t)]==t,"reverse span")
  v=v[:at]+f+v[at+len(t):];need(pin(v)==e["whole_before"],"whole reverse")
 need(v==a,"entire inverse")
 return dict(before=pin(a),after=pin(b),edits=len(positions))
def literal_json(raw,key):
 tree=ast.parse(raw);matches=[n.value for n in tree.body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==key]
 need(len(matches)==1,"one complete frozen JSON assignment");v=matches[0]
 need(isinstance(v,ast.Call)and isinstance(v.func,ast.Attribute)and isinstance(v.func.value,ast.Name)and v.func.value.id=="json"and v.func.attr=="loads"and len(v.args)==1 and not v.keywords and isinstance(v.args[0],ast.Constant)and type(v.args[0].value)is str,"literal frozen JSON")
 return parse(v.args[0].value)
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def file_row(path):return dict(path=path,**{k:FIXED["files"][path][k]for k in("bytes","sha256")})
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated installer")
raw=sys.stdin.buffer.read(1048577);need(pin(raw)==FIXED["bundle"],"entire frozen bundle under original read bound")
q=parse(raw);need(q["schema"]=="r54.c8fd.client-factory-prepared-controls.v1"and q["status"]=="PREPARED_UNBOUND_NOT_EXECUTED"and len(q["files"])==FIXED["payload_files"],"all unbound controls")
need(q["numeric_controls"]==FIXED["numeric_controls"]and q["runner_controls"]==FIXED["runner_controls"],"two exact control namespaces")
files={};syntax=[]
for row in q["files"]:
 path=row["path"];need(path in FIXED["files"]and path not in files and Path(path).parent.as_posix()in FIXED["roots"]and Path(path).name==row["name"],"exact unique path in two fresh roots")
 b=row["whole_utf8"].encode("utf-8");f=FIXED["files"][path]
 need(pin(b)=={k:f[k]for k in("bytes","sha256")}=={k:row[k]for k in("bytes","sha256")},"whole control bytes")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==f["git_blob"]==row["git_blob"],"exact Git object identity")
 files[path]=b
 if path.endswith(".py"):ast.parse(b,filename=path);compile(b,path,"exec");syntax.append(path)
 else:parse(b)
need(set(files)==set(FIXED["files"]),"closed complete installation population")
C=FIXED["runner_controls"];N=FIXED["numeric_controls"]
caller=parse(files[C+"/CALLER_REQUEST.unbound.json"]);launch=parse(files[C+"/LAUNCH.unbound.json"])
need(caller["ready"]is False and all(caller[k]is None for k in("factory_request","request_inverse","resource_profile","resource")),"factory caller remains completely unbound")
need(caller["driver"]==file_row(C+"/RUN_CLIENT_FACTORY.py")and caller["whole_inverse"]==file_row(C+"/RUN_CLIENT_FACTORY_WHOLE_INVERSE.json"),"complete runner request identity")
need(caller["factory"]==file_row(N+"/CLIENT_BINDING_FACTORY.py")and caller["factory_template"]==file_row(N+"/FACTORY_REQUEST.unbound.json"),"complete final numeric factory")
need(launch["stdin"].encode()==files[C+"/CALLER_REQUEST.unbound.json"]and launch["args"]==["-I","-S","-B",caller["driver"]["path"]],"exact complete unbound launch projection")
need(launch["ready"]is False and launch["selected_for_execution"]is False and launch["timeout_seconds"]is None and launch["memory_max_bytes"]is None,"no selected factory execution budget")
factory_request=parse(files[N+"/FACTORY_REQUEST.unbound.json"])
need(factory_request["ready"]is False and factory_request["original32_report"]is None and literal_json(files[N+"/CLIENT_BINDING_FACTORY.py"],"FROZEN_REQUEST")==factory_request,"entire numeric factory unbound literal")
runner_fixed=literal_json(files[C+"/RUN_CLIENT_FACTORY.py"],"FIXED")
for name in("factory","factory_template","guard","original_driver","interface","prepare","control_inputs","target","command"):need(caller[name]==runner_fixed[name],"whole runner frozen row")
driver_inverse=inverse(parse(files[C+"/RUN_CLIENT_FACTORY_WHOLE_INVERSE.json"]),files[C+"/RUN_CLIENT_FACTORY.py"])
need(whole(parse(files[C+"/RUN_CLIENT_FACTORY_WHOLE_INVERSE.json"])["before"])==files[C+"/ORIGINAL_RUN_GENUINE_COLLECTOR.py"],"whole driver inverse returns exact original caller")
names=("need","pin","ident","unique","parse","enc","whole","inverse","metadata","put","module","stable_read","tracked_read")
def spans(b):
 t=b.decode();return {n.name:ast.get_source_segment(t,n)for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
a,b=spans(files[C+"/ORIGINAL_RUN_GENUINE_COLLECTOR.py"]),spans(files[C+"/RUN_CLIENT_FACTORY.py"])
need(all(a[n]==b[n]for n in names),"all thirteen entire original helper definitions")
wrapper_inverse=inverse(parse(files[N+"/CLIENT_BINDING_TEMPLATE_WHOLE_INVERSE.json"]),files[N+"/CLIENT_BINDING.template.py"])
need(whole(parse(files[N+"/CLIENT_BINDING_TEMPLATE_WHOLE_INVERSE.json"])["before"])==files[N+"/ORIGINAL_SOURCE_COLD_CLIENT_BINDING.py"]and wrapper_inverse["edits"]==13,"entire original thirteen wrapper edits")
binder_inverse=inverse(parse(files[C+"/BIND_READY_REQUESTS_WHOLE_INVERSE.json"]),files[C+"/BIND_READY_REQUESTS.py"])
need(binder_inverse["before"]==pin(b"")and binder_inverse["edits"]==1,"explicit additive pure ready binder")
need(parse(files[C+"/BIND_READY_REQUESTS.unbound.json"])==dict(schema="r54.c8fd.client-factory.bind-ready-inputs.v1",ready=False,original32_report=None,resource_profile=None),"ready binder has no synthetic report or selected profile")
binder_fixed=literal_json(files[C+"/BIND_READY_REQUESTS.py"],"FIXED")
need(binder_fixed["caller_template"]==file_row(C+"/CALLER_REQUEST.unbound.json")and binder_fixed["launch_template"]==file_row(C+"/LAUNCH.unbound.json")and binder_fixed["factory_template"]==file_row(N+"/FACTORY_REQUEST.unbound.json")and binder_fixed["profiles"]==runner_fixed["profiles"],"pure ready binder complete frozen inputs")
contract=parse(files[C+"/CONTROL_CONTRACT.json"])
need(contract["resource_boundaries"]["installation"]==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)and contract["resource_boundaries"]["runtime_selected"]is None,"unchanged install budget and unselected factory budget")
roots=[ordinary(p)for p in FIXED["roots"]];parent=ordinary(FIXED["root"])
need(parent.is_dir()and all(p.parent==parent and not os.path.lexists(p)for p in roots),"two absent create-only roots under the existing fixed parent")
written={};created=[]
try:
 for root in roots:root.mkdir(mode=0o700);created.append(root);fsync_dir(root.parent)
 for path in sorted(files):
  p=Path(path);written[path]=put(p.parent,p.name,files[path])
 bundle=put(Path(C),"ORIGINAL_BUNDLE.json",raw)
 for path,row in written.items():need(Path(path).read_bytes()==files[path]and pin(Path(path).read_bytes())==ident(row),"entire installed control readback")
 report=dict(schema="r54.c8fd.client-factory-control-materialization.v1",status="PASS_EXACT_UNBOUND_CLIENT_FACTORY_CONTROLS_SYNTAX_ONLY",files=written,original_bundle=bundle,python_AST_and_compile=syntax,
  driver_complete_inverse=driver_inverse,wrapper_complete_inverse=wrapper_inverse,additive_binder_inverse=binder_inverse,unchanged_original_helpers=list(names),
  materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),
  factory_runtime_selected=False,requests_remain_unbound=True,factory_executed=False,wrapper_executed=False,original32_executed=False,root_PREPARE_executed=False,compiler_executed=False,linker_executed=False,native_executed=False,full3043_qualification=None,full_PyTorch_qualification=None)
 rr=put(Path(C),"MATERIALIZATION_REPORT.json",encoded(report))
 for root in roots:
  expected={Path(p).name for p in files if Path(p).parent==root}
  if str(root)==C:expected|={"ORIGINAL_BUNDLE.json","MATERIALIZATION_REPORT.json"}
  need({p.name for p in root.iterdir()}==expected,"closed complete installed directory");fsync_dir(root)
 fsync_dir(parent);signal.alarm(0)
 print(json.dumps(dict(status=report["status"],report=rr,files=len(written),syntax=len(syntax),requests_remain_unbound=True),sort_keys=True),flush=True)
except BaseException as error:
 signal.alarm(0)
 failure=dict(schema="r54.c8fd.client-factory-control-materialization-failure.v1",status="FAIL_NO_USABLE_INSTALLATION_HANDOFF",error_type=type(error).__name__,error=str(error),created_roots=[str(p)for p in created],written=written,original_inputs_untouched=True,partial_new_controls_retained=True,factory_executed=False)
 if Path(C)in created and not os.path.lexists(Path(C)/"MATERIALIZATION_FAILURE.json"):
  try:put(Path(C),"MATERIALIZATION_FAILURE.json",encoded(failure));fsync_dir(Path(C))
  except BaseException:pass
 raise
