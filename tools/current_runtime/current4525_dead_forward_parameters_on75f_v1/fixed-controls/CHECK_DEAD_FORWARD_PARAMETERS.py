"""Independent forward-use closure proof for dead internal parameter deletion.

No liveness producer is imported.  Every deleted block parameter is resolved
to its original SSA identity and every direct consumer is checked.  The deleted
set must be closed under parameter forwarding and cannot reach any operation,
branch condition or returned value.  Cycles are covered by this closed-set
invariant; no assumed termination of a dataflow worklist is required.
"""
import hashlib
class Refusal(AssertionError):
 def __init__(self,code,detail):
  self.code=code;super().__init__(code+": "+detail)
def need(x,c,d):
 if not x:raise Refusal(c,d)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
def split(raw,vm):
 need(type(raw)is bytes and raw.endswith(b"\nend\n"),"WHOLE_BODY","canonical complete function")
 text=raw.decode("ascii");f=vm.parse(text);all_lines=text.splitlines();heads={};lines={};label=None
 for line in all_lines[1:-1]:
  m=vm.BLOCK.fullmatch(line)
  if m:
   label=m[1];need(label not in heads,"UNIQUE_LABEL",label);heads[label]=line;lines[label]=[]
  else:
   need(label is not None,"BLOCK_SCOPE","operation has a block");lines[label].append(line)
 need(list(heads)==list(f["blocks"]),"FULL_BLOCK_ORDER","all original labels")
 for label,b in f["blocks"].items():
  need(len(lines[label])==len(b["code"])and b["code"]and all(i[0]=="op"for i in b["code"][:-1])and
       b["code"][-1][0]in("ret","jump","branch"),"CONTROL_STRUCTURE","one terminal at block end")
 return f,all_lines[0],heads,lines
