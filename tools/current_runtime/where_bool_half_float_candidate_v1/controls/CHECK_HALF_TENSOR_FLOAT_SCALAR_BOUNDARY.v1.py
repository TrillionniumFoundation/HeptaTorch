#!/usr/bin/env python3
"""New public Half tensor / Float zero-d Tensor boundary; unchanged production VM."""
import hashlib,importlib.util,json,os,resource,signal,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 start=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_AS,(2147483648,)*2);resource.setrlimit(resource.RLIMIT_CPU,(90,90));signal.alarm(120);os.nice(19-os.nice(0))
 path=ROOT/"controls/CHECK_PUBLIC_CASE.successor-v1.py";assert pin(path.read_bytes())==dict(bytes=14206,sha256="62407ace1211948047d5c9562d525322a19ad944f56d8230045280ef396b667c")
 sp=importlib.util.spec_from_file_location("unchanged_where_public_helpers",path);C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
 ev=C.Evidence(ROOT/"actual/boundary-half-tensor-float-scalar-v1");report=dict(status="STARTED",phases=[],native_qualification=False,cgroup_qualification=False,full_SOURCE_admission=False,actual_new_Torch_execution=False);exitcode=1
 try:
  M,ds0,ds1,plan,oracle,binding=C.inputs();report["inputs"]=binding
  original=plan["cases"][19];assert original["left"]["dtype"]==5 and original["right"]["dtype"]==0 and original["left"]["shape"]==original["right"]["shape"]==[2]
  case=json.loads(json.dumps(original));case["right"].update(shape=[],strides=[],storage_elements=1,storage_hex=original["right"]["storage_hex"][8:])
  assert case["right"]["storage_hex"]=="00002040" and case["condition"]==original["condition"] and case["left"]==original["left"]
  report.update(original_fixed_case19=original,new_case=case,exact_derivation="Keep original condition and Half left; make Float right a rank0 Tensor containing its original element1 (2.5). No Python scalar operand.",primitive_name_in_old_definitions="round_f16"in ds0,primitive_name_in_candidate_definitions="round_f16"in ds1,expected_mathematical_result=dict(dtype=5,shape=[2],logical_hex="003c0041",basis="1.0 and 2.5 are exactly representable in binary16; this is a derived boundary expectation, not a new Torch run"))
  assert "round_f16" not in ds0 and "round_f16" not in ds1
  vm=M.VM(ds0);mark=ev.begin(vm);size=139264+vm.run("so_state_size",[64,262144]);state=bytearray(size);assert vm.run("init_state",[state,64,262144])==1
  report["initialization"],_=ev.trace(vm,mark,"initialize");handles=[]
  for name in("condition","left","right"):
   frame,reply,_=ev.command(vm,state,C.create_request(case[name]),"create-"+name);report["phases"].append(frame);assert frame["first_trap"] is None and frame["header"][:2]==[147,0];handles.append(frame["header"][2])
  snapshots=[ev.inspect(vm,state,h,"input-%d"%i)for i,h in enumerate(handles)];report["input_snapshots"]=snapshots;common=bytes(state);report["complete_common_before"]=pin(common);ev.seal("complete-common-before.bin.gz",common,True)
  request=C.words([200,1,1,*handles,0,0]);report["request_hex"]=request.hex();versions=[]
  for label,defs in(("old",ds0),("candidate",ds1)):
   v=M.VM(defs);s=bytearray(common);frame,reply,trace=ev.command(v,s,request,label+"-where");report["phases"].append(frame)
   preserved=all(C.intervals_equal(s,x)for x in snapshots);assert preserved
   row=dict(label=label,frame=frame,input_storage_descriptor_version_intervals_preserved=preserved,round_f16_call_count=trace["calls"].get("round_f16",0),final_state=pin(s))
   ev.seal(label+"-final-state.bin.gz",bytes(s),True);versions.append(row)
  report["versions"]=versions;old,new=versions
  assert old["frame"]["first_trap"] is None and old["frame"]["header"]==[200,2,0,0]
  trap=new["frame"]["first_trap"];assert trap and trap["type"]=="KeyError" and trap["message"]=="'round_f16'" and trap["hia_stack"][-1]=="round_f16" and new["round_f16_call_count"]==1
  assert C.TARGET in trap["hia_stack"] or "u1524_rankn_where_tensor"in trap["hia_stack"]
  report["maximum_VM_steps"]=max(vm.steps,*[x["trace"]["end_steps"]for x in report["phases"]]);assert report["maximum_VM_steps"]<=20000000
  report["status"]="BLOCKED_MISSING_ORIGINAL_HIA_PRIMITIVE_ROUND_F16";report["blocker_scope"]="Original4483 source-VM input closure; this is not evidence that the native primitive provider is absent."
  exitcode=2
 except Exception as e:report.update(status="FAIL_BOUNDARY_DIAGNOSTIC",exception=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",[])))
 finally:
  signal.alarm(0);report.update(wall_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,maximum_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource_enforcement_claimed=False,program=pin(Path(__file__).read_bytes()),files=ev.files)
  if report["cpu_seconds"]>90 or report["wall_seconds"]>120:report["status"]="FAIL_OBSERVED_RESOURCE_BUDGET";exitcode=1
  raw=C.enc(report);(ev.path/"REPORT.json").write_bytes(raw);print(json.dumps(dict(status=report["status"],report=pin(raw),wall_seconds=report["wall_seconds"],cpu_seconds=report["cpu_seconds"],exception=report.get("exception"))),flush=True)
 return exitcode
if __name__=="__main__":raise SystemExit(main())
