#!/usr/bin/env python3
"""Original-source model obligations for a private96/64-byte diagnostic wrapper.
Does not rerun the original complete pair certificate, execute C++ or native tools.
"""
import argparse,collections,hashlib,importlib.util,itertools,json,os,resource,signal,struct,sys,time,traceback
from pathlib import Path
COMMON_PIN={"bytes":17951,"sha256":"28aef3bba3cccb07ffc7d2159a5e7a943c2ba5819a19f9d714487176e96e28e4"}
def load_common(root):
 p=root/"COMMON.py";b=p.read_bytes()
 if len(b)!=COMMON_PIN["bytes"]or hashlib.sha256(b).hexdigest()!=COMMON_PIN["sha256"]:raise AssertionError("whole frozen common control")
 spec=importlib.util.spec_from_file_location("private_diag_common",p);m=importlib.util.module_from_spec(spec);exec(compile(b,str(p),"exec"),m.__dict__);return m
def expected(C,O,T,promotion,regions,request,output_before):
 data=bytearray(output_before);events=[]
 def write(at,value):
  raw=struct.pack("<Q",value)
  for index,v in enumerate(raw):offset=at+index;events.append(["store",offset,data[offset],v]);data[offset]=v
 def loads(raw,positions):
  for index in positions:events.append(["load",index,raw[index]])
 def emit(words):
  for at,v in enumerate(words):write(at*8,v)
  return dict(returned_bytes=64,output=bytes(data),events=events,words=list(words))
 def reject(reason,want,actual):return emit((0,0,0,5,6,want,actual,reason))
 if len(data)<64:return dict(returned_bytes=0,output=bytes(data),events=[],words=None)
 if len(request)!=96:return reject(1,96,len(request))
 loads(request,range(96));index,cache,cx,mode,incoming,ak,al,ah,bk,bl,bh,version=struct.unpack("<12Q",request)
 if version!=1:return reject(2,1,version)
 if mode not in(0,1):return reject(3,2,mode)
 if mode==0 and incoming:return reject(4,0,incoming)
 if mode==0:
  setter_status=4;loads(request,[*range(8),*range(16,24)])
 else:
  for at,v in enumerate((index,cache,cx)):write(at*8,v)
  if incoming>=65536:setter_status=2
  else:
   write(0,incoming);index=incoming
   if incoming<48:
    cache=incoming;cx=O.complex_default(incoming);write(8,cache);write(16,cx);setter_status=0
   else:setter_status=1
  loads(data,range(24))
 def region(values):
  matches=[r for r in regions if all(lo<=v<=hi for v,(lo,hi)in zip(values,r["bounds"]))]
  C.need(len(matches)==1,"exact original192bit partition lookup");return matches[0]
 result=O.expected_pair(T,promotion,T.U(index),cx,region((ak,al,ah)),region((bk,bl,bh)))
 status,value,detail=(v.one()for v in result)
 return emit((index,cache,cx,setter_status,status,value,detail,0))
def actual(C,M,F,request,output_before):
 s=bytearray(request);o=bytearray(output_before);state=bytearray(range(17));env=bytearray(range(71,80))
 C.need(len({id(s),id(o),id(state),id(env)})==4,"separate model buffer allocations")
 before=(bytes(s),bytes(o),bytes(state),bytes(env));vm=M.VM(F);ret=None;trap=None
 try:ret=vm.run("step",[s,o,state,env])
 except M.Trap as e:trap=e.data
 owner_same=isinstance(ret,tuple)and len(ret)==2 and ret[0]is state
 n=ret[1]if owner_same else None
 return dict(returned_bytes=n,return_owner_same_object=owner_same,first_trap=trap,request_before=before[0].hex(),request_after=bytes(s).hex(),output_before=before[1].hex(),output_after=bytes(o).hex(),owner_before=before[2].hex(),owner_after=bytes(state).hex(),environment_before=before[3].hex(),environment_after=bytes(env).hex(),events=vm.events,calls=dict(vm.calls),source_steps=vm.steps)
def check_case(C,O,M,T,F,promotion,regions,request,output_before):
 want=expected(C,O,T,promotion,regions,request,output_before);got=actual(C,M,F,request,output_before)
 C.need(got["first_trap"]is None and got["return_owner_same_object"]and got["returned_bytes"]==want["returned_bytes"],"complete private return and first-trap outcome")
 C.need(got["request_before"]==got["request_after"]and got["owner_before"]==got["owner_after"]and got["environment_before"]==got["environment_after"],"complete immutable input/Owner/environment")
 C.need(got["output_after"]==want["output"].hex()and got["events"]==want["events"],"every ordered read/store/old byte/new byte and suffix")
 return dict(expected=dict(returned_bytes=want["returned_bytes"],output_hex=want["output"].hex(),events=want["events"],words=want["words"]),actual=got)
