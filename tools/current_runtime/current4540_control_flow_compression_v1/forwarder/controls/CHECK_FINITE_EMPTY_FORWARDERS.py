"""Independent finite-path simulation of operation-free forwarding blocks.

The producer is not imported. Every supplied path is finite and consists only
of original parameter-binding jumps. All retained operation lines and headers
are exact; all original and redirected typed edge values are checked.
"""
import hashlib
PROTECTED=frozenset(("r56_sgd_rankn_shared_cached_permutation_v4","r56_sgd_rankn_guarded_metadata_address_v5"))
class Refusal(AssertionError):
 def __init__(self,code,detail):self.code=code;super().__init__(code+":"+detail)
def need(x,c,s):
 if not x:raise Refusal(c,s)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def parse(b,V):
 need(type(b)is bytes and b.endswith(b"\nend\n"),"FRAME","whole canonical function")
 text=b.decode("ascii");f=V.parse(text);ls=text.splitlines();heads={};lines={};at=None
 for line in ls[1:-1]:
  m=V.BLOCK.fullmatch(line)
  if m:
   at=m[1];need(at not in heads,"BLOCK_UNIQUE",at);heads[at]=line;lines[at]=[]
  else:need(at is not None,"BLOCK_SCOPE","instruction under block");lines[at].append(line)
 need(list(heads)==list(f["blocks"]),"COMPLETE_PARSE","all original physical blocks")
 for n,block in f["blocks"].items():
  need(len(lines[n])==len(block["code"])and block["code"]and all(i[0]=="op"for i in block["code"][:-1])and
       block["code"][-1][0]in("jump","branch","ret"),"CONTROL_FRAME","exactly one final terminal")
 return f,ls[0],heads,lines
def values(env,names):
 need(all(n in env for n in names),"DEFINED_VALUES","all local values defined")
 return [env[n]for n in names]
def scope(params,tokens):
 need(len({n for n,t in params})==len(params),"PARAMETER_UNIQUE","distinct names")
 need([t for n,t in params]==[t for value,t in tokens],"PARAMETER_TYPES","complete ordered types")
 return dict(zip([n for n,t in params],tokens))
