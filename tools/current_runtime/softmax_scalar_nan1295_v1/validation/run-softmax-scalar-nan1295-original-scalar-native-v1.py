#!/usr/bin/env python3
"""Execute every original rank-zero Softmin case with unchanged full native predicates."""
import hashlib,importlib.util,json,math,os,stat,struct,sys,time,traceback
from pathlib import Path
CFG=json.loads("{\"base\":\"/home/qq/heptatorch-work/20261210-96be4b2d\",\"source\":\"1d8829c66f5945a55f1bb0067f8406b42a9b29490da28898f144bc84d30db0a0\",\"parent\":\"aae68ceb86d3c542beef9804411bf251e5eebbbfd4461c7fca096797bc097a78\",\"native\":\"3bf2e9145c7a6aad90fb80644bab15c7671020bb9b7f3ac0a708be49ce4efcd9\",\"source_report\":\"a493428f704ff9da7620ff8e77f18a1199fbdcef1e95758cfcf820b25ecb5541\",\"source_proof\":\"533f7ba81747964d39646a51fe6676ed75f6fdb80212e87082b0cd0d555aff9b\",\"source_authority\":\"c0fe861712791e2c75942bacb2e1be6f1770a0f99dcdedd23ff1526d802dc0ea\",\"build_report\":\"15103069c4379a89f8484f0e8acbd6d669ad801c487dcc3d7e129cc307a407d9\",\"cold_authority\":\"bc1f2f67de5eade970ebe2e346f5081d4ab56f8418796bb61e6a15144959f4f7\",\"source_job\":\"1a266ccf915-10ced-a985\",\"cold_job\":\"1a266ceb6df-10ced-a9a5\",\"build\":\"66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a\",\"gate\":\"46817d733f2118de6ac0ea5336caa0b8ebfc4818cf755d15781f31283b84d9ff\",\"session\":\"c4f36a7f8cddeb3a80be7d3fb52b7b4c7fbab34d93abd8bbf888e02e7d190f6a\",\"capture\":\"9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7\",\"frozen\":\"a0a3cd163ffc20fd0e4a9a41c7106d3c7387e780f3619ff8b29817cb0a1a98dc\",\"cases\":\"fe1e3b775d601b120db84c7c12c58f9fe68760d70415364a1664d24cb02f05cb\",\"reference_contract\":\"a1b46ebc06482ccf874422cc8463f0b4aeb05e08a9c09234cd3196ba70a82f18\",\"manifest\":\"3b45091dbe4a73c771e5db860a1ead9e10d93b635dcca4596dd2d718e8671f43\"}")
BASE=Path(CFG["base"]);ROOT=BASE/"HeptaTorch";TOOLS=ROOT/"tools/current_runtime"
DRAFT=BASE/"softmax-scalar-nan1295-draft-v1";SRC=DRAFT/"source-v1";COLD=DRAFT/"cold-v1"
OUT=DRAFT/"scalar-native-v1";FROZEN=TOOLS/"softmin_f32_qualification_exact1247_v1";WATCH={}
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(s):
 return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(path,pin=None):
 path=Path(path)
 need(path.is_absolute()and path.resolve(strict=True)==path,"canonical input")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  first=os.fstat(fd);need(stat.S_ISREG(first.st_mode)and first.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as stream:raw=stream.read()
  need(identity(first)==identity(os.fstat(fd))==identity(path.lstat())and len(raw)==first.st_size,"stable entire input")
  need(pin is None or sha(raw)==pin,"whole pinned input "+str(path))
 finally:os.close(fd)
 need(path not in WATCH or WATCH[path]==raw,"single unchanged input "+str(path));WATCH[path]=raw;return raw
def module(path,pin,name):
 raw=read(path,pin);s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s)
 sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def save(name,value):
 path=OUT/name;path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write((json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
 return dict(path=str(path),bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
def unwrap(r):
 need(not r.get("isError"),"actual original tool result")
 return r.get("structuredContent")or json.loads(next(x["text"]for x in r["content"]if x["type"]=="text"))
def authority(path,pin,job):
 a=json.loads(read(path,pin));s=unwrap(a["status_raw_call_tool_result"]);o=unwrap(a["output_raw_call_tool_result"])
 need(s["job_id"]==o["job_id"]==job and s["state"]=="succeeded"and s["exit_code"]==0
      and s["output_complete"]and s["output_durable"]and not s["timed_out"]and not s["cancelled"],"actual successful source/cold")
 for role in("stdout","stderr"):
  row=o[role];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]and row["next_offset"]==row["size"]==len(raw)
       and row["text"].encode()==raw and s["log_bytes"][role]==dict(seen=len(raw),stored=len(raw)),"complete raw authority")
 need(o["stderr"]["size"]==0,"empty original stderr")
def admit():
 read(Path(__file__).resolve())
 source=read(SRC/"aggregate.hepta",CFG["source"]);sr=json.loads(read(SRC/"report.json",CFG["source_report"]))
 proof=json.loads(read(SRC/"whole-source-derivation.json",CFG["source_proof"]))
 need(sr["functions"]==1295 and sr["physical_units"]==26 and sr["changed_calls"]==3
      and sr["changed_complete_functions"]==["back_softmax"]and sr["all_inputs_unchanged"],"actual complete source scope")
 authority(SRC/"actual-authority-raw-v1.json",CFG["source_authority"],CFG["source_job"])
 authority(COLD/"actual-authority-raw-v1.json",CFG["cold_authority"],CFG["cold_job"])
 old,new=proof["original_function"].encode(),proof["derived_function"].encode()
 need(source.count(new)==1 and sha(source.replace(new,old,1))==CFG["parent"],"entire parent source inverse")
 build=module(SRC/"build.py",CFG["build"],"scalar_native_original_build")
 manifest=json.loads(read(SRC/"partition/manifest.json",CFG["manifest"]))
 actual,units,summary=build.check_sources(manifest,SRC/"partition",read)
 need(actual==source and len(units)==26,"all original source and physical units")
 record=json.loads(read(COLD/"build.json",CFG["build_report"]))
 need(record["status"]=="PASS_NATIVE_BUILD_ONLY"and record["source_sha256"]==CFG["source"]
      and record["native_sha256"]==CFG["native"]and record["functions"]==1295 and record["units_planned"]==26
      and record["limits"]==build.LIMITS and not record["objects_reused"]and record["all_inputs_unchanged"],
      "exact completed independent cold")
 need(read(COLD/"runtime.hepta",CFG["source"])==source,"complete actual compiled source")
 image=read(COLD/"heptatorch",CFG["native"])
 need(len(image)==record["native_bytes"]and len(image)<=build.LIMITS["link_bytes"]
      and image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",image,16)[0]==2
      and struct.unpack_from("<H",image,18)[0]==62,"whole actual native ELF")
 need(len(record["units"])==26 and len(record["processes"])==27,"actual26 compiler and one linker")
 for name,pin in(("stack-module-compiler",build.COMPILER),("stack-linker-session",build.LINKER)):
  read(COLD/"toolchain"/name,pin)
 objects=[]
 for(entry,raw,syntax),row in zip(units,record["units"]):
  name=entry["name"]
  need(row["name"]==name and row["source_sha256"]==sha(raw)and row["compiler_exit"]==0
       and row["compiler_stderr_bytes"]==0 and read(COLD/(name+".hepta"),sha(raw))==raw,"whole unit binding")
  obj=read(COLD/(name+".o"),row["object_sha256"])
  need(len(obj)==row["object_bytes"]and len(obj)<=build.LIMITS["object_bytes"],"complete object")
  objects.append(obj)
 request=b"HIACGS01"+struct.pack("<3Q",26,4,0)+b"step"+b"".join(struct.pack("<Q",len(o))+o for o in objects)
 need(read(COLD/"link.request.bin")==request,"complete original linker input")
 for name,p in zip([e["name"]for e,_,_ in units]+["link"],record["processes"]):
  need(p["name"]==name and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]
       and p["started"]and not p.get("timed_out")and p["stderr_bytes"]==0,"actual complete process")
  stdout=image if name=="link"else read(COLD/(name+".o"))
  need(len(stdout)==p["stdout_bytes"]and sha(stdout)==p["stdout_sha256"]
       and read(COLD/(name+".stderr"),p["stderr_sha256"])==b"","all original tool outputs")
 for path,row in record["inputs"].items():need(len(read(Path(path),row["sha256"]))==row["bytes"],"all original cold inputs")
 need(record["stack"]["maximum_path_bytes"]<=build.LIMITS["stack_path_bytes"]
      and record["stack_inspector_sha256"]==build.INSPECTOR,"original actual stack gate")
 return dict(source_sha256=CFG["source"],native_sha256=CFG["native"],functions=1295,units=26,
             source_job=CFG["source_job"],cold_job=CFG["cold_job"],independent_cold_builds=1,
             full800_or_two_cold_qualification=False)

