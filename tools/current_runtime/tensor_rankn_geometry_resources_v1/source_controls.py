"""Source-only corruption controls and every resource role's real fixed-reference/report interface."""
from pathlib import Path
import copy,json,struct
def rejected(call,label,out):
 try:call()
 except(AssertionError,KeyError,ValueError,TypeError,struct.error):out.append(label)
 else:raise AssertionError("accepted concrete corruption "+label)
def source_rows(s,gate,rows,w):
 s.need(len(rows)==8 and [x["index"]for x in rows]==list(range(8))and [x["role"]["label"]for x in rows]==list(gate.LABELS),"whole fixed role list")
 records=[];snapshots=[];fake_handle=4311744513
 def fixed_snapshot(x,label):
  keys={"shape","strides","numel","storage_offset","storage_byte_offset","storage_bytes","version","dtype","requires_grad","is_leaf","is_view","base_is_none","gradient_is_none"}
  s.need(set(x)==keys|({"physical_hex","logical_hex"}if"physical_hex"in x else{"physical_blob","logical_blob"}),"every actual reference snapshot field "+label)
  s.need(len(x["shape"])==len(x["strides"])<=64 and x["dtype"]=="torch.float32"and x["requires_grad"]==0 and x["is_leaf"]is True and x["is_view"]is False and x["base_is_none"]is True and x["gradient_is_none"]is True,"whole fixed noAD reference")
  snapshots.append(dict(label=label,rank=len(x["shape"]),numel=x["numel"],storage_bytes=x["storage_bytes"],binary="physical_blob"in x))
 def packet(commands,label):
  body=w.packet(commands);s.need(body[:8]==b"HTORCH03"and len(body)<=1048576 and struct.unpack_from("<3Q",body,8)==(len(commands),len(body),0),"complete declared fixed wire header")
  values=[struct.unpack_from("<8Q",body,32+64*i)for i in range(len(commands))]
  for v in values:
   s.need(v[0]==147 and v[1]==1 and v[2]in(1,2,3,4,5,6),"exact original versioned147 ABI")
   if v[2]in(1,6):
    start,length=(v[3],v[4])if v[2]==1 else(v[4],v[5])
    s.need(start%8==0 and length>=32 and start+length<=len(body),"whole packed geometry extent")
    geo=struct.unpack_from("<%dQ"%(length//8),body,start)
    s.need(geo[0]==0 and geo[1]<=64 and length==32+16*geo[1],"complete F32 rank/shape/stride geometry")
  records.append(dict(label=label,bytes=len(body),sha256=s.sha(body),commands=len(commands),words=[list(v)for v in values]))
  return body
 for row in rows:
  i=row["index"];ref=row["reference"]
  s.need(set(row)=={"index","role","sentinel","reference","page_preload","alias_reference","large_read_reference"},"whole actual admitted row schema")
  s.need(ref["status"]==row["sentinel"]["status"]=="SUCCESS"and 0<row["sentinel"]["before"]["numel"]<=256,"real original existing sentinel")
  fixed_snapshot(row["sentinel"]["before"],"sentinel-"+str(i));fixed_snapshot(ref["before"],"source-"+str(i))
  packet(gate.create_commands(w,row["sentinel"]["spec"]),"sentinel-create-"+str(i))
  if i<3:packet(gate.create_commands(w,ref["spec"]),"pressure-create-"+str(i))
  elif i in(3,4):
   packet([(147,1,4,fake_handle)],"pressure-copy-"+str(i));fixed_snapshot(ref["copies"][0]["output"],"copy-"+str(i))
  elif i==5:
   a=row["alias_reference"];x=a["spec"]
   fixed_snapshot(a["before"]["tensors"]["source"],"alias-source");fixed_snapshot(a["before"]["tensors"]["first"],"alias-first")
   s.need(x["storage_elements"]*4==len(bytes.fromhex(x["physical_hex"]))and len(x["alias_shape"])==64,"real fixed alias complete geometry/storage")
   packet(gate.create_commands(w,x),"alias-source")
   packet(gate.alias_commands(w,fake_handle,x["dtype"],x["alias_shape"],x["alias_strides"],x["alias_offset"],x["storage_elements"]),"pressure-alias")
  elif i==6:
   s.need(ref["spec"]["rank"]==64 and ref["before"]["numel"]==0,"complete rank64 query capacity role")
   packet([(147,1,2,fake_handle)]*1024,"reply-query-capacity")
   large=row["large_read_reference"];fixed_snapshot(large["before"],"large-read")
   s.need(large["before"]["numel"]*4==67108864,"actual maximum logical read, not a small substitute")
   packet(gate.create_commands(w,large["spec"]),"large-read-source");packet([(147,1,3,fake_handle)],"reply-logical-capacity")
  else:
   output=ref["copies"][0]["output"];fixed_snapshot(output,"transaction-copy-alias")
   prefix=[*gate.create_commands(w,ref["spec"]),(147,1,4,w.reference(1)),*gate.alias_commands(w,w.reference(2),0,output["shape"],output["strides"],output["storage_offset"],output["storage_bytes"]//4)]
   packet(prefix,"whole-valid-prefix");body=packet([*prefix,(147,1,2,w.reference(3),0,0,0,1)],"whole-final-error")
   s.need(struct.unpack_from("<Q",body,32+3*64+56)[0]==1,"single original malformed reserved field")
  if i==2:
   fixed_snapshot(row["page_preload"]["before"],"descriptor-page-preload")
   s.need(row["page_preload"]["before"]["storage_bytes"]==262144,"fixed actual256KiB page-boundary preload")
  if i==3:
   s.need(ref["spec"]["shape"]==[64,262144,1,1,1]and ref["spec"]["strides"]==[0]*5 and ref["before"]["storage_bytes"]==4 and ref["copies"][0]["output"]["storage_bytes"]==67108864,"all original maximum copy data")
 return dict(source_only=True,all_eight_roles_constructed=True,packets=records,snapshots=snapshots,native_executed=False)
def report_controls(s,gate,rows):
 results=[];bad=[]
 for row in rows:
  i=row["index"];pressure=None;failures=[];page=None
  if i<6:
   held=1 if i in(0,1,4,5)else 0
   pressure=dict(attempts=[dict(status=0)]*held+[dict(status=3,whole_Owner_rollback=True)],pressure_successes=held,
    failed_request_sha256="a"*64,recovery_request_sha256="a"*64,allocation_failure_site_observed=False)
  else:failures=[dict(status=3 if i==6 else 7,whole_Owner_rollback=True)]*(2 if i==6 else 1)
  if i==2:page=dict(highwater=256,page1=0,after_highwater=257,after_page1=1)
  r=gate.result_row(row,1,10,{}, {},{},pressure,page,failures,[],1)
  results.append(r)
  for key in sorted(r):
   mutant=copy.deepcopy(r);del mutant[key];rejected(lambda:gate.validate_result(mutant),"role%d-missing-%s"%(i,key),bad)
  for key,value in(("index",True),("label","other"),("original_same_process_recovery",False),
   ("actual_allocation_failure_site_claimed",True),("reply_capacity_is_OS_OOM",True),("released_handles",0),
   ("maximum_successful_copy_bytes",0 if i==3 else 67108864)):
   mutant=copy.deepcopy(r);mutant[key]=value;rejected(lambda:gate.validate_result(mutant),"role%d-corrupt-%s"%(i,key),bad)
  if i<6:
   for key,value in(("failed_request_sha256","b"*64),("allocation_failure_site_observed",True),("pressure_successes",-1),("attempts",[])):
    mutant=copy.deepcopy(r);mutant["pressure"][key]=value;rejected(lambda:gate.validate_result(mutant),"role%d-pressure-%s"%(i,key),bad)
  else:
   mutant=copy.deepcopy(r);mutant["refusals"][0]["status"]=7 if i==6 else 3;rejected(lambda:gate.validate_result(mutant),"role%d-wrong-exact-status"%i,bad)
 s.need(len(results)==8,"every branch of the same actual report constructor exercised")
 return dict(scope="source-only synthetic report corruption controls, never an OS or native result",all_role_constructors=len(results),refusals=bad)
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
def check(s,c,gate,rows,state):
 path=Path(s.__file__).with_name("source-contract.json");s.need(s.contract(s.sha(s.read(path)))==c,"whole actual resource contract")
 s.verify_derivations(c);bad=[]
 pairs=(("source_sha256","0"*64),("native_sha256","0"*64),("build_sha256","0"*64),("functions",1346),("schema","other"),
  ("original_core_contract_sha256","0"*64),("original_core_support_sha256","0"*64),("negative_plan_sha256","0"*64),
  ("independent_resource_review_sha256","0"*64),("resource3_reference_sha256","0"*64),("alias_reference_sha256","0"*64),
  ("cases",7),("max_pressure_requests",129),("fixed_margin_bytes",65537),("Owner_capture_limit_bytes",536870912),
  ("wire_limit_bytes",2097152),("native_timeout_seconds",1801),("pure_timeout_seconds",1801),
  ("native_launch_enabled",False),("qualification_transferred",True),("allocation_failure_site_claimed",True),("two_cold_build_claimed",True))
 for key,value in pairs:
  x=copy.deepcopy(c);x[key]=value;b=(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
  def bind(p,pin=None):
   if Path(p)==path:s.need(pin is None or pin==s.sha(b),"entire mutated contract");return b
   return s.read(p,pin)
  rejected(lambda:s.contract(s.sha(b),bind),key,bad)
 old=s.CORE.contract(s.CORE_CONTRACT_SHA)
 oldgate=s.load(s.CORE_DIR/"gate.py","rankn_resources_original_core_gate",old["local_inputs"]["gate.py"])
 oldcontrols=s.load(s.CORE_DIR/"source_controls.py","rankn_resources_original_core_controls",old["local_inputs"]["source_controls.py"])
 inherited=oldcontrols.check(s.CORE,old,oldgate)
 return dict(status="PASS_RESOURCE8_SOURCE_AND_ALL_REPORT_INTERFACES_ONLY",contract_refusals=bad,
  inherited_original_core_controls=inherited,
  complete_fixed_role_construction=source_rows(s,gate,rows,state["ctx"]["wire"]),
  complete_report_interfaces=report_controls(s,gate,rows),fixed_capacity_controls=capacity_controls(s,state["capacity"]),
  actual_native_executed=False,actual_OS_resource_pressure=False)
