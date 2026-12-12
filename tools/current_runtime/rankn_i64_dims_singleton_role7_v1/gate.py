"""Twelve fixed opcode152 resource roles on exact1409; full original bytes and errors."""
from pathlib import Path
import hashlib,itertools,json,math,struct
MAX_PRESSURE=128;WIRE_LIMIT=1048576;OWNER_LIMIT=536870912
LABELS=("sum-inline-data-pressure","amin-extended-data-pressure","amax-empty-rank64-geometry-pressure","sum-empty-selected-rank64-geometry-pressure","sum-next-descriptor-page-pressure","amin-scalar-result-and-temporary-geometry-pressure","amax-nonempty-rank64-geometry-pressure","sum-maximum-I64-result-failure-and-full-recovery","empty-amin-priority-under-pressure","empty-amax-and-invalid-axes-priority-under-pressure","152-prefix-plus-147-query-reply-capacity","three-reductions-then-invalid152-transaction")
WIDTH={0:4,1:1,2:8,4:8,5:2,6:2}
ACTION={"sum":1,"amin":3,"amax":4}
def counters():
 return dict(cases=0,OS_resource_cases=0,actual_OOM_refusals=0,reply_capacity_refusals=0,transaction_refusals=0,semantic_refusals=0,
  pressure_successes=0,pressure_attempts=0,recovery_cases=0,Owner_audits=0,snapshots=0,
  full_physical_bytes_compared=0,full_logical_bytes_compared=0,large_logical_comparisons_without_wire=0,
  releases=0,stale_refusals=0,independent_results=0,semantic_windows=0)
def need(v,m):
 if not v:raise AssertionError(m)

def sha(b):return hashlib.sha256(b).hexdigest()

def audit(state,native,total,label):
 native.phase=label;state["original"].audit(native);total["Owner_audits"]+=1