def verify(before,after,cert,pins,vm):
 need(pins==[pin(before),pin(after)],"BODY_PINS","complete exact current bodies")
 old,h,heads,lines=split(before,vm);new,nh,nheads,nlines=split(after,vm)
 need(h==nh and list(old["blocks"])==list(new["blocks"]),"FULL_ABI_CFG","entire function header and complete block order retained")
 need(cert.get("schema")=="heptatorch.dead-forward-parameter-proposal.v1"and cert.get("name")==old["name"],"CERTIFICATE_ROLE","exact named role")
 if old["name"]in PROTECTED:
  need(cert.get("protected")is True and before==after,"PROTECTED_BODY","exact protected byte body")
  return {"verified":True,"protected":True,"before":pin(before),"after":pin(after),"removed_parameter_count":0}
 need(cert.get("protected")is False and cert.get("semantics_admitted")is False,"PROPOSAL_ONLY","producer cannot admit semantics")
 slots=cert.get("removed_parameter_slots");need(type(slots)is dict,"SLOT_MAP","finite deletion map")
 for b,xs in slots.items():
  need(b in old["blocks"]and b!=old["entry"]and type(xs)is list and xs and
       all(type(i)is int and 0<=i<len(old["blocks"][b]["params"])for i in xs)and xs==sorted(set(xs)),
       "SLOT_POPULATION","only unique valid internal parameter positions")
 gone={("parameter",b,k)for b,xs in slots.items()for k in xs}
 need(old["entry"]in old["blocks"]and old["blocks"][old["entry"]]["params"]==new["blocks"][new["entry"]]["params"],
      "ENTRY_ABI","every original function entry parameter retained")
 need([t for n,t in old["blocks"][old["entry"]]["params"]]==[t for n,t in old["params"]],"ENTRY_TYPES","actual function argument types")
 edges=[];facts=[];changed=[];retained_ops=0;direct_consumers={g:[]for g in gone}
 for label,b in old["blocks"].items():
  nb=new["blocks"][label];remove=set(slots.get(label,[]))
  expected_params=[p for k,p in enumerate(b["params"])if k not in remove]
  need(nb["params"]==expected_params,"PARAMETER_PROJECTION","only exact designated positions removed")
  expected_head="block "+label+"("+",".join(n+":"+t for n,t in expected_params)+")"
  need(nheads[label]==expected_head if remove else nheads[label]==heads[label],"PARAMETER_HEADER_BYTES","exact canonical retained names/types/order")
  need(len(b["code"])==len(nb["code"]),"INSTRUCTION_COUNT","no actual instruction removed or added")
  env={n:(("parameter",label,k),t)for k,(n,t)in enumerate(b["params"])}
  nenv={n:(("parameter",label,k),t)for k,(n,t)in enumerate(b["params"])if k not in remove}
  need(len(env)==len(b["params"]),"UNIQUE_PARAMETERS","original nonduplicate parameter names")
  for ordinal,(i,ni)in enumerate(zip(b["code"][:-1],nb["code"][:-1])):
   need(i[0]=="op"and ni[0]=="op"and lines[label][ordinal]==nlines[label][ordinal]and i==ni,
        "COMPLETE_OPERATION_BYTES","all call/memory/trap/total operations unchanged in original order")
   refs=[]
   for name in i[3]:
    need(name in env,"ORIGINAL_DEFINITION",name);ref=env[name];refs.append(ref)
    need(ref[0]not in gone,"OBSERVABLE_USE","removed parameter reaches an actual operation")
    need(name in nenv and nenv[name]==ref,"RETAINED_VALUE_IDENTITY","same exact surviving SSA input despite shadowing")
   need(len({n for n,t in i[1]})==len(i[1]),"DISTINCT_OUTPUTS","simultaneous outputs")
   for k,(name,t)in enumerate(i[1]):
    value=(("operation",label,ordinal,k),t);env[name]=value;nenv[name]=value
   retained_ops+=1
  term=b["code"][-1];nt=nb["code"][-1]
  def edge(target,args):
   need(target in old["blocks"]and len(args)==len(old["blocks"][target]["params"]),"EDGE_ARITY","complete original edge")
   keep=[];incoming=[]
   for slot,(name,(param,typ))in enumerate(zip(args,old["blocks"][target]["params"])):
    need(name in env and env[name][1]==typ,"EDGE_TYPES","exact original argument type")
    source=env[name][0];destination=("parameter",target,slot);deleted=destination in gone
    if source in gone:
     need(deleted,"FORWARD_CLOSURE","removed source reaches a retained target parameter")
     direct_consumers[source].append({"block":label,"target":target,"target_slot":slot})
    if not deleted:
     need(name in nenv and nenv[name]==env[name],"EDGE_RETAINED_IDENTITY","same retained edge argument")
     keep.append(name)
    incoming.append({"slot":slot,"source_identity":list(source),"target_removed":deleted})
   edges.append({"from":label,"target":target,"complete_original_arguments":args,"projected_arguments":keep,"all_argument_identities":incoming})
   return keep
  if term[0]=="ret":
   for name in term[1]:
    need(name in env and env[name][0]not in gone,"RETURN_USE","deleted parameter never reaches result")
    need(name in nenv and nenv[name]==env[name],"RETURN_IDENTITY","retained returned identity")
   need([env[n][1]for n in term[1]]==old["returns"],"RETURN_TYPES","original return types")
   expected=term
  elif term[0]=="jump":expected=("jump",term[1],edge(term[1],term[2]))
  else:
   name=term[1]
   need(name in env and env[name][1]=="bool"and env[name][0]not in gone,"BRANCH_USE","original condition not deleted")
   need(name in nenv and nenv[name]==env[name],"BRANCH_IDENTITY","same original Boolean condition")
   expected=("branch",name,term[2],edge(term[2],term[3]),term[4],edge(term[4],term[5]))
  need(nt==expected,"TERMINAL_PROJECTION","only target-designated argument positions removed, branch and destination preserved")
  if lines[label][-1]!=nlines[label][-1]:
   changed.append({"block":label,"before":lines[label][-1],"after":nlines[label][-1]})
  else:need(term==nt,"UNCHANGED_TERMINAL","unchanged bytes parsed equal")
 for value in sorted(gone):
  facts.append({"identity":list(value),"parameter":old["blocks"][value[1]]["params"][value[2]],
                "all_direct_forwarding_consumers":direct_consumers[value],"operation_branch_return_consumers":0})
 need(cert.get("removed_parameter_count")==len(gone)and type(cert.get("removed_parameter_count"))is int,"PARAMETER_CENSUS","actual finite deleted population")
 need(cert.get("changed_control_lines")==changed,"CONTROL_CENSUS","actual complete changed control lines")
 return {"schema":"heptatorch.independent-dead-forward-parameter-proof.v1","verified":True,"before":pin(before),"after":pin(after),
  "removed_parameter_count":len(gone),"all_removed_parameter_forward_closures":facts,"all_control_edges":edges,
  "all_actual_operations_byte_identical_in_original_order":retained_ops,"changed_control_lines":changed,
  "scope":"All original typed executions. Entry ABI, all operations, all control destinations/conditions, returns and every surviving SSA identity preserved. Removed values occur only in a closed set of internal parameter forwarding edges, including cycles.",
  "native_qualification":None,"full_SOURCE_admission":False}
