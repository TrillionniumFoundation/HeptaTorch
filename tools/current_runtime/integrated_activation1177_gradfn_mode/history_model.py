#!/usr/bin/env python3
"""Actual getter/history HIA on copies of captured Owners, with explicit boundaries.
This model does not execute a native image, the graph collector, response encoder
or allocator growth. Complete original raw Owners remain unchanged on disk.
"""
import ast,collections,hashlib,json,lzma,re,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
INTERPRETER="6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9"
TAG=1<<63
BASE=139264
MASK=TAG-1
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError("History HIA model: "+msg)
class Memory:
 def __init__(self,raw):
  self.raw=bytearray(raw);self.writes=[];self.packet={};self.fail_page=False
  need(self.raw[64:72]==b"HTSINT02" and self.raw[BASE:BASE+8]==b"HTOSIN02","actual complete Owner headers")
  self.slots=self.q(BASE+16);self.start=BASE+144+552*self.slots
  need(self.start+self.q(BASE+24)==len(raw),"complete physical Owner extent")
 def q(self,at):
  need(0<=at<=len(self.raw)-8,"physical aligned word bounds");return struct.unpack_from("<Q",self.raw,at)[0]
 def physical(self,at):return self.start+(at&MASK) if at&TAG else at
 def __getitem__(self,at):return self.q(self.physical(at))
 def __setitem__(self,at,value):
  physical=self.physical(at);need(0<=physical<=len(self.raw)-8,"physical write bounds")
  self.writes.append([physical,int(value)]);struct.pack_into("<Q",self.raw,physical,int(value))
 def row(self,kind,token):
  slot=token&0xffffff
  if token>>24&255!=kind or not 0<slot<=self.slots:return 0
  at=BASE+128+((kind-1)*self.slots+slot-1)*64
  return at if self.q(at)==token>>32 and self.q(at+8)==1 else 0
 def dp(self,n):return self[4096+(n>>8)*8]+(n&255)*672
 def node(self,n):return [self[self.dp(n)+8*i] for i in range(84)]
 def version_rows(self):
  at=BASE+128+2*self.slots*64
  return bytes(self.raw[at:at+self.slots*64])
 def storage_payloads(self):
  rows=[]
  pages={self.physical(self[4096+8*i]) for i in range(256) if self[4096+8*i]}
  tensor_slots={self.node(n)[27]&0xffffff for n in range(1,self[8]) if self.node(n)[30]==1 and self.node(n)[38]==1}
  for slot in range(self.slots):
   at=BASE+128+self.slots*64+slot*64
   if self.q(at+8)!=1:continue
   start=self.start+self.q(at+16);length=self.q(at+24)
   if start in pages and length==256*672:
    need(slot+1 not in tensor_slots,"descriptor arena is never user Tensor Storage")
    continue
   rows.append([slot,sha(bytes(self.raw[start:start+length]))])
  return rows
def engine(p,candidate):
 bodies=p.bodies(candidate);original=p.read(HERE/"phase_model.py",INTERPRETER)
 node=next(x for x in ast.parse(original).body if isinstance(x,ast.FunctionDef) and x.name=="run")
 definitions={}
 for name,raw in bodies.items():
  text=raw.decode();entry=re.search(r"entry\((\w+)\)",text)[1];blocks={}
  for m in re.finditer(r"^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end$)",text,re.M|re.S):
   blocks[m[1]]=([v.split(":")[0] for v in m[2].split(",")] if m[2] else [],
    [line.strip() for line in m[3].splitlines() if line.strip()])
  definitions[name]=(entry,blocks)
 env=dict(re=re,json=json,MASK=(1<<64)-1,FUNCTIONS=definitions)
 exec(compile(ast.Module(body=[node],type_ignores=[]),str(HERE/"phase_model.py"),"exec"),env)
 original_run=env["run"];calls=collections.Counter();trace=[];executed=set()
 def dispatch(name,args,m):
  calls[name]+=1
  if name=="getw":return m[args[1]]
  if name=="putw":m[args[1]]=args[2];return args[2]
  if name=="getr":return m.packet[args[1]]
  if name=="so_tensor_live":return m.row(1,args[1])
  if name=="so_version_live":return m.row(3,args[1])
  if name=="so_storage_live":return m.row(2,args[1])
  if name=="so_slot_lookup":return m.row(args[1],args[2])
  if name=="so_uget":return m.q(args[1])
  if name=="descriptor_page":
   if m.fail_page:
    if m[0]==0:m[0]=3
    return 0
   need(m[4096+(args[1]>>8)*8]!=0,"model never substitutes allocator growth")
   return 1
  if name=="memory_fill":
   at=m.physical(args[1]);length=args[2];value=args[3]
   need(0<=at<=len(m.raw) and length<=len(m.raw)-at and value==0,"existing descriptor page zeroing")
   m.raw[at:at+length]=b"\0"*length;trace.append(["memory_fill",at,length]);return 0
  if name=="graph_collect_since":
   trace.append(["graph_collector_boundary",list(args)]);return 1
  if name=="view_previous_inspect_command":
   trace.append(["original_metadata_encoder_boundary",list(args),m[0]]);return 128
  if name not in definitions:raise AssertionError("Undeclared external boundary: "+name)
  executed.add(name)
  if name in ("history_capture","history_snapshot","history_rebind_captured_edges","view_previous_record"):
   trace.append([name,list(args)])
  before=m.node(args[1]) if name=="history_capture" else None
  first_new=m[8] if before is not None else None
  result=original_run(name,args,m)
  if before is not None and result and result>=first_new:
   after=m.node(result)
   fields=[0,1,2,5,6,7,9,10,*range(12,20),20,22,23,27,28,29,*range(32,38),41,43,44,73,74]
   need(all(after[i]==before[i] for i in fields),"actual history_snapshot/transfer keeps every old geometry, edge and Saved role")
   trace.append(["complete_original_history_roles_preserved",args[1],result,{str(i*8):before[i] for i in fields}])
  return result
 env["run"]=dispatch
 def call(m,token,opcode=13,mode=1):
  m.packet={8*i:0 for i in range(8)};m.packet.update({0:opcode,8:token,16:mode})
  return dispatch("inspect_command",[1,2,0,0,96],m)
 def provenance():
  return dict(original_interpreter_sha256=INTERPRETER,
   original_run_AST_sha256=sha(ast.dump(node,include_attributes=False).encode()),
   executed_actual_HIA_functions={n:sha(bodies[n]) for n in sorted(executed)},
   boundary_calls=dict(calls),trace=trace)
 return call,provenance