def main():
 started=time.monotonic()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
      and sys.version_info[:2]==(3,12)and Path.cwd().resolve()==ROOT and "torch"not in sys.modules,"pure original isolated runtime")
 OUT.mkdir(parents=True,exist_ok=False)
 active=None;owners=None;completed=[];processes=[];current=None;selected=[]
 try:
  source_admission=admit();save("source-build-admission.json",source_admission)
  q=module(TOOLS/"empty_saved_view_lifetime/qualify.py",CFG["capture"],"scalar_native_original_capture")
  ctx=q.helpers()
  gate=module(FROZEN/"gate.py",CFG["gate"],"scalar_native_unchanged_main_gate")
  session=module(FROZEN/"native_session.py",CFG["session"],"scalar_native_unchanged_session")
  frozen=module(FROZEN/"frozen_reference.py",CFG["frozen"],"scalar_native_complete_frozen_reference")
  original=TOOLS/"softmin_f32"
  contract=json.loads(read(original/"reference-input-contract.json",CFG["reference_contract"]))
  for name,pin in contract["local_inputs"].items():read(original/name,pin)
  cases=module(original/"reference_cases.py",CFG["cases"],"scalar_native_original_cases")
  fixed=frozen.read(read,cases)
  selected=[r for r in fixed["main"]if r["specification"]["shape"]==[]]
  indexes=[r["specification"]["index"]for r in selected]
  need(selected and 3 in indexes and indexes==[s["index"]for s in cases.specifications()if s["shape"]==[]],
       "every original scalar case in original order")
  save("selected-original-references.json",selected);save("original-reference-custody-reports.json",fixed["reports"])
  state=dict(ctx=ctx,native_session=session);counters=session.counter()
  owners=q.Owners(OUT);Capture=q.capture_session_class(ctx["wire"])
  for path,raw in q.witness.source_inventory([q,gate,session,frozen,cases,*ctx["modules"],*list(sys.modules.values())]).items():
   need(read(path,sha(raw))==raw,"all actual loaded helper bytes")
  with(OUT/"case-results.jsonl").open("x")as results:
   for ordinal,row in enumerate(selected):
    current=row["specification"];save("expected/case-%04d.json"%current["index"],row)
    if ordinal%16==0:
     active=Capture(COLD/"heptatorch",OUT/("native-%03d"%(ordinal//16)),owners)
     ctx["count"].initialize(ctx["prod"],ctx["wire"],active,ctx["Memory"],ctx["life"])
    result=gate.execute_main(state,active,current,row,counters)
    results.write(json.dumps(result,sort_keys=True,allow_nan=False)+"\n");results.flush()
    completed.append(current["index"])
    if(ordinal+1)%16==0 or ordinal+1==len(selected):
     active.finish()
     terminal=json.loads(read(active.directory/"native-terminal.json"))
     transport=json.loads(read(active.directory/"transport.json"))
     need(terminal["exit_code"]==0 and terminal["executable_sha256"]==CFG["native"]
          and terminal["stdout_EOF_observed_by_frozen_finish"]and terminal["stderr_EOF_observed_by_frozen_finish"],
          "actual native exit and full original EOF")
     processes.append(dict(directory=str(active.directory),pid=transport["pid"],frames=transport["frames"],
                           terminal=terminal,transport=transport))
     active=None
     print(json.dumps(dict(stage="original-scalar-native",completed=len(completed),total=len(selected))),flush=True)
  need(completed==indexes and len(processes)==math.ceil(len(selected)/16)
       and len({p["pid"]for p in processes})==len(processes),"all selected original cases and bounded children")
  need("torch"not in sys.modules,"no reference rerun or changed reference")
  for path,raw in list(WATCH.items()):need(read(path,sha(raw))==raw,"every complete original input remains unchanged")
  input_records={str(p):dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))for p,raw in WATCH.items()}
  save("source-input-manifest.json",input_records);save("owner-manifest.json",owners.records)
  save("native-processes.json",processes)
  report=dict(status="PASS_ALL_ORIGINAL_SCALAR_SOFTMIN_NATIVE_PREDICATES_ONLY",
              source_sha256=CFG["source"],native_sha256=CFG["native"],functions=1295,
              source_admission=source_admission,selected_original_cases=len(selected),selected_original_indexes=indexes,
              all_original_scalar_cases_selected=True,full_original_cases=1576,non_scalar_cases_executed=False,
              original_gate_sha256=CFG["gate"],original_session_sha256=CFG["session"],
              original_main_reference_sha256=frozen.PINS["main_observations"],
              full_original_reference_custody_checked=True,all_original_predicates_unchanged=True,
              native_processes=len(processes),native_frames=sum(p["frames"]for p in processes),counters=counters,
              owner_snapshots=len(owners.records),complete_native_frames_and_Owner_bytes_preserved=True,
              public_requests_only=True,process_memory_writes=False,all_inputs_unchanged=True,
              inputs=len(input_records),Torch_executed=False,interpreter_executed=False,native_executed=True,
              reference_reexecuted=False,pure_readback_completed=False,whole800_source_seal=False,
              two_cold_qualification=False,parent_runtime_qualification_transferred=False,
              full_pytorch_rewrite_complete=False,seconds=time.monotonic()-started)
  save("report.json",report)
  print(json.dumps({k:report[k]for k in("status","source_sha256","native_sha256","selected_original_cases","native_frames","native_processes")},sort_keys=True),flush=True)
 except BaseException:
  primary=traceback.format_exc();cleanup=[]
  if active is not None:
   try:active.finish()
   except BaseException:cleanup.append(traceback.format_exc())
  if owners is not None:save("partial-owner-manifest.json",owners.records)
  save("failure.json",dict(status="FAIL",source_sha256=CFG["source"],native_sha256=CFG["native"],
                          current_case=current,completed_original_cases=completed,selected_original_cases=len(selected),
                          phase=getattr(active,"phase",None),traceback=primary,cleanup=cleanup,
                          original_predicates_unchanged=True,original_sources_modified=False))
  raise
if __name__=="__main__":main()
