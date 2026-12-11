#!/usr/bin/env python3
"""Execute all 1576 original Softmin main cases with unchanged full native predicates."""
import hashlib,importlib.util,json,math,os,stat,struct,sys,time,traceback
from pathlib import Path
CFG=json.loads("{\"base\":\"/home/qq/heptatorch-work/20261210-96be4b2d\",\"source\":\"f72d34c17c40737d243a61c7165932598bb04ca00e6f370461ef3f86790bbad9\",\"parent\":\"bc06ba3f54873be59d2158de0b899fa2854197db5597a798a9b7ef02d0cd3c1c\",\"native\":\"bff495287eb438477296b6610995678ba260779ed0f70e90c6531d4da3a042da\",\"source_report\":\"a5bcb18c4af4e9fcc7f82102e5e72a809fcb58d22e32109adeeffec205cee817\",\"source_proof\":\"49bc646d3a0734fa899c5b23e65eec816bf754f5d1b1f4f9c9dd45c4cba49273\",\"source_authority\":\"2e9a81dc1bdeff617213e4eb4017fe6b1160f7ed5fcec513e0b333e26ce16fd8\",\"build_report\":\"03023619e44b3c154440968aa6b16448630c5a7102742f8095ff29af2455cc34\",\"cold_authority\":\"fbaacd2287e94826ec9c50a80fa6ccb0dc197d1fb07d0109e5299894f9449ee5\",\"source_job\":\"1a26717c2fb-10ced-ad32\",\"cold_job\":\"1a267183b7c-10ced-ad38\",\"build\":\"66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a\",\"gate\":\"46817d733f2118de6ac0ea5336caa0b8ebfc4818cf755d15781f31283b84d9ff\",\"session\":\"c4f36a7f8cddeb3a80be7d3fb52b7b4c7fbab34d93abd8bbf888e02e7d190f6a\",\"capture\":\"9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7\",\"frozen\":\"a0a3cd163ffc20fd0e4a9a41c7106d3c7387e780f3619ff8b29817cb0a1a98dc\",\"cases\":\"fe1e3b775d601b120db84c7c12c58f9fe68760d70415364a1664d24cb02f05cb\",\"reference_contract\":\"a1b46ebc06482ccf874422cc8463f0b4aeb05e08a9c09234cd3196ba70a82f18\",\"manifest\":\"848df618817a6dadd590ff9490f5694f4c5e40dfd52d5edf5464536cd04d5f2c\"}")
BASE=Path(CFG["base"]);ROOT=BASE/"HeptaTorch";TOOLS=ROOT/"tools/current_runtime"
DRAFT=BASE/"softmax-nonlast-avx21300-draft-v1";SRC=DRAFT/"source-v1";COLD=DRAFT/"cold-v1"
OUT=DRAFT/"main-native-v1";FROZEN=TOOLS/"softmin_f32_qualification_exact1247_v1";WATCH={}
CONTROLLER_ORIGIN=BASE/"continuation-inputs/run-softmax-nonlast-avx21300-original-main-native-v1-derivation.json"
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
 controller=read(Path(__file__).resolve())
 origin=json.loads(read(CONTROLLER_ORIGIN));need(sha(controller)==origin["derived_sha256"],"whole current native controller")
 recovered=controller.decode()
 for item in reversed(origin["edits"]):
  need(recovered.count(item["after"])==item["count"],"native controller inverse occurrence count")
  recovered=recovered.replace(item["after"],item["before"])
 need(recovered==origin["original_full_source"]and recovered.encode()==read(Path(origin["original_path"]),origin["original_sha256"]),"whole original main controller inverse")
 source=read(SRC/"aggregate.hepta",CFG["source"]);sr=json.loads(read(SRC/"report.json",CFG["source_report"]))
 proof=json.loads(read(SRC/"whole-source-derivation.json",CFG["source_proof"]))
 need(sr["source_sha256"]==CFG["source"]and sr["functions"]==1300 and sr["physical_units"]==26
      and sr["changed_complete_functions"]==["back_softmax_group"]
      and sr["new_private_helpers"]==["native_softmax_backward_nonlast_fma_f32"]
      and sr["unchanged_complete_functions"]==1298 and sr["all_inputs_unchanged"]
      and sr["scalar_softmax_unchanged"]and sr["logsoftmax_original_mapping_and_arithmetic_preserved"]
      and sr["short_vector_mapping_and_addition_preserved"]and sr["original_finite_fmaf_body_unchanged"]
      and sr["fixed_serial_isa_observations_bound"]and sr["lastdim_all_bodies_unchanged"]and sr["nonlast_accumulation_fused"]and sr["whole_serial_parent_inverse"],"actual complete nonlast arithmetic source scope")
 authority(SRC/"actual-authority-raw-v1.json",CFG["source_authority"],CFG["source_job"])
 authority(COLD/"actual-authority-raw-v1.json",CFG["cold_authority"],CFG["cold_job"])
 need(proof["source_sha256"]==CFG["source"]and proof["functions"]==1300 and proof["parent_source_sha256"]==CFG["parent"]
      and proof["all1298_other_bodies_unchanged"]and proof["global_arithmetic_unchanged"]
      and proof["scalar_softmax_unchanged"]and proof["logsoftmax_original_mapping_and_arithmetic_preserved"]
      and proof["short_vector_mapping_and_addition_preserved"]and proof["all_existing_ABI_effects_unchanged"],
      "declared exact source scope")
 need(list(proof["complete_changes"])==["back_softmax_group"]
      and list(proof["added_helpers"])==["native_softmax_backward_nonlast_fma_f32"],
      "all declared changed and added functions")
 restored=source
 for name,row in reversed(list(proof["added_helpers"].items())):
  raw=row["body"].encode();need(sha(raw)==row["sha256"]and restored.count(raw)==1,"whole new helper "+name)
  need(raw==read(SRC/"added"/(name+".hepta"),row["sha256"]),"physical whole helper")
  restored=restored.replace(raw,b"",1)
 for name,row in reversed(list(proof["complete_changes"].items())):
  before,after=row["before"].encode(),row["after"].encode()
  need(sha(before)==row["before_sha256"]and sha(after)==row["after_sha256"]and restored.count(after)==1,"complete changed function "+name)
  need(before==read(SRC/"before"/(name+".hepta"),row["before_sha256"])and
       after==read(SRC/"after"/(name+".hepta"),row["after_sha256"]),"both physical complete bodies")
  old_parts=[];new_parts=[];old_end=new_end=0
  for op in row["operations"]:
   x,y=bytes.fromhex(op["before_hex"]),bytes.fromhex(op["after_hex"])
   need(op["old_start"]==old_end and op["new_start"]==new_end
        and op["old_end"]-op["old_start"]==len(x)and op["new_end"]-op["new_start"]==len(y)
        and x==before[op["old_start"]:op["old_end"]]and y==after[op["new_start"]:op["new_end"]],"all complete diff segments")
   old_parts.append(x);new_parts.append(y);old_end=op["old_end"];new_end=op["new_end"]
  need(b"".join(old_parts)==before and b"".join(new_parts)==after,"whole literal function inverse")
  restored=restored.replace(after,before,1)
 need(sha(restored)==CFG["parent"]and proof["whole_parent_byte_inverse"]
      and restored==read(BASE/"softmax-serial-avx21299-draft-v1/source-v1/aggregate.hepta",CFG["parent"]),
      "whole actual serial-parent source restored")
 serial=json.loads(read(Path(proof["parent_proof_path"]),"edb56a153896cc00521d67efe221f6a44059ba0661399fd2f8c5258d7999f14f"))
 need(serial["source_sha256"]==CFG["parent"]and serial["functions"]==1299
      and list(serial["complete_changes"])==["native_softmax_backward_lane_f32","native_softmax_backward_sum_f32"]
      and list(serial["added_helpers"])==["native_softmax_backward_first_f32","native_softmax_backward_tail_f32","native_softmax_exact_fma132"],"complete fixed serial ancestor identity")
 for name,row in reversed(list(serial["added_helpers"].items())):
  body=row["body"].encode();need(sha(body)==row["sha256"]and restored.count(body)==1,"whole serial ancestor helper")
  restored=restored.replace(body,b"",1)
 for name,row in reversed(list(serial["complete_changes"].items())):
  before,after=row["before"].encode(),row["after"].encode()
  need(sha(before)==row["before_sha256"]and sha(after)==row["after_sha256"]and restored.count(after)==1,"whole serial ancestor body")
  need(b"".join(bytes.fromhex(x["before_hex"])for x in row["operations"])==before and
       b"".join(bytes.fromhex(x["after_hex"])for x in row["operations"])==after,"whole serial ancestor segmented inverse")
  restored=restored.replace(after,before,1)
 need(restored==read(BASE/"softmax-vector-order1296-draft-v1/source-v1/aggregate.hepta","7f035b53ca572ca8e10ca0ce824759bd79fcb3c4b84527500526fbaca647f1d1"),"whole actual order7f ancestor restored")
 order=json.loads(read(Path(proof["order_proof_path"]),"7a07bce750253efc736f036ff673a432c31dfa90ac057d2c845d359718dfc86c"))
 before,after=order["original_function"].encode(),order["derived_function"].encode()
 expected_before=b'  v172:u64 = call(v157,v171) {"function":"native_softmax_exact_mul"}\n'
 expected_after=b'  v172:u64 = call(v171,v157) {"function":"native_softmax_exact_mul"}\n'
 need(order["edits"]==[dict(before=expected_before.decode(),after=expected_after.decode(),count=1)]
      and before.count(expected_before)==1 and after.count(expected_after)==1
      and before.replace(expected_before,expected_after,1)==after
      and sha(before)==order["original_function_sha256"]and sha(after)==order["derived_function_sha256"]
      and restored.count(after)==1,"whole exact operand-order ancestor inverse")
 restored=restored.replace(after,before,1)
 need(restored==read(BASE/"softmax-vector-nan1296-draft-v1/source-v1/aggregate.hepta","2423d17421c15f0cd44e41b7c013705369a1ca4169e510cee40cba8bfdb6fa2d"),"whole vector2423 ancestor restored")
 vector=json.loads(read(Path(proof["vector_proof_path"]),"2bcf778dc68ba299321a0ef89ae2c0eefd2ada4e36052b445274b06facdae151"))
 helper=vector["added_helper"]["body"].encode()
 need(vector["source_sha256"]=="2423d17421c15f0cd44e41b7c013705369a1ca4169e510cee40cba8bfdb6fa2d"and sha(helper)==vector["added_helper"]["sha256"]
      and restored.count(helper)==1,"whole pinned vector-parent helper")
 scalar=restored.replace(helper,b"",1)
 for name,row in reversed(list(vector["complete_changes"].items())):
  vb,va=row["before"].encode(),row["after"].encode();derived=vb
  for x,y in row["edits"]:
   need(derived.count(x.encode())==1,"ancestor exact source edit")
   derived=derived.replace(x.encode(),y.encode(),1)
  need(derived==va and sha(vb)==row["before_sha256"]and sha(va)==row["after_sha256"]and scalar.count(va)==1,"whole vector-parent function "+name)
  scalar=scalar.replace(va,vb,1)
 need(scalar==read(BASE/"softmax-scalar-nan1295-draft-v1/source-v1/aggregate.hepta","1d8829c66f5945a55f1bb0067f8406b42a9b29490da28898f144bc84d30db0a0"),
      "whole scalar1d88 restored")
 scalar_proof=json.loads(read(Path(proof["scalar_proof_path"]),"533f7ba81747964d39646a51fe6676ed75f6fdb80212e87082b0cd0d555aff9b"))
 sb,sa=scalar_proof["original_function"].encode(),scalar_proof["derived_function"].encode()
 need(sha(sb)==scalar_proof["original_function_sha256"]and sha(sa)==scalar_proof["derived_function_sha256"]and scalar.count(sa)==1,"complete scalar-parent body")
 composed=scalar.replace(sa,sb,1)
 need(composed==read(BASE/"integrated-math-targeted1295-draft-v1/source-v1/aggregate.hepta","aae68ceb86d3c542beef9804411bf251e5eebbbfd4461c7fca096797bc097a78"),"whole composedaae68 restored")
 composed_proof=json.loads(read(Path(proof["composed_proof_path"]),"48c9eafca02e1f09d0cc4a4964f5581c35f940163fd68a8f493d798ee9b72bce"))
 utility=module(BASE/"continuation-inputs/derive-integrated-math-targeted1295-v1.py","f2efa47d5b386724977ce381fd3e80f049062ab97de64be024c364660faa2e5f","nonlast1300_original_composition_utility")
 need(len(composed_proof["parents"])==3,"all three complete parent recipes")
 for recipe in composed_proof["parents"]:
  need(utility.restore(composed,recipe)==read(Path(recipe["source_path"]),recipe["sha256"]),"whole original composed-parent inverse "+recipe["name"])
 build=module(SRC/"build.py",CFG["build"],"scalar_native_original_build")
 manifest=json.loads(read(SRC/"partition/manifest.json",CFG["manifest"]))
 actual,units,summary=build.check_sources(manifest,SRC/"partition",read)
 need(actual==source and len(units)==26,"all original source and physical units")
 record=json.loads(read(COLD/"build.json",CFG["build_report"]))
 need(record["status"]=="PASS_NATIVE_BUILD_ONLY"and record["source_sha256"]==CFG["source"]
      and record["native_sha256"]==CFG["native"]and record["functions"]==1300 and record["units_planned"]==26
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
 return dict(source_sha256=CFG["source"],native_sha256=CFG["native"],functions=1300,units=26,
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
  selected=list(fixed["main"])
  indexes=[r["specification"]["index"]for r in selected]
  need(len(selected)==1576 and indexes==list(range(1576)) and indexes==[s["index"]for s in cases.specifications()],
       "every original1576 main case in original order")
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
     print(json.dumps(dict(stage="original-main-native",completed=len(completed),total=len(selected))),flush=True)
  need(completed==indexes and len(processes)==math.ceil(len(selected)/16)
       and len({p["pid"]for p in processes})==len(processes),"all selected original cases and bounded children")
  need(counters["backwards"]==2592 and counters["refusals"]==136,
       "all original2592 backward transactions and136 dimension refusals")
  need("torch"not in sys.modules,"no reference rerun or changed reference")
  for path,raw in list(WATCH.items()):need(read(path,sha(raw))==raw,"every complete original input remains unchanged")
  input_records={str(p):dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode))for p,raw in WATCH.items()}
  save("source-input-manifest.json",input_records);save("owner-manifest.json",owners.records)
  save("native-processes.json",processes)
  report=dict(status="PASS_ALL_ORIGINAL1576_SOFTMIN_MAIN_NATIVE_PREDICATES_ONLY",
              source_sha256=CFG["source"],native_sha256=CFG["native"],functions=1300,
              source_admission=source_admission,selected_original_cases=len(selected),selected_original_indexes=indexes,
              all_original_main_cases_selected=True,full_original_cases=1576,non_scalar_cases_executed=True,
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
