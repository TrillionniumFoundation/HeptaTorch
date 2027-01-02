#!/usr/bin/env python3
"""New rel8 v2 bootstrap with complete256-export workspace separation; original17 process algorithms and limits."""
from pathlib import Path
import argparse,hashlib,json,os,re,resource,selectors,signal,stat,struct,subprocess,sys,time,traceback
PINS={
 "original-compiler-linker-source-v1/fixed-bootstrap/compiler":(729088,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),
 "original-compiler-linker-source-v1/fixed-bootstrap/bridge":(421888,"caf46f20eff1ae036a9a459151954bc1948da1f71e392d6649e00d8d751e7286"),
 "original-compiler-linker-source-v1/compiler-linker/source.hepta":(284507,"64a5d67afaf76c2c236de96da7a8deeaa13a0a5c834131532819d6e336c6d690"),
 "original-tool-linker-source-v1/tool-linker/source.hepta":(284508,"80748b73685af56ee9640760b866612b65ac0c3cca8a383eb45c90e86fb99747"),
 "original-abi3-source-v1/compiler/source.hepta":(490766,"f76f619d5011f06d2503fff6c6f5433cd60f29931ba3541cc41d8f2a22832e73"),
 "original-abi3-source-v1/compiler/functions.json":(3225,"f2269c179e48a66d6a030ed305c9872872ad4fa6fd5d09aed1fb5a64143ae1b7"),
 "fixed-heptatorch/tools/stack_budget/bootstrap.py":(8948,"8708f964de9c8812f94485e9841dede00d52af1c17225a496da2665a2e141f2b"),
 "fixed-heptatorch/tools/stack_budget/profile.json":(12361,"c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"),
 "/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/compiler/source.hepta":(514222,"8c9f6c0c3beb10ce1f20e69fc9cac7dfa871fe3e72cb6ac117d97790edc12fec"),
 "/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/partition/frontend.hepta":(348674,"96bccd1869b7f64de3f716f82d057142ccf9fd02033cb71c56af499271656c68"),
 "/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/partition/backend.hepta":(169227,"61843f96d1d9226057f9126a17c90fcf0cabf5addf6c180e4317a7f5bbc447c7"),
 "/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/REPORT.json":(73604,"34b3946eba9daed3a9bdb13a1eade937a069a8bde51fc88fff72d34beb914579"),
 "/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/COMPLETE_SOURCE_RELATION.json":(1570691,"84e50f673e53542e4111d1ce6a5cf73d5c7d1bedfb29a0aee5fea4b0db486cd6"),
 "/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/compiler/functions.json":(3405,"e573edc642512646d7a6debbad35f92af0e2395a708374f8e64dc79e86d7b857"),
 "/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/source-process-v1/REQUEST.json":(992,"27952d9e6d714bd69d2908d835de167aa13dfdfea5fc2a891cfc8d0636685df0"),
 "/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/source-process-v1/TERMINAL.json":(871,"faa3ec24483ec1899dc5117ed74a17c379c82087e665febe706287caaba0a958"),
 "/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/compiler/authoring.txt":(105593,"6e1833fc0d70649ea1406f2c1af29f5852c3a7f8ec69072fdecedcea9bfa688b"),
 "/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/controls/FINITE_CHECKER_REPORT.json":(1416,"3dbdce52b05ca6c2eccc9bc067fe7a9326eb7ed4153f8fb9770c98faca0d054b"),
 "/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/controls/FINITE_LAYOUT_PROOF.json":(286297,"501e6e4743f236cfb0c2cdda39c75d5c337c35a1a6723c2f178b8b717e2e4a50"),
 "/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/controls/DERIVE_REL8_COMPILER_SOURCE.v2.py":(14345,"4c18da7920b305565adc325fcfe2994c66789129816843af52ae261d8fb230c9"),
}
AS=4294967296
def whole_timeout(signum,frame):
 raise TimeoutError("original whole-bootstrap 600-second wall deadline")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def sha(b):return hashlib.sha256(b).hexdigest()