def packed(state,mode,incoming,left,right,version=1):return struct.pack("<12Q",*state,mode,incoming,*left,*right,version)
def pattern(n):return bytes((17+37*i)&255 for i in range(n))
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();C=load_common(a.root)
 C.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated assertions-enabled Python")
 C.need(not a.output.exists(),"fresh model output");v=os.statvfs(a.root);C.need(v.f_bavail*v.f_frsize>=67108864,"unchanged64MiB diagnostic disk reserve")
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(19);signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("private original120second source-model alarm")));signal.alarm(120)
 a.output.mkdir();started=time.monotonic();proof=None;report=dict(schema="heptatorch.typemeta-private-diagnostic.original-source-model.v1",status="FAIL_PRIVATE_DIAGNOSTIC_SOURCE_MODEL",native_executed=False,Cpp_executed=False,Torch_executed=False,production_changed=False,runtime_qualified=False,aggregate_resource_admission=False,parent_complete_proof_custody_admitted=False,prior_parent_model_reexecuted=False)
 try:
  inputs,O,M,T,F,promotion,cpp,admission=C.sources(a.root)
  report["source_admission"]=C.emit(a.output/"ORIGINAL_SOURCE_ADMISSION.json",admission)
  report["direct_source_semantics"]=C.emit(a.output/"COMPLETE_DIRECT_SOURCE_RELATIONS.json",cpp)
  regions=T.regions();T.partition(regions);valid=[r for r in regions if r["valid"]];C.need(len(regions)==18 and len(valid)==9,"all original Scalar domain partitions")
  proof=O.Proof(a.output/"COMPLETE_PROOF.jsonl.gz");proof.write(dict(kind="private_input_and_scope",all_inputs=C.PINS,original23_bodies_unchanged=True,actual_model_only=True,Cpp_or_HIA_native_executed=False,parent_complete_proof_custody_admitted=False,source_admission=admission))
  families=collections.Counter();steps=0;status_counts=collections.Counter()
  def one(label,family,request,out_bytes=80):
   nonlocal steps
   row=check_case(C,O,M,T,F,promotion,regions,request,pattern(out_bytes));families[family]+=1;steps+=row["actual"]["source_steps"]
   if row["expected"]["words"]is not None:status_counts[str(row["expected"]["words"][4])]+=1
   proof.write(dict(kind="complete_private_case",label=label,family=family,**row))
  for old,incoming in itertools.product(range(48),[None,*range(48),48,65535,65536,C.MASK]):
   state=(old,old,O.complex_default(old));left=(3,(old*0x123456789abcdef)&C.MASK,C.MASK);right=(0,old,0)
   one("transition-%d-%s"%(old,incoming),"all48_by53_state_transitions",packed(state,0 if incoming is None else 1,0 if incoming is None else incoming,left,right))
  C.need(families["all48_by53_state_transitions"]==2544,"all48 by53 transition population")
  for state,left,right in itertools.product(((6,6,9),(48,7,10),(65535,5,8)),valid,valid):
   la=tuple(v[0]for v in left["bounds"]);ra=tuple(v[0]for v in right["bounds"])
   one("normalized-%s-%s-%s"%(state,left["name"],right["name"]),"three_states_by9_by9_normalized_pairs",packed(state,0,0,la,ra))
  C.need(families["three_states_by9_by9_normalized_pairs"]==243,"all normalized wrapper pairs")
  for left,right in itertools.product(regions,repeat=2):
   la=tuple(v[0]for v in left["bounds"]);ra=tuple(v[0]for v in right["bounds"])
   one("encoded-%s-%s"%(left["name"],right["name"]),"all18_by18_encoded_boundaries",packed((6,6,9),0,0,la,ra))
  C.need(families["all18_by18_encoded_boundaries"]==324,"all encoded wrapper classes")
  positive=packed((7,7,10),0,0,(3,0,C.MASK),(0,0,0))
  for n,request in itertools.product(range(64),(b"",positive)):one("short-output-%d-input%d"%(n,len(request)),"all64_short_output_lengths_before_input",request,n)
  for n in [*range(96),97,104,128]:one("input-length-"+str(n),"all99_input_length_boundaries",pattern(n))
  headers=[("version-zero",0,0,0),("version-two",0,0,2),("version-max",0,0,C.MASK),("mode-two",2,0,1),("mode-max",C.MASK,0,1),("query-incoming-one",0,1,1),("query-incoming48",0,48,1),("query-incoming-max",0,C.MASK,1),("version-priority",C.MASK,C.MASK,0)]
  for label,mode,incoming,version in headers:one(label,"all9_protocol_refusals_and_priority",packed((7,7,10),mode,incoming,(3,0,C.MASK),(0,0,0),version))
  for n in(64,65,71,72,127,128):one("output-tail-"+str(n),"all6_output_tail_boundaries",positive,n)
  expected_families={"all48_by53_state_transitions":2544,"three_states_by9_by9_normalized_pairs":243,"all18_by18_encoded_boundaries":324,"all64_short_output_lengths_before_input":128,"all99_input_length_boundaries":99,"all9_protocol_refusals_and_priority":9,"all6_output_tail_boundaries":6}
  C.need(dict(families)==expected_families and sum(families.values())==3353,"all predefined private entry cases")
  helper_rows=0;helper_traps=0
  for n,at in [*(itertools.product(range(25),(0,8,16))),(17,C.MASK),(17,C.MASK-3)]:
   buffer=bytearray(pattern(n));before=bytes(buffer);vm=M.VM(F);got=None;trap=None
   try:got=vm.run("typemeta_diag_load_mut_word_v1",[buffer,at])
   except M.Trap as e:trap=e.data
   events=[];value=0;want_trap=None
   for j in range(8):
    where=(at+j)&C.MASK;present=where<len(before);events.append(["load",where,before[where]if present else None])
    if not present:want_trap=dict(operation="buffer.load",offset=where,buffer_bytes=len(before));break
    value|=before[where]<<(j*8)
   C.need(trap==want_trap and got==(value if want_trap is None else None)and vm.events==events and bytes(buffer)==before,"whole eight-byte mutable specialization and first trap")
   proof.write(dict(kind="complete_mutable_read_boundary",bytes=n,offset=at,before_hex=before.hex(),after_hex=bytes(buffer).hex(),return_value=got,first_trap=trap,events=vm.events,calls=dict(vm.calls),source_steps=vm.steps))
   helper_rows+=1;helper_traps+=int(trap is not None);steps+=vm.steps
  C.need(helper_rows==77,"all77 direct read-boundary cases")
  failed=packed((7,7,10),1,48,(3,0,C.MASK),(0,0,0))
  mutant_specs=[
   ("short_output_guard_weakened",'  required_output:u64 = const() {"value":64}','  required_output:u64 = const() {"value":56}',positive,56),
   ("trailing_input_accepted",'  input_ok:bool = compare.eq(input_bytes,required_input)','  input_ok:bool = compare.ge(input_bytes,required_input)',positive+b"\0",80),
   ("wrong_version_word",'  version:u64 = call(ds,at88) {"function":"getr"}','  version:u64 = call(ds,at80) {"function":"getr"}',positive,80),
   ("query_mode_inverted",'  query:bool = compare.eq(qm,zero)','  query:bool = compare.ne(qm,zero)',positive,80),
   ("setter_uses_old_cache",'  setter_status:u64 = call(so,sn) {"function":"typemeta_default_project_set_state_v1"}','  setter_status:u64 = call(so,sc) {"function":"typemeta_default_project_set_state_v1"}',failed,80),
   ("query_drops_actual_state_reads",'  status:u64,value:u64,detail:u64 = call(rs,rak,ral,rah,rbk,rbl,rbh) {"function":"typemeta_scalar_project_pair_state_v1"}','  status:u64,value:u64,detail:u64 = call(ri,rx,rak,ral,rah,rbk,rbl,rbh) {"function":"typemeta_scalar_project_pair_v1"}',positive,80),
   ("setter_complex_reads_scalar_cache",'  new_complex:u64 = call(so,set16) {"function":"typemeta_diag_load_mut_word_v1"}','  new_complex:u64 = call(so,set8) {"function":"typemeta_diag_load_mut_word_v1"}',failed,80),
   ("last_reply_word_wrong_offset",'  w7:u64 = call(o,at56,protocol) {"function":"typemeta_default_project_store_word_v1"}','  w7:u64 = call(o,at48,protocol) {"function":"typemeta_default_project_store_word_v1"}',positive,80),
   ("entry_discards_reply_size",'  reply_size:u32 = int.cast(reply_bytes) {"mode":"wrap"}','  reply_size:u32 = const() {"value":0}',positive,80),
   ("initial_cache_wrong_offset",'  init_cache:u64 = call(so,set8,sc) {"function":"typemeta_default_project_store_word_v1"}','  init_cache:u64 = call(so,set16,sc) {"function":"typemeta_default_project_store_word_v1"}',failed,80)
  ]
  source=inputs["DIAGNOSTIC_AGGREGATE.hepta"].decode();mutants=[]
  B=C.module(inputs["parent-component/ORIGINAL_BUILDER.py"],a.root/"parent-component/ORIGINAL_BUILDER.py","mutant_source_builder")
  DU=C.module(inputs["parent-component/ORIGINAL_DECLARATIONS.py"],a.root/"parent-component/ORIGINAL_DECLARATIONS.py","mutant_declarations")
  CFG=C.module(inputs["parent-component/ORIGINAL_CFG.py"],a.root/"parent-component/ORIGINAL_CFG.py","mutant_CFG")
  SSA=C.module(inputs["parent-component/ORIGINAL_SSA.py"],a.root/"parent-component/ORIGINAL_SSA.py","mutant_SSA")
  for label,before,after,request,output_size in mutant_specs:
   C.need(source.count(before)==1,"one complete actual mutant source span")
   changed=source.replace(before,after);MF=M.parse(changed);bp=B.parse_source(changed.encode())
   C.need(set(MF)==set(F)and changed.split("\n",1)[1]=="".join(f["text"]for f in MF.values()),"whole27 mutant source parse")
   differing=[n for n in F if F[n]["text"]!=MF[n]["text"]];C.need(len(differing)==1 and differing[0]in("typemeta_diag_run_v1","typemeta_diag_emit_v1","step"),"one private body changed; original23 preserved")
   name=differing[0];body=bp["definitions"][name]
   C.need(DU.inspect_function(body)["status"]=="PASS_UNIQUE_DECLARATIONS"and not CFG.inspect(body)["unreachable"]and SSA.highest_slot(body)<=2047,"actual mutant keeps original source envelopes")
   baseline=check_case(C,O,M,T,F,promotion,regions,request,pattern(output_size))
   observed=actual(C,M,MF,request,pattern(output_size))
   C.need(observed!=baseline["actual"],"whole actual semantic mutant rejected "+label)
   C.need(any(observed[k]!=baseline["actual"][k]for k in("returned_bytes","return_owner_same_object","first_trap","output_after","events")),"observable semantic difference, not just instruction count")
   row=dict(label=label,function=name,request_hex=request.hex(),output_bytes=output_size,exact_edit=dict(before_utf8=before,after_utf8=after),before_complete_function=F[name]["text"],after_complete_function=MF[name]["text"],whole_before_source=C.pin(source.encode()),whole_after_source=C.pin(changed.encode()),whole_inverse_equal=changed.replace(after,before)==source,baseline=baseline,actual_mutant=observed,semantic_refusal=True)
   C.need(row["whole_inverse_equal"],"complete mutant reverse")
   proof.write(dict(kind="complete_actual_private_semantic_mutant",**row));mutants.append(row)
  C.need(len(mutants)==10,"all ten private semantic mutants")
  report.update(case_families=dict(families),private_entry_cases=3353,mutable_read_boundary_cases=77,mutable_read_first_traps=helper_traps,private_pair_status_counts=dict(status_counts),source_VM_steps=steps,actual_semantic_mutants_rejected=10)
  report["complete_mutants"]=C.emit(a.output/"COMPLETE_ACTUAL_MUTANTS.json",dict(rows=mutants))
  proof.write(dict(kind="private_scope_and_counts",counts=report,all_disjoint_model_buffers=True,whole_original23_bodies_unchanged=True,prior_complete_parent_certificate_not_reexecuted=True,private_component_qualification=False))
  done=proof.finish();proof=None;C.need(C.all_inputs(a.root)==inputs,"all complete frozen inputs unchanged")
  report.update(status="PASS_PRIVATE_DIAGNOSTIC_SOURCE_MODELS_ONLY",complete_proof=done,all_inputs_unchanged=True,source=C.pin(inputs["DIAGNOSTIC_AGGREGATE.hepta"]),unit=C.pin(inputs["DIAGNOSTIC_UNIT.hepta"]),original14_limits=C.LIMITS,CPU_seconds=90,alarm_seconds=120,outer_seconds=150,address_space_bytes=268435456,nice=os.getpriority(os.PRIO_PROCESS,0),whole_original23_bodies_unchanged=True,original_frozen_VM_unchanged=True,private_format_bytes=dict(input=96,output=64),whole_encoded_core_domain_qualification_inherited=False)
 except BaseException as e:
  report["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  if proof is not None:
   try:report["complete_partial_proof"]=proof.finish()
   except BaseException as more:report["partial_proof_finish_error"]=repr(more)
 report["elapsed_seconds"]=time.monotonic()-started;report["actual_executed_controller"]=C.pin(Path(__file__).read_bytes())
 C.emit(a.output/"REPORT.json",report);signal.alarm(0);print(json.dumps(report,sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_PRIVATE_DIAGNOSTIC_SOURCE_MODELS_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
