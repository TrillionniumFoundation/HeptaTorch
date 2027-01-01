#!/usr/bin/env python3
"""Execute one complete fixed public command case in the unchanged HIA VM.

The interpreter, all production callees, and the 20M-step bound are unchanged.
Each case has its own fixed 90 CPU / 120 alarm / 2 GiB diagnostic budget.
This records source execution, not native, application, cgroup or full-SOURCE admission.
"""
import argparse,gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
BASELINE=ROOT/"model-source/baseline6e6.hepta"
OLD="6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd"
NEW="7cd235d71e46c6745a6ed085716cd7dca081fc17fb0b2cb305f42b636af55cd3"
VM_SHA="35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"
POP_SHA="960ec5894a91e994d8d965623122a749e49132d9c9f81fec18bc72571339a090"
REF_SHA="2f2d5fb62e8716153bd68a83b905bafcd74516f4ae4302f778859f0b5cdee1ca"
TARGET="u1524_rankn_where_promoted_dtype"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(d):return(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def words(v):return struct.pack("<"+"Q"*len(v),*v)
def unpack(b):assert len(b)%8==0;return list(struct.unpack("<"+"Q"*(len(b)//8),b))
def exact(p,h,n=None):
 b=p.read_bytes();assert pin(b)["sha256"]==h and (n is None or len(b)==n),str(p);return b
def definitions(b):
 ds={}
 for m in re.finditer(r"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",b.decode(),re.M|re.S):
  assert m[1] not in ds;ds[m[1]]=m[0]
 assert len(ds)==4483
 return ds
def inputs():
 old=exact(BASELINE,OLD,15674964);new=exact(ROOT/"model-source/runtime.hepta",NEW,15676925)
 ds0,ds1=definitions(old),definitions(new);assert set(ds0)==set(ds1) and [n for n in ds0 if ds0[n]!=ds1[n]]==[TARGET,"te220_tensor"]
 before=exact(ROOT/"original-before"/(TARGET+".hepta"),"e0e4145ea0216855565f1d215f8df2325cbb16c350739c5e5c9da104fc4216b3",3834)
 after=exact(ROOT/"after"/(TARGET+".hepta"),"ab109d24881e438fe74dd0dd01b55fc02b48bc4d4272b4f547a956fc20d442c4",4975)
 empty_before=exact(ROOT/"composition-before/te220_tensor.hepta","42afe8d435ae7f7cdb1149fc71492ec832e7c936ba1bf1af8ce0572808b5daee",1150)
 empty_after=exact(ROOT/"composition-after/te220_tensor.hepta","cbf15ae173b3fa691eb6252be83e09c72362189cef0fd8951af45daf46ea1779",1970)
 assert old.count(before)==new.count(after)==old.count(empty_before)==new.count(empty_after)==1
 assert ds0[TARGET].encode()==before and ds1[TARGET].encode()==after
 assert ds0["te220_tensor"].encode()==empty_before and ds1["te220_tensor"].encode()==empty_after
 assert old.replace(before,after).replace(empty_before,empty_after)==new
 assert new.replace(after,before).replace(empty_after,empty_before)==old
 composition=exact(ROOT/"preparation/SOURCE_BINDING.json","d254018f584841250077e2326ee6013ca199a580883c04dc83ec47882b0c8910",38626)
 observation=json.loads(composition);assert observation["composed"]==pin(new) and observation["baseline"]==pin(old) and observation["package_files"]==113 and observation["whole_forward_inverse"]
 vmraw=exact(ROOT/"controls/ORIGINAL_SOURCE_VM.py",VM_SHA,7092)
 sp=importlib.util.spec_from_file_location("original_uncut_source_VM",ROOT/"controls/ORIGINAL_SOURCE_VM.py");M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
 planraw=exact(ROOT/"controls/FIXED_CASES.json",POP_SHA,27581);refraw=exact(ROOT/"actual/oracle/REPORT.json",REF_SHA,142371)
 plan,ref=json.loads(planraw),json.loads(refraw);assert len(plan["cases"])==len(ref["cases"])==22
 assert ref["status"]=="PASS_ALL_FIXED_ACTUAL_PYTORCH_OBSERVATIONS"
 return M,ds0,ds1,plan,ref,{"old_runtime":pin(old),"new_runtime":pin(new),"VM":pin(vmraw),"population":pin(planraw),"actual_reference":pin(refraw),"complete_two_function_composition":pin(composition),"where_function":pin(after),"empty_leaf_function":pin(empty_after)}
class Evidence:
 def __init__(self,path):self.path=path;self.path.mkdir(exist_ok=False);self.files={};self.serial=0
 def seal(self,name,raw,compress=False):
  assert "/" not in name and name not in self.files
  assert len(raw)<=64*1024*1024,("evidence member 64MiB bound",name,len(raw))
  body=gzip.compress(raw,compresslevel=6,mtime=0) if compress else raw
  assert len(body)<=24*1024*1024,("compressed/member 24MiB bound",name,len(body))
  p=self.path/name;p.write_bytes(body);assert p.read_bytes()==body
  row={"stored":pin(body),"decoded":pin(raw),"compression":"gzip" if compress else "none"}
  self.files[name]=row;return row
 def begin(self,vm):
  vm.calls.clear();vm.blocks.clear();vm.returns.clear();vm.stores.clear()
  return vm.steps
 def trace(self,vm,start,name,exception=None):
  body={"calls":dict(vm.calls),"blocks":[[f,b,n] for (f,b),n in sorted(vm.blocks.items())],"returns":list(vm.returns),"stores":list(vm.stores),"first_trap":exception}
  summary={"start_steps":start,"end_steps":vm.steps,"delta_steps":vm.steps-start,"call_count":sum(vm.calls.values()),"store_count":len(vm.stores),"return_count":len(vm.returns)}
  summary["complete_original_VM_observation"]=self.seal(name+".trace.json.gz",enc(body),True)
  return summary,body
 def command(self,vm,s,request,name):
  start=self.begin(vm);old=bytes(s);out=bytearray([165])*4096;length=None;trap=None
  try:length=vm.run("command",[request,out,s,0,0,64])
  except Exception as e:trap={"type":type(e).__name__,"message":str(e),"hia_stack":getattr(e,"hia_stack",[])}
  t,tr=self.trace(vm,start,name,trap)
  self.seal(name+".request.bin",request);self.seal(name+".output.bin",bytes(out));self.seal(name+".before-state.bin.gz",old,True);self.seal(name+".after-state.bin.gz",bytes(s),True)
  if length is not None:
   assert isinstance(length,int) and 32<=length<=len(out)
   response=bytes(out[:length]);header=unpack(response[:32])
   assert bytes(out[length:])==bytes([165])*(4096-length),"output tail overwritten"
  else:response=b"";header=None
  return {"name":name,"return":length,"response_hex":response.hex(),"header":header,"before_state":pin(old),"after_state":pin(s),"trace":t,"first_trap":trap},response,tr
 def inspect(self,vm,s,handle,name):
  start=self.begin(vm);node=vm.run("rankn_lookup",[s,handle]);assert node
  ptr=vm.run("dptr",[s,node]);at=vm.run("object_address",[s,ptr]);rank=vm.run("getw",[s,ptr]);dtype=vm.run("tensor_dtype",[s,node])
  storage=vm.run("getw",[s,ptr+216]);version=vm.run("getw",[s,ptr+224]);public=vm.run("so_slot_lookup",[s,1,handle])
  sr=vm.run("so_storage_live",[s,storage]);vr=vm.run("so_version_live",[s,version]);assert sr and vr and public
  data_relative=vm.run("so_uget",[s,sr+16]);data_bytes=vm.run("so_uget",[s,sr+24]);data_at=vm.run("object_address",[s,(1<<63)+data_relative])
  shape=vm.run("rankn_shape_base",[s,node]);stride=vm.run("rankn_stride_base",[s,node]);shape_at=vm.run("object_address",[s,shape]);stride_at=vm.run("object_address",[s,stride])
  iv=[("descriptor",at,672),("public_tensor_slot",139264+public,64),("storage_slot",139264+sr,64),("version_slot",139264+vr,64),("storage_bytes",data_at,data_bytes),("shape",shape_at,rank*8),("strides",stride_at,rank*8)]
  intervals=[]
  for kind,a,n in iv:
   assert 0<=a<=len(s) and 0<=n<=len(s)-a
   b=bytes(s[a:a+n]);intervals.append({"kind":kind,"offset":a,"bytes":n,"hex":b.hex(),"sha256":hashlib.sha256(b).hexdigest()})
  result={"handle":handle,"node":node,"descriptor_pointer":ptr,"descriptor_physical":at,"rank":rank,"dtype":dtype,"numel":vm.run("getw",[s,ptr+8]),"requires_grad_field":vm.run("getw",[s,ptr+32]),"operation_kind":vm.run("getw",[s,ptr+24]),"storage_handle":storage,"version_handle":version,"version":vm.run("tversion",[s,node]),"intervals":intervals}
  t,_=self.trace(vm,start,name);result["trace"]=t;return result
def intervals_equal(s,snap):
 return all(bytes(s[r["offset"]:r["offset"]+r["bytes"]]).hex()==r["hex"] for r in snap["intervals"])
def create_request(spec):
 raw=bytes.fromhex(spec["storage_hex"]);geo=words([spec["dtype"],len(spec["shape"]),spec["storage_offset"],spec["storage_elements"]]+spec["shape"]+spec["strides"])
 return words([147,1,1,64,len(geo),64+len(geo),len(raw),0])+geo+raw
def compare_reference(query,logical,expected):
 q=unpack(query[32:]);rank=q[2]
 found={"dtype":{0:"torch.float32",1:"torch.bool",2:"torch.int64",4:"torch.float64",5:"torch.float16",6:"torch.bfloat16"}[q[1]],"rank":rank,"shape":q[14:14+rank],"strides":q[14+rank:14+2*rank],"numel":q[3],"storage_offset":q[4],"storage_elements":q[5],"storage_handle":q[6],"version_handle":q[7],"version":q[8],"logical_hex":logical[32:].hex()}
 for k in ("dtype","shape","strides","numel","storage_offset","logical_hex"):assert found[k]==expected[k],(k,found[k],expected[k])
 assert found["storage_elements"]*expected["element_size"]==expected["storage_nbytes"]
 return found
def main():
 p=argparse.ArgumentParser();p.add_argument("index",type=int);a=p.parse_args()
 started=time.monotonic();cpu=time.process_time()
 resource.setrlimit(resource.RLIMIT_AS,(2147483648,)*2);resource.setrlimit(resource.RLIMIT_CPU,(90,90));signal.alarm(120);os.nice(19-os.nice(0))
 ev=Evidence(ROOT/"actual"/("case-composed-v1-%02d"%a.index));report={"status":"STARTED","index":a.index,"native_qualification":False,"cgroup_qualification":False,"full_SOURCE_admission":False,"where_AD_added":False,"public_scope":"HIA command dispatch 147/200; outer entry transport/transaction qualification not granted","phases":[]};code=1
 try:
  M,ds0,ds1,plan,ref,binding=inputs();report["inputs"]=binding
  assert 0<=a.index<len(plan["cases"]);original_case=plan["cases"][a.index];case=dict(original_case);oracle=ref["cases"][a.index]
  report["original_fixed_case"]=original_case
  if a.index in (18,19):
   assert original_case["category"]=="retained_refusal" and original_case["expected_old_status"]==original_case["expected_new_status"]==2 and oracle["status"]=="RETURNED"
   case["expected_new_status"]=0;case["category"]="new_success"
  report["case"]=case;report["oracle"]=oracle
  report["fixture_tensor_inputs_and_actual_reference_unchanged"]=all(case[k]==original_case[k]for k in("condition","left","right","public_opcode","Python_scalar_operands","name","index"))
  assert report["fixture_tensor_inputs_and_actual_reference_unchanged"]
  vm=M.VM(ds0);start=ev.begin(vm);size=139264+vm.run("so_state_size",[64,262144]);s=bytearray(size);assert vm.run("init_state",[s,64,262144])==1
  init_trace,_=ev.trace(vm,start,"initialize");report["initialization"]=init_trace
  handles=[]
  for name in ("condition","left","right"):
   frame,reply,tr=ev.command(vm,s,create_request(case[name]),"create-"+name);report["phases"].append(frame)
   assert frame["first_trap"] is None and frame["header"][0:2]==[147,0] and frame["header"][2]!=0,(name,frame)
   assert TARGET not in tr["calls"]
   handles.append(frame["header"][2])
  snapshots=[ev.inspect(vm,s,h,"input-%d"%i) for i,h in enumerate(handles)];report["input_snapshots"]=snapshots
  assert all(x["requires_grad_field"]==x["operation_kind"]==0 for x in snapshots)
  common=bytes(s);ev.seal("complete-common-before.bin.gz",common,True);report["complete_common_before"]=pin(common)
  where_record=words([200,1,1,*handles,0,0]);report["where_request_hex"]=where_record.hex()
  versions=[]
  for label,defs,expected_status in [("old",ds0,case["expected_old_status"]),("candidate",ds1,case["expected_new_status"])]:
   v=M.VM(defs);state=bytearray(common)
   frame,reply,tr=ev.command(v,state,where_record,label+"-where");report["phases"].append(frame)
   assert frame["first_trap"] is None and frame["header"][0]==200 and frame["header"][1]==expected_status,(label,frame["header"],frame["first_trap"],expected_status)
   assert all(intervals_equal(state,x) for x in snapshots),(label,"input descriptor/storage/version changed")
   row={"label":label,"status":expected_status,"whole_input_intervals_preserved":True,"where_frame":frame}
   if expected_status==0:
    assert oracle["status"]=="RETURNED";h=frame["header"][2];assert h not in handles and h!=0
    qframe,qreply,_=ev.command(v,state,words([147,1,2,h,0,0,0,0]),label+"-query");report["phases"].append(qframe)
    rframe,rreply,_=ev.command(v,state,words([147,1,3,h,0,0,0,0]),label+"-read");report["phases"].append(rframe)
    assert qframe["header"][0:2]==rframe["header"][0:2]==[147,0]
    result=compare_reference(qreply,rreply,oracle["result"])
    assert result["storage_handle"] not in [x["storage_handle"] for x in snapshots] and result["version_handle"] not in [x["version_handle"] for x in snapshots]
    observed=ev.inspect(v,state,h,label+"-result-inspect");assert observed["requires_grad_field"]==observed["operation_kind"]==0
    row.update(result=result,result_snapshot=observed,actual_fixed_Torch_bits_and_geometry_equal=True,result_storage_and_version_independent=True)
    assert all(intervals_equal(state,x) for x in snapshots)
    drop,_,_=ev.command(v,state,words([147,1,5,h,0,0,0,0]),label+"-drop");report["phases"].append(drop)
    assert drop["first_trap"] is None and drop["header"][0:2]==[147,0]
    assert all(intervals_equal(state,x) for x in snapshots),"dropping fresh output mutated an input"
    row["output_drop_and_input_retention"]=True
   else:assert frame["header"][2:]==[0,0]
   row["final_state"]=pin(state);ev.seal(label+"-final-state.bin.gz",bytes(state),True)
   versions.append((row,reply,bytes(state),tr));report.setdefault("versions",[]).append(row)
  if case["category"] in ("retained_success","retained_refusal"):
   assert versions[0][1:]==versions[1][1:],"retained complete response/final-state/VM return-store-call-block trace equality"
   report["retained_whole_state_response_firsttrap_and_trace_equal"]=True
  else:report["retained_whole_state_response_firsttrap_and_trace_equal"]=None
  report["maximum_VM_steps"]=max(vm.steps,*[phase["trace"]["end_steps"] for phase in report["phases"]],*[row["result_snapshot"]["trace"]["end_steps"] for row in report["versions"] if "result_snapshot" in row])
  assert report["maximum_VM_steps"]<=20000000
  report["status"]="PASS_FIXED_FINITE_PUBLIC_SOURCE_VM_CASE";code=0
 except Exception as e:report.update(status="FAIL_FIXED_FINITE_PUBLIC_SOURCE_VM_CASE",exception={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc(),"hia_stack":getattr(e,"hia_stack",[])})
 finally:
  signal.alarm(0);report["wall_seconds"]=time.monotonic()-started;report["cpu_seconds"]=time.process_time()-cpu;report["maximum_rss_KiB"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss;report["limits_readback"]={"AS":resource.getrlimit(resource.RLIMIT_AS),"CPU":resource.getrlimit(resource.RLIMIT_CPU),"nice":os.nice(0)}
  if report["cpu_seconds"]>90 or report["wall_seconds"]>120:report["status"]="FAIL_OBSERVED_RESOURCE_BUDGET";code=1
  report["resource_enforcement_claimed"]=False;report["program"]=pin(Path(__file__).read_bytes());report["files"]=ev.files
  raw=enc(report);(ev.path/"REPORT.json").write_bytes(raw);assert(ev.path/"REPORT.json").read_bytes()==raw
  print(json.dumps({"status":report["status"],"index":a.index,"report":pin(raw),"wall_seconds":report["wall_seconds"],"cpu_seconds":report["cpu_seconds"],"exception":report.get("exception")},sort_keys=True),flush=True)
 return code
if __name__=="__main__":raise SystemExit(main())