def verify(before,after,certificate,pins,V):
 need(pins==[pin(before),pin(after)],"WHOLE_PINS","complete input bodies")
 old,h,heads,lines=parse(before,V);new,nh,nheads,nlines=parse(after,V)
 need(h==nh,"FUNCTION_ABI","complete ABI/effects/entry unchanged")
 need(certificate.get("schema")=="heptatorch.finite-empty-forwarder-proposal.v1"and certificate.get("name")==old["name"],
      "CERTIFICATE_ROLE","exact complete function")
 if old["name"]in PROTECTED:
  need(certificate.get("protected")is True and before==after,"PROTECTED_BODY","complete protected bytes")
  return {"verified":True,"protected":True,"before":pin(before),"after":pin(after),"removed_blocks":[]}
 need(certificate.get("protected")is False and certificate.get("semantics_admitted")is False,"PROPOSAL_SCOPE","untrusted proposal")
 removed=certificate.get("removed_blocks");paths=certificate.get("forwarding_paths")
 need(type(removed)is list and all(type(n)is str and n in old["blocks"]for n in removed)and
      len(set(removed))==len(removed),"REMOVED_POPULATION","unique original blocks")
 removed_set=set(removed);kept=[n for n in old["blocks"]if n not in removed_set]
 need(old["entry"]not in removed_set,"ENTRY_RETAINED","original entry")
 need(removed==[n for n in old["blocks"]if n in removed_set]and list(new["blocks"])==kept,
      "COMPLETE_BLOCK_PROJECTION","exact retained and removed order")
 need(nheads=={n:heads[n]for n in kept},"RETAINED_HEADERS","complete retained block headers")
 need(type(paths)is dict and set(paths)==removed_set,"COMPLETE_PATH_POPULATION","one path per removed block")
 for n in removed:
  b=old["blocks"][n]
  need(len(b["code"])==1 and b["code"][0][0]=="jump","OPERATION_FREE_FORWARDER","only a jump, no operations or condition")
  p=paths[n]
  need(type(p)is list and 2<=len(p)<=len(old["blocks"])+1 and p[0]==n and len(set(p))==len(p)and
       all(type(k)is str and k in old["blocks"]for k in p),"FINITE_PATH","finite noncyclic explicit original path")
  need(all(k in removed_set for k in p[:-1])and p[-1]in kept,"PATH_ENDPOINT","all internal blocks removed; final retained")
  for left,right in zip(p,p[1:]):
   term=old["blocks"][left]["code"][0]
   need(term[0]=="jump"and term[1]==right,"ACTUAL_PATH_EDGE","every original jump follows the path")
 def typed_edge(target,args,env):
  need(target in old["blocks"],"TARGET_EXISTS","original target")
  vs=values(env,args);need([t for v,t in vs]==[t for n,t in old["blocks"][target]["params"]],"EDGE_TYPES","all ordered target types")
  return vs
 environments={};all_original_edges=[]
 for label,b in old["blocks"].items():
  initial=[(("parameter",i),t)for i,(n,t)in enumerate(b["params"])]
  env=scope(b["params"],initial)
  for oi,op in enumerate(b["code"][:-1]):
   values(env,op[3]);need(len({n for n,t in op[1]})==len(op[1]),"RESULT_UNIQUE","distinct simultaneous outputs")
   for slot,(n,t)in enumerate(op[1]):env[n]=(("operation",oi,slot),t)
  t=b["code"][-1]
  if t[0]=="ret":need([typ for v,typ in values(env,t[1])]==old["returns"],"RETURN_TYPES","original complete return types")
  elif t[0]=="jump":all_original_edges.append({"from":label,"target":t[1],"typed_values":typed_edge(t[1],t[2],env)})
  else:
   cv=values(env,[t[1]]);need(cv[0][1]=="bool","BOOLEAN_CONDITION","original Boolean branch")
   for dst,args in((t[2],t[3]),(t[4],t[5])):all_original_edges.append({"from":label,"target":dst,"typed_values":typed_edge(dst,args,env)})
  environments[label]=env
 redirects=[];operations=0
 def edge(from_label,ot,oa,nt,na,env):
  vs=typed_edge(ot,oa,env);path=paths[ot]if ot in removed_set else [ot];steps=[]
  for target in path[:-1]:
   block=old["blocks"][target];local=scope(block["params"],vs);t=block["code"][0]
   out=typed_edge(t[1],t[2],local);steps.append({"block":target,"input_values":vs,"output_values":out});vs=out
  need(nt==path[-1]and nt in new["blocks"],"REDIRECT_TARGET","same complete finite-path endpoint")
  actual=values(env,na);need(actual==vs,"REDIRECT_VALUES","same ordered values after every parameter transfer")
  need([t for v,t in actual]==[t for n,t in new["blocks"][nt]["params"]],"REDIRECT_TYPES","same final target types")
  redirects.append({"from":from_label,"original_target":ot,"finite_path":path,"parameter_transfers":steps,"final_target":nt,"final_values":vs})
 for label in kept:
  b=old["blocks"][label];n=new["blocks"][label]
  need(lines[label][:-1]==nlines[label][:-1],"ORDINARY_OPERATION_BYTES","all ordinary operation lines unchanged")
  operations+=len(b["code"])-1
  t=b["code"][-1];nt=n["code"][-1];env=environments[label]
  need(t[0]==nt[0],"TERMINAL_KIND","same retained terminal kind")
  if t[0]=="ret":need(lines[label][-1]==nlines[label][-1],"RETURN_BYTES","whole unchanged return")
  elif t[0]=="jump":edge(label,t[1],t[2],nt[1],nt[2],env)
  else:
   need(t[1]==nt[1],"BRANCH_CONDITION","same original condition name and value")
   edge(label,t[2],t[3],nt[2],nt[3],env);edge(label,t[4],t[5],nt[4],nt[5],env)
 return {"schema":"heptatorch.independent-finite-empty-forwarder-proof.v1","verified":True,
  "before":pin(before),"after":pin(after),"removed_blocks":removed,"all_original_blocks":len(old["blocks"]),
  "all_retained_blocks":len(kept),"ordinary_operations_preserved":operations,
  "all_original_typed_edges":all_original_edges,"complete_retained_edge_paths":redirects,
  "scope":"Every removed block performs only a total typed parameter binding and unconditional jump along a checked finite path. Identical ordered operations, calls, memory effects, first traps, typed returns and infinite executions at retained nodes are preserved. Static block/debug identities and VM step-count/limit instrumentation are excluded.",
  "native_qualification":None,"full_SOURCE_admission":False}
