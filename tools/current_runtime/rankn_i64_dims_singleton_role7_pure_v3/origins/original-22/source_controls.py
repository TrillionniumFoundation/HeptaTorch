"""Source-only interface and corruption checks; no simulated native resource success."""
from pathlib import Path
import copy,json,struct
def rejected(call,label,out):
 try:call()
 except(AssertionError,KeyError,ValueError,TypeError,struct.error):out.append(label)
 else:raise AssertionError("accepted concrete corruption "+label)
def capacity_controls(s,cap):
 # This declared synthetic prefix tests only the unchanged accounting formula.
 # It is not represented as a valid native Tensor graph or an allocation observation.
 size=139264+4*552+144+16;raw=bytearray(size)
 for at,value in((64,3616483195992888392),(139264,3616476577615795272),(139280,4),(139288,16)):struct.pack_into("<Q",raw,at,value)
 owner=dict(pointer=4096,length=size,live=1,bytes=bytes(raw));pid=123
 status=b"Name:\tfixture\nPid:\t123\nVmSize:\t1024 kB\n"
 before=b"Limit                     Soft Limit           Hard Limit           Units\nMax address space         unlimited            unlimited            bytes\n"
 auxv=struct.pack("<4Q",6,4096,0,0)
 budget=cap.derive(owner,status,auxv,pid,before)
 independent=1048576+((size+16+4095)//4096)*4096+((5056+16+4095)//4096)*4096+65536
 s.need(budget["native_limit_bytes"]==independent and budget["fixed_original_margin_bytes"]==65536,"independent integer fixed original budget")
 restricted=("Limit                     Soft Limit           Hard Limit           Units\nMax address space         %d            unlimited            bytes\n"%independent).encode()
 evidence=dict(before_limits=before,restricted_limits=restricted,after_limits=before,before_status=status,before_auxv=auxv)
 s.need(cap.verify_record(owner,pid,budget,evidence)==budget,"whole original formula and restored limit bytes")
 bad=[]
 for key in sorted(budget):
  x=copy.deepcopy(budget)
  value=x[key];x[key]=not value if type(value)is bool else value+1 if type(value)is int else {}if type(value)is dict else str(value)+"changed"
  rejected(lambda:cap.verify_record(owner,pid,x,evidence),"budget-"+key,bad)
 mutations=dict(before_limits=before.replace(b"unlimited",b"1",1),restricted_limits=restricted.replace(str(independent).encode(),str(independent+4096).encode()),
  after_limits=before+b"changed",before_status=status.replace(b"Pid:\t123",b"Pid:\t124"),before_auxv=struct.pack("<4Q",6,8192,0,0))
 for key,value in mutations.items():
  x=dict(evidence);x[key]=value
  rejected(lambda:cap.verify_record(owner,pid,budget,x),"evidence-"+key,bad)
 for key,value in(("length",size-1),("pointer",0),("live",0)):
  x=dict(owner);x[key]=value;rejected(lambda:cap.verify_record(x,pid,budget,evidence),"Owner-"+key,bad)
 rejected(lambda:cap.verify_record(owner,pid+1,budget,evidence),"different-PID",bad)
 return dict(source_only=True,synthetic_formula_bytes=size,independent_limit=independent,refusals=bad,OS_pressure_applied=False)

def source_rows(s,gate,rows,state):
 w=state["ctx"]["wire"];need=s.need
 need(len(rows)==12 and [r["index"]for r in rows]==list(range(12)),"complete fixed role sequence")
 packets=[];snapshots=[];fake=4311744513
 def packet(commands,label):
  raw=w.packet(commands);need(raw[:8]==b"HTORCH03"and len(raw)<=1048576 and struct.unpack_from("<3Q",raw,8)==(len(commands),len(raw),0),"whole original wire header")
  words=[struct.unpack_from("<8Q",raw,32+64*n)for n in range(len(commands))]
  for v in words:
   if v[0]==152:
    need(v[1]==1 and v[2]in(1,3,4)and v[5]<=64 and v[6]in(0,1)and v[7]in(0,1),"whole actual reduction wire")
    if v[5]:need(v[4]%8==0 and v[4]>=32+64*len(commands)and v[4]+v[5]*8<=len(raw),"complete actual signed axis payload")
    else:need(v[4]==0,"empty dims has no payload offset")
   else:
    need(v[0]==147 and v[1]==1 and v[2]in(1,2),"only declared real setup/query")
    if v[2]==1:
     off,length=v[3:5];need(off%8==0 and off>=32+64*len(commands)and off+length<=len(raw),"whole actual geometry buffer")
     geo=struct.unpack_from("<%dQ"%(length//8),raw,off);need(geo[0]in(0,2)and length==32+16*geo[1]and geo[1]<=64,"complete fixed I64/setup F32 geometry")
  packets.append(dict(label=label,bytes=len(raw),sha256=s.sha(raw),records=len(words),words=[list(v)for v in words]))
  return raw,words
 seen=set()
 for row in rows:
  i=row["index"];need(set(row)=={"index","role","references","sentinel","page_preload"}and row["role"]["name"]==gate.LABELS[i],"entire admitted result/source schema")
  need([r["spec"]["index"]for r in row["references"]]==row["role"]["reference_indices"],"all fixed reference roles")
  for n,ref in enumerate([row["sentinel"],*row["references"]]):
   state["reference_schema"].check(ref,ref["spec"]);seen.add(ref["spec"]["index"])
   packet(gate.create_commands(w,ref["spec"]["geometry"]),"role%d-input%d"%(i,n))
   state["reference_schema"].snapshot(ref["before"]);snapshots.append(dict(role=i,input=n,fields=sorted(ref["before"])))
   for attempt in ref["attempts"]:
    if ref["status"]=="SUCCESS":state["reference_schema"].snapshot(attempt["output"])
  refs=row["references"]
  if i<8:packet(gate.reduction_commands(w,refs[0]["spec"],fake),"role%d-pressure-and-identical-retry"%i)
  elif i<10:
   for n,ref in enumerate(refs):packet(gate.reduction_commands(w,ref["spec"],fake+n),"role%d-refusal-or-valid-followup%d"%(i,n))
  elif i==10:packet([*gate.reduction_commands(w,refs[0]["spec"],fake),*([(147,1,2,fake+1)]*1023)],"fixed-response-capacity")
  else:
   prefix=[]
   for n,ref in enumerate(refs):prefix+=gate.reduction_commands(w,ref["spec"],fake+n)
   packet(prefix,"three-original-valid-reductions")
   raw,words=packet([*prefix,*gate.reduction_commands(w,refs[2]["spec"],fake+2,1)],"reserved-final-failure")
   need(words[-1][-1]==1 and all(x[-1]==0 for x in words[:-1]),"only final record malformed")
  if i==4:
   pre=row["page_preload"];need(pre["status"]=="SUCCESS"and pre["before"]["storage_bytes"]==262144,"independent fixed256KiB setup")
   packet(gate.create_commands(w,pre["spec"]),"fixed-descriptor-boundary-preload")
  else:need(row["page_preload"]is None,"no undeclared preload")
 need(seen==set(range(16)),"all16 original reference schemas and entire branches visited")
 return dict(source_only=True,all_twelve_roles=True,all_sixteen_reference_records=True,packets=packets,snapshots=snapshots,native_executed=False)
def report_controls(s,gate,rows):
 results=[];bad=[]
 for row in rows:
  i=row["index"];pressure=None;failures=[];page=None;window=None
  if i<8:
   held=row["role"]["minimum_held"]
   pressure=dict(attempts=[dict(status=0)]*held+[dict(status=3,whole_Owner_rollback=True)],pressure_successes=held,
    failed_request_sha256="a"*64,recovery_request_sha256="a"*64,allocation_failure_site_observed=False)
  else:
   failures=[dict(status=2 if i<10 else 3 if i==10 else 7,whole_Owner_rollback=True)]*(3 if i==9 else 1)
   if i<10:window={}
  if i==4:page=dict(highwater=256,page1=0,after_highwater=257,after_page1=1)
  r=gate.result_row(row,1,10,{},{},{},pressure,page,failures,[],2,window);results.append(r)
  for key in sorted(r):
   x=copy.deepcopy(r);del x[key];rejected(lambda:gate.validate_result(x),"role%d-missing-%s"%(i,key),bad)
  for key,value in(("index",True),("label","changed"),("actual_allocation_failure_site_claimed",True),
   ("reply_capacity_is_OS_OOM",True),("released_handles",1),("recovery_scope","unproven"),
   ("whole_original_counters_restored_except_descriptor_pages",False),("maximum_successful_result_bytes",0 if i==7 else 134217728)):
   x=copy.deepcopy(r);x[key]=value;rejected(lambda:gate.validate_result(x),"role%d-value-%s"%(i,key),bad)
  if i<8:
   for key,value in(("failed_request_sha256","b"*64),("allocation_failure_site_observed",True),("pressure_successes",-1),("attempts",[])):
    x=copy.deepcopy(r);x["pressure"][key]=value;rejected(lambda:gate.validate_result(x),"role%d-pressure-%s"%(i,key),bad)
  else:
   x=copy.deepcopy(r);x["refusals"][0]["status"]=1;rejected(lambda:gate.validate_result(x),"role%d-error-status"%i,bad)
 s.need(len(results)==12,"every complete same report constructor branch executed")
 return dict(scope="source-only synthetic report records, never native outcomes",all_role_constructors=12,refusals=bad)
def check(s,c,gate,rows,state):
 path=Path(s.__file__).with_name("source-contract.json");s.need(s.contract(s.sha(s.read(path)))==c,"whole actual contract")
 s.verify_derivations(c);bad=[]
 for key,value in c.items():
  if key=="local_inputs":continue
  x=copy.deepcopy(c);x[key]=not value if type(value)is bool else value+1 if type(value)is int else value+"changed"
  raw=(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
  def bind(p,pin=None):
   if Path(p)==path:s.need(pin is None or pin==s.sha(raw),"complete mutated contract");return raw
   return s.read(p,pin)
  rejected(lambda:s.contract(s.sha(raw),bind),"wrong-"+key,bad)
  y=copy.deepcopy(c);del y[key];missing=(json.dumps(y,sort_keys=True,indent=2)+"\n").encode()
  def bind_missing(p,pin=None):
   if Path(p)==path:s.need(pin is None or pin==s.sha(missing),"complete missing-field contract");return missing
   return s.read(p,pin)
  rejected(lambda:s.contract(s.sha(missing),bind_missing),"missing-"+key,bad)
 old=s.CORE.contract(s.CORE_CONTRACT_SHA)
 oldgate=s.load(s.CORE_DIR/"gate.py","rankn152_original_core_gate",old["local_inputs"]["gate.py"])
 oldcontrols=s.load(s.CORE_DIR/"source_controls.py","rankn152_original_core_controls",old["local_inputs"]["source_controls.py"])
 inherited=oldcontrols.check(s.CORE,old,oldgate)
 return dict(status="PASS_RESOURCE12_SOURCE_AND_ALL_REPORT_INTERFACES_ONLY",contract_refusals=bad,
  inherited_original_core_source_controls=inherited,source_cold_binding_scope="actual ancestor1409 original Q3 plus separate exact1411 full source/model/cold admission; original roles0-to6 not rerun",
  complete_fixed_role_construction=source_rows(s,gate,rows,state),complete_report_interfaces=report_controls(s,gate,rows),
  fixed_capacity_controls=capacity_controls(s,state["capacity"]),actual_native_executed=False,actual_OS_resource_pressure=False)
