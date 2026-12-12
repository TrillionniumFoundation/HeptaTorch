"""Eight original allocation, reply-capacity, and transaction roles on own1347; no inferred allocation-site success."""
from pathlib import Path
import hashlib,itertools,json,struct
MAX_PRESSURE=128;WIRE_LIMIT=1048576;OWNER_LIMIT=268435456
LABELS=("create-data-allocation","create-geometry-allocation","create-descriptor-page","copy-data-allocation","copy-geometry-allocation","alias-geometry-allocation","query-read-reply-capacity","multi-command-final-error")
WIDTH={0:4,1:1,2:8,4:8,5:2,6:2}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def counters():
 return dict(cases=0,OS_resource_cases=0,actual_OOM_refusals=0,reply_capacity_refusals=0,transaction_refusals=0,
  pressure_successes=0,pressure_attempts=0,recovery_cases=0,Owner_audits=0,snapshots=0,
  full_physical_bytes_compared=0,full_logical_bytes_compared=0,large_logical_comparisons_without_wire=0,
  releases=0,stale_refusals=0)
def audit(state,native,total,label):
 native.phase=label;state["original"].audit(native);total["Owner_audits"]+=1
def owner_record(owner):
 need(set(owner)=={"pointer","length","bytes","live"}and owner["length"]==len(owner["bytes"])<=OWNER_LIMIT,"complete bounded physical Owner")
 return dict(pointer=owner["pointer"],length=owner["length"],live=owner["live"],sha256=sha(owner["bytes"]))
def create_commands(w,spec):
 raw=bytes.fromhex(spec["physical_hex"]);width=WIDTH[spec["dtype"]]
 need(len(raw)%width==0 and len(spec["shape"])==len(spec["strides"])<=64,"whole fixed constructor data and geometry")
 words=[spec["dtype"],len(spec["shape"]),spec["offset"],len(raw)//width,*spec["shape"],*spec["strides"]]
 geo=struct.pack("<%dQ"%len(words),*words)
 return [(147,1,1,w.Payload(geo),len(geo),w.Payload(raw),len(raw),0)]
def alias_commands(w,source,dtype,shape,strides,offset,storage_elements):
 need(len(shape)==len(strides)<=64,"complete actual alias geometry")
 words=[dtype,len(shape),offset,storage_elements,*shape,*strides];geo=struct.pack("<%dQ"%len(words),*words)
 return [(147,1,6,source,w.Payload(geo),len(geo),0,0)]
def create(w,native,spec):
 return native.run(create_commands(w,spec))[0]["value"]
def observe(state,native,handle,expected,total,label):
 original=state["original"];total["snapshots"]+=1
 if "physical_hex"in expected:
  result=original.observe(state,native,handle,expected,label)
  total["full_physical_bytes_compared"]+=len(bytes.fromhex(expected["physical_hex"]))
  total["full_logical_bytes_compared"]+=len(bytes.fromhex(expected["logical_hex"]))
  return result
 need(set(expected)=={"shape","strides","numel","storage_offset","storage_byte_offset","storage_bytes","version","dtype","requires_grad","is_leaf","is_view","base_is_none","physical_blob","logical_blob","gradient_is_none"},"whole independent fixed large reference fields")
 data=original.query(state,native,handle);q=data["query"];node=data["node"];physical=bytes(data["physical"]);width=WIDTH[q[1]]
 metadata=dict(shape=data["shape"],strides=data["strides"],numel=q[3],storage_offset=q[4],storage_byte_offset=q[4]*width,
  storage_bytes=len(physical),version=q[8],dtype=original.DTYPE[q[1]],requires_grad=int(node[4]),is_leaf=node[5]==0,
  is_view=bool(node[51]),base_is_none=node[83]==0,gradient_is_none=node[48]==0 and node[49]==0)
 original.exact(metadata,{k:v for k,v in expected.items()if k not in("physical_blob","logical_blob")},label+" complete13 metadata")
 def reference_blob(row):
  need(set(row)=={"path","bytes","sha256"}and row["sha256"]in state["reference_blobs"],"actual fixed complete binary observation")
  raw=state["reference_blobs"][row["sha256"]];need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"entire original reference binary")
  return raw
 need(physical==reference_blob(expected["physical_blob"]),label+" every physical Storage byte")
 if original.contiguous(data["shape"],data["strides"]):
  logical=physical[q[4]*width:(q[4]+q[3])*width]
 elif all(x==0 for x in data["strides"]):
  logical=physical[q[4]*width:(q[4]+1)*width]*q[3]
 else:raise AssertionError("fixed resource3 observation outside C/all-zero-stride domain")
 need(len(logical)==q[3]*width and logical==reference_blob(expected["logical_blob"]),label+" every logical reference byte via full actual Owner")
 wire_read=len(logical)+64<=WIRE_LIMIT
 if wire_read:
  before=native.owner();record=native.run([(147,1,3,handle)])[0]
  need(record["value"]==handle and record["payload"]==logical and original.readonly_owner_equal(native.owner(),before),"complete bounded actual logical reply and unchanged Owner")
 else:total["large_logical_comparisons_without_wire"]+=1
 total["full_physical_bytes_compared"]+=len(physical);total["full_logical_bytes_compared"]+=len(logical)
 return dict(snapshot=metadata,physical=dict(bytes=len(physical),sha256=sha(physical)),
  logical=dict(bytes=len(logical),sha256=sha(logical)),logical_wire_read_performed=wire_read,
  public_handle=handle,storage_handle=q[6],version_handle=q[7],geometry_hold=q[12],geometry_bytes=q[13])