def check(p,candidate,output=None):
 diag=json.loads(p.read(HERE/"diagnosis.json"));fixtures=diag["fixtures"]
 need(len(fixtures)==15,"all fifteen original native failure fixtures")
 call,provenance=engine(p,candidate);results=[];first=None
 for fixture in fixtures:
  raw=p.read(Path(fixture["case_report"]),fixture["case_report_sha256"])
  original=json.loads(raw);snap=next(x for x in original["snapshots"] if x["label"].endswith("/after"))
  packed=p.read(Path(snap["owner_path"]),snap["compressed_sha256"])
  owner=lzma.decompress(packed);need(sha(owner)==snap["owner_sha256"] and len(owner)==snap["owner_bytes"],"entire original physical Owner")
  m=Memory(owner);versions=m.version_rows();storage=m.storage_payloads();count=m[8]
  old={name:m.node(item["node"]) for name,item in snap["nodes"].items()}
  order=snap["snapshot"]["tensor_getter_order"]
  if fixture["group"]=="view26" and fixture["index"]==0:first=(owner,snap,old)
  for name in order:
   need(name in old,"complete original getter order")
   before_metadata=bytes(m.raw);call(m,old[name][24],mode=0)
   need(bytes(m.raw)==before_metadata,"metadata-only mode preserves every complete Owner byte")
   call(m,old[name][24],mode=1)
   need(m[0]==0,"actual history path succeeds: "+fixture["name"]+"/"+name)
  current={name:m.node(item["node"]) for name,item in snap["nodes"].items()}
  if fixture["group"]=="view26":
   result=current["result"];need(result[5]==44,"actual AsStrided history after shared Version change")
   need(result[6]==result[80],"new edge points to actual ultimate base")
   need(result[82]==m.q(m.row(3,result[28])+16),"history epoch matches unchanged actual Version")
   if fixture["index"] in (23,24):
    observations=[x["expected"] for x in original["all_mismatches"] if x["path"].startswith(snap["label"]+"/result/") and x["path"].endswith("/edge_0/None")]
    need(len(observations)==1 and type(observations[0]) is bool,"one complete original Torch edge observation")
    need(bool(result[9]) is not observations[0],"real base edge follows the unchanged original Torch None-edge observation")
   if fixture["index"]==24:
    need(current["input"][4]==1 and current["input"][5]==44,"derived view gets actual current history")
  else:
   if fixture["index"]==11:
    need(current["view2"][6]==snap["nodes"]["base"]["node"],"live chained view rebases to ultimate base")
    need(current["old_copy"][6]!=snap["nodes"]["view2"]["node"],"captured old chain stays on distinct old history")
   elif fixture["index"]==12:
    root=current["root"];view=snap["nodes"]["view"]["node"]
    need(root[6]==root[7] and root[6]!=view,"both saved Mul edges keep one old private history")
    need(root[74]==old["root"][74] and root[37]==old["root"][37] and root[73]==old["root"][73],
      "all old Saved pointer/role identities remain exact")
   else:raise AssertionError("Unexpected original view14 failure")
  need(m.version_rows()==versions,"complete Version table unchanged")
  need(m.storage_payloads()==storage,"every complete non-descriptor Storage payload unchanged")
  for name,node in old.items():
   now=current[name]
   need(now[24]==node[24] and now[27:30]==node[27:30] and now[40]==node[40],
    "all live public Tensor/Storage/Version/incarnation identities unchanged")
  after=bytes(m.raw)
  for name in order:call(m,current[name][24])
  need(bytes(m.raw)==after,"same-epoch getters are byte-idempotent on the modeled complete Owner")
  results.append(dict(group=fixture["group"],index=fixture["index"],name=fixture["name"],
   original_owner_sha256=sha(owner),modeled_owner_sha256=sha(after),original_nodes=count,modeled_nodes=m[8],
   original_all_live_nodes={k:{"node":snap["nodes"][k]["node"],"graph_op":v[5],"parents":v[6:8],"epoch":v[82]} for k,v in old.items()},
   modeled_all_live_nodes={k:{"node":snap["nodes"][k]["node"],"graph_op":v[5],"parents":v[6:8],"epoch":v[82]} for k,v in current.items()},
   full_Version_table_unchanged=True,all_non_descriptor_Storage_payloads_unchanged=True,same_epoch_idempotent=True,
   all_plain_metadata_getters_preserve_complete_Owner=True))
 owner,snap,old=first;target=old["result"];token=target[24];checks=[]
 def run_control(label,prepare,expected_error,expect_refresh=False,opcode=13,mode=1):
  m=Memory(owner);prepare(m);before=bytes(m.raw);prior=provenance();captures=sum(x[0]=="history_capture" for x in prior["trace"])
  call(m,token,opcode,mode)
  fresh=provenance();delta=sum(x[0]=="history_capture" for x in fresh["trace"])-captures
  need(m[0]==expected_error,"exact error priority: "+label)
  need(bool(delta)==expect_refresh,"refresh/capture boundary: "+label)
  if expected_error or not expect_refresh:
   adjusted=bytearray(m.raw);adjusted[:8]=before[:8]
   need(bytes(adjusted)==before,"no other modeled Owner mutation on early refusal/no refresh: "+label)
  checks.append(dict(label=label,status=expected_error,history_capture_calls=delta))
 for op in (10,11,39,40):run_control("original-other-inspect-"+str(op),lambda m:None,0,False,op)
 run_control("metadata-only-stale-view",lambda m:None,0,False,13,0)
 for invalid in (2,3,(1<<63),(1<<64)-1):
  run_control("invalid-mode-"+str(invalid),lambda m:None,4,False,13,invalid)
 run_control("sticky-error-before-invalid-mode",lambda m:m.__setitem__(0,6),6,False,13,2)
 run_control("same-epoch",lambda m:m.__setitem__(m.dp(snap["nodes"]["result"]["node"])+656,m.q(m.row(3,target[28])+16)),0)
 run_control("preexisting-Saved-version-error",lambda m:m.__setitem__(0,6),6)
 row=Memory(owner).row(1,token)
 run_control("released-public-slot",lambda m:struct.pack_into("<Q",m.raw,row+8,0),1)
 run_control("invalid-handle-precedes-invalid-mode",lambda m:struct.pack_into("<Q",m.raw,row+8,0),1,False,13,2)
 run_control("wrong-public-incarnation",lambda m:m.__setitem__(m.dp(snap["nodes"]["result"]["node"])+192,token+(1<<32)),1)
 run_control("stale-ultimate-base-incarnation",lambda m:m.__setitem__(m.dp(snap["nodes"]["result"]["node"])+648,0),9)
 # Prefix references use the actual unmodified resolve_handle body.
 for label,prefix,good in (("valid-prefix",0xfe000001,True),("invalid-prefix-zero",0xfe000000,False),("invalid-prefix-range",0xfe000002,False)):
  m=Memory(owner);m[96]=1024;m[104]=1;m[1024]=token;before=bytes(m.raw)
  call(m,prefix);need(m[0]==(0 if good else 1),"exact prefix handle interpretation")
  if good:need(m.node(snap["nodes"]["result"]["node"])[5]==44,"prefix invokes real refresh after resolution")
  else:
   adjusted=bytearray(m.raw);adjusted[:8]=before[:8];need(bytes(adjusted)==before,"invalid prefix rejects before history mutation")
  checks.append(dict(label=label,status=m[0],declared_synthetic_prefix_table=True))
 proof=provenance()
 report=dict(status="PASS_ACTUAL_HISTORY_HIA_MODEL_WITH_EXPLICIT_BOUNDARIES",source_sha256=sha(candidate),
  original_physical_owner_cases=len(results),extra_route_and_error_controls=len(checks),
  rows=results,controls=checks,provenance=proof,actual_full_old_Owner_inputs=True,
  native_executed=False,Torch_executed=False,graph_collector_executed=False,
  response_encoder_executed=False,allocator_growth_executed=False,
  no_complete_native_Owner_poststate_claim=True,original76_native_pass_claimed=False)
 if output is not None:
  with Path(output).open("x") as f:json.dump(report,f,sort_keys=True,indent=2);f.write("\n")
 return report
