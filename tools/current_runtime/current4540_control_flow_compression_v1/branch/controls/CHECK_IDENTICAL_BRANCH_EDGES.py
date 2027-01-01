"""Independent all-input proof of identical-successor branch elimination.

Ordinary operation lines, complete headers and block order are unchanged.
A rewritten condition must be defined and Boolean. Both original complete
edges must equal the one candidate edge, including ordered typed arguments.
"""
import hashlib,json
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
class Refusal(AssertionError):
 def __init__(self,code,text):self.code=code;super().__init__(code+": "+text)
def need(x,c,s):
 if not x:raise Refusal(c,s)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def parse(b,V):
 need(type(b)is bytes and b.endswith(b"\nend\n"),"FRAME","complete canonical function")
 s=b.decode("ascii");f=V.parse(s);lines=s.splitlines();heads={};codes={};label=None
 for line in lines[1:-1]:
  m=V.BLOCK.fullmatch(line)
  if m:
   label=m[1];need(label not in heads,"BLOCK_UNIQUE",label);heads[label]=line;codes[label]=[]
  else:need(label is not None,"BLOCK_SCOPE","inside block");codes[label].append(line)
 need(list(heads)==list(f["blocks"]),"COMPLETE_PARSE","all physical blocks")
 for n,q in f["blocks"].items():
  need(len(codes[n])==len(q["code"])and q["code"]and all(v[0]=="op"for v in q["code"][:-1])and
       q["code"][-1][0]in("ret","jump","branch"),"CONTROL_FRAME","one final terminal")
 return f,lines[0],heads,codes
def verify(before,after,certificate,pins,V):
 need(pins==[pin(before),pin(after)],"WHOLE_PINS","complete pinned bodies")
 old,h,heads,lines=parse(before,V);new,nh,nheads,nlines=parse(after,V)
 need(h==nh,"FUNCTION_ABI","whole ABI/effects/entry")
 need(certificate.get("schema")=="heptatorch.identical-successor-branch-proposal.v1"and
      certificate.get("name")==old["name"],"CERTIFICATE_ROLE","exact complete function")
 if old["name"]in PROTECTED:
  need(before==after and certificate.get("protected")is True,"PROTECTED_BODY","exact original protected function")
  return {"verified":True,"protected":True,"before":pin(before),"after":pin(after),"rewritten_blocks":[]}
 need(certificate.get("protected")is False and certificate.get("semantics_admitted")is False,"PROPOSAL_SCOPE","untrusted proposal")
 need(heads==nheads and list(old["blocks"])==list(new["blocks"]),"BLOCK_HEADERS","all original block headers/order")
 rows=[];changed=[]
 for label,block in old["blocks"].items():
  need(lines[label][:-1]==nlines[label][:-1],"ORDINARY_OPERATION_BYTES","every ordinary operation line unchanged")
  before_term=block["code"][-1];after_term=new["blocks"][label]["code"][-1]
  if lines[label][-1]==nlines[label][-1]:continue
  need(before_term[0]=="branch"and after_term[0]=="jump","EXACT_CONTROL_KIND","only branch to jump")
  need(before_term[2]==before_term[4]and before_term[3]==before_term[5],"IDENTICAL_ORIGINAL_EDGES","both complete original targets and ordered arguments identical")
  need(after_term[1]==before_term[2]and after_term[2]==before_term[3],"EXACT_NEW_EDGE","candidate edge exactly the original edge")
  env={}
  for name,typ in block["params"]:
   need(name not in env,"PARAMETER_UNIQUE","typed unique block parameter");env[name]=typ
  for i in block["code"][:-1]:
   need(all(n in env for n in i[3]),"DEFINED_OPERATION_INPUT","all original local input values defined")
   need(len({n for n,t in i[1]})==len(i[1]),"RESULT_UNIQUE","distinct outputs of an operation")
   for n,t in i[1]:env[n]=t
  need(before_term[1]in env and env[before_term[1]]=="bool","DEFINED_BOOLEAN_CONDITION","reading the removed local condition cannot trap")
  target=before_term[2];need(target in old["blocks"],"TARGET_EXISTS","existing original target")
  need(all(n in env for n in before_term[3]),"DEFINED_EDGE_ARGUMENTS","all edge values defined")
  types=[env[n]for n in before_term[3]]
  need(types==[t for n,t in old["blocks"][target]["params"]],"EDGE_TYPES","entire ordered target parameter types")
  changed.append(label);rows.append({"block":label,"condition":before_term[1],"condition_type":"bool",
   "original_terminal":before_term,"candidate_terminal":after_term,"all_argument_types":types,
   "complete_original_operation_lines":lines[label][:-1]})
 need(certificate.get("rewritten_blocks")==changed,"COMPLETE_REWRITE_POPULATION","all and only actual control rewrites")
 return {"schema":"heptatorch.independent-identical-successor-branch-proof.v1","verified":True,
  "before":pin(before),"after":pin(after),"rewritten_blocks":changed,"all_changed_terminals":rows,
  "all_original_blocks_and_ordinary_operations_retained":True,
  "scope":"For both Boolean condition values, both old successor edges equal the new jump with exactly the same ordered typed values. All preceding operations and all later control flow are unchanged. Source instruction/debug identities are excluded.",
  "native_qualification":None,"full_SOURCE_admission":False}
