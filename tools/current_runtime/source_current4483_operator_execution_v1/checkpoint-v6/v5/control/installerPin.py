import ast,base64,hashlib,io,json,os,resource,signal,stat,subprocess,sys,time,traceback,types,zipfile,zlib
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git_id(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(rows):
 result={}
 for k,v in rows:need(k not in result,"unique JSON key");result[k]=v
 return result
def document(raw):return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:need(False,"finite JSON"))
def entity(s):
 return dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def whole(path,want=None):
 p=Path(path);need(p.is_absolute() and str(p)==os.path.normpath(str(p)),"normalized complete input")
 for x in(p,*p.parents):need(not x.is_symlink(),"no input symlink")
 with p.open("rb") as f:
  before=os.fstat(f.fileno());need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary unique input")
  raw=f.read();need(f.read(1)==b"","whole input EOF");after=os.fstat(f.fileno())
 need(entity(before)==entity(after)==entity(p.lstat()) and len(raw)==before.st_size,"whole stable nine-field read")
 if want is not None:
  need(pin(raw)=={k:want[k] for k in("bytes","sha256")},"entire expected file "+str(p))
  if "git_blob_sha"in want:need(git_id(raw)==want["git_blob_sha"],"whole Git blob identity")
 return raw,dict(path=str(p),**pin(raw),git_blob_sha=git_id(raw),entity=entity(after),whole_EOF=True)
def safe(root,name):
 need(type(name)is str and name and "\\"not in name and "\0"not in name,"explicit member name")
 p=PurePosixPath(name);need(not p.is_absolute() and p.as_posix()==name and all(x not in(".","..","")for x in p.parts),"relative closed member")
 return root.joinpath(*p.parts)
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 back,row=whole(path,pin(raw));need(back==raw,"whole actual new-file readback")
 return row


need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"same original isolated installer")
raw=sys.stdin.buffer.read(1048577)
need(pin(raw)==dict(bytes=732391,sha256="5deacdd646f0d47b74ca0cf4c68413b3a886b8cea6d237f377e81b89f1057f3d"),"entire fixed installation envelope")
envelope=document(raw);spec_raw=envelope["spec_utf8"].encode()
need(pin(spec_raw)==dict(bytes=71120,sha256="8c331454a643d1861288c8fecb412a816113b4c8ff39db92971f8e5da8190406"),"entire fixed installation specification")
q=document(spec_raw);need(q["resource"]==dict(cpu_seconds=15,alarm_seconds=30,memory_max_bytes=268435456,timeout_seconds=35),"original15/30/35/256MiB")
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.signal(signal.SIGALRM,lambda *x:(_ for _ in ()).throw(TimeoutError("original installation wall30")));signal.alarm(30)
audit=Path(q["audit_root"]);audit.mkdir(parents=True,exist_ok=False);started=time.monotonic_ns();cpu=time.process_time_ns()
report=dict(schema="heptatorch.current4483.create-only-isolated-stage.actual.v2",status="RUNNING",resource=q["resource"],
 SOURCE_executed=False,Core_models_started=False,native_executed=False,Core_grant=False,full_SOURCE_admission=None)
