"""Materialize complete SOURCE147 inputs and controls under original installation limits."""
import argparse,ast,base64,copy,hashlib,json,os,resource,signal,stat,time,types,zlib
from pathlib import Path
def need(value,label):
 if not value:raise AssertionError(label)

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def enc(value):return (json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()

def pairs(items):
 result={}
 for key,value in items:need(key not in result,"duplicate JSON key");result[key]=value
 return result

def parse(raw):return json.loads(raw,object_pairs_hook=pairs)

def st(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

def read(row):
 p=Path(row["path"]);need(p.is_absolute()and ".."not in p.parts,"absolute non-traversing input")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=parent);os.close(parent);parent=child
  fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=parent)
  try:
   before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"single regular input")
   chunks=[]
   while True:
    chunk=os.read(fd,1048576)
    if not chunk:break
    chunks.append(chunk)
   raw=b"".join(chunks);after=os.fstat(fd);entry=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
   need(st(before)==st(after)==st(entry),"whole nine-field descriptor and directory entry stability")
  finally:os.close(fd)
 finally:os.close(parent)
 need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"whole input pin: "+str(p))
 return raw,st(before)

def put(path,raw):
 p=Path(path);need(type(raw)is bytes,"output bytes");p.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
 try:
  with os.fdopen(fd,"wb",closefd=False)as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 finally:os.close(fd)
 row=dict(path=str(p),**pin(raw));actual,_=read(row);need(actual==raw,"complete output readback");return row
# SOURCE147 materialization keeps the complete original strict I/O helpers above.
import io,tarfile,ctypes,gc,sys
RESOURCE=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
STAGE=H+"/r56-current110-source147-controls-v1"
INPUTROOT=H+"/r56-current110-source147-inputs-v1"
AUDIT=H+"/r56-current110-source147-materialization-v1"
PROPOSAL=H+"/r56-current110-source147-proposal-v1"
ACTUAL=H+"/r56-current110-source147-actual-v1"
ORIGINAL_PACKET_PIN=dict(bytes=864916,sha256="4b69618c14b1109eeda63e9e012d8f7b01916f53662c1af4d8454cf92f317425")
ORIGINAL_IO_PIN=dict(bytes=367108,sha256="ea741629a33ecd1f9621f90c771a82ed3c67e589b251f91e33742b00767d9371")
ORIGINAL_READER_PIN=dict(bytes=44871,sha256="2255e20c36234da6e90d74dc073c2ea2848b1213c6cd591c8679374c29a199c1")
def ident(r):return{k:r[k]for k in("bytes","sha256")}
def file_row(v):
 need(type(v)is dict and set(v)=={"path","bytes","sha256"}and type(v["path"])is str and Path(v["path"]).is_absolute()
  and str(Path(v["path"]))==v["path"]and ".."not in Path(v["path"]).parts and type(v["bytes"])is int and v["bytes"]>=0
  and type(v["sha256"])is str and len(v["sha256"])==64,"one complete immutable row")
 return dict(v)
def stable_directory(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))and p.is_dir(),"ordinary existing absolute directory")
 return p
def inventory(root,names):
 root=stable_directory(root);need(type(names)is list and names==sorted(set(names)),"whole sorted directory population")
 actual=[]
 for p in root.rglob("*"):
  mode=p.lstat().st_mode
  need(not p.is_symlink()and(stat.S_ISREG(mode)or stat.S_ISDIR(mode)),"no symlink or special member")
  if stat.S_ISREG(mode):actual.append(p.relative_to(root).as_posix())
 need(sorted(actual)==names,"whole exact directory membership "+str(root))
 return dict(path=str(root),files=names,count=len(names))
def fsync_directory(path):
 fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
 try:os.fsync(fd)
 finally:os.close(fd)
def publish_directory(source,target):
 source,target=Path(source),Path(target);need(source.parent==target.parent and not target.exists(),"fresh same-parent directory publication")
 stable_directory(source);stable_directory(source.parent)
 libc=ctypes.CDLL(None,use_errno=True);f=libc.renameat2;f.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint];f.restype=ctypes.c_int
 if f(-100,os.fsencode(source),-100,os.fsencode(target),1)!=0:raise OSError(ctypes.get_errno(),"renameat2 RENAME_NOREPLACE",str(target))
 fsync_directory(target.parent);need(not source.exists()and target.is_dir(),"published fresh directory")