def copied_identity(state,original,copy,expected):
 need(copy["public_handle"]!=original["public_handle"]and copy["storage_handle"]!=original["storage_handle"]
  and copy["version_handle"]!=original["version_handle"],"fresh independent actual Tensor/Storage/Version")
 if original["geometry_hold"]:need(copy["geometry_hold"]not in(0,original["geometry_hold"]),"fresh independent actual geometry owner")
 actual=dict(same_tensor=copy["public_handle"]==original["public_handle"],same_storage=copy["storage_handle"]==original["storage_handle"],is_set_to=False)
 state["original"].exact(actual,expected,"whole independently observed copy identity relation")
 return actual
def alias_identity(source,alias):
 need(alias["public_handle"]!=source["public_handle"]and alias["storage_handle"]==source["storage_handle"]
  and alias["version_handle"]==source["version_handle"],"real alias has distinct Tensor with exactly shared data Storage and Version")
 if alias["geometry_hold"]:need(alias["geometry_hold"]!=source["geometry_hold"],"real alias owns distinct geometry")
 return dict(same_tensor=False,same_storage=True,same_version=True,independent_geometry=True)
def successful_records(w,body,reply,commands):
 status,records=w.parse(reply)
 need(status==0 and len(records)==len(commands)and [r["opcode"]for r in records]==[c[0]for c in commands],"every complete actual successful operation record")
 return records
def refusal(state,native,commands,status,total,label,kind):
 w=state["ctx"]["wire"];before=native.owner();counts=state["ctx"]["life"].counts(before,state["ctx"]["Memory"])
 body=w.packet(commands);reply=native.exchange(body);actual,records=w.parse(reply)
 need(actual==status and records==[]and native.owner()==before,"exact public error and entire original Owner transaction rollback: "+label)
 need(state["ctx"]["life"].counts(native.owner(),state["ctx"]["Memory"])==counts,"all original live-kind counters unchanged on refusal")
 total[kind]+=1
 return dict(label=label,status=actual,request_bytes=len(body),request_sha256=sha(body),response_bytes=len(reply),response_sha256=sha(reply),Owner=owner_record(before),counts=counts,whole_Owner_rollback=True)
def release(state,native,handle,total,label):
 native.phase=label;record=native.run([(147,1,5,handle)])[0]
 need(record["opcode"]==147 and record["payload"]==b"","complete release result")
 total["releases"]+=1;native.error([(147,1,2,handle)],1);total["stale_refusals"]+=1
