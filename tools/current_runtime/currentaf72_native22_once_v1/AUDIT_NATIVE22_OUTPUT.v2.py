#!/usr/bin/env python3
"""Independent complete native22 wire, endpoint-carrier and original lifetime readback; never execute the image."""
import gzip,hashlib,json,struct,sys,types,zlib
from pathlib import Path
_p=Path(__file__).with_name("AF72_CI_COMMON.py");_b=_p.read_bytes()
if (len(_b),hashlib.sha256(_b).hexdigest())!=(11433,"52d8453eb5a95aacf880661c06083802c32fe4c758ea7bc6f2ccdaf00ef9a099"):raise ValueError("whole fixed common")
C=types.ModuleType("_af72_native22_audit_common");C.__file__=str(_p);exec(compile(_b,str(_p),"exec"),C.__dict__)
def continuous_owner(previous_endpoint,previous_raw,current_endpoint,current_raw):
 C.need(previous_raw==current_raw and C.enc({k:previous_endpoint[k]for k in("pointer","length","live")})==C.enc({k:current_endpoint[k]for k in("pointer","length","live")}),"entire adjacent actual Owner bytes pointer length live continuity")
def audit(actual,root,prepared,N,P,wire,memory,lifetime,plans,oracle):
 C.need(actual["status"]=="PASS_ALL22_ACTUAL_NATIVE_WHERE_TORCH_BYTES_AND_COMPLETE_OWNER"and actual["completed_cases"]==len(actual["cases"])==22 and actual["source"]==C.SOURCE and actual["native"]==C.NATIVE and actual["native_executed"]is True,"whole actual fixed22 result")
 C.need(actual["original_child_seconds"]==1500 and actual["requested_original_outer_seconds"]==1800 and actual["original_aggregate_memory_bytes"]==4294967296 and actual["original14_caps"]==C.CAPS and actual["wall_seconds"]<=1500 and actual["complete_inputs_after_equal"]is True and actual["cleanup_actions"]==[],"complete original worker policy and end state")
 for k in("Torch_executed","source_VM_executed","runtime_qualified","hard_resource_qualification","Core","full_SOURCE","full_PyTorch","where_AD","Python_scalar_operands","production_registry_changed","source_profile_qualification_inherited"):C.need(actual[k]is False,"finite native-only qualification boundary "+k)
 summaries=[];inputs={};decoded_owners=0;frames_total=0
 def get(path,expected=None):
  raw,row=C.read(path,expected);key=str(path);C.need(key not in inputs or inputs[key]==row,"one complete endpoint carrier identity");inputs[key]=row;return raw
 def stream(raw,magic):
  at=0;out=[]
  while at<len(raw):
   C.need(at+16<=len(raw),"entire original native stream header")
   tag,n=struct.unpack_from("<8sQ",raw,at);at+=16
   C.need(tag==magic and 32<=n<=1048576 and at+n<=len(raw),"bounded whole actual native frame")
   out.append(raw[at:at+n]);at+=n
  C.need(at==len(raw),"whole stream EOF with no remainder");return out
 for i,(row,spec,ref)in enumerate(zip(actual["cases"],plans["cases"],oracle["cases"])):
  case=root/("case-%02d"%i);saved=C.parse(get(case/"REPORT.json"))
  C.need(saved==row and row["index"]==i and row["name"]==spec["name"]==ref["name"]and row["original_fixed_case"]==spec and row["original_Torch_observation"]==ref,"whole original22 actual case bindings")
  C.need(row["status"]=="PASS_FIXED_ACTUAL_NATIVE_WHERE_AND_COMPLETE_OWNER"and row["native_process_started"]is True and row["native_executed"]is True and row["native_exit_code"]==0 and row["original_finish_returned"]is True and row["original_terminal_verified"]is True and row["stdout_EOF"]is True and row["stderr_EOF"]is True and row["all_observed_pipe_bytes_stored"]is True and row["forced_cleanup"]is False,"each actual native process and strict dual EOF")
  C.need(row["whole_input_observations_unchanged"]is True and row["expected_native_status"]==row["native_where_status"]==(0 if i<20 else 2 if i==20 else 7),"each exact independent success or error category")
  trace=C.parse(get(case/"frames.json"));capture=C.parse(get(case/"NATIVE_PIPE_CAPTURE.json"));transport=C.parse(get(case/"raw/transport.json"))
  C.need(transport==row["original_transport_terminal"]and transport["pid"]==row["native_pid"]and transport["executable_sha256"]==C.NATIVE["sha256"]and transport["exit_code"]==0 and transport["frames"]==row["frames"]==len(trace),"whole actual process-image-frame terminal join")
  C.need(capture["pid"]==row["native_pid"]and capture["all_observed_bytes_stored"]and capture["stdout_EOF"]and capture["stderr_EOF"]and capture["errors"]==[],"all actual raw pipe bytes")
  C.need(len(capture["waits"])==1 and capture["waits"][0]["pid"]==row["native_pid"]and capture["waits"][0]["exit_code"]==0,"one real successful actual wait")
  for role in("stdin","stdout","stderr"):
   x=capture["streams"][role];C.need(x["closed"]and x["capture_complete"]and x["observed_bytes"]==x["stored_bytes"],"full captured actual stream")
   b=get(Path(x["path"]),{"bytes":x["stored_bytes"],"sha256":x["sha256"]})
   C.need(Path(x["path"]).is_relative_to(case/"native-io"),"only this case stream")
   if role=="stdin":request_stream=b
   elif role=="stdout":response_stream=b
   else:C.need(b==b"","whole actual stderr empty")
  C.need(request_stream==get(case/"raw/requests.frames.bin")and response_stream==get(case/"raw/responses.frames.bin"),"every actual pipe byte equals original transport")
  requests=stream(request_stream,b"HTOWNR01");responses=stream(response_stream,b"HTOWNS01")
  C.need(len(requests)==len(responses)==len(trace)==(30 if i<20 else 21),"complete actual public-frame population")
  owners={};endpoint_rows=[]
  def owner(endpoint):
   nonlocal decoded_owners
   path=Path(endpoint["archive"]["path"]);C.need(path.is_relative_to(case/"owners"),"same actual Owner archive")
   key=(str(path),endpoint["raw"]["sha256"])
   if key not in owners:
    packed=get(path,endpoint["archive"]);d=zlib.decompressobj(31);raw=d.decompress(packed,endpoint["raw"]["bytes"]+1)
    C.need(d.eof and not d.unused_data and not d.unconsumed_tail and C.pin(raw)==endpoint["raw"],"complete actual Owner gzip checksum size SHA EOF")
    if raw:memory.Memory(raw)
    owners[key]=raw;decoded_owners+=1
   raw=owners[key];C.need(len(raw)==endpoint["length"]and endpoint["live"]==1,"whole live Owner endpoint extent")
   return raw
  for j,(q,a,t)in enumerate(zip(requests,responses,trace)):
   C.need(t["frame"]==j+1 and C.pin(q)==t["request"]and C.pin(a)==t["response"],"every whole wire body matches actual endpoint frame")
   status,records=wire.parse(a);C.need(status==t["status"],"independent original response parser")
   left,right=owner(t["before"]),owner(t["after"])
   if j:continuous_owner(trace[j-1]["after"],endpoint_rows[-1][1],t["before"],left)
   if status:C.need(left==right and {k:t["before"][k]for k in("pointer","length","live")}=={k:t["after"][k]for k in("pointer","length","live")},"entire original error Owner rollback")
   endpoint_rows.append((left,right))
  position=0
  def expected(command,return_opcode=None):
   nonlocal position
   body=wire.packet(command);C.need(requests[position]==body,"exact original public request sequence and every payload byte")
   status,records=wire.parse(responses[position]);position+=1
   if return_opcode is not None:C.need(status==0 and len(records)==1 and records[0]["opcode"]==return_opcode,"actual typed public response")
   return status,records
  status,records=expected([]);C.need(status==0 and not records,"original neutral initialization response")
  handles=[]
  for label in("condition","left","right"):
   x=spec[label];raw=bytes.fromhex(x["storage_hex"]);words=[x["dtype"],len(x["shape"]),x["storage_offset"],x["storage_elements"],*x["shape"],*x["strides"]];geometry=struct.pack("<"+"Q"*len(words),*words)
   status,rs=expected([(147,1,1,wire.Payload(geometry),len(geometry),wire.Payload(raw),len(raw),0)],147);handles.append(rs[0]["value"])
  class Replay(P.Observer):
   def __init__(self):
    self.memory=memory;self.wire=wire;self.bases={};self.after={"bytes":endpoint_rows[position-1][1]}
   def one(self,command):
    status,rs=expected([command],command[0]);self.after={"bytes":endpoint_rows[position-1][1]};return rs[0]
  replay=Replay()
  def inspect(token):
   replay.after={"bytes":endpoint_rows[position-1][1]}
   return N.inspect(replay,token)
  observed_inputs=[inspect(token)for token in handles]
  C.need(observed_inputs==row["input_observations"],"all original tensor/storage/version fields independently replayed")
  comparisons=[N.compare_torch(x,y,"independent-input"+str(k))for k,(x,y)in enumerate(zip(observed_inputs,ref["before"]))]
  C.need(comparisons==row["input_Torch_equal"],"all actual original Torch input fields independently joined")
  initial=lifetime.capture(memory,endpoint_rows[position-1][1]);C.need(initial==row["initial_complete_lifetime"],"whole original initial8 tables/page/descriptor readback")
  status,rs=expected([(200,1,1,*handles,0,0)])
  C.need(status==row["expected_native_status"],"this exact public where200 result")
  if not status:
   C.need(len(rs)==1 and rs[0]["opcode"]==200 and rs[0]["value"]not in handles and rs[0]["value"]!=0,"actual distinct result token")
   result=rs[0]["value"];observed_result=inspect(result)
   C.need(observed_result==row["result_observation"]and N.compare_torch(observed_result,ref["result"],"independent-result")==row["result_Torch_equal"],"all actual native result fields and every logical/storage byte independently joined to original Torch")
   C.need(all(observed_result["descriptor_words"][27]!=x["descriptor_words"][27]and observed_result["descriptor_words"][28]!=x["descriptor_words"][28]for x in observed_inputs),"independent output Storage and Version")
   C.need([inspect(token)for token in handles]==observed_inputs,"all complete input words unchanged while output live")
   expected([(147,1,5,result)],147)
   C.need(row["result_storage_and_version_independent"]and row["whole_inputs_unchanged_while_output_live"]and row["output_publicly_released"],"complete active-result Owner/input claims")
  else:C.need(not rs and row["complete_error_Owner_rollback"]is True,"both full error rollback claims and no partial result records")
  C.need([inspect(token)for token in handles]==observed_inputs,"all complete input words unchanged after output release or error")
  for token in handles:expected([(147,1,5,token)],147)
  status,rs=expected([(53,)],53);C.need(rs[0]["value"]==1,"actual public whole Owner audit")
  C.need(position==len(trace),"entire exact request sequence exhausted")
  final=lifetime.finish(memory,endpoint_rows[-1][1],initial)
  C.need(final==row["final_complete_lifetime"],"complete independent original8-table final lifetime result")
  for token in handles:C.need(token!=0,"actual real input handles")
  C.need(row["complete_Owner_endpoints"]==2*len(trace),"every before and after endpoint")
  summaries.append({"index":i,"native_pid":row["native_pid"],"frames":len(trace),"Owner_endpoints":2*len(trace),"adjacent_Owner_transitions":len(trace)-1,"whole_owner_carriers":len(owners),"native_status":status,"where_status":row["native_where_status"],"all_wire_bytes_and_original_lifetime_equal":True})
  frames_total+=len(trace)
 for x in inputs.values():C.same(x)
 C.need(frames_total==actual["frames"]==642 and actual["complete_Owner_endpoints"]==1284,"all fixed642 frames/1284 original Owner endpoints")
 return {"status":"PASS_INDEPENDENT_ALL22_NATIVE_WIRE_OWNER_CARRIERS_AND_ORIGINAL_LIFETIME","cases":summaries,"frames":642,"Owner_endpoints":1284,"complete_adjacent_Owner_transitions":620,"whole_unique_owner_carriers":decoded_owners,"complete_inputs":inputs,"native_or_source_model_executed_by_auditor":False,"original_full_tensor_reader_replayed_on_actual_snapshots":True,"original_Torch_all_fields_rejoined":True,"universal_Owner_qualification":False,"full_SOURCE_admission":None}
