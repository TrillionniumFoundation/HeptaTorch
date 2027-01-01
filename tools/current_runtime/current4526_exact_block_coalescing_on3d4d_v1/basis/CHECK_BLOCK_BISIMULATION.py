"""Independent block-bisimulation proof; opaque operations must match exactly.

The proposal's hash-consing/signature construction is not imported or replayed.
For each original block and its representative, this checker builds a fresh
left-to-right value correspondence and compares every instruction and every
control edge.  The supplied relation must be closed under successor edges.
This is a direct coinductive simulation relation, including nonterminating CFGs.
"""
import hashlib,json
class Refusal(AssertionError):
 def __init__(self,c,d):self.code=c;super().__init__(c+": "+d)
def need(x,c,d):
 if not x:raise Refusal(c,d)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def exact(a,b):return json.dumps(a,sort_keys=True,separators=(",",":"),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(",",":"),allow_nan=False)
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
def parse(raw,vm):
 need(type(raw)is bytes and raw.endswith(b"\nend\n"),"WHOLE_FUNCTION","complete canonical byte body")
 text=raw.decode("ascii");f=vm.parse(text);ls=text.splitlines();headers={};lines={};label=None
 for line in ls[1:-1]:
  m=vm.BLOCK.fullmatch(line)
  if m:
   label=m[1];need(label not in headers,"UNIQUE_BLOCK",label);headers[label]=line;lines[label]=[]
  else:
   need(label is not None,"BLOCK_SCOPE","instruction under block");lines[label].append(line)
 need(list(f["blocks"])==list(headers),"BLOCK_ORDER","complete parse")
 for b,block in f["blocks"].items():
  need(len(lines[b])==len(block["code"])and block["code"]and all(i[0]=="op"for i in block["code"][:-1])and
       block["code"][-1][0]in("jump","branch","ret"),"CONTROL_FRAME","one final control instruction")
 return f,ls[0],headers,lines
def same_block(f,left,right,rep):
 a=f["blocks"][left];b=f["blocks"][right]
 need([t for n,t in a["params"]]==[t for n,t in b["params"]],"PARAMETER_TYPES","equal typed ordered incoming values")
 need(len(a["code"])==len(b["code"]),"OPERATION_LENGTH","same complete operation count")
 le={n:(("parameter",k),t)for k,(n,t)in enumerate(a["params"])}
 re={n:(("parameter",k),t)for k,(n,t)in enumerate(b["params"])}
 need(len(le)==len(a["params"])and len(re)==len(b["params"]),"PARAMETER_NAMES","nonduplicate original parameter names")
 def refs(env,names):
  need(all(n in env for n in names),"VALUE_DEFINITION","every input resolves")
  return[env[n]for n in names]
 def corresponding(ln,rn):
  lv=refs(le,ln);rv=refs(re,rn);need(lv==rv,"VALUE_CORRESPONDENCE","exact ordered typed value identities");return lv
 def edge(lt,la,rt,ra):
  need(lt in f["blocks"]and rt in f["blocks"],"EDGE_TARGET","known original blocks")
  need(rep[lt]==rep[rt],"SUCCESSOR_RELATION","successor pair belongs to same supplied relation")
  lv=corresponding(la,ra)
  need([t for _,t in lv]==[t for n,t in f["blocks"][lt]["params"]]and
       [t for _,t in lv]==[t for n,t in f["blocks"][rt]["params"]],"EDGE_TYPES","whole exact target parameter types")
  return {"left_target":lt,"right_target":rt,"representative":rep[lt],"argument_correspondence":lv}
 observations=[];successors=[]
 for k,(li,ri)in enumerate(zip(a["code"],b["code"])):
  need(li[0]==ri[0],"OPERATION_KIND","same original operation/control kind")
  if li[0]=="op":
   need(li[2]==ri[2]and exact(li[4],ri[4])and[t for n,t in li[1]]==[t for n,t in ri[1]],
        "EXACT_OPERATION","opcode, all exact typed attributes and output types unchanged")
   input_ids=corresponding(li[3],ri[3])
   need(len({n for n,t in li[1]})==len(li[1])and len({n for n,t in ri[1]})==len(ri[1]),"DISTINCT_RESULTS","outputs distinct")
   for slot,((ln,lt),(rn,rt))in enumerate(zip(li[1],ri[1])):
    le[ln]=(("operation",k,slot),lt);re[rn]=(("operation",k,slot),rt)
   observations.append({"ordinal":k,"opcode":li[2],"attributes":li[4],"all_input_correspondence":input_ids,"outputs":[t for n,t in li[1]]})
  elif li[0]=="ret":
   ids=corresponding(li[1],ri[1]);need([t for _,t in ids]==f["returns"],"RETURN_ABI","same full result types")
  elif li[0]=="jump":successors.append(edge(li[1],li[2],ri[1],ri[2]))
  else:
   ids=corresponding([li[1]],[ri[1]]);need(ids[0][1]=="bool","CONDITION_TYPE","same Boolean condition")
   successors.append(edge(li[2],li[3],ri[2],ri[3]));successors.append(edge(li[4],li[5],ri[4],ri[5]))
 return {"left":left,"right":right,"complete_ordered_operations":observations,"complete_successor_relations":successors}