def create_commands(w,spec):
 raw=bytes.fromhex(spec["physical_hex"]);width=WIDTH[spec["dtype"]]
 need(len(raw)%width==0 and len(spec["shape"])==len(spec["strides"])<=64,"whole fixed constructor data and geometry")
 words=[spec["dtype"],len(spec["shape"]),spec["offset"],len(raw)//width,*spec["shape"],*spec["strides"]]
 geo=struct.pack("<%dQ"%len(words),*words)
 return [(147,1,1,w.Payload(geo),len(geo),w.Payload(raw),len(raw),0)]

def create(w,native,spec):
 return native.run(create_commands(w,spec))[0]["value"]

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

def owner_record(owner):
 need(set(owner)=={"pointer","length","bytes","live"}and owner["length"]==len(owner["bytes"])<=OWNER_LIMIT,"complete bounded physical Owner; never truncated")
 return dict(pointer=owner["pointer"],length=owner["length"],live=owner["live"],sha256=sha(owner["bytes"]))
def reduction_commands(w,spec,handle,reserved=0):
 axes=spec["dim"]["axes"];raw=struct.pack("<%dq"%len(axes),*axes)
 return [(152,1,ACTION[spec["operation"]],handle,w.Payload(raw)if raw else 0,len(axes),int(spec["keepdim"]),reserved)]
def channels_last(shape,strides):
 if len(shape)!=4:return False
 size=1
 for axis in(1,3,2,0):
  if shape[axis]!=1:
   if strides[axis]!=size:return False
   size*=shape[axis]
 return True
def observe(state,native,handle,expected,total,label):
 state["reference_schema"].snapshot(expected);original=state["original"]
 data=original.query(state,native,handle);q=data["query"];node=data["node"];physical=bytes(data["physical"]);width=WIDTH[q[1]]
 need(q[1]==2 and width==8 and node[3]==node[4]==node[5]==node[51]==node[83]==0,"actual I64 noAD result/input has no hidden history or view")
 metadata=dict(shape=data["shape"],strides=data["strides"],numel=q[3],storage_offset=q[4],storage_byte_offset=q[4]*width,
  storage_bytes=len(physical),version=q[8],dtype=original.DTYPE[q[1]],element_width=width,
  requires_grad=int(node[4]),is_leaf=node[5]==0,is_view=bool(node[51]),base_is_none=node[83]==0,
  gradient_is_none=node[48]==0 and node[49]==0,grad_fn=None,
  contiguous=original.contiguous(data["shape"],data["strides"]),channels_last=channels_last(data["shape"],data["strides"]))
 original.exact(metadata,{k:v for k,v in expected.items()if k not in("physical_blob","logical_blob")},label+" all17 non-byte fields")
 def reference_blob(row):
  need(set(row)=={"path","bytes","sha256"}and row["sha256"]in state["reference_blobs"],"fixed actual full binary observation")
  raw=state["reference_blobs"][row["sha256"]];need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete original actual reference bytes")
  return raw
 need(physical==reference_blob(expected["physical_blob"]),label+" every physical Storage byte")
 if metadata["contiguous"]:logical=physical[q[4]*width:(q[4]+q[3])*width]
 elif all(x==0 for x in data["strides"]):logical=physical[q[4]*width:(q[4]+1)*width]*q[3]
 else:
  pieces=[]
  for ix in itertools.product(*(range(x)for x in data["shape"])):
   at=(q[4]+sum(a*b for a,b in zip(ix,data["strides"])))*width
   need(0<=at<=len(physical)-width,"independent logical address within actual Storage")
   pieces.append(physical[at:at+width])
  logical=b"".join(pieces)
 need(len(logical)==q[3]*width and logical==reference_blob(expected["logical_blob"]),label+" every logical I64 byte")
 wire_read=len(logical)+64<=WIRE_LIMIT
 if wire_read:
  before=native.owner();record=native.run([(147,1,3,handle)])[0]
  need(record["value"]==handle and record["payload"]==logical and original.readonly_owner_equal(native.owner(),before),"complete bounded reply and unchanged full Owner")
 else:total["large_logical_comparisons_without_wire"]+=1
 total["snapshots"]+=1;total["full_physical_bytes_compared"]+=len(physical);total["full_logical_bytes_compared"]+=len(logical)
 return dict(snapshot=metadata,physical=dict(bytes=len(physical),sha256=sha(physical)),logical=dict(bytes=len(logical),sha256=sha(logical)),
  logical_wire_read_performed=wire_read,public_handle=handle,storage_handle=q[6],version_handle=q[7],geometry_hold=q[12],geometry_bytes=q[13])
def independent_result(state,before,after,ref,total):
 need(after["public_handle"]!=before["public_handle"]and after["storage_handle"]!=before["storage_handle"]
  and after["version_handle"]!=before["version_handle"],"actual distinct Tensor/Storage/Version reduction result")
 if after["geometry_hold"]:need(after["geometry_hold"]!=before["geometry_hold"],"independent full output geometry")
 relations=dict(same_tensor=after["public_handle"]==before["public_handle"],same_storage=after["storage_handle"]==before["storage_handle"],
  is_set_to=after["storage_handle"]==before["storage_handle"]and all(after["snapshot"][k]==before["snapshot"][k]for k in("shape","strides","storage_offset")))
 state["original"].exact(relations,ref["attempts"][0]["relations"],"all actual fixed result identities")
 total["independent_results"]+=1;return relations

def execute(state,native,row,total):
 w=state["ctx"]["wire"];i=row["index"];role=row["role"];refs=row["references"]
 need(type(i)is int and 0<=i<12 and role["name"]==LABELS[i]and [x["spec"]["index"]for x in refs]==role["reference_indices"],"complete role and reference identity")
 first=native.frames+1;baseline=state["ctx"]["life"].counts(native.owner(),state["ctx"]["Memory"])
 live=[];observations=[];failures=[];pressure_record=None;page=None;window=None;inputs=[];preload=None
 def make(ref,label):
  native.phase=label;x=create(w,native,ref["spec"]["geometry"]);need(x>0 and x not in live,"new actual input Tensor");live.append(x)
  before=observe(state,native,x,ref["before"],total,label+" before");inputs.append((x,ref,before));return x,before
 def watch(x,expected,label):
  native.phase=label;a=observe(state,native,x,expected,total,label);observations.append(a);return a
 sentinel,sentinel_before=make(row["sentinel"],"role%d-sentinel"%i)
 audit(state,native,total,"role%d-initial-audit"%i)
 sources=[make(ref,"role%d-input%d"%(i,n))for n,ref in enumerate(refs)]
 source,source_before=sources[0]
 if i==4:
  # Independently observed old256KiB setup Storage; no old native qualification is imported.
  pre=row["page_preload"];native.phase="role4-fixed-page-preload"
  ph=create(w,native,pre["spec"]);live.append(ph)
  pv=state["setup_gate"].observe(state,native,ph,pre["before"],total,"actual fixed256KiB page setup");preload=(ph,pre,pv)
  prefilled=[]
  for ordinal in range(256):
   raw=native.owner()["bytes"];highwater=struct.unpack_from("<Q",raw,8)[0];page1=struct.unpack_from("<Q",raw,4104)[0]
   need(highwater<=256 and page1==0,"page1 absent until actual next descriptor boundary")
   if highwater==256:break
   x=create(w,native,refs[0]["spec"]["geometry"]);need(x not in live,"distinct page setup Tensor");live.append(x);prefilled.append(x)
  else:raise AssertionError("fixed bounded setup never reached next descriptor256")
  need(highwater==256 and prefilled,"actual descriptor boundary");page=dict(highwater=highwater,page1=page1,preloaded=len(prefilled))
 if i<8:
  commands=reduction_commands(w,refs[0]["spec"],source);native.phase="role%d-fixed-OS-window"%i
  held,pressure_record,body=pressure(state,native,commands,state["limits"],total,i,role["minimum_held"]==1);live.extend(held)
  need(observe(state,native,source,refs[0]["before"],total,"source after failed request")==source_before,"all original source data/Version/geometry preserved")
  audit(state,native,total,"role%d-post-OS-refusal"%i)
  native.phase="role%d-identical-request-recovery"%i
  records=successful_records(w,body,native.exchange(body),commands)
  need(len(records)==1 and records[0]["opcode"]==152 and records[0]["value"]>0 and records[0]["payload"]==b"","same exact reduction succeeds after restored limits")
  recovered=records[0]["value"];need(recovered not in live,"new recovery result");live.append(recovered)
  pressure_record["recovery_request_sha256"]=sha(body);pressure_record["recovery_handle"]=recovered
  need(pressure_record["recovery_request_sha256"]==pressure_record["failed_request_sha256"],"same request bytes; no smaller recovery")
  if i==4:
   raw=native.owner()["bytes"];page.update(after_highwater=struct.unpack_from("<Q",raw,8)[0],after_page1=struct.unpack_from("<Q",raw,4104)[0])
   need(page["after_highwater"]==257 and page["after_page1"]!=0,"identical result crosses actual new descriptor page")
   for n,x in enumerate(prefilled):watch(x,refs[0]["before"],"role4-prefill-after%d"%n)
  expected=refs[0]["attempts"][0]["output"]
  for n,x in enumerate([*held,recovered]):
   got=watch(x,expected,"role%d-result%d"%(i,n));independent_result(state,source_before,got,refs[0],total)
  if i==7:need(expected["storage_bytes"]==134217728 and observations[-1]["physical"]["bytes"]==134217728,"all128MiB recovery bytes retained")
 elif i in(8,9):
  native.phase="role%d-semantic-fixed-window"%i;budget=state["limits"].begin(native)
  try:
   for n,ref in enumerate(refs):
    if ref["status"]=="REJECTED":
     failures.append(refusal(state,native,reduction_commands(w,ref["spec"],sources[n][0]),2,total,
      "fixed Torch refusal priority: "+ref["spec"]["family"],"semantic_refusals"))
  finally:window=state["limits"].end()
  need(window["budget"]==budget,"one exact semantic-pressure budget");total["semantic_windows"]+=1
  for n,ref in enumerate(refs):
   if ref["status"]=="SUCCESS":
    native.phase="role%d-valid-distinct-followup"%i
    rr=native.run(reduction_commands(w,ref["spec"],sources[n][0]))[0];need(rr["opcode"]==152 and rr["payload"]==b"","valid distinct reduction followup")
    x=rr["value"];need(x not in live,"fresh semantic followup result");live.append(x)
    got=watch(x,ref["attempts"][0]["output"],"role%d-followup-output"%i);independent_result(state,sources[n][1],got,ref,total)
 elif i==10:
  commands=[*reduction_commands(w,refs[0]["spec"],source),*([(147,1,2,sources[1][0])]*1023)]
  need(len(commands)==1024,"one actual152 prefix plus1023 actualrank64 queries")
  failures.append(refusal(state,native,commands,3,total,"fixed1MiB reply capacity after152 prefix","reply_capacity_refusals"))
  native.phase="role10-valid-prefix-recovery"
  x=native.run(reduction_commands(w,refs[0]["spec"],source))[0]["value"];need(x not in live,"fresh prefix result");live.append(x)
  got=watch(x,refs[0]["attempts"][0]["output"],"role10-prefix-result");independent_result(state,source_before,got,refs[0],total)
  watch(sources[1][0],refs[1]["before"],"role10-single-rank64-query-recovery")
 else:
  prefix=[]
  for n,ref in enumerate(refs):prefix+=reduction_commands(w,ref["spec"],sources[n][0])
  commands=[*prefix,*reduction_commands(w,refs[2]["spec"],sources[2][0],1)]
  failures.append(refusal(state,native,commands,7,total,"three valid reductions then final reserved1","transaction_refusals"))
  native.phase="role11-exact-valid-prefix-recovery";results=native.run(prefix)
  need(len(results)==3 and len({r["value"]for r in results})==3 and all(r["opcode"]==152 and r["payload"]==b""for r in results),"all three original valid operations recover independently")
  for n,r in enumerate(results):
   x=r["value"];need(x not in live,"distinct prefix output");live.append(x)
   got=watch(x,refs[n]["attempts"][0]["output"],"role11-output%d"%n);independent_result(state,sources[n][1],got,refs[n],total)
 for n,(x,ref,before)in enumerate(inputs):
  need(watch(x,ref["before"],"role%d-input%d-final"%(i,n))==before,"full unchanged input metadata/Storage/Version/geometry and values")
 if preload is not None:
  ph,pre,pv=preload;need(state["setup_gate"].observe(state,native,ph,pre["before"],total,"preload final")==pv,"all fixed page-preload bytes unchanged")
 audit(state,native,total,"role%d-all-results-audit"%i)
 for n,x in enumerate(reversed(live)):release(state,native,x,total,"role%d-release%04d"%(i,n))
 audit(state,native,total,"role%d-final-audit"%i);terminal=state["ctx"]["life"].counts(native.owner(),state["ctx"]["Memory"])
 state["ctx"]["life"].assert_results(baseline,terminal,0);total["cases"]+=1;total["recovery_cases"]+=1
 return result_row(row,first,native.frames,baseline,terminal,sentinel_before,pressure_record,page,failures,observations,len(live),window)

def result_row(row,first,last,baseline,terminal,sentinel,pressure,page,failures,observations,released,window):
 i=row["index"];r=dict(index=i,label=LABELS[i],role=row["role"],first_frame=first,last_frame=last,
  baseline_counts=baseline,terminal_counts=terminal,sentinel=sentinel,pressure=pressure,descriptor_page_boundary=page,
  refusals=failures,observations=observations,released_handles=released,semantic_window=window,
  recovery_scope="same-exact-request"if i<8 else"distinct-valid-followup"if i in(8,9)else"exact-valid-prefix",
  actual_allocation_failure_site_claimed=False,maximum_successful_result_bytes=134217728 if i==7 else 0,
  reply_capacity_is_OS_OOM=False,whole_original_counters_restored_except_descriptor_pages=True)
 validate_result(r);return r
def validate_result(r):
 fields={"index","label","role","first_frame","last_frame","baseline_counts","terminal_counts","sentinel","pressure","descriptor_page_boundary","refusals","observations","released_handles","semantic_window","recovery_scope","actual_allocation_failure_site_claimed","maximum_successful_result_bytes","reply_capacity_is_OS_OOM","whole_original_counters_restored_except_descriptor_pages"}
 need(type(r)is dict and set(r)==fields,"every complete role result field")
 i=r["index"];need(type(i)is int and 0<=i<12 and r["label"]==r["role"]["name"]==LABELS[i]and r["role"]["index"]==i,"whole fixed role identity")
 need(r["first_frame"]<=r["last_frame"]and r["released_handles"]>=2 and r["actual_allocation_failure_site_claimed"]is r["reply_capacity_is_OS_OOM"]is False and r["whole_original_counters_restored_except_descriptor_pages"]is True,"exact scope, actual frames/releases, original cleanup")
 need(r["maximum_successful_result_bytes"]==(134217728 if i==7 else 0)and (r["descriptor_page_boundary"]is not None)==(i==4),"true page/max roles")
 if i<8:
  p=r["pressure"];need(type(p)is dict and 1<=len(p["attempts"])<=128 and p["attempts"][-1]["status"]==3 and p["attempts"][-1]["whole_Owner_rollback"]is True
   and p["failed_request_sha256"]==p["recovery_request_sha256"]and p["allocation_failure_site_observed"]is False
   and p["pressure_successes"]==len(p["attempts"])-1 and p["pressure_successes"]>=r["role"]["minimum_held"]
   and r["refusals"]==[]and r["semantic_window"]is None and r["recovery_scope"]=="same-exact-request","all actual bounded OS failure and identical recovery predicates")
 else:
  need(r["pressure"]is None and len(r["refusals"])==(3 if i==9 else 1)and all(x["whole_Owner_rollback"]is True and x["status"]==(2 if i<10 else 3 if i==10 else 7)for x in r["refusals"]),"complete semantic/reply/transaction refusal fields")
  need((r["semantic_window"]is not None)==(i<10)and r["recovery_scope"]==("distinct-valid-followup"if i<10 else"exact-valid-prefix"),"exact non-OS recovery scope")
def final_check(rows,total,w):
 need(len(rows)==12 and [r["index"]for r in rows]==list(range(12))and [r["role"]["name"]for r in rows]==list(LABELS),"all twelve fixed roles")
 need(total["cases"]==total["recovery_cases"]==12 and total["OS_resource_cases"]==total["actual_OOM_refusals"]==8
  and total["semantic_refusals"]==4 and total["semantic_windows"]==2 and total["reply_capacity_refusals"]==total["transaction_refusals"]==1
  and 8<=total["pressure_attempts"]<=770 and total["pressure_successes"]>=6 and total["pressure_attempts"]==total["pressure_successes"]+8
  and total["stale_refusals"]==total["releases"]and total["independent_results"]==total["pressure_successes"]+14
  and total["large_logical_comparisons_without_wire"]>=3 and total["full_physical_bytes_compared"]>=134217728
  and total["full_logical_bytes_compared"]>=134217728,"all exact roles, independent results, every byte and rollback without quota widening")
