"""Independent finite-region simulation proof for straight-line block fusion.

This checker never imports the producer or computes its predecessor merge
fixed point.  It verifies an explicit complete partition, every original edge
and ordered operation, and every candidate typed consumer and terminal.
"""
import hashlib,json
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
class Refusal(AssertionError):
 def __init__(self,code,detail):self.code=code;super().__init__(code+": "+detail)
def need(x,c,d):
 if not x:raise Refusal(c,d)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def exact(a,b):return json.dumps(a,sort_keys=True,separators=(",",":"),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(",",":"),allow_nan=False)
def parse(raw,vm):
 need(type(raw)is bytes and raw.endswith(b"\nend\n"),"WHOLE_FUNCTION","whole canonical function")
 text=raw.decode("ascii");f=vm.parse(text);ls=text.splitlines();heads={};lines={};label=None
 for line in ls[1:-1]:
  m=vm.BLOCK.fullmatch(line)
  if m:
   label=m[1];need(label not in heads,"BLOCK_UNIQUE",label);heads[label]=line;lines[label]=[]
  else:
   need(label is not None,"BLOCK_SCOPE","instruction under block");lines[label].append(line)
 need(list(heads)==list(f["blocks"]),"COMPLETE_PARSE","complete block order")
 for n,b in f["blocks"].items():
  need(len(lines[n])==len(b["code"])and b["code"]and all(i[0]=="op"for i in b["code"][:-1])and
       b["code"][-1][0]in("jump","branch","ret"),"CONTROL_FRAME","one final terminal")
 return f,ls[0],heads,lines
def refs(env,names):
 need(all(n in env for n in names),"DEFINED_VALUES","every typed use defined in current block")
 return [env[n]for n in names]
def out_scope(params,values):
 need(len({n for n,t in params})==len(params),"PARAMETER_NAMES","distinct block parameter names")
 need(len(params)==len(values)and[t for n,t in params]==[t for value,t in values],"PARAMETER_TYPES","exact ordered incoming types")
 return dict(zip([n for n,t in params],values))
def edge_targets(t):
 if t[0]=="jump":return [t[1]]
 if t[0]=="branch":return [t[2],t[4]]
 need(t[0]=="ret","CONTROL_KIND","known control");return []
def attributes(line,vm):
 m=vm.EXPR.fullmatch(line[2:].split(" = ",1)[1]);need(m is not None,"EXPRESSION_FRAME","whole original operation")
 return m[3]
