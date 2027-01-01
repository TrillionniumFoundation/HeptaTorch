"""Independent inductive certificate checker for inter-block scalar constants.

The proposal producer is never imported.  This checker verifies a conservative
post-fixpoint for every reachable block, rather than re-running its worklist.
Every possible incoming original execution is covered by induction from the
all-unknown entry.  Only closed total unsigned/Boolean values can be constants.
"""
import hashlib,json

class Refusal(AssertionError):
 def __init__(self,code,detail):
  self.code=code
  super().__init__(code+": "+detail)
def require(ok,code,detail):
 if not ok:raise Refusal(code,detail)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
WIDTH={"u8":8,"u16":16,"u32":32,"u64":64,"usize":64}
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
def literal(t,v):
 return type(v)is bool if t=="bool" else t in WIDTH and type(v)is int and 0<=v<2**WIDTH[t]
def equal(a,b):return type(a)is type(b)and a==b
def allowed(i,ts):
 if i[0]!="op"or len(i[1])!=1:return False
 _,outs,op,args,attrs=i;t=outs[0][1]
 if len(args)!=len(ts):return False
 if op=="const":return ts==[]and set(attrs)=={"value"}and literal(t,attrs["value"])
 if op=="int.cast":return len(ts)==1 and ts[0]in WIDTH and t in WIDTH and attrs=={"mode":"wrap"}
 if attrs!={}:return False
 if op in("int.add.wrap","int.sub.wrap","int.mul.wrap"):return t in("u64","usize")and ts==[t,t]
 if op in("bit.and","bit.or","bit.xor"):return t in WIDTH and ts==[t,t]
 if op in("bool.and","bool.or"):return t=="bool"and ts==["bool","bool"]
 if op=="bool.not":return t=="bool"and ts==["bool"]
 if op in("compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge"):
  return t=="bool"and len(ts)==2 and ts[0]in WIDTH and ts[0]==ts[1]
 if op=="select":return (t in WIDTH or t=="bool")and ts==["bool",t,t]
 return False
def derive_constant(inst,refs,vm):
 if not allowed(inst,[r[1]for r in refs]):return None,None
 op=inst[2];t=inst[1][0][1];vs=[r[2]for r in refs]
 if all(v is not None for v in vs):
  value=vm.VM({}).op(op,vs,inst[4],inst[1])
  require(literal(t,value),"ORIGINAL_VM_CONSTANT","original VM returns exact typed scalar")
  return value,"exact-original-VM"
 if len(refs)==2 and refs[0][0]==refs[1][0]:
  if op in("compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge"):
   return op in("compare.eq","compare.le","compare.ge"),"unsigned-reflexivity"
  if op in("int.sub.wrap","bit.xor"):return 0,"same-definition-cancellation"
 if op in("int.mul.wrap","bit.and")and any(type(v)is int and v==0 for v in vs):
  return 0,"unsigned-zero-annihilator"
 if op=="bit.or"and any(type(v)is int and v==2**WIDTH[t]-1 for v in vs):
  return 2**WIDTH[t]-1,"unsigned-all-bits-annihilator"
 if op=="bool.and"and any(v is False for v in vs):return False,"boolean-false-annihilator"
 if op=="bool.or"and any(v is True for v in vs):return True,"boolean-true-annihilator"
 if op=="select":
  if vs[0]is not None:
   chosen=vs[1]if vs[0]else vs[2]
   if chosen is not None:return chosen,"known-condition-known-arm"
  if vs[1]is not None and vs[2]is not None and equal(vs[1],vs[2]):
   return vs[1],"equal-exact-type-constant-arms"
 return None,None
def split(raw,vm):
 require(type(raw)is bytes and raw.endswith(b"\nend\n"),"COMPLETE_BYTES","complete canonical function body")
 text=raw.decode("ascii");f=vm.parse(text);lines=text.splitlines()
 heads={};body={};active=None
 for line in lines[1:-1]:
  if line.startswith("block "):
   m=vm.BLOCK.fullmatch(line);require(m is not None,"BLOCK_HEADER",line)
   active=m[1];require(active not in heads,"DUPLICATE_BLOCK",active)
   heads[active]=line;body[active]=[]
  else:
   require(active is not None,"INSTRUCTION_SCOPE","instruction has block");body[active].append(line)
 require(list(heads)==list(f["blocks"]),"PARSED_BLOCKS","complete exact block order")
 for label,b in f["blocks"].items():
  require(len(body[label])==len(b["code"])and b["code"]and
          all(i[0]=="op"for i in b["code"][:-1])and b["code"][-1][0]in("jump","branch","ret"),
          "BLOCK_TERMINATOR","one final control instruction")
 return f,lines[0],heads,body