def pressure(state,native,commands,limit,total,role,loop):
 w=state["ctx"]["wire"];body=w.packet(commands);held=[];attempts=[];failed=None
 budget=limit.begin(native)
 try:
  for ordinal in range(MAX_PRESSURE if loop else 1):
   native.phase="resource-%d-pressure-%03d"%(role,ordinal);before=native.owner()
   before_counts=state["ctx"]["life"].counts(before,state["ctx"]["Memory"]);reply=native.exchange(body)
   status,records=w.parse(reply);total["pressure_attempts"]+=1
   row=dict(attempt=ordinal+1,status=status,request_bytes=len(body),request_sha256=sha(body),
    response_bytes=len(reply),response_sha256=sha(reply),before=owner_record(before),after=owner_record(native.owner()))
   if status==0:
    values=successful_records(w,body,reply,commands)
    need(len(values)==1 and values[0]["value"]>0 and values[0]["payload"]==b"","one actual newly created public Tensor")
    held.append(values[0]["value"]);row["handle"]=held[-1];total["pressure_successes"]+=1
   else:
    need(status==3 and records==[]and native.owner()==before,"actual allocation failure and full Owner rollback")
    need(state["ctx"]["life"].counts(native.owner(),state["ctx"]["Memory"])==before_counts,"exact original counters after actual OS refusal")
    row["whole_Owner_rollback"]=True;row["counts"]=before_counts;failed=row;total["actual_OOM_refusals"]+=1
   attempts.append(row)
   if failed is not None:break
  need(failed is not None and len(attempts)<=MAX_PRESSURE and (not loop or len(held)>=1),"original bounded pressure reaches real OOM after required live successful allocation")
 finally:resource_record=limit.end()
 total["OS_resource_cases"]+=1
 return held,dict(attempts=attempts,failed_request_sha256=sha(body),pressure_successes=len(held),resource=resource_record,allocation_failure_site_observed=False),body
