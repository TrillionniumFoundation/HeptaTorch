#!/usr/bin/env python3
"""Fixed guard/first-trap controls and independent F64 scalar cast observations."""
import gzip,hashlib,importlib.util,json,os,resource,signal,struct,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def main():
 start=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_AS,(2147483648,)*2);resource.setrlimit(resource.RLIMIT_CPU,(90,90));signal.alarm(120);os.nice(19-os.nice(0))
 model=ROOT/"controls/CHECK_PUBLIC_CASE.successor-v1.py";assert pin(model.read_bytes())=={"bytes":14206,"sha256":"62407ace1211948047d5c9562d525322a19ad944f56d8230045280ef396b667c"}
 sp=importlib.util.spec_from_file_location("fixed_public_case_helpers",model);C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
 ev=C.Evidence(ROOT/"actual/controls-recovery-v1");report={"status":"STARTED","controls":[],"casts":[],"semantic_mutants":[],"native_qualification":False,"cgroup_qualification":False,"full_SOURCE_admission":False};exit_code=1
 try:
  M,ds0,ds1,plan,reference,binding=C.inputs();report["inputs"]=binding
  first=C.exact(ROOT/"actual/case-recovery-v1-00/REPORT.json","bc9ed1d76183170f18ae77b380f1cc93f30d845cc97cc993bd6cf98d5d606c06",53051);first=json.loads(first)
  carrier=C.exact(ROOT/"actual/case-recovery-v1-00/complete-common-before.bin.gz","59b9e5fe2621a4289aa7c62b17356034415f61f1a986dc39e08c1330e253f8a6",772)
  common=gzip.decompress(carrier);assert pin(common)=={"bytes":436880,"sha256":"2e9ea387ca013d156078dcd9cac13eee38db592dd53e45985e028825fad55883"}
  base_record=bytes.fromhex(first["where_request_hex"]);original=C.unpack(base_record);left=first["input_snapshots"][1];target=left["descriptor_pointer"]
  assert len(plan["controls"])==13
  for index,name in enumerate(plan["controls"]):
   state=bytearray(common);rec=list(original);setup_vm=M.VM(ds0);setup=[]
   if name=="version_not_one":rec[1]=2
   elif name=="action_not_one":rec[2]=2
   elif name=="reserved6_nonzero":rec[6]=1
   elif name=="reserved7_nonzero":rec[7]=1
   elif name=="unknown_condition_handle":rec[3]=0
   elif name=="unknown_left_handle":rec[4]=0
   elif name=="unknown_right_handle":rec[5]=0
   elif name=="left_signed_stride":setup_vm.run("putw",[state,target+128,1<<63]);assert setup_vm.run("getw",[state,target+128])==1<<63
   elif name=="left_invalid_dtype3":setup_vm.run("putw",[state,target+576,3]);assert setup_vm.run("getw",[state,target+576])==3
   elif name=="left_corrupt_operation_kind":setup_vm.run("putw",[state,target+24,1]);assert setup_vm.run("getw",[state,target+24])==1
   elif name=="left_requires_grad_public202":
    sf,_,_=ev.command(setup_vm,state,C.words([202,1,1,left["handle"],0,0,0,0]),"control-%02d-enable-grad"%index);setup.append(sf)
    assert sf["first_trap"] is None and sf["header"][1]==0,("public AD setup failed",sf)
   elif name=="truncated_state_before_descriptor":state=state[:left["descriptor_physical"]+575]
   elif name!="truncated_record_56":raise AssertionError(name)
   if name in ("left_signed_stride","left_invalid_dtype3","left_corrupt_operation_kind"):
    setup_trace,_=ev.trace(setup_vm,0,"control-%02d-mutation"%index);setup.append({"fixture_mutation_is_actual_HIA_putw_and_getw":True,"trace":setup_trace})
   request=C.words(rec)
   if name=="truncated_record_56":request=request[:56]
   before=bytes(state);pair=[]
   for label,defs in (("old",ds0),("candidate",ds1)):
    vm=M.VM(defs);s=bytearray(before);frame,response,trace=ev.command(vm,s,request,"control-%02d-%s"%(index,label))
    assert frame["first_trap"] is not None or frame["header"][1]!=0,("invalid control unexpectedly accepted",name,label,frame)
    pair.append({"frame":frame,"state":bytes(s),"response":response,"trace":trace})
   equal=all(pair[0][k]==pair[1][k] for k in ("state","response","trace"))
   assert equal,("guard state/response/first-trap/complete VM instrumentation mismatch",name)
   report["controls"].append({"index":index,"name":name,"setup":setup,"old":pair[0]["frame"],"candidate":pair[1]["frame"],"whole_state_response_first_trap_return_store_call_block_trace_equal":True,"target_reached_before_refusal":C.TARGET in pair[0]["trace"]["calls"]})
  # The cast is an existing HIA production callee, run without replacement.
  for label,defs in (("old",ds0),("candidate",ds1)):
   vm=M.VM(defs);mark=ev.begin(vm);observed=[]
   for item in reference["cast_words"]:
    word=int(item["source_word_hex"],16);answer=vm.run("half_mul_cast",[word,4,0,0]);expected=int.from_bytes(bytes.fromhex(item["cast_hex"]),"little")
    assert answer==expected,(label,item["source_word_hex"],answer,expected)
    observed.append({"source_word_hex":item["source_word_hex"],"HIA_word_hex":f"{answer:08x}","actual_Torch_bytes":item["cast_hex"]})
   assert len(observed)==256
   trace,_=ev.trace(vm,mark,"cast256-"+label);report["casts"].append({"label":label,"population":256,"all_actual_fixed_Torch_equal":True,"observations":observed,"trace":trace})
  assert report["casts"][0]["observations"]==report["casts"][1]["observations"]
  # Checker sensitivity: passing the old constant target silently mis-types the new domain.
  good=ds1[C.TARGET];wrong=good.replace("choose(w_s,w_left,w_right,w_left_dtype,w_result)","choose(w_s,w_left,w_right,w_left_dtype,w_target)")
  assert wrong!=good and wrong.count("choose(w_s,w_left,w_right,w_left_dtype,w_target)")==1
  mutants=[("target_constant4",wrong),("original_refusal",ds0[C.TARGET])]
  for name,body in mutants:
   defs=dict(ds1);defs[C.TARGET]=body;vm=M.VM(defs);s=bytearray(common)
   frame,response,_=ev.command(vm,s,base_record,"mutant-"+name);row={"name":name,"function_body":pin(body.encode()),"frame":frame}
   ev.seal("mutant-"+name+".hepta",body.encode())
   if name=="original_refusal":assert frame["header"]==[200,2,0,0];row["rejection"]="original gap is reproduced"
   else:
    assert frame["header"][1]==0
    q,reply,_=ev.command(vm,s,C.words([147,1,2,frame["header"][2],0,0,0,0]),"mutant-"+name+"-query")
    assert C.unpack(reply[32:])[1]==4 and reference["cases"][0]["result"]["dtype"]=="torch.float32"
    row.update(query=q,rejection="actual result dtype4 differs from fixed Torch dtype0")
   row["semantic_checker_detected_wrong_source"]=True;report["semantic_mutants"].append(row)
  assert len(report["controls"])==13 and len(report["semantic_mutants"])==2
  report["AD_scope"]={"public_F32_requires_grad_control_executed":True,"where_AD_still_refused":True,"actual_Torch_backward_dtype_reference_in_oracle":True,"HIA_where_AD_implemented":False}
  report["status"]="PASS_ALL13_GUARDS_256_CASTS_AND2_SEMANTIC_MUTANTS";exit_code=0
 except Exception as e:report.update(status="FAIL_FIXED_CONTROL_POPULATION",exception={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc(),"hia_stack":getattr(e,"hia_stack",[])})
 finally:
  signal.alarm(0);report["wall_seconds"]=time.monotonic()-start;report["cpu_seconds"]=time.process_time()-cpu;report["maximum_rss_KiB"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss;report["resource_enforcement_claimed"]=False;report["program"]=pin(Path(__file__).read_bytes());report["files"]=ev.files
  if report["cpu_seconds"]>90 or report["wall_seconds"]>120:report["status"]="FAIL_OBSERVED_RESOURCE_BUDGET";exit_code=1
  body=C.enc(report);(ev.path/"REPORT.json").write_bytes(body);assert(ev.path/"REPORT.json").read_bytes()==body
  print(json.dumps({"status":report["status"],"report":pin(body),"controls":len(report["controls"]),"cast_sides":len(report["casts"]),"mutants":len(report["semantic_mutants"]),"wall_seconds":report["wall_seconds"],"cpu_seconds":report["cpu_seconds"],"exception":report.get("exception")},sort_keys=True),flush=True)
 return exit_code
if __name__=="__main__":raise SystemExit(main())