def validate_all_structure(f):
 require(f["entry"]in f["blocks"],"ENTRY","entry exists")
 require([t for _,t in f["params"]]==[t for _,t in f["blocks"][f["entry"]]["params"]],"ENTRY_ABI","entry argument types")
 for label,b in f["blocks"].items():
  env={n:t for n,t in b["params"]}
  require(len(env)==len(b["params"]),"PARAMETER_NAMES","unique block parameters")
  for inst in b["code"]:
   if inst[0]=="op":
    require(all(n in env for n in inst[3]),"INPUT_DEFINITION","all operands resolve in own block")
    require(len({n for n,t in inst[1]})==len(inst[1]),"RESULT_NAMES","distinct simultaneous outputs")
    for n,t in inst[1]:env[n]=t
   else:
    def edge(target,names):
     require(target in f["blocks"],"EDGE_TARGET",target)
     require(all(n in env for n in names),"EDGE_VALUES","arguments resolve")
     require([env[n]for n in names]==[t for _,t in f["blocks"][target]["params"]],"EDGE_TYPES","exact edge types/arity")
    if inst[0]=="jump":edge(inst[1],inst[2])
    elif inst[0]=="branch":
     require(env.get(inst[1])=="bool","BRANCH_TYPE","Boolean condition")
     edge(inst[2],inst[3]);edge(inst[4],inst[5])
    else:
     require(all(n in env for n in inst[1])and[env[n]for n in inst[1]]==f["returns"],"RETURN_ABI","full return types")