def verify(before,after,certificate,pins,vm):
 need(pins==[pin(before),pin(after)],"WHOLE_PINS","original and candidate complete bodies")
 old,h,heads,lines=parse(before,vm);new,nh,nheads,nlines=parse(after,vm)
 need(h==nh,"FUNCTION_ABI","entire original header including effects/entry preserved")
 need(certificate.get("schema")=="heptatorch.exact-block-coalescing-proposal.v1"and certificate.get("name")==old["name"],"CERTIFICATE_ROLE","exact function")
 if old["name"]in PROTECTED:
  need(certificate.get("protected")is True and before==after,"PROTECTED_BODY","exact guard/permutation body")
  return {"verified":True,"protected":True,"before":pin(before),"after":pin(after),"removed_blocks":[]}
 need(certificate.get("protected")is False and certificate.get("semantics_admitted")is False,"PROPOSAL_SCOPE","untrusted proposal")
 rep=certificate.get("representative");need(type(rep)is dict and set(rep)==set(old["blocks"]),"FULL_RELATION","every original block")
 for b,r in rep.items():need(r in old["blocks"]and rep[r]==r,"RELATION_IDEMPOTENT","one existing fixed representative")
 need(rep[old["entry"]]==old["entry"],"ENTRY_FIXED","original actual entry block retained")
 kept=[b for b in old["blocks"]if rep[b]==b];gone=[b for b in old["blocks"]if rep[b]!=b]
 need(list(new["blocks"])==kept and certificate.get("removed_blocks")==gone,"EXACT_BLOCK_PROJECTION","complete original order and removal population")
 need({b:heads[b]for b in kept}==nheads,"REPRESENTATIVE_HEADERS","full kept parameter byte declarations")
 proof=[]
 for b in old["blocks"]:proof.append(same_block(old,b,rep[b],rep))
 for b in kept:
  original=old["blocks"][b]["code"];actual=new["blocks"][b]["code"]
  need(len(original)==len(actual),"KEPT_INSTRUCTION_COUNT","no new operation in representative")
  for i in range(len(original)-1):
   need(lines[b][i]==nlines[b][i]and exact(original[i],actual[i]),"KEPT_OPERATION_BYTES","every kept operation exact original bytes")
  term=original[-1]
  if term[0]=="jump":expected=("jump",rep[term[1]],term[2])
  elif term[0]=="branch":expected=("branch",term[1],rep[term[2]],term[3],rep[term[4]],term[5])
  else:expected=term
  need(exact(actual[-1],expected),"EXACT_SUCCESSOR_REWRITE","only proved representative labels change")
 return {"schema":"heptatorch.independent-block-bisimulation.v1","verified":True,"before":pin(before),"after":pin(after),
  "all_original_blocks":len(old["blocks"]),"all_retained_blocks":len(kept),"removed_blocks":gone,
  "all_block_simulation_pairs":proof,
  "scope":"Every original typed input and every terminating or infinite execution: corresponding blocks have identical ordered operation/opcode/attribute/typed-value sequences, hence identical calls, memory effects, returns and first traps. Block labels/SSA spellings follow the proved relation; no per-block debug label identity is claimed.",
  "native_qualification":None,"full_SOURCE_admission":False}