def replay_inverse(v):
 before,after=v["before"]["whole_utf8"].encode(),v["after"]["whole_utf8"].encode()
 need(pin(before)==ident(v["before"])and pin(after)==ident(v["after"]),"whole immutable inverse endpoints")
 value=before
 for e in v["edits"]:
  a,b=e.get("before",e.get("before_utf8")).encode(),e.get("after",e.get("after_utf8")).encode();at=e["offset"]
  need(type(at)is int and 0<=at<=len(value)and value[at:at+len(a)]==a and pin(value)==e["whole_before"],"whole position-bound forward edit")
  value=value[:at]+b+value[at+len(a):];need(pin(value)==e["whole_after"],"whole forward after")
 need(value==after,"complete forward result")
 for e in reversed(v["edits"]):
  a,b=e.get("before",e.get("before_utf8")).encode(),e.get("after",e.get("after_utf8")).encode();at=e["offset"]
  need(value[at:at+len(b)]==b and pin(value)==e["whole_after"],"whole position-bound inverse edit")
  value=value[:at]+a+value[at+len(b):];need(pin(value)==e["whole_before"],"whole inverse before")
 need(value==before,"complete original inverse restored")
 return before,after
def decode_bundle(parts,q):
 compressed=b"".join(parts);need(pin(compressed)==q["compressed_bundle"],"complete ordered compressed bundle")
 d=zlib.decompressobj();raw=d.decompress(compressed,q["decoded_bundle"]["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==q["decoded_bundle"],"one bounded exact tar stream")
 expected=q["bundle_members"];need(type(expected)is dict and expected,"complete exact archive population")
 values={};order=[]
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:")as archive:
  for m in archive:
   name=m.name;rel=Path(name)
   need(m.isfile()and not m.issym()and not m.islnk()and name not in values and name in expected
    and not rel.is_absolute()and str(rel)==name and ".."not in rel.parts
    and m.uid==m.gid==m.mtime==0 and m.mode==0o600,"one exact ordinary archive member")
   stream=archive.extractfile(m);need(stream is not None,"complete archive body");body=stream.read()
   need(m.size==len(body)and pin(body)==expected[name],"entire archive member bytes")
   values[name]=body;order.append(name)
 need(order==sorted(expected)and set(values)==set(expected),"entire ordered archive without omitted members")
 return values
def preflight(values,q):
 spec=parse(values["metadata/INSTALL_SPEC.json"]);need(pin(values["metadata/INSTALL_SPEC.json"])==q["spec"],"complete install specification")
 need(spec["schema"]=="heptatorch.current110.source147.complete-install-spec.v1"and spec["resource"]==RESOURCE
  and spec["stage"]==STAGE and spec["input_root"]==INPUTROOT and spec["audit"]==AUDIT
  and spec["proposal"]==PROPOSAL and spec["actual"]==ACTUAL,"entire isolated installation roots and original resources")
 original=values["metadata/ORIGINAL_PACKET.json"];need(pin(original)==ORIGINAL_PACKET_PIN,"complete original1833 request")
 original=parse(original)["request"];need(len(original["fixed_inputs"])==original["fixed_input_count"]==1833 and len(original["closed_directories"])==26,"entire original input and directory populations")
 oldio=values["metadata/ORIGINAL_IO_BINDINGS.json"];need(pin(oldio)==ORIGINAL_IO_PIN,"complete original1192 SOURCE allowlist")
 oldio=parse(oldio);need(oldio["current_input_count"]==1192 and sum(r["bytes"]for r in oldio["current_inputs"])==365524717,"original1192 rows")
 manifest=parse(values["stage/CONTROL_MANIFEST.json"]);stage={n:values["stage/"+n]for n in set(manifest["files"])|{"CONTROL_MANIFEST.json"}}
 original_manifest=parse(values["inputs/history/original-v2/CONTROL_MANIFEST.json"])
 need(set(stage)==set(original_manifest["files"])|{"CONTROL_MANIFEST.json"}and len(stage)==27,"all original27 control roles")
 need(set(manifest["files"])==set(stage)-{"CONTROL_MANIFEST.json"}and all(pin(stage[n])==p for n,p in manifest["files"].items()),"entire exact stage manifest")
 current=parse(stage["IO_BINDINGS.json"]);need(current["stage_root"]==STAGE and current["source_output"]==PROPOSAL and current["actual_output"]==ACTUAL,"exact SOURCE output roots")
 need(current["resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"unchanged original SOURCE180/2GiB")
 for k in("read_aliases","directory_aliases","input_root","input_count","input_bytes","directory_count","closed_scope_counts","resource","original_source_reader"):
  need(current[k]==oldio[k],"complete original SOURCE IO authority "+k)
 current_rows={r["path"]:file_row(r)for r in current["current_inputs"]};original_rows={r["path"]:r for r in oldio["current_inputs"]}
 need(len(current_rows)==current["current_input_count"]and list(current_rows)==sorted(current_rows)
  and sum(r["bytes"]for r in current_rows.values())==current["current_input_bytes"]
  and all(current_rows[p]==r for p,r in original_rows.items()),"all original1192 exact rows retained in complete new declaration")
 fixed={r["path"]:file_row(r)for r in spec["fixed_inputs"]}
 need(len(fixed)==len(spec["fixed_inputs"])and list(fixed)==sorted(fixed)
  and all(fixed.get(r["path"])==r for r in original["fixed_inputs"]),"all original1833 fixed physical inputs retained")
 for root,names in original["closed_directories"].items():need(spec["closed_directories"].get(root)==names,"all original26 exact closed populations retained")
 aliasraw=values["inputs/CURRENT_LOCATION_ALIASES.json"];aliases=parse(aliasraw)
 need(current["current_location_aliases"]==dict(path=INPUTROOT+"/CURRENT_LOCATION_ALIASES.json",**pin(aliasraw))
  and aliases["input_root"]==INPUTROOT and aliases["all_original1192_rows_retained"]is True and aliases["full_SOURCE_admission"]is None,"exact additional current-file mapping")
 dests={};mapped={}
 for x in aliases["aliases"]:
  logical,actual=file_row(x["logical"]),file_row(x["actual"]);p=logical["path"]
  need(set(x)=={"logical","actual","whole_bytes_equal"}and x["whole_bytes_equal"]is True and ident(logical)==ident(actual)
   and p in current_rows and current_rows[p]==logical and p not in mapped and actual["path"]not in dests
   and Path(INPUTROOT)in Path(actual["path"]).parents,"one explicitly allowed byte-equal current file alias")
  mapped[p]=actual;dests[actual["path"]]=logical
 need(len(mapped)==44 and list(mapped)==sorted(mapped),"complete44 exact aliases")
 outputs=spec["outputs"];need(set(outputs)=={k for k in values if k.startswith("inputs/")or k.startswith("stage/")},"all materialized archive payloads")
 for name,r in outputs.items():
  root=INPUTROOT if name.startswith("inputs/")else STAGE;suffix=name.split("/",1)[1]
  need(file_row(r)==dict(path=root+"/"+suffix,**pin(values[name])),"exact complete payload path and bytes")
 copies=spec["copies"];need(len(copies)==1,"one explicit original1cf8 full-runtime byte copy")
 for c in copies:
  need(set(c)=={"source","output"}and fixed.get(c["source"]["path"])==c["source"]and c["output"]["path"]in dests
   and ident(c["source"])==ident(c["output"])==ident(dests[c["output"]["path"]]),"entire fixed original runtime donor")
 wanted={r["path"]for name,r in outputs.items()if name.startswith("inputs/")and name!="inputs/CURRENT_LOCATION_ALIASES.json"}
 wanted.update(c["output"]["path"]for c in copies);need(wanted==set(dests),"every exact alias has one complete concrete payload or donor")
 inverse_rows=[]
 inverse_stage={"SOURCE_CURRENT.py.whole_inverse.json":"SOURCE_CURRENT.py","RUN_SOURCE_CURRENT.py.whole_inverse.json":"RUN_SOURCE_CURRENT.py",
  "CURRENT_SOURCE_SUPPORT.py.whole_inverse.json":"CURRENT_SOURCE_SUPPORT.py","AI_SOURCE_IO.py.whole_inverse.json":"AI_SOURCE_IO.py","STATIC_HELPER_WHOLE_INVERSE.json":"CURRENT_TARGET_INTEGRATION.py"}
 for name,target in inverse_stage.items():
  v=parse(values["proofs/"+name]);before,after=replay_inverse(v)
  need(after==stage[target]and before==values["inputs/history/original-v2/"+target],"all complete original/current code endpoints")
  inverse_rows.append(dict(name=name,before=pin(before),after=pin(after),edits=len(v["edits"])))
 for name,target in(("IO_BINDINGS.json.whole_inverse.json","IO_BINDINGS.json"),("CURRENT_INPUTS.json.whole_inverse.json","CURRENT_INPUTS.json"),
  ("RUN_SOURCE_INPUTS.json.whole_inverse.json","RUN_SOURCE_INPUTS.json"),("CONTROL_MANIFEST.json.whole_inverse.json","CONTROL_MANIFEST.json"),
  ("STATIC_REQUEST_ENDPOINT_INVERSE.json","CURRENT_STATIC_REQUEST.json")):
  v=parse(values["proofs/"+name]);before,after=v["before"]["whole_utf8"].encode(),v["after"]["whole_utf8"].encode()
  need(pin(before)==ident(v["before"])and pin(after)==ident(v["after"])and before==values["inputs/history/original-v2/"+target]
   and after==stage[target],"complete metadata endpoints "+target)
  inverse_rows.append(dict(name=name,before=pin(before),after=pin(after),whole_complete_metadata_endpoints=True))
 ci=parse(stage["CURRENT_INPUTS.json"]);qstatic=parse(stage["CURRENT_STATIC_REQUEST.json"]);run=parse(stage["RUN_SOURCE_INPUTS.json"])
 need(ci["source"]==dict(path=STAGE+"/SOURCE_CURRENT.py",**pin(stage["SOURCE_CURRENT.py"]))
  and ci["support"]==dict(path=STAGE+"/CURRENT_SOURCE_SUPPORT.py",**pin(stage["CURRENT_SOURCE_SUPPORT.py"]))
  and ci["static_request"]==dict(path=STAGE+"/CURRENT_STATIC_REQUEST.json",**pin(stage["CURRENT_STATIC_REQUEST.json"]))
  and ci["core_assets"]==dict(path=STAGE+"/CURRENT_ASSETS.json",**pin(stage["CURRENT_ASSETS.json"])),"whole SOURCE consumer controls")
 for role,n in(("core","FULL_SEMANTIC_CORE_CURRENT.py"),("core_task","CORE_GROUP_TASK_CURRENT.py"),("helper","CURRENT_TARGET_INTEGRATION.py")):
  need(ci["modules"][role]==dict(path=STAGE+"/"+n,**pin(stage[n])),"one complete current module row "+role)
 need(ci["current_endpoint"]==qstatic["current_endpoint"]==current["current_endpoint"]==spec["current_endpoint"],"same explicit current147 endpoint")
 need(qstatic["helper"]==ci["modules"]["helper"]and run["io_bindings"]==dict(path=STAGE+"/IO_BINDINGS.json",**pin(stage["IO_BINDINGS.json"])),"whole static and runner bindings")
 need(run["stage"]["timeout_seconds"]==180 and run["stage"]["memory_max_bytes"]==2147483648 and run["proposal_output"]==PROPOSAL and run["actual_output"]==ACTUAL,"original SOURCE resources and fresh outputs")
 launch=parse(values["metadata/SOURCE_EXECUTION_ARGS.json"])
 need(launch==spec["source_execution_args"]and launch["args"]==["-I","-S","-B",STAGE+"/RUN_SOURCE_CURRENT.py"]
  and launch["cwd"]==STAGE and launch["executable"]=="/usr/bin/python3"and launch["host"]=="ai395"
  and launch["memory_max_bytes"]==2147483648 and launch["timeout_seconds"]==420 and launch["nice"]==19,"unchanged isolated original SOURCE outer command/resources")
 ast_rows=[]
 for name,raw in stage.items():
  if name.endswith(".py"):ast.parse(raw,filename=name);compile(raw,name,"exec");ast_rows.append(dict(name=name,**pin(raw)))
 need(len(ast_rows)==16,"all sixteen complete Python controls parsed and compiled")
 io_ns={"__name__":"_source147_materializer_io","__file__":STAGE+"/AI_SOURCE_IO.py"};exec(compile(stage["AI_SOURCE_IO.py"],io_ns["__file__"],"exec"),io_ns)
 need(stage["AI_SOURCE_IO.py"][:ORIGINAL_READER_PIN["bytes"]]==values["inputs/history/original-v2/AI_SOURCE_IO.py"],"whole original44871 reader prefix")
 for n in("location","read","query_path","directory","scan_directories","stage_readback"):
  need(getattr(io_ns["AliasIO"],n)is getattr(io_ns["CI147_OriginalAliasIO"],n),"whole original inherited reader "+n)
 review=dict(original_fixed_inputs=1833,original_closed_directories=26,original_current_rows=1192,current_rows=len(current_rows),
  current_declared_bytes=current["current_input_bytes"],new_exact_aliases=len(mapped),source_stage_files=27,
  full_source_inverses=inverse_rows,AST=ast_rows,all_original_input_readers_preserved=True,full_SOURCE_admission=None,original32_admission=None)
 return spec,review
def main():
 a=argparse.ArgumentParser();a.add_argument("--request",required=True);a.add_argument("--request-sha256",required=True);args=a.parse_args()
 started=time.monotonic_ns();cpu=time.process_time_ns();resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.alarm(30)
 raw=Path(args.request).read_bytes();need(hashlib.sha256(raw).hexdigest()==args.request_sha256,"entire launch-bound request")
 q=parse(raw);need(q["schema"]=="heptatorch.current110.source147.materialization-request.v1"and q["resource"]==RESOURCE,"fixed installation request and original budget")
 need(q["controller"]["path"]==__file__,"actual unchanged controller locator")
 inputs={};calls=[]
 def bind(r):
  r=file_row(r);b,s=read(r);before=inputs.get(r["path"]);need(before is None or before==dict(row=r,stat=s),"all repeated full input descriptors unchanged")
  inputs[r["path"]]=dict(row=r,stat=s);calls.append(dict(row=r,stat=s,whole_read=True));return b
 bind(dict(path=args.request,**pin(raw)));bind(q["controller"])
 parts=[bind(r)for r in q["bundle_parts"]];values=decode_bundle(parts,q);del parts;gc.collect()
 spec,review=preflight(values,q)
 roots=[Path(x)for x in(STAGE,INPUTROOT,AUDIT,PROPOSAL,ACTUAL,STAGE+".staging",INPUTROOT+".staging")]
 need(len(set(roots))==len(roots)and all(not p.exists()and not p.is_symlink()for p in roots),"all seven isolated outputs initially absent")
 stable_directory(H);audit=Path(AUDIT);audit.mkdir();put(audit/"REQUEST.original.json",raw)
 phase="all fixed original and current input bytes";report=None;failed_inputs=[]
 try:
  first=[]
  for r in spec["fixed_inputs"]:
   try:bind(r);first.append(inputs[r["path"]])
   except (OSError,AssertionError)as error:failed_inputs.append(dict(row=r,error_type=type(error).__name__,error=str(error)))
  need(not failed_inputs,"complete fixed-input census has "+str(len(failed_inputs))+" exact failures")
  inventories={p:inventory(p,names)for p,names in spec["closed_directories"].items()}
  query=parse(bind(spec["query_materialization_report"]))
  need(query["schema"]=="r54.c8fd.query-source-materialization.report.v1"and query["status"]=="PASS_COMPLETE_CURRENT_QUERY_SOURCE_CONTROL_MATERIALIZATION_ONLY"
   and query["asset_binding"]==spec["query_binding"]and len(query["written_files"])==27 and len(query["AST"])==8
   and query["full_SOURCE_admission"]is None,"actual full Query147 materialization remains distinct from SOURCE")
  for p in("metadata/INSTALL_SPEC.json","metadata/SOURCE_EXECUTION_ARGS.json"):put(audit/Path(p).name,values[p])
  phase="prevalidated create-only inputs and controls"
  instaging=Path(INPUTROOT+".staging");staging=Path(STAGE+".staging");instaging.mkdir();staging.mkdir()
  for name,r in spec["outputs"].items():
   root=instaging if name.startswith("inputs/")else staging;target=root/name.split("/",1)[1]
   put(target,values[name])
  for c in spec["copies"]:
   b=bind(c["source"]);need(pin(b)==ident(c["output"]),"complete exact byte-copy donor");put(instaging/Path(c["output"]["path"]).relative_to(INPUTROOT),b)
  expected_inputs=sorted([str(Path(r["path"]).relative_to(INPUTROOT))for name,r in spec["outputs"].items()if name.startswith("inputs/")]+[str(Path(c["output"]["path"]).relative_to(INPUTROOT))for c in spec["copies"]])
  expected_stage=sorted(Path(r["path"]).name for name,r in spec["outputs"].items()if name.startswith("stage/"))
  inventory(instaging,expected_inputs);inventory(staging,expected_stage)
  phase="all original fixed inputs and directories unchanged before publication"
  for r in spec["fixed_inputs"]:bind(r)
  for p,names in spec["closed_directories"].items():need(inventory(p,names)==inventories[p],"all fixed real directory memberships unchanged")
  publish_directory(instaging,INPUTROOT);publish_directory(staging,STAGE)
  phase="all actual whole outputs read back"
  outputs=[]
  for name,r in spec["outputs"].items():
   actual,s=read(r);need(actual==values[name],"all published payload bytes exact");outputs.append(dict(name=name,row=r,stat=s,entire_bytes_equal=True))
  for c in spec["copies"]:
   actual,s=read(c["output"]);need(pin(actual)==ident(c["source"]),"complete original byte-copy output");outputs.append(dict(name="copy/"+Path(c["output"]["path"]).name,row=c["output"],stat=s,entire_bytes_equal=True))
  inventory(INPUTROOT,expected_inputs);inventory(STAGE,expected_stage)
  for name,body in values.items():
   if name.startswith("proofs/"):put(audit/name,body)
  report=dict(schema="heptatorch.current110.source147.materialization-report.v1",status="PASS_COMPLETE_SOURCE147_CONTROLS_MATERIALIZED_ONLY",
   controller=q["controller"],request=dict(path=args.request,**pin(raw)),resource=RESOURCE,
   original_SOURCE_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),original_outer_resource=dict(timeout_seconds=420,memory_max_bytes=2147483648,nice=19),
   complete_preflight=review,all_input_calls=calls,all_unique_input_records=[inputs[p]for p in sorted(inputs)],
   all_fixed_before_records=first,complete_existing_directory_memberships=inventories,published_outputs=outputs,
   exact_output_directories={INPUTROOT:expected_inputs,STAGE:expected_stage},
   source_execution_args=dict(path=AUDIT+"/SOURCE_EXECUTION_ARGS.json",**pin(values["metadata/SOURCE_EXECUTION_ARGS.json"])),
   failure_atomic_executable_stage=True,all_original1833_inputs_preserved=True,all_original26_closures_preserved=True,
   all_original1192_reader_rows_preserved=True,source_executed=False,model_executed=False,native_executed=False,
   full_SOURCE_admission=None,original32_admission=None,elapsed_ns=time.monotonic_ns()-started,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  rb=enc(report);rr=put(audit/"REPORT.json",rb);zr=put(audit/"REPORT.json.zlib",zlib.compress(rb,9))
  handoff=dict(schema="heptatorch.current110.source147.materialization-handoff.v1",status=report["status"],report=rr,report_compressed=zr,
   source_execution_args=report["source_execution_args"],stage=STAGE,input_root=INPUTROOT,source_stage_files=27,total_output_files=len(outputs),
   all_original1833_inputs_preserved=True,all_original26_closures_preserved=True,full_SOURCE_admission=None,original32_admission=None)
  hr=put(audit/"HANDOFF.json",enc(handoff));signal.alarm(0);print(json.dumps(dict(status=report["status"],report=rr,report_compressed=zr,handoff=hr),sort_keys=True))
 except BaseException as error:
  failure=dict(schema="heptatorch.current110.source147.materialization-failure.v1",status="FAIL_SOURCE147_MATERIALIZATION_ONLY",phase=phase,
   error_type=type(error).__name__,error=str(error),resource=RESOURCE,all_completed_input_calls=calls,complete_failed_fixed_inputs=failed_inputs,
   stage_exists=Path(STAGE).exists(),inputs_exist=Path(INPUTROOT).exists(),audit=AUDIT,full_SOURCE_admission=None,
   original32_admission=None,elapsed_ns=time.monotonic_ns()-started,cpu_ns=time.process_time_ns()-cpu)
  try:put(audit/"FAILURE.json",enc(failure))
  except BaseException:pass
  raise
if __name__=="__main__":main()