def verify(before,after,certificate,pins,vm):
 require(pins==[pin(before),pin(after)],"WHOLE_PINS","complete original and new bodies")
 old,header,heads,lines=split(before,vm);new,nheader,nheads,nlines=split(after,vm)
 validate_all_structure(old);validate_all_structure(new)
 require(header==nheader,"FUNCTION_ABI","entire original function header is unchanged")
 require(certificate.get("schema")=="heptatorch.interblock-constant-proposal.v1"and certificate.get("name")==old["name"],"CERTIFICATE_ROLE","exact function/schema")
 if old["name"]in PROTECTED:
  require(certificate.get("protected")is True and before==after,"PROTECTED_BODY","guard and permutation remain complete original bytes")
  return {"before":pin(before),"after":pin(after),"protected":True,"folds":[],"branches":[],"unreachable_blocks":[],"verified":True}
 require(certificate.get("protected")is False and certificate.get("semantics_admitted")is False,"PROPOSAL_SCOPE","proposal does not self-admit")
 states=certificate.get("block_parameter_abstract_states")
 require(type(states)is dict and set(states)==set(old["blocks"]),"STATE_POPULATION","every original block exactly once")
 for label,b in old["blocks"].items():
  state=states[label]
  require(state is None or type(state)is list and len(state)==len(b["params"]),"STATE_ARITY",label)
  if state is not None:
   for (n,t),v in zip(b["params"],state):require(v is None or literal(t,v),"STATE_DOMAIN",label+"/"+n)
 require(states[old["entry"]]==[None]*len(old["params"]),"ENTRY_TOP","entry covers every original typed input")
 kept=[b for b in old["blocks"]if states[b]is not None]
 gone=[b for b in old["blocks"]if states[b]is None]
 require(list(new["blocks"])==kept,"KEPT_BLOCKS","only certificate-bottom blocks are removed, in original order")
 require({b:heads[b]for b in kept}==nheads,"BLOCK_FRAME","complete kept block parameters and headers")
 facts=[];branches=[];edges=[];opaque=[];abstract_operations=0
 for label in kept:
  b=old["blocks"][label];nb=new["blocks"][label]
  require(len(b["code"])==len(nb["code"]),"KEPT_LENGTH","one old operation per new operation")
  env={n:(("parameter",label,k),t,v)for k,((n,t),v)in enumerate(zip(b["params"],states[label]))}
  for k,inst in enumerate(b["code"][:-1]):
   ni=nb["code"][k];refs=[env[n]for n in inst[3]];value,reason=derive_constant(inst,refs,vm);abstract_operations+=1
   if lines[label][k]!=nlines[label][k]:
    require(value is not None and allowed(inst,[r[1]for r in refs]),"FOLD_TOTAL","independent complete-domain scalar proof")
    require(ni[0]=="op"and ni[1]==inst[1]and ni[2]=="const"and ni[3]==[]and set(ni[4])=={"value"},
            "FOLD_SHAPE","same exact output and one literal replacement")
    require(literal(ni[1][0][1],ni[4]["value"])and equal(ni[4]["value"],value),"FOLD_VALUE","independent exact type/value")
    facts.append({"block":label,"ordinal":k,"before":lines[label][k],"after":nlines[label][k],"value":value,"reason":reason})
   else:
    require(inst==ni,"SAME_LINE_PARSE","same retained bytes parse equally")
   if not allowed(inst,[r[1]for r in refs]):
    require(lines[label][k]==nlines[label][k],"OPAQUE_OPERATION","calls/memory/possibly trapping/non-proved ops unchanged")
    opaque.append({"block":label,"ordinal":k,"line":lines[label][k]})
   for slot,(n,t)in enumerate(inst[1]):
    env[n]=(("operation",label,k,slot),t,value if slot==0 else None)
  term=b["code"][-1];nt=nb["code"][-1];possibilities=[]
  if term[0]=="jump":possibilities=[(term[1],term[2])]
  elif term[0]=="branch":
   r=env[term[1]];require(r[1]=="bool","CONDITION_TYPE","typed Boolean branch")
   if r[2]is None:possibilities=[(term[2],term[3]),(term[4],term[5])]
   else:
    require(type(r[2])is bool,"CONDITION_VALUE","exact Boolean")
    target,names=term[2:4]if r[2]else term[4:6]
    possibilities=[(target,names)]
  if lines[label][-1]!=nlines[label][-1]:
   require(term[0]=="branch"and env[term[1]][2]is not None,"BRANCH_KNOWN","only independently known branches simplify")
   target,names=possibilities[0]
   require(nt==("jump",target,names),"EXACT_CHOSEN_EDGE","same destination and complete argument order")
   branches.append({"block":label,"value":env[term[1]][2],"target":target,"arguments":names,
                    "before":lines[label][-1],"after":nlines[label][-1]})
  else:require(term==nt,"TERMINAL_BYTES","unchanged terminal parses identically")
  for target,names in possibilities:
   destination=states[target]
   require(destination is not None,"REACHABLE_BOTTOM","possible edge cannot reach a removed block")
   incoming=[env[n][2]for n in names]
   require(len(incoming)==len(destination),"JOIN_ARITY","whole incoming vector")
   for actual,assumed in zip(incoming,destination):
    require(assumed is None or actual is not None and equal(actual,assumed),"POSTFIXPOINT","target assumption covers every possible incoming value")
   edges.append({"from":label,"to":target,"incoming_abstract_values":incoming,"target_abstract_values":destination})
 require(certificate.get("unreachable_blocks")==gone,"REMOVAL_CENSUS","complete bottom block census")
 supplied_folds=certificate.get("constant_folds");supplied_branches=certificate.get("known_branches")
 require(type(supplied_folds)is list and len(supplied_folds)==len(facts),"FOLD_CENSUS","complete actual transformed operations")
 for a,b in zip(supplied_folds,facts):
  require(a.get("block")==b["block"]and a.get("ordinal")==b["ordinal"]and equal(a.get("value"),b["value"]),
          "FOLD_CENSUS_VALUE","actual ordered changed locations/values")
 require(type(supplied_branches)is list and len(supplied_branches)==len(branches),"BRANCH_CENSUS","complete actual changed branches")
 for a,b in zip(supplied_branches,branches):
  require({k:a.get(k)for k in("block","value","target","arguments")}==
          {k:b[k]for k in("block","value","target","arguments")}and type(a.get("value"))is bool,"BRANCH_CENSUS_VALUE","exact changed chosen edges")
 return {"schema":"heptatorch.independent-interblock-postfixpoint-proof.v1","before":pin(before),"after":pin(after),
         "verified":True,"all_original_blocks":len(old["blocks"]),"kept_blocks":len(kept),"abstract_operations":abstract_operations,
         "folds":facts,"branches":branches,"unreachable_blocks":gone,"complete_postfixpoint_edges":edges,
         "retained_opaque_operations_in_original_order":opaque,
         "inductive_scope":"All original well-typed scalar/buffer inputs: every original reachable state is represented; reachable opaque operations and first trap/call/memory order are unchanged. Original VM instrumentation step counts/step-limit outcomes excluded.",
         "native_qualification":None,"full_SOURCE_admission":False}