def fields(s):return {k:getattr(s,k) for k in FIELDS}
def read(path,want=None):
 first=path.lstat();assert stat.S_ISREG(first.st_mode) and not path.is_symlink()
 with path.open("rb") as f:b=f.read();inside=os.fstat(f.fileno())
 assert fields(first)==fields(inside)==fields(path.lstat())
 if want:assert (len(b),sha(b))==want,(str(path),pin(b),want)
 return b,{"path":str(path),**pin(b),"nine_fields":fields(first)}
def save(path,value):
 b=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
 with path.open("xb") as f:f.write(b)
 return pin(b)
def retain(path,b,mode=0o400):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(b)
 path.chmod(mode);raw,fact=read(path);assert raw==b
 return fact
def group_absent(pid):
 try:os.killpg(pid,0)
 except ProcessLookupError:return True
 return False
def limit_child():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60))
 resource.setrlimit(resource.RLIMIT_AS,(AS,AS))
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 resource.setrlimit(resource.RLIMIT_FSIZE,(16777216,16777216))
class Run:
 def __init__(self,out):
  self.out=out;self.begin=time.monotonic();self.deadline=self.begin+600;self.processes=[];self.total_cpu=0.
 def native(self,label,tool,request):
  assert len(self.processes)<17 and re.fullmatch("[a-z0-9-]+",label)
  assert time.monotonic()<self.deadline
  folder=self.out/"processes"/f"{len(self.processes)+1:02d}-{label}";folder.mkdir(parents=True,exist_ok=False)
  tool_raw,tool_fact=read(tool)
  actual=folder/"actual-exe.bin";actual_fact=retain(actual,tool_raw,0o500)
  stdin_fact=retain(folder/"stdin.bin",request)
  request_record={"schema":"heptatorch.mov32.native-process-request.v1","label":label,
       "tool_original":tool_fact,"actual_executable":actual_fact,"stdin":stdin_fact,"argv":[str(actual)],
       "CPU_seconds":60,"wall_seconds":60,"RLIMIT_AS_bytes":AS,"RLIMIT_FSIZE_bytes":16777216,
       "outer_total_seconds":600,"nice":os.getpriority(os.PRIO_PROCESS,0),"aggregate_cgroup_qualification":False}
  save(folder/"REQUEST.json",request_record)
  started=time.monotonic();timed_out=False;reason=None;wait_status=None;usage=None;p=None
  eof={"stdout":False,"stderr":False};sizes={"stdout":0,"stderr":0};sel=selectors.DefaultSelector();streamfiles={}
  row={"label":label,"directory":str(folder),"request":pin((folder/"REQUEST.json").read_bytes()),"status":"FAIL"}
  self.processes.append(row)
  try:
   with (folder/"stdin.bin").open("rb") as source:
    p=subprocess.Popen([str(actual)],stdin=source,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
          cwd=folder,env={"PATH":"","LC_ALL":"C"},start_new_session=True,preexec_fn=limit_child)
   save(folder/"START.json",{"pid":p.pid,"owned_process_group":p.pid,"started_monotonic":started,
                            "executable":actual_fact,"stdin":stdin_fact,"new_process_identity":True})
   for name,pipe in [("stdout",p.stdout),("stderr",p.stderr)]:
    os.set_blocking(pipe.fileno(),False);sel.register(pipe,selectors.EVENT_READ,name)
    streamfiles[name]=(folder/(name+".bin")).open("xb")
   deadline=min(started+60,self.deadline);killed=False
   while sel.get_map() or usage is None:
    now=time.monotonic()
    if now>=deadline and not killed:
     timed_out=True;reason="original 60-second process or 600-second whole-bootstrap deadline"
     try:os.killpg(p.pid,signal.SIGKILL)
     except ProcessLookupError:pass
     killed=True
    if killed and now>=deadline+5:raise RuntimeError("owned streams did not reach EOF after deadline cleanup")
    if usage is None:
     pid,status,ru=os.wait4(p.pid,os.WNOHANG)
     if pid:
      wait_status=status;usage=ru;p.returncode=os.waitstatus_to_exitcode(status)
    for key,event in sel.select(.05 if sel.get_map() else 0):
     name=key.data
     try:block=os.read(key.fileobj.fileno(),65536)
     except BlockingIOError:continue
     if block:
      streamfiles[name].write(block);sizes[name]+=len(block)
      if sizes[name]>16777216 and not killed:
       reason="capture extent exceeded original bounded output";os.killpg(p.pid,signal.SIGKILL);killed=True;deadline=time.monotonic()
     else:
      eof[name]=True;sel.unregister(key.fileobj);key.fileobj.close()
    if not sel.get_map() and usage is None:time.sleep(.005)
   assert usage is not None and p.returncode is not None
  except BaseException:
   row["capture_error"]=traceback.format_exc()
   if p is not None:
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    if usage is None:
     try:
      _,wait_status,usage=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(wait_status)
     except ChildProcessError:pass
   raise
  finally:
   sel.close()
   for f in streamfiles.values():f.close()
   elapsed=time.monotonic()-started
   cpu=None if usage is None else usage.ru_utime+usage.ru_stime
   if cpu is not None:self.total_cpu+=cpu
   absent=p is not None and group_absent(p.pid)
   row.update(pid=None if p is None else p.pid,exit_code=None if p is None else p.returncode,
       wait_returned=usage is not None,wait_status=wait_status,stdout_EOF=eof["stdout"],stderr_EOF=eof["stderr"],
       elapsed_seconds=elapsed,user_CPU_seconds=None if usage is None else usage.ru_utime,
       system_CPU_seconds=None if usage is None else usage.ru_stime,total_CPU_seconds=cpu,
       maxrss_KiB=None if usage is None else usage.ru_maxrss,process_group_observed_absent=absent,
       timed_out=timed_out,resource_or_capture_failure=reason,
       actual_resource_pass=usage is not None and cpu<=60 and elapsed<=60 and usage.ru_maxrss*1024<=AS and not timed_out,
       streams={n:pin((folder/(n+".bin")).read_bytes()) for n in ["stdout","stderr"] if (folder/(n+".bin")).is_file()})
   row["status"]="PASS" if row.get("exit_code")==0 and not row.get("capture_error") and row["actual_resource_pass"] and all(eof.values()) and absent and row["streams"]["stderr"]["bytes"]==0 and row["streams"]["stdout"]["bytes"]>0 else "FAIL"
   save(folder/"TERMINAL.json",row)
  assert row["status"]=="PASS",row
  output=(folder/"stdout.bin").read_bytes();assert output.startswith(b"\x7fELF")
  assert self.total_cpu<=600 and time.monotonic()-self.begin<=600
  assert read(tool)[1]==tool_fact and read(actual)[1]==actual_fact
  return output,row
 def linked(self,label,linker,magic,entry,objects):
  assert len(objects)<=64 and entry and len(entry)<=4096
  request=magic+struct.pack("<3Q",len(objects),len(entry),0)+entry+b"".join(struct.pack("<Q",len(o))+o for o in objects)
  assert len(request)<=8388608
  b,row=self.native(label,linker,request)
  fact=retain(self.out/"products"/label,b,0o500)
  return Path(fact["path"]),fact,row
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--root",type=Path,required=True);parser.add_argument("--output",type=Path,required=True);a=parser.parse_args()
 root=a.root.resolve(strict=True);out=a.output.absolute();assert not out.exists();out.mkdir(parents=True)
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__ and sys.platform=="linux"
 os.nice(19);resource.setrlimit(resource.RLIMIT_CPU,(600,600));resource.setrlimit(resource.RLIMIT_AS,(AS,AS));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 started=time.monotonic();start_cpu=time.process_time()
 signal.signal(signal.SIGALRM,whole_timeout);signal.alarm(600)
 r=Run(out);bound={};raw={};error=None;report={"schema":"heptatorch.rel8.new-native-bootstrap.v2","status":"FAIL","processes":r.processes,
       "native_executed":False,"whole_pytorch_rewrite_complete":False,"compiler_qualified":False,"runtime_qualification_transferred":False,
       "aggregate_cgroup_qualification":False,"per_process_CPU_and_wall_seconds":60,"whole_CPU_and_wall_seconds":600,"RLIMIT_AS_bytes":AS}
 try:
  own_raw,own=read(Path(__file__).resolve());report["controller"]=own
  for rel,want in PINS.items():raw[rel],bound[rel]=read(root/rel,want)
  proof=json.loads(raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/controls/FINITE_CHECKER_REPORT.json"]);source=json.loads(raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/REPORT.json"])
  complete=json.loads(raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/COMPLETE_SOURCE_RELATION.json"])
  finite=json.loads(raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/controls/FINITE_LAYOUT_PROOF.json"])
  source_terminal=json.loads(raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/source-process-v1/TERMINAL.json"])
  source_request=json.loads(raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/source-process-v1/REQUEST.json"])
  assert proof["status"]==source["status"]=="PASS"
  assert proof["fixture_count"]==finite["fixture_count"]==124 and proof["meaningful_mutants_rejected"]==len(finite["mutants"])==11
  assert proof["complete_proof"]["sha256"]==sha(raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/controls/FINITE_LAYOUT_PROOF.json"])
  assert proof["candidate"]["sha256"]==sha(raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/compiler/authoring.txt"])
  assert source["changed_original_functions"]==["compile","parse_block","edge","instruction","function_start","relocation","fix_all"]
  assert source["added_helpers"]==["rel8_block_jump","rel8_false_edge_begin","rel8_false_edge_patch","rel8_prefix_before","rel8_layout","rel8_write"]
  assert source["whole_original128_ABIs_preserved"] is True and source["native_executed"] is False
  assert source["new_compiler_qualified"] is False and source["whole_machine_equivalence_passed"] is False
  assert source["candidate_HIA"]==pin(raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/compiler/source.hepta"])
  assert source["candidate_authoring"]==pin(raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/compiler/authoring.txt"])
  assert source["controller"]["sha256"]==sha(raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/controls/DERIVE_REL8_COMPILER_SOURCE.v2.py"])
  assert source["complete_source_relation"]==pin(raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/COMPLETE_SOURCE_RELATION.json"])
  assert source["structure"]=={"functions":134,"blocks":1702,"instructions":8753,"source_bytes":514222,"maximum_block_parameters":14}
  assert len(source["original14_limits"])==14 and len(source["partition_checks"])==2
  assert complete["all_original128_ABIs_equal"] is True and complete["complete_forward_and_inverse_equal"] is True
  assert len(complete["unchanged121"])==121 and len(complete["added_functions"])==6 and len(complete["changed_original_functions"])==7
  assert complete["candidate_HIA_complete"].encode()==raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/compiler/source.hepta"]
  assert complete["candidate_authoring_complete"].encode()==raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/compiler/authoring.txt"]
  assert complete["new_function_names"]==json.loads(raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/compiler/functions.json"])
  for unit in source["partition_checks"]:
   b=raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/partition/"+unit["name"]+".hepta"]
   assert unit["original_full_unit_parser_pass"] is True
   assert all(unit[k]==pin(b)[k] for k in ("bytes","sha256","git_blob_sha"))
  assert source_terminal["status"]=="PASS" and source_terminal["exit_code"]==0 and source_terminal["wait_returned"] is True
  assert source_terminal["stdout_EOF"] is True and source_terminal["stderr_EOF"] is True and source_terminal["actual_resources_pass"] is True
  assert source_terminal["total_child_CPU_seconds"]<=60 and source_terminal["elapsed_seconds"]<=90
  assert source_terminal["request"]["sha256"]==sha(raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/source-process-v1/REQUEST.json"])
  assert source_request["cpu_seconds"]==60 and source_request["wall_seconds"]==90 and source_request["RLIMIT_AS_bytes"]==2147483648 and source_request["nice"]==19
  old_profile=json.loads(raw["fixed-heptatorch/tools/stack_budget/profile.json"])
  compiler=Path(retain(out/"inputs"/"original-compiler",raw["original-compiler-linker-source-v1/fixed-bootstrap/compiler"],0o500)["path"])
  bridge=Path(retain(out/"inputs"/"retained-bridge",raw["original-compiler-linker-source-v1/fixed-bootstrap/bridge"],0o500)["path"])
  original_sources=out/"original-source"/"compiler";original_sources.mkdir(parents=True)
  for name in ["source.hepta","functions.json"]:
   retain(original_sources/name,raw["original-abi3-source-v1/compiler/"+name])
  template=raw["fixed-heptatorch/tools/stack_budget/bootstrap.py"].decode()
  begin="raw=(S/'compiler/source.hepta').read_bytes();assert sha(raw)==adapt['compiler']['source_sha256']\n";end="def compiler_generation(previous,linker,magic,label):\n"
  assert template.count(begin)==template.count(end)==1
  selected=template[template.index(begin):template.index(end)];original_partition=out/"original-partition";original_partition.mkdir()
  env={"__builtins__":__builtins__,"S":out/"original-source","O":original_partition,"adapt":{"compiler":{"source_sha256":PINS["original-abi3-source-v1/compiler/source.hepta"][1]}},"sha":sha,"json":json,"re":re}
  exec(compile(selected,str(root/"fixed-heptatorch/tools/stack_budget/bootstrap.py")+"::unchanged-original-partition","exec"),env)
  save(out/"ORIGINAL_PARTITION_PROVENANCE.json",{"original_bootstrap":bound["fixed-heptatorch/tools/stack_budget/bootstrap.py"],"unchanged_complete_statements":selected,"actual_partition":env["partition"]})
  sources={}
  for label,rel in [("tool-linker","original-tool-linker-source-v1/tool-linker/source.hepta"),("compiler-linker","original-compiler-linker-source-v1/compiler-linker/source.hepta")]:
   before=raw[rel];head,tail=before.split(b"\n",1);module=head+b"\nexports(f0)\n"+tail
   assert module.replace(b"\nexports(f0)\n",b"\n",1)==before
   retain(out/"inputs"/(label+".hepta"),module);sources[label]=module
  linker_obj,_=r.native("compile-original-tool-linker",compiler,sources["tool-linker"])
  interim,interim_fact,_=r.linked("interim-tool-linker",bridge,b"HIASTKL1",b"f0",[linker_obj])
  exact_tool,exact_tool_fact,_=r.linked("original-tool-linker",interim,b"HIASTKL1",b"f0",[linker_obj])
  assert exact_tool_fact["sha256"]==old_profile["linkers"]["linker"]["executable_sha256"]=="fa3065b5dc42bfe09fd29cf773c5adc5a9296c125a6a161daecf2fa885ea160b"
  target_obj,_=r.native("compile-original-compiler-linker",compiler,sources["compiler-linker"])
  exact_target,exact_target_fact,_=r.linked("original-compiler-linker",exact_tool,b"HIASTKL1",b"f0",[target_obj])
  assert exact_target_fact["sha256"]==old_profile["linkers"]["compiler"]["executable_sha256"]=="d71b3eb0ecc3e916aee830396736b953cc8b9ad11c14d3591082aa9dd0977017"
  names=json.loads(raw["original-abi3-source-v1/compiler/functions.json"])
  entry=names["compile"].encode("ascii");generations=[]
  def generation(previous,label,unit_source):
   objs=[];rows=[]
   for unit in ["frontend","backend"]:
    obj,row=r.native(label+"-"+unit,previous,unit_source[unit]);objs.append(obj);rows.append(row)
   executable,fact,row=r.linked(label+"-compiler",exact_target,b"HIASTKC1",entry,objs)
   generations.append({"label":label,"producer":pin(previous.read_bytes()),"source_units":{k:pin(v) for k,v in unit_source.items()},
                       "objects":[pin(b) for b in objs],"image":fact,"actual_processes":[x["directory"] for x in rows]+[row["directory"]]})
   return executable,fact
  baseline,baseline_fact=generation(compiler,"original-reproduction",{n:(original_partition/(n+".hepta")).read_bytes() for n in ["frontend","backend"]})
  assert baseline.read_bytes()==compiler.read_bytes() and baseline_fact["sha256"]==old_profile["compiler"]["executable_sha256"]
  candidate_units={n:raw["/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/derived-source-v1/partition/"+n+".hepta"] for n in ["frontend","backend"]}
  previous=compiler;facts=[]
  for n in [0,1,2]:
   previous,fact=generation(previous,"rel8-generation-"+str(n),candidate_units);facts.append(fact)
  assert facts[1]["sha256"]==facts[2]["sha256"] and facts[1]["bytes"]==facts[2]["bytes"]
  assert previous.read_bytes()==Path(facts[1]["path"]).read_bytes()
  assert facts[2]["sha256"]!=old_profile["compiler"]["executable_sha256"]
  assert len(r.processes)==17
  report.update(status="PASS_NATIVE_REL8_BOOTSTRAP_COMPONENT",original_tool_linker=exact_tool_fact,original_compiler_linker=exact_target_fact,
       retained_bridge_normalization_intermediate=interim_fact,original_compiler_reproduced_exactly=baseline_fact,
       generations=generations,new_compiler=facts[2],self_hosted_generation1_equals_generation2=True,
       whole_original128_ABIs_preserved=True,unchanged_original121_HIA_bodies=True,source_function_population=134,finite_authoring_cases=124,finite_real_mutants_rejected=11,original_MOV32_and_RBP_disp8_emitters_preserved=True,unchanged_original_per_unit_limits=old_profile["unchanged_per_unit_limits"])
 except BaseException:
  error=traceback.format_exc();report["error"]=error
 finally:
  signal.alarm(0)
  try:
   for rel,before in bound.items():assert read(root/rel)[1]==before,rel
   if "own" in locals():assert read(Path(__file__).resolve())[1]==own
   report["all_fixed_inputs_physically_unchanged"]=True
  except BaseException:
   report["input_stability_error"]=traceback.format_exc();error=error or report["input_stability_error"];report["status"]="FAIL"
  report.update(inputs_before_after=bound,actual_native_processes=sum(x.get("pid") is not None for x in r.processes),
       native_process_attempts=len(r.processes),native_executed=any(x.get("pid") is not None for x in r.processes),
       elapsed_seconds=time.monotonic()-started,parent_CPU_seconds=time.process_time()-start_cpu,
       total_native_CPU_seconds=r.total_cpu,observed_parent_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),
       observed_parent_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),native_process_budget=17,
       all_actual_CPU_seconds_including_parent=r.total_cpu+time.process_time()-start_cpu)
  if report["elapsed_seconds"]>600 or report["all_actual_CPU_seconds_including_parent"]>600:report["status"]="FAIL_RESOURCE";error=error or "actual total resource limit"
  save(out/"REPORT.json",report)
 print(json.dumps({"status":report["status"],"actual_native_processes":report["actual_native_processes"],"report":pin((out/"REPORT.json").read_bytes()),"new_compiler":report.get("new_compiler"),"compiler_qualified":False},sort_keys=True))
 if error:raise SystemExit(1)
if __name__=="__main__":main()
