from pathlib import Path
import contextlib,copy,hashlib,io,json,os,sys,tempfile,time,types
P=Path(sys.argv[1]);case=sys.argv[2];OUT=P/"source-install-v1"
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
source=(OUT/"MATERIALIZE_UNIFIED_SOURCE27.v1.py").read_bytes();M=types.ModuleType("_production_filesystem_boundary");exec(compile(source,"<complete_production_installer>","exec"),M.__dict__)
bundle=json.loads((OUT/"BUNDLE.json").read_bytes());files={n:s.encode()for n,s in bundle["stage"].items()};original=json.loads((OUT/"REQUEST.ready.json").read_bytes())["request"];started=time.monotonic()
with tempfile.TemporaryDirectory(prefix="source27-main-"+case+"-")as td:
 root=Path(td);inputs=root/"inputs";inputs.mkdir();target=root/"stage";staging=root/"staging";audit=root/"audit";names=["AI_SOURCE_IO.py","CURRENT_SOURCE_SUPPORT.py","SOURCE_CURRENT.py"];rows=[]
 for n in names:
  b=files[n];(inputs/n).write_bytes(b);rows.append(dict(path=str(inputs/n),**pin(b)))
 outer=copy.deepcopy(original["outer_args"]);outer.update(args=["-I","-S","-B",str(target/"RUN_SOURCE_CURRENT.py")],cwd=str(target),idempotency_key="local-filesystem-"+case)
 q=dict(parent=str(root),stage=str(target),staging=str(staging),audit=str(audit),actual_output=str(root/"actual"),proposal_output=str(root/"proposal"),closed_directories={str(inputs):sorted(names)},outer_args=outer,outer_launch=dict(path=str(audit/"SOURCE_EXECUTION_ARGS.json"),**pin(enc(outer))),current_endpoint=original["current_endpoint"],explicit_test_scope="production_install_main_filesystem_lifecycle_only",fixture_input_rows=rows)
 raw=enc(dict(request=q));M.INSTALL_PACKET_PIN=pin(raw);calls=[]
 def filesystem_scope_derivation(read,packet):
  need(packet==dict(request=q),"entire filesystem fixture packet")
  for r in rows:need(pin(read(r))=={k:r[k]for k in("bytes","sha256")},"entire real local fixture input")
  calls.append(True)
  return files,dict(schema="r54.unified.local-filesystem-boundary-only.v1",status="PASS_LOCAL_FILESYSTEM_BOUNDARY_ONLY",full_SOURCE_admission=None,model_executed=False,H_executed=False,complete27_source_payloads=27,full1833_original_input_loop_executed=False)
 # Explicit filesystem-only derivation adapter; complete production metadata
 # verification is independently executed in LOCAL_EXECUTABLE_CHECK.json.
 M.derive_install=filesystem_scope_derivation;oldwrite=M.write;oldpublish=M.publish;counter=[0]
 if case=="existing-target":target.mkdir();(target/"sentinel").write_bytes(b"existing")
 if case=="closed-extra":(inputs/"unexpected").write_bytes(b"x")
 if case=="symlink-input":
  backing=root/"backing";(inputs/names[0]).rename(backing);(inputs/names[0]).symlink_to(backing)
 if case=="hardlink-input":os.link(inputs/names[0],root/"second-link")
 if case in("write-fault","input-changed"):
  def fault_write(where,name,b):
   if where==staging:
    counter[0]+=1
    if case=="write-fault"and counter[0]==3:raise OSError("injected durable write failure")
    if case=="input-changed"and counter[0]==1:
     with (inputs/names[0]).open("ab")as f:f.write(b"!");f.flush();os.fsync(f.fileno())
   return oldwrite(where,name,b)
  M.write=fault_write
 if case=="publish-collision":
  def collision(source,destination):
   destination.mkdir();(destination/"sentinel").write_bytes(b"racing publisher");return oldpublish(source,destination)
  M.publish=collision
 if case=="wrong-request-byte":raw+=b" "
 saved=sys.stdin;sys.stdin=io.TextIOWrapper(io.BytesIO(raw),encoding="utf-8");captured=io.StringIO();error=None
 try:
  with contextlib.redirect_stdout(captured):M.install_main()
 except BaseException as e:error=dict(type=type(e).__name__,message=str(e))
 finally:sys.stdin=saved
 report=json.loads((audit/"REPORT.json").read_bytes())if(audit/"REPORT.json").exists()else None
 failure=json.loads((audit/"FAILURE.json").read_bytes())if(audit/"FAILURE.json").exists()else None
 if case=="success":
  need(error is None and report["status"]=="PASS_LOCAL_FILESYSTEM_BOUNDARY_ONLY"and len(report["output_rows"])==27 and len(report["runtime_input_readback"])==6,"real install_main whole output and final reread")
  need(M.closed_tree(target,files)==sorted(files)and all((target/n).read_bytes()==b for n,b in files.items())and not staging.exists(),"atomic publish and27 complete actual bytes")
 elif case in("existing-target","closed-extra","symlink-input","hardlink-input","wrong-request-byte"):
  need(error is not None and not audit.exists()and not staging.exists(),"refusal before audit/staging creation")
  if case=="existing-target":need((target/"sentinel").read_bytes()==b"existing","existing target unchanged")
  else:need(not target.exists(),"no target created")
 else:
  need(error is not None and failure is not None and failure["status"]=="FAIL_WITH_DURABLE_STATE_RETAINED"and failure["stage_publish_completed"]is False and staging.exists(),"actual durable failed unpublished staging")
  if case=="publish-collision":need((target/"sentinel").read_bytes()==b"racing publisher"and len(list(staging.rglob("*.py")))==16,"racing target and full stage retained")
  else:need(not target.exists(),"failed stage not published")
 inputs_after=[]
 for r in rows:
  f=Path(r["path"]);b=f.read_bytes();same=pin(b)=={k:r[k]for k in("bytes","sha256")}
  if not(case=="input-changed"and f.name==names[0]):need(same,"original fixture bytes unchanged")
  inputs_after.append(dict(input=r,after=pin(b),same=same))
 result=dict(case=case,status="PASS_EXPECTED_FILESYSTEM_BOUNDARY",actual_error=error,actual_report=report,actual_failure=failure,stdout=captured.getvalue(),actual_inputs=inputs_after,derivation_fixture_called=bool(calls),production_install_main_used=True,production_Reader_used=True,original_resources=dict(cpu_seconds=15,alarm_seconds=30,memory_max_bytes=268435456),fixture_derivation_replaced_only_for_filesystem_scope=True,full1833_input_loop_executed=False,H_executed=False,model_executed=False,full_SOURCE_admission=None,elapsed_seconds=time.monotonic()-started)
 print(json.dumps(result,sort_keys=True))