def verify(before,after,certificate,pins,vm):
 need(pins==[pin(before),pin(after)],"WHOLE_PINS","complete before and after")
 old,h,heads,lines=parse(before,vm);new,nh,nheads,nlines=parse(after,vm)
 need(h==nh,"FUNCTION_ABI","whole function signature/effects/entry unchanged")
 need(certificate.get("schema")=="heptatorch.single-predecessor-region-proposal.v1"and
      certificate.get("name")==old["name"],"CERTIFICATE_ROLE","exact function role")
 if old["name"]in PROTECTED:
  need(certificate.get("protected")is True and before==after,"PROTECTED_BODY","original whole protected body")
  return {"verified":True,"protected":True,"before":pin(before),"after":pin(after),"removed_blocks":[]}
 need(certificate.get("protected")is False and certificate.get("semantics_admitted")is False,"PROPOSAL_SCOPE","untrusted proposal")
 regions=certificate.get("regions");need(type(regions)is dict and regions,"REGIONS","nonempty explicit partition")
 flattened=[]
 for head,path in regions.items():
  need(head in old["blocks"]and type(path)is list and path and path[0]==head and len(path)<=len(old["blocks"]),
       "REGION_PATH","finite nonempty path begins at retained head")
  need(all(type(n)is str and n in old["blocks"]for n in path),"REGION_MEMBERS","only original block identities")
  flattened.extend(path)
 need(len(flattened)==len(old["blocks"])and len(set(flattened))==len(flattened)and set(flattened)==set(old["blocks"]),
      "COMPLETE_DISJOINT_PARTITION","each original block exactly once")
 need(old["entry"]in regions,"ENTRY_RETAINED","original public entry is a retained head")
 kept=[n for n in old["blocks"]if n in regions];removed=[n for n in old["blocks"]if n not in regions]
 need(list(new["blocks"])==kept and certificate.get("removed_blocks")==removed,"EXACT_BLOCK_PROJECTION","complete retained order/population")
 need({n:heads[n]for n in kept}==nheads,"HEAD_HEADERS","complete retained block parameters unchanged")
 predecessors={n:set()for n in old["blocks"]}
 for n,b in old["blocks"].items():
  for target in edge_targets(b["code"][-1]):
   need(target in predecessors,"ORIGINAL_EDGE_TARGET","known original target");predecessors[target].add(n)
 proofs=[];total_operations=0;boundary_parameters=0
 for head in kept:
  path=regions[head]
  for previous,current in zip(path,path[1:]):
   t=old["blocks"][previous]["code"][-1]
   need(t[0]=="jump"and t[1]==current,"UNCONDITIONAL_INTERNAL_EDGE","no conditional speculation")
   need(predecessors[current]=={previous},"SINGLE_PREDECESSOR","no other execution enters an internal block")
  actual=new["blocks"][head]["code"];cursor=0
  initial=[(("parameter",i),t)for i,(n,t)in enumerate(old["blocks"][head]["params"])]
  le=out_scope(old["blocks"][head]["params"],initial);re=out_scope(new["blocks"][head]["params"],initial)
  events=[];boundaries=[]
  for pi,label in enumerate(path):
   block=old["blocks"][label]
   for oi,left in enumerate(block["code"][:-1]):
    need(cursor<len(actual)-1 and actual[cursor][0]=="op","ORDERED_OPERATION_COUNT","one candidate operation per original operation")
    right=actual[cursor]
    need(left[2]==right[2]and[t for n,t in left[1]]==[t for n,t in right[1]]and
         exact(left[4],right[4])and attributes(lines[label][oi],vm)==attributes(nlines[head][cursor],vm),
         "EXACT_OPERATION","same opcode/raw attribute bytes/output types")
    lv=refs(le,left[3]);rv=refs(re,right[3])
    need(lv==rv,"TYPED_VALUE_CORRESPONDENCE","every ordered candidate consumer receives the same value")
    need(len({n for n,t in left[1]})==len(left[1])and len({n for n,t in right[1]})==len(right[1]),
         "DISTINCT_RESULTS","distinct outputs of one operation")
    for slot,((ln,lt),(rn,rt))in enumerate(zip(left[1],right[1])):
     token=("operation",cursor,slot);le[ln]=(token,lt);re[rn]=(token,rt)
    events.append({"old_block":label,"old_ordinal":oi,"new_ordinal":cursor,"opcode":left[2],
      "raw_attributes":attributes(lines[label][oi],vm),"input_correspondence":lv,"output_types":[t for n,t in left[1]]})
    cursor+=1
   terminal=block["code"][-1]
   if pi+1<len(path):
    need(terminal[0]=="jump"and terminal[1]==path[pi+1],"FINITE_PATH","actual next block")
    values=refs(le,terminal[2]);params=old["blocks"][path[pi+1]]["params"]
    le=out_scope(params,values);boundary_parameters+=len(params)
    boundaries.append({"from":label,"to":path[pi+1],"passed_values":values})
   else:
    need(cursor==len(actual)-1,"NO_EXTRA_OPERATION","complete ordered candidate operation population")
    final=actual[-1];need(final[0]==terminal[0],"FINAL_CONTROL_KIND","same final branch/jump/return")
    def edge(ot,oa,nt,na):
     need(ot==nt and ot in regions,"EXTERNAL_REGION_EDGE","only retained original head target")
     left_values=refs(le,oa);right_values=refs(re,na)
     need(left_values==right_values,"CONTROL_VALUES","same ordered values on final edge")
     need([t for v,t in left_values]==[t for n,t in old["blocks"][ot]["params"]]==
          [t for n,t in new["blocks"][nt]["params"]],"CONTROL_TYPES","full target types")
     return {"target":ot,"values":left_values}
    if terminal[0]=="ret":
     values=refs(le,terminal[1]);need(values==refs(re,final[1])and[t for v,t in values]==old["returns"],"RETURN_VALUES","all original typed returns")
     final_proof={"kind":"ret","values":values}
    elif terminal[0]=="jump":final_proof={"kind":"jump","edge":edge(terminal[1],terminal[2],final[1],final[2])}
    else:
     condition=refs(le,[terminal[1]])
     need(condition==refs(re,[final[1]])and condition[0][1]=="bool","BRANCH_CONDITION","same Boolean condition value")
     final_proof={"kind":"branch","condition":condition,"true":edge(terminal[2],terminal[3],final[2],final[3]),
      "false":edge(terminal[4],terminal[5],final[4],final[5])}
  total_operations+=cursor
  proofs.append({"head":head,"finite_original_block_path":path,"all_ordered_operation_events":events,
    "all_pure_parameter_transfers":boundaries,"final_control":final_proof})
 return {"schema":"heptatorch.independent-finite-single-predecessor-region-proof.v1","verified":True,
  "before":pin(before),"after":pin(after),"all_original_blocks":len(old["blocks"]),"all_retained_blocks":len(kept),
  "removed_blocks":removed,"removed_boundary_parameters":boundary_parameters,"operations_preserved":total_operations,
  "complete_disjoint_regions":proofs,
  "scope":"Finite unconditionally entered regions execute identical ordered opaque operations on corresponding typed values. All calls/memory effects/first traps/returns and infinite executions are preserved. Source block debug identity and VM instrumentation step counts/step-limit outcomes are excluded.",
  "native_qualification":None,"full_SOURCE_admission":False}