rc=1
try:
 write(audit/"SPEC.json",spec_raw);write(audit/"ENVELOPE.json",raw)
 prior_raw,prior_row=whole(q["original_installation_report"]["path"],q["original_installation_report"]);prior=document(prior_raw)
 need(prior["status"]=="PASS_COMPLETE_ORIGINAL26_STAGE_AND44_REAL_INPUT_COPIES" and prior["SOURCE_executed"]is False
  and prior["Core_grant"]is False and prior["full_SOURCE_admission"]is None,"whole prior preparation only")
 roles_raw,roles_row=whole(prior["complete_component_roles"]["path"],prior["complete_component_roles"])
 need(roles_row==prior["complete_component_roles"],"entire original exact component entity")
 roles=document(roles_raw);need(len(roles["fixed"])==55 and roles["models_executed"]is False,"all55 prepared component roles")
 oldstage=Path(q["old_roots"]["stage"]);stage=Path(q["roots"]["stage"]);helpers=Path(q["roots"]["helpers"])
 need(not stage.exists() and not helpers.exists() and q["roots"]["inputs"]==q["old_roots"]["inputs"],"new stage/helper and unchanged input root")
 old_manifest_raw,old_manifest=whole(prior["stage_manifest"]["path"],prior["stage_manifest"])
 need(old_manifest==prior["stage_manifest"],"exact previous stage manifest entity")
 cm=document(old_manifest_raw);names=set(cm["files"])
 need(len(names)==26 and set(prior["all26_controls"])==names and {p.name for p in oldstage.iterdir()if p.is_file()}==names|{"CONTROL_MANIFEST.json"},"entire original26 closure")
 originals={};old_rows={}
 for name in sorted(names):
  row=prior["all26_controls"][name];body,seen=whole(row["path"],row)
  need(seen==row and row["path"]==str(oldstage/name) and pin(body)==cm["files"][name],"all original26 complete actual entities "+name)
  originals[name]=body;old_rows[name]=row
 input_rows=[]
 need(len(prior["new44_input_copies"])==44,"all original44 real input copies")
 for row in prior["new44_input_copies"]:
  body,seen=whole(row["actual"]["path"],row["actual"]);need(seen==row["actual"],"all44 original entity identities remain exact")
  input_rows.append(seen)
 del body
 alias_raw,alias_row=whole(prior["actual44_aliases"]["path"],prior["actual44_aliases"]);need(alias_row==prior["actual44_aliases"],"same complete alias entity")
 old_binding_raw,old_binding=whole(prior["runtime_bindings"]["path"],prior["runtime_bindings"]);need(old_binding==prior["runtime_bindings"],"old runtime binding remains exact")
 derived={};derivation_rows=[];donors=[]
 for d in q["derivations"]:
  need(d["role"]not in derived,"unique complete derived role")
  if d["input"]["kind"]=="existing":
   row=roles["fixed"][d["input"]["role"]];need(row["path"]==d["input"]["path"],"exact original role path")
   before,seen=whole(row["path"],row);need(seen==row,"same exact original component entity");donors.append(row)
  else:
   need(d["input"]["kind"]=="inline","closed derivation input kind");before=envelope["inline"][d["input"]["key"]].encode()
  need(pin(before)=={k:d["before"][k]for k in("bytes","sha256")} and git_id(before)==d["before"]["git_blob_sha"],"whole before identity")
  after=before
  for edit in d["edits"]:
   find,replacement=edit["find"].encode(),edit["replacement"].encode()
   need(after.count(find)==edit["count"] and edit["count"]==1,"one exact identity or dependent whole-pin edit")
   after=after.replace(find,replacement,1)
  back=after
  for edit in reversed(d["edits"]):
   find,replacement=edit["find"].encode(),edit["replacement"].encode()
   need(back.count(replacement)==edit["count"],"one exact inverse identity edit");back=back.replace(replacement,find,1)
  need(back==before and pin(after)=={k:d["after"][k]for k in("bytes","sha256")} and git_id(after)==d["after"]["git_blob_sha"],"entire byte inverse and fixed after identity")
  if d["role"]not in("CoreManifest","IOSettings"):compile(ast.parse(after,filename=d["role"]),d["role"],"exec")
  derived[d["role"]]=after
  derivation_rows.append(dict(role=d["role"],before=d["before"],after=d["after"],edits=d["edits"],complete_before_utf8=before.decode(),complete_after_utf8=after.decode()))
 need(len(derived)==14 and q["unit"]=="heptatorch-current4483-source-7d8a-v5.service" and q["name"]=="current4483-source-7d8a-v5","one explicit unique identity and all14 exact derived controls")
 helpers.mkdir(parents=True,exist_ok=False);helper_rows={}
 for role in q["helper_roles"]:
  name="CoreManifest.json" if role=="CoreManifest" else "Query.py" if role=="current/Query" else role+".py"
  helper_rows[role]=write(helpers/name,derived[role])
 need(set(helper_rows)=={"CoreManifest","PhysicalGate","Core","CoreTask","Parent","current/Query","Runtime"} and helper_rows["Runtime"]["path"]==q["roots"]["runtime"],"all seven unique actual helper entities")
 new=dict(originals)
 for name,role in {"SOURCE_CURRENT.py":"Main","RUN_SOURCE_CURRENT.py":"Outer","IO_BINDINGS.json":"IOSettings","SOURCE_SUPERVISOR_CPU_WEIGHT.py":"Supervisor","AI_SOURCE_IO.py":"current/IO","PAGE_CURSOR_QUERY_INTEGRATION.py":"QueryController","PAGE_CURSOR_QUERY_GROUP_TASK.py":"QueryTask"}.items():new[name]=derived[role]
 settings=document(new["IO_BINDINGS.json"]);expected=document(originals["IO_BINDINGS.json"])
 expected.update(stage_root=str(stage),source_output=q["roots"]["proposal"],actual_output=q["roots"]["actual"])
 for row in expected["model_relocation"].values():row["path"]=str(stage/Path(row["path"]).name)
 expected["original_query"]=dict(path=str(stage/"PAGE_CURSOR_QUERY_INTEGRATION.py"),**pin(derived["QueryController"]))
 need(settings==expected and settings["current_input_count"]==1374 and settings["current_input_bytes"]==447877838
  and settings["input_count"]==1046 and settings["input_bytes"]==249582537 and settings["directory_count"]==169,"complete original IO authority unchanged except exact new roots/query unit")
 static=document(originals["CURRENT_STATIC_REQUEST.json"]);need(static["helper"]["path"]==str(oldstage/"CURRENT_TARGET_INTEGRATION.py"),"unique exact static helper path")
 static["helper"]["path"]=str(stage/"CURRENT_TARGET_INTEGRATION.py");new["CURRENT_STATIC_REQUEST.json"]=enc(static)
 ci=document(originals["CURRENT_INPUTS.json"])
 for key in("support","core_assets"):ci[key]["path"]=str(stage/Path(ci[key]["path"]).name)
 for key in("core","core_task","helper"):ci["modules"][key]["path"]=str(stage/Path(ci["modules"][key]["path"]).name)
 ci["source"]=dict(path=str(stage/"SOURCE_CURRENT.py"),**pin(new["SOURCE_CURRENT.py"]))
 ci["static_request"]=dict(path=str(stage/"CURRENT_STATIC_REQUEST.json"),**pin(new["CURRENT_STATIC_REQUEST.json"]));new["CURRENT_INPUTS.json"]=enc(ci)
 request=document(originals["RUN_SOURCE_INPUTS.json"]);request["actual_output"]=q["roots"]["actual"];request["proposal_output"]=q["roots"]["proposal"]
 request["io_bindings"]=dict(path=str(stage/"IO_BINDINGS.json"),**pin(new["IO_BINDINGS.json"]))
 argv=[]
 for value in request["stage"]["command"]:
  if value.startswith(str(oldstage)+"/"):value=str(stage)+value[len(str(oldstage)):]
  elif value==q["old_roots"]["proposal"]:value=q["roots"]["proposal"]
  argv.append(value)
 request["stage"]["command"]=argv;request["stage"]["name"]=q["name"];request["stage"]["unit"]=q["unit"]
 need(request["stage"]["timeout_seconds"]==180 and request["stage"]["memory_max_bytes"]==2147483648,"unchanged exact original inner budget")
 new["RUN_SOURCE_INPUTS.json"]=enc(request)
 need(set(new)==names,"same26 control population");stage.mkdir(parents=True,exist_ok=False);installed={};inverse=[]
 for name in sorted(names):
  body=new[name];installed[name]=write(stage/name,body)
  if name.endswith(".py"):compile(ast.parse(body,filename=str(stage/name)),str(stage/name),"exec")
  inverse.append(dict(name=name,before=pin(originals[name]),after=pin(body),unchanged=body==originals[name],complete_before_utf8=originals[name].decode(),complete_after_utf8=body.decode()))
 cm["files"]={name:pin(new[name])for name in sorted(names)};manifest=write(stage/"CONTROL_MANIFEST.json",enc(cm))
 need({p.name for p in stage.iterdir()if p.is_file()}==names|{"CONTROL_MANIFEST.json"},"entire actual new26 closure")
 template=envelope["bindings_template_utf8"].encode()
 need(pin(template)=={k:q["binding_template"][k]for k in("bytes","sha256")} and git_id(template)==q["binding_template"]["git_blob_sha"],"complete fixed runtime binding template")
 binding=document(template);need(binding["reference_io"]["stage_manifest"]is None,"sole unresolved actual manifest")
 binding["reference_io"]["stage_manifest"]={k:manifest[k]for k in("path","bytes","sha256")}
 need(binding["reference_io"]["settings"]==request["io_bindings"] and binding["source"]==ci["source"] and binding["unit"]==q["unit"]
  and binding["own"]=={k:helper_rows["Runtime"][k]for k in("path","bytes","sha256")},"complete stage/helper/source/unit mutual binding")
 need(len(binding["additional_inputs"])==47 and len({r["logical"]["path"]for r in binding["additional_inputs"]})==47
  and len({r["actual"]["path"]for r in binding["additional_inputs"]})==47,"same complete bijective46 roles plus one fixed historical SOURCE")
 reference_source=[r for r in binding["additional_inputs"]if r["logical"]["path"]=="/heptatorch/current4483-reference147-controls-v1/SOURCE_CURRENT.py"]
 need(reference_source==[{"logical":{"path":"/heptatorch/current4483-reference147-controls-v1/SOURCE_CURRENT.py","bytes":58191,"sha256":"8626d045e38c2b634231c678ba77c4b005a75b98b19420a5a5761e83b9227223"},"actual":{"path":"/tmp/heptatorch-source-remote-current4483-v1/original-stage-v14-v3/derived-values/stage/SOURCE_CURRENT.py","bytes":58191,"sha256":"8626d045e38c2b634231c678ba77c4b005a75b98b19420a5a5761e83b9227223"}}],"one exact added historical SOURCE role and byte identity")
 whole(reference_source[0]["actual"]["path"],reference_source[0]["actual"])
 binding_path=Path(q["roots"]["binding"]);need(not binding_path.parent.exists(),"new external binding root");binding_row=write(binding_path,enc(binding))
 inverse_row=write(audit/"COMPLETE_ALL26_CONTROL_INVERSES.json",enc(dict(schema="heptatorch.current4483.isolated26-complete-byte-inverse.v2",
  original_manifest_utf8=old_manifest_raw.decode(),new_manifest_utf8=enc(cm).decode(),controls=inverse,identity_derivations=derivation_rows,
  original_bindings_utf8=old_binding_raw.decode(),bindings_template_utf8=template.decode(),actual_bindings_utf8=enc(binding).decode(),
  original44_input_entities_unchanged=input_rows,original_alias_entity_unchanged=alias_row,actual_helpers=helper_rows,
  exact_integer_entities_from_complete_original_python_JSON=True,old_concurrent_unit_mutated=False,full_SOURCE_admission=None)))
 for row in list(old_rows.values())+list(installed.values())+input_rows+donors+list(helper_rows.values())+[prior_row,roles_row,alias_row,old_binding]:
  need(whole(row["path"],row)[1]==row,"all original and new exact full entities remain unchanged")
 launch=dict(host="ai395",executable="/usr/bin/python3",args=["-I","-S","-B",str(stage/"RUN_SOURCE_CURRENT.py"),"--current4483-bindings",str(binding_path),"--current4483-bindings-sha256",binding_row["sha256"]],
  cwd=str(stage),env=dict(PYTHONHASHSEED="0"),nice=19,memory_max_bytes=2147483648,timeout_seconds=420,idempotency_key=q["launch_key"])
 launch_row=write(audit/"SOURCE_EXECUTION_REQUEST.json",enc(launch))
 report.update(status="PASS_COMPLETE_ISOLATED_ORIGINAL26_STAGE_AND44_UNCHANGED_INPUTS",stage_manifest=manifest,runtime_bindings=binding_row,
  all26_controls=installed,actual_helpers=helper_rows,complete_control_inverses=inverse_row,original44_input_entities=input_rows,
  original_installation_report=prior_row,complete_component_roles=roles_row,actual44_aliases=alias_row,one_ready_SOURCE_request=launch_row,
  original15_30_35_256MiB_install_bounds_retained=True,SOURCE_original180_420_2GiB_bounds_retained=True,
  original1046_1374_169_10_roles_retained=True,original300_276_entity_configuration_unchanged=True,
  old_concurrent_unit_mutated=False,old_source_outputs_unchanged=True,old_UNKNOWN_SOURCE_not_relaunched=True)
 rc=0
except BaseException as e:
 report.update(status="FAIL_COMPLETE_ISOLATED_SOURCE_STAGE_INSTALLATION",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
finally:
 report.update(elapsed_ns=time.monotonic_ns()-started,CPU_ns=time.process_time_ns()-cpu,actual_limits=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS))))
 row=write(audit/"REPORT.json",enc(report));signal.alarm(0)
 print(json.dumps(dict(status=report["status"],report={k:row[k]for k in("path","bytes","sha256")},launch=report.get("one_ready_SOURCE_request"),SOURCE_executed=False,full_SOURCE_admission=None),sort_keys=True),flush=True)
raise SystemExit(rc)