def execute(state,native,row,total):
 w=state["ctx"]["wire"];original=state["original"];i=row["index"]
 need(type(i)is int and 0<=i<8 and row["role"]["label"]==LABELS[i],"all eight fixed role identities")
 first=native.frames+1;baseline=state["ctx"]["life"].counts(native.owner(),state["ctx"]["Memory"]);live=[];observations=[];failures=[];pressure_record=None
 native.phase="resource-%d-sentinel-create"%i
 sentinel=create(w,native,row["sentinel"]["spec"]);live.append(sentinel)
 audit(state,native,total,"resource-%d-initial-audit"%i)
 native.phase="resource-%d-sentinel-before"%i
 sentinel_before=observe(state,native,sentinel,row["sentinel"]["before"],total,"existing sentinel before")
 ref=row["reference"];source=None;base=None;page_boundary=None
 def make(spec,label):
  native.phase=label;handle=create(w,native,spec);need(handle>0 and handle not in live,"distinct real public Tensor");live.append(handle);return handle
 def watch(handle,expected,label):
  native.phase=label;answer=observe(state,native,handle,expected,total,label);observations.append(answer);return answer
 if i in(3,4,6):
  source=make(ref["spec"],"resource-%d-source-create"%i);base=watch(source,ref["before"],"resource-%d-source-before"%i)
 if i==5:
  a=row["alias_reference"];source=make(a["spec"],"resource-5-source-create")
  base=watch(source,a["before"]["tensors"]["source"],"resource-5-source-before")
 if i==2:
  preload=make(row["page_preload"]["spec"],"resource-2-page-preload-create")
  watch(preload,row["page_preload"]["before"],"resource-2-page-preload-observe");preloaded=[]
  for ordinal in range(256):
   raw=native.owner()["bytes"];highwater=struct.unpack_from("<Q",raw,8)[0];page1=struct.unpack_from("<Q",raw,4104)[0]
   need(highwater<=256 and page1==0,"original first new descriptor page still absent during bounded setup")
   if highwater==256:break
   preloaded.append(make(ref["spec"],"resource-2-prefill-%03d"%ordinal))
  else:raise AssertionError("bounded setup did not reach actual descriptor page boundary")
  page_boundary=dict(highwater=highwater,page1=page1,preloaded=len(preloaded))
  need(highwater==256 and preloaded,"actual next descriptor crosses original256-row boundary")
 if i<=5:
  if i in(0,1,2):commands=create_commands(w,ref["spec"]);expected=ref["before"]
  elif i in(3,4):commands=[(147,1,4,source)];expected=ref["copies"][0]["output"]
  else:
   a=row["alias_reference"];spec=a["spec"]
   commands=alias_commands(w,source,spec["dtype"],spec["alias_shape"],spec["alias_strides"],spec["alias_offset"],spec["storage_elements"])
   expected=a["before"]["tensors"]["first"]
  native.phase="resource-%d-fixed-window"%i
  held,pressure_record,body=pressure(state,native,commands,state["limits"],total,i,i in(0,1,4,5));live.extend(held)
  native.phase="resource-%d-existing-after-restoration"%i
  need(observe(state,native,sentinel,row["sentinel"]["before"],total,"existing sentinel after refusal")==sentinel_before,"every preexisting sentinel field/value/identity unchanged")
  audit(state,native,total,"resource-%d-post-refusal-audit"%i)
  # Reissue precisely the failed original request in this same child with the original limits restored.
  native.phase="resource-%d-exact-success-recovery"%i
  recovery=successful_records(w,body,native.exchange(body),commands)
  need(len(recovery)==1 and recovery[0]["value"]>0 and recovery[0]["payload"]==b"","same exact operation genuinely succeeds after restoration")
  recovered=recovery[0]["value"];need(recovered not in live,"new recovery object");live.append(recovered)
  pressure_record["recovery_request_sha256"]=sha(body);pressure_record["recovery_handle"]=recovered
  need(pressure_record["recovery_request_sha256"]==pressure_record["failed_request_sha256"],"no smaller replacement recovery")
  if i==2:
   raw=native.owner()["bytes"];page_boundary["after_highwater"]=struct.unpack_from("<Q",raw,8)[0];page_boundary["after_page1"]=struct.unpack_from("<Q",raw,4104)[0]
   need(page_boundary["after_highwater"]==257 and page_boundary["after_page1"]!=0,"same real page-boundary construction succeeds")
   for ordinal,handle in enumerate(preloaded):watch(handle,ref["before"],"resource-2-prefilled-verify-%03d"%ordinal)
  for ordinal,handle in enumerate([*held,recovered]):
   got=watch(handle,expected,"resource-%d-created-verify-%03d"%(i,ordinal))
   if i in(3,4):copied_identity(state,base,got,ref["copies"][0]["relations"])
   if i==5:alias_identity(base,got)
  if source is not None:
   expected_source=row["alias_reference"]["before"]["tensors"]["source"]if i==5 else ref["before"]
   need(watch(source,expected_source,"resource-%d-original-source-after"%i)==base,"source Storage/Version/data/grad preserved")
  if i==3:
   need(expected["storage_bytes"]==67108864 and observations[-2]["physical"]["bytes"]==67108864,"original maximum64MiB successful copy fully observed")
 elif i==6:
  native.phase="resource-6-query-capacity-refusal"
  failures.append(refusal(state,native,[(147,1,2,source)]*1024,3,total,"complete rank64 query response exceeds unchanged1MiB","reply_capacity_refusals"))
  need(watch(source,ref["before"],"resource-6-valid-single-query-recovery")==base,"valid same-source query/read remains exact after reply refusal")
  large=row["large_read_reference"];big=make(large["spec"],"resource-6-large-read-source")
  large_before=watch(big,large["before"],"resource-6-large-read-before")
  native.phase="resource-6-logical-read-capacity-refusal"
  failures.append(refusal(state,native,[(147,1,3,big)],3,total,"entire64MiB logical read exceeds unchanged1MiB","reply_capacity_refusals"))
  need(watch(big,large["before"],"resource-6-large-read-physical-after")==large_before,"complete large source preserved without widening wire reply")
  native.phase="resource-6-valid-bounded-existing-read-recovery"
  need(observe(state,native,sentinel,row["sentinel"]["before"],total,"original bounded valid read recovery")==sentinel_before,"bounded existing operation succeeds")
 else:
  source_commands=create_commands(w,ref["spec"])
  output=ref["copies"][0]["output"];width=WIDTH[ref["spec"]["dtype"]]
  prefix=[*source_commands,(147,1,4,w.reference(1)),*alias_commands(w,w.reference(2),ref["spec"]["dtype"],
   output["shape"],output["strides"],output["storage_offset"],output["storage_bytes"]//width)]
  invalid=(147,1,2,w.reference(3),0,0,0,1)
  native.phase="resource-7-complete-prefix-final-error"
  failures.append(refusal(state,native,[*prefix,invalid],7,total,"original complete create-copy-alias prefix then malformed reserved field","transaction_refusals"))
  native.phase="resource-7-exact-valid-prefix-recovery"
  results=native.run(prefix);need(len(results)==3 and all(r["payload"]==b""for r in results),"all actual request-local result references resolve")
  handles=[r["value"]for r in results];need(len(set(handles))==3 and all(x>0 and x not in live for x in handles),"real distinct three-object recovery");live.extend(handles)
  src=watch(handles[0],ref["before"],"resource-7-recovered-source")
  dst=watch(handles[1],output,"resource-7-recovered-copy")
  ali=watch(handles[2],output,"resource-7-recovered-alias")
  copied_identity(state,src,dst,ref["copies"][0]["relations"]);alias_identity(dst,ali)
  audit(state,native,total,"resource-7-recovered-whole-audit")
 native.phase="resource-%d-final-sentinel"%i
 need(observe(state,native,sentinel,row["sentinel"]["before"],total,"existing sentinel final")==sentinel_before,"entire original sentinel identity/value/Version/grad unchanged")
 for ordinal,handle in enumerate(reversed(live)):release(state,native,handle,total,"resource-%d-release-%04d"%(i,ordinal))
 audit(state,native,total,"resource-%d-final-audit"%i)
 terminal=state["ctx"]["life"].counts(native.owner(),state["ctx"]["Memory"]);state["ctx"]["life"].assert_results(baseline,terminal,0)
 total["cases"]+=1;total["recovery_cases"]+=1
 return result_row(row,first,native.frames,baseline,terminal,sentinel_before,pressure_record,page_boundary,failures,observations,len(live))
def result_row(row,first,last,baseline,terminal,sentinel,pressure,page,failures,observations,released):
 i=row["index"]
 result=dict(index=i,label=LABELS[i],original_role=row["role"],first_frame=first,last_frame=last,
  baseline_counts=baseline,terminal_counts=terminal,sentinel=sentinel,pressure=pressure,
  descriptor_page_boundary=page,refusals=failures,observations=observations,
  released_handles=released,original_same_process_recovery=True,actual_allocation_failure_site_claimed=False,
  maximum_successful_copy_bytes=67108864 if i==3 else 0,
  reply_capacity_is_OS_OOM=False,whole_original_counters_restored_except_declared_descriptor_pages=True)
 validate_result(result);return result
def validate_result(r):
 need(set(r)=={"index","label","original_role","first_frame","last_frame","baseline_counts","terminal_counts","sentinel","pressure","descriptor_page_boundary","refusals","observations","released_handles","original_same_process_recovery","actual_allocation_failure_site_claimed","maximum_successful_copy_bytes","reply_capacity_is_OS_OOM","whole_original_counters_restored_except_declared_descriptor_pages"},"every whole eight-role result field")
 i=r["index"];need(type(i)is int and 0<=i<8 and r["label"]==r["original_role"]["label"]==LABELS[i],"fixed role and original plan retained")
 need(r["original_same_process_recovery"] is r["whole_original_counters_restored_except_declared_descriptor_pages"] is True
  and r["actual_allocation_failure_site_claimed"] is r["reply_capacity_is_OS_OOM"] is False,"exact recovery and claimed scope")
 need(r["first_frame"]<=r["last_frame"]and r["released_handles"]>=1,"actual frames/releases")
 if i<6:
  p=r["pressure"];need(type(p)is dict and 1<=len(p["attempts"])<=128 and p["attempts"][-1]["status"]==3
   and p["attempts"][-1]["whole_Owner_rollback"] is True
   and p["failed_request_sha256"]==p["recovery_request_sha256"]
   and p["allocation_failure_site_observed"] is False and r["refusals"]==[],"all actual fixed-window refusal/recovery records")
  need(p["pressure_successes"]==len(p["attempts"])-1 and (i not in(0,1,4,5)or p["pressure_successes"]>=1),"real held successful allocations")
 else:
  need(r["pressure"]is None and len(r["refusals"])==(2 if i==6 else 1)
   and all(x["whole_Owner_rollback"]is True and x["status"]==(3 if i==6 else 7)for x in r["refusals"]),"all exact non-OS actual refusal records")
 need((r["descriptor_page_boundary"]is not None)==(i==2)and r["maximum_successful_copy_bytes"]==(67108864 if i==3 else 0),"real page-boundary and maximum recovery roles preserved")
def final_check(rows,total,w):
 need(len(rows)==8 and [r["index"]for r in rows]==list(range(8))and [r["role"]["label"]for r in rows]==list(LABELS),"all eight original roles")
 need(total["cases"]==total["recovery_cases"]==8 and total["OS_resource_cases"]==total["actual_OOM_refusals"]==6
  and total["reply_capacity_refusals"]==2 and total["transaction_refusals"]==1
  and 6<=total["pressure_attempts"]<=514 and total["pressure_successes"]>=4
  and total["pressure_attempts"]==total["pressure_successes"]+6
  and total["stale_refusals"]==total["releases"]and total["large_logical_comparisons_without_wire"]>=4
  and total["full_physical_bytes_compared"]>=67108864 and total["full_logical_bytes_compared"]>=67108864,
  "complete real resource/transaction/counter/full-byte coverage without quota widening")
