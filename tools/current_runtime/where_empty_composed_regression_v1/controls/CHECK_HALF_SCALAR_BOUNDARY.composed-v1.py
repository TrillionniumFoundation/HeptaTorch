#!/usr/bin/env python3
"""New public Half tensor / Float zero-d Tensor boundary; unchanged production VM."""
import hashlib,importlib.util,json,os,re,resource,signal,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 start=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_AS,(2147483648,)*2);resource.setrlimit(resource.RLIMIT_CPU,(90,90));signal.alarm(120);os.nice(19-os.nice(0))
 path=ROOT/"controls/CHECK_PUBLIC_CASE.composed-v1.py";assert pin(path.read_bytes())==dict(bytes=15147,sha256="ea7fd74fc39632d6b1ba2b3669263f771f21a77b71f0b0468bbdbba96a21fd6d")
 sp=importlib.util.spec_from_file_location("unchanged_where_public_helpers",path);C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
 ev=C.Evidence(ROOT/"actual/boundary-half-tensor-float-scalar-composed-v1");report=dict(status="STARTED",phases=[],native_qualification=False,cgroup_qualification=False,full_SOURCE_admission=False,actual_new_Torch_execution=False);exitcode=1
 try:
  M,ds0,ds1,plan,oracle,binding=C.inputs();report["inputs"]=binding
  provider=C.exact(ROOT/"model-source/rng03.hepta","7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",23515)
  original_bodies={m[1]:m[0]for m in re.finditer(r"^fn ([A-Za-z0-9_]+)\([^\n]* entry\([A-Za-z0-9_]+\)\n.*?^end\n",provider.decode(),re.M|re.S)}
  assert len(original_bodies)==18
  extra={"round_f16":original_bodies["round_f16"]}
  assert set(extra).isdisjoint(ds0) and set(extra).isdisjoint(ds1) and '"function":'not in extra["round_f16"]
  assert pin(extra["round_f16"].encode())==dict(bytes=3238,sha256="bfbc7cdfe038b6c70e8fbdf93b7b121c072a571764069391b23964909eec7821") and M.parse(extra["round_f16"])["name"]=="round_f16"
  ds0={**ds0,**extra};ds1={**ds1,**extra};assert len(ds0)==len(ds1)==4484
  report["original_call_free_provider"]={"original_unit":pin(provider),"unit_body_count":18,"added_names":["round_f16"],"complete_body":pin(extra["round_f16"].encode()),"old_and_candidate_same_original_provider":True,"production_runtime_unit_or_caps_changed":False,"source_profile_functions":4484,"unrelated_RNG_private_helpers_not_merged":True}
  original=plan["cases"][19];assert original["left"]["dtype"]==5 and original["right"]["dtype"]==0 and original["left"]["shape"]==original["right"]["shape"]==[2]
  case=json.loads(json.dumps(original));case["right"].update(shape=[],strides=[],storage_elements=1,storage_hex=original["right"]["storage_hex"][8:])
  assert case["right"]["storage_hex"]=="00002040" and case["condition"]==original["condition"] and case["left"]==original["left"]
  report.update(original_fixed_case19=original,new_case=case,exact_derivation="Keep original condition and Half left; make Float right a rank0 Tensor containing its original element1 (2.5). No Python scalar operand.",primitive_name_in_old_definitions="round_f16"in ds0,primitive_name_in_candidate_definitions="round_f16"in ds1,expected_mathematical_result=dict(dtype=5,shape=[2],logical_hex="003c0041",basis="1.0 and 2.5 are exactly representable in binary16; this is a derived boundary expectation, not a new Torch run"))
  assert "round_f16" in ds0 and "round_f16" in ds1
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
   if label=="candidate":
    assert frame["first_trap"] is None and frame["header"][0:2]==[200,0] and frame["header"][2]not in handles
    h=frame["header"][2];q,qr,_=ev.command(v,s,C.words([147,1,2,h,0,0,0,0]),"candidate-query");rd,rb,_=ev.command(v,s,C.words([147,1,3,h,0,0,0,0]),"candidate-read");report["phases"]+=[q,rd]
    assert q["header"][:2]==rd["header"][:2]==[147,0] and q["first_trap"] is rd["first_trap"] is None
    expected={"dtype":"torch.float16","shape":[2],"strides":[1],"numel":2,"storage_offset":0,"element_size":2,"storage_nbytes":4,"logical_hex":"003c0041"}
    found=C.compare_reference(qr,rb,expected);assert found["storage_handle"]not in[x["storage_handle"]for x in snapshots] and found["version_handle"]not in[x["version_handle"]for x in snapshots]
    observed=ev.inspect(v,s,h,"candidate-result-inspect");assert observed["requires_grad_field"]==observed["operation_kind"]==0
    drop,_,_=ev.command(v,s,C.words([147,1,5,h,0,0,0,0]),"candidate-drop");report["phases"].append(drop);assert drop["first_trap"]is None and drop["header"][:2]==[147,0] and all(C.intervals_equal(s,x)for x in snapshots)
    row.update(actual_result=found,derived_exact_binary16_values_and_geometry_equal=True,actual_new_Torch_execution=False,result_storage_and_version_independent=True,output_drop_and_input_retention=True,round_f16_returns=[x for x in trace["returns"]if x["function"]=="round_f16"],final_state=pin(s))
   ev.seal(label+"-final-state.bin.gz",bytes(s),True);versions.append(row)
  report["versions"]=versions;old,new=versions
  assert old["frame"]["first_trap"] is None and old["frame"]["header"]==[200,2,0,0]
  assert new["frame"]["first_trap"]is None and new["frame"]["header"][:2]==[200,0] and new["round_f16_call_count"]==1 and new["round_f16_returns"]==[{"function":"round_f16","result":[16640]}]
  report["maximum_VM_steps"]=max(vm.steps,*[x["trace"]["end_steps"]for x in report["phases"]]);assert report["maximum_VM_steps"]<=20000000
  report["status"]="PASS_ORIGINAL_ROUND_F16_PUBLIC_HALF_SCALAR_BOUNDARY";report["closed_scope"]="This new public boundary adds exactly the original call-free round_f16 body equally to both VM inputs (4484 definitions). Other RNG module private helpers are not merged. No production implementation changed and no new Torch execution."
  exitcode=0
 except Exception as e:report.update(status="FAIL_BOUNDARY_DIAGNOSTIC",exception=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",[])))
 finally:
  signal.alarm(0);report.update(wall_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,maximum_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource_enforcement_claimed=False,program=pin(Path(__file__).read_bytes()),files=ev.files)
  if report["cpu_seconds"]>90 or report["wall_seconds"]>120:report["status"]="FAIL_OBSERVED_RESOURCE_BUDGET";exitcode=1
  raw=C.enc(report);(ev.path/"REPORT.json").write_bytes(raw);print(json.dumps(dict(status=report["status"],report=pin(raw),wall_seconds=report["wall_seconds"],cpu_seconds=report["cpu_seconds"],exception=report.get("exception"))),flush=True)
 return exitcode
if __name__=="__main__":raise SystemExit(main())
