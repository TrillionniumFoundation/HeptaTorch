#!/usr/bin/env python3
"""Independent typed whole-function evaluator and symbolic ordered-read proof."""
import hashlib,json,re,resource,signal,time,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MASK=(1<<64)-1
OFFSETS=[24,40,48,56,72,80,88,160,168,176,184,208,248,256,264,272,280,288,296,312,328]+list(range(344,569,8))+list(range(584,665,8))
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def params(s):
 return [tuple(x.split(":"))for x in s.split(",")]if s else []
def args(s):return s.split(",")if s else []
def parse(raw,signatures):
 text=raw.decode();lines=text.splitlines()
 h=re.fullmatch(r"fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)",lines[0]);need(h is not None,"whole function header")
 result={"header":lines[0],"entry":h[5],"parameters":params(h[2]),"returns":args(h[3]),"blocks":{}}
 block=None
 for line in lines[1:]:
  if line=="end":continue
  m=re.fullmatch(r"block (\w+)\(([^)]*)\)",line)
  if m:
   need(m[1]not in result["blocks"],"unique block")
   block={"params":params(m[2]),"instructions":[],"term":None};result["blocks"][m[1]]=block;continue
  need(block is not None and block["term"]is None,"instruction before terminator")
  m=re.fullmatch(r"  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?",line)
  if m:block["instructions"].append((m[1],m[2],m[3],args(m[4]),json.loads(m[5])if m[5]else{}));continue
  m=re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
  if m:block["term"]=("branch",m[1],m[2],args(m[3]),m[4],args(m[5]));continue
  m=re.fullmatch(r"  jump (\w+)\(([^)]*)\)",line)
  if m:block["term"]=("jump",m[1],args(m[2]));continue
  m=re.fullmatch(r"  ret\(([^)]*)\)",line)
  if m:block["term"]=("ret",args(m[1]));continue
  raise AssertionError("unparsed whole-function line: "+line)
 need(result["blocks"][result["entry"]]["params"]==result["parameters"],"entry ABI")
 for name,b in result["blocks"].items():
  env=dict(b["params"]);need(len(env)==len(b["params"]),"unique block params")
  for dst,typ,op,a,attrs in b["instructions"]:
   need(dst not in env and all(x in env for x in a),"strict block SSA")
   t=[env[x]for x in a]
   if op=="const":need(t==[]and typ=="u64"and set(attrs)=={"value"}and type(attrs["value"])is int and 0<=attrs["value"]<=MASK,"u64 constant")
   elif op in("int.add.wrap","bit.or"):need(t==["u64","u64"]and typ=="u64"and not attrs,"typed u64 arithmetic")
   elif op in("compare.eq","compare.ne","compare.lt","compare.le"):need(t==["u64","u64"]and typ=="bool"and not attrs,"typed comparison")
   elif op in("bool.or","bool.and"):need(t==["bool","bool"]and typ=="bool"and not attrs,"typed bool")
   elif op=="select":need(t==["bool",typ,typ]and not attrs,"typed select")
   elif op=="call":
    need(set(attrs)=={"function"}and attrs["function"]in signatures,"whole actual callee")
    sig=signatures[attrs["function"]]
    need(tuple(x.encode()for x in t)==sig[0]and sig[1]==(typ.encode(),),"actual full source callee ABI")
   else:raise AssertionError("unsupported typed opcode "+op)
   env[dst]=typ
  term=b["term"];need(term is not None,"complete terminator")
  def edge(target,values):
   need(target in result["blocks"]and all(v in env for v in values),"defined typed edge")
   need([env[v]for v in values]==[t for n,t in result["blocks"][target]["params"]],"full edge ABI")
  if term[0]=="branch":
   need(env.get(term[1])=="bool","branch bool");edge(term[2],term[3]);edge(term[4],term[5])
  elif term[0]=="jump":edge(term[1],term[2])
  else:need(all(v in env for v in term[1])and [env[v]for v in term[1]]==result["returns"],"whole result ABI")
 return result
class ExternalTrap(Exception):pass
class Frontier(Exception):
 def __init__(self,value):self.value=value
def symbolic_or(a,b):
 def parts(v):
  if type(v)is int:return v,()
  if v[0]=="or":return v[1],v[2]
  need(v[0]=="word","symbolic OR value");return 0,(v[1],)
 ca,sa=parts(a);cb,sb=parts(b);c=(ca|cb)&MASK;s=tuple(sorted(set(sa+sb)))
 return c if not s else("or",c,s)
def eval_op(op,v,attrs,symbolic,external):
 if op=="const":return attrs["value"]
 if op=="call":return external(attrs["function"],v)
 if op=="int.add.wrap":
  if all(type(x)is int for x in v):return(v[0]+v[1])&MASK
  need(symbolic and v[0]==("p",)and type(v[1])is int,"symbolic wrapped pointer")
  return("p_plus",v[1]&MASK)
 if op=="bit.or":return symbolic_or(*v)if symbolic else(v[0]|v[1])&MASK
 if op=="select":need(type(v[0])is bool,"concrete loop selector");return v[1]if v[0]else v[2]
 if op=="bool.or":return v[0]or v[1]
 if op=="bool.and":return v[0]and v[1]
 if symbolic and any(type(x)is not int for x in v):
  need(op in("compare.eq","compare.ne")and v[1]==0 and v[0][0]=="or","symbolic complete zero predicate")
  if v[0][1]:return op=="compare.ne"
  return("zero_OR"if op=="compare.eq"else"nonzero_OR",v[0][2])
 a,b=v
 return {"compare.eq":lambda:a==b,"compare.ne":lambda:a!=b,"compare.lt":lambda:a<b,"compare.le":lambda:a<=b}[op]()
def execute(P,initial,external,symbolic=False,entry=None):
 block=entry or P["entry"];values=initial;steps=0;visits=[]
 while True:
  b=P["blocks"][block];need(len(values)==len(b["params"]),"actual edge arity")
  env={n:v for(n,t),v in zip(b["params"],values)};visits.append(block)
  for dst,typ,op,a,attrs in b["instructions"]:
   steps+=1;need(steps<3000,"bounded interpreter")
   env[dst]=eval_op(op,[env[x]for x in a],attrs,symbolic,external)
  term=b["term"]
  if term[0]=="ret":return {"kind":"return","values":[env[x]for x in term[1]]},steps,visits
  if term[0]=="jump":block=term[1];values=[env[x]for x in term[2]];continue
  cond=env[term[1]]
  if type(cond)is not bool:
   raise Frontier({"predicate":cond,"true":[term[2],[env[x]for x in term[3]]],"false":[term[4],[env[x]for x in term[5]]]})
  block=term[2]if cond else term[4];values=[env[x]for x in(term[3]if cond else term[5])]

def symbolic(P,trap=None):
 trace=[]
 def external(name,v):
  need(name=="getw"and v[0]=="S"and len(v)==2,"only unchanged metadata reader")
  event={"function":name,"arguments":v,"state_before":len(trace),"state_after":len(trace)+1}
  trace.append(event)
  if len(trace)-1==trap:raise ExternalTrap()
  return("word",len(trace)-1)
 try:execute(P,["S",("p",)],external,True,"no_history")
 except Frontier as f:return {"frontier":f.value,"external_trace":trace}
 except ExternalTrap:return {"trap_at":trap,"external_trace":trace}
 raise AssertionError("expected symbolic branch frontier")
def concrete(P,case,trap=None):
 trace=[];p=case.get("p",0);node=case.get("node",9);requires=case.get("requires",1)
 words=case.get("words",{})
 def external(name,v):
  event={"function":name,"arguments":v,"state_before":len(trace),"state_after":len(trace)+1}
  trace.append(event)
  if len(trace)-1==trap:raise ExternalTrap()
  if name=="u1524_rankn_leaf_geometry_valid":return case.get("geometry",1)
  if name=="dptr":return p
  if name=="so_version_live":return case.get("version_live",123)
  need(name=="getw"and v[0]=="S","actual original callee")
  off=(v[1]-p)&MASK
  if off==32:return case.get("stored_requires",requires)
  if off==576:return case.get("dtype",4)
  if off==64:return case.get("stored_node",node)
  if off==224:return case.get("version_token",246)
  return words.get(str(off),0)
 try:
  result,steps,visits=execute(P,["S",node,requires],external)
  return {"result":result,"external_trace":trace},steps
 except ExternalTrap:return {"result":{"kind":"trap","at":trap},"external_trace":trace},None
def cases():
 yield "clean",{}
 for p in(0,1,MASK,MASK-336,1<<63):
  for dtype in(0,4,5,6):
   for req in(0,1):yield "clean-p%d-d%d-r%d"%(p,dtype,req),{"p":p,"dtype":dtype,"requires":req}
  for off in OFFSETS:yield "wrap-p%d-off%d"%(p,off),{"p":p,"words":{str(off):MASK}}
 for off in OFFSETS:
  for bit in range(64):yield "flag-%d-bit-%d"%(off,bit),{"words":{str(off):1<<bit}}
 for value in(2,3,MASK):yield "invalid-requires-%d"%value,{"requires":value}
 for value in(0,2,MASK):yield "invalid-geometry-%d"%value,{"geometry":value}
 for dtype in(1,2,3,7,8,9,10,11,12,MASK):yield "invalid-dtype-%d"%dtype,{"dtype":dtype}
 yield "requires-mismatch",{"stored_requires":0}
 yield "owner-mismatch",{"stored_node":10}
 yield "dead-version",{"version_live":0}
 yield "arbitrary-version-token",{"version_token":MASK}
 yield "all-metadata-dirty",{"words":{str(o):MASK for o in OFFSETS}}
def write(n,x):
 raw=x if isinstance(x,bytes)else enc(x);p=ROOT/"checked-v2"/n
 with p.open("xb")as f:f.write(raw)
 need(p.read_bytes()==raw,"whole check output")
 return pin(raw)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60))
 resource.setrlimit(resource.RLIMIT_AS,(768*1024*1024,768*1024*1024))
 signal.alarm(90);started=time.monotonic();cpu=time.process_time()
 out=ROOT/"checked-v2";out.mkdir(exist_ok=False)
 oldraw=(ROOT/"source/FUNCTION.before.hepta").read_bytes();newraw=(ROOT/"source/FUNCTION.after.hepta").read_bytes()
 need(pin(oldraw)=={"bytes":12384,"sha256":"22e2b2a6b5ad88bfd55003669817103c005b2a20e75f3568331020846480d929"},"whole original")
 need(pin(newraw)=={"bytes":6586,"sha256":"0d8f60eab66d580a8d8173295ef08f333ee6123252171353238398b9ecd2fbf4"},"whole new independent candidate")
 builder=(ROOT/"original/build.py").read_bytes()
 need(pin(builder)=={"bytes":18797,"sha256":"1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717"},"complete original parser")
 M=types.ModuleType("_original_parser");M.__file__=str(ROOT/"original/build.py")
 exec(compile(builder,M.__file__,"exec"),M.__dict__)
 unit=(ROOT/"source/UNIT00.before.hepta").read_bytes()
 need(pin(unit)=={"bytes":361229,"sha256":"20b5526ca437ccf33e737d5d520d194fcf684879a3a58b0de724496c160793fb"},"whole actual unit")
 signatures=M.parse_source(unit,unit=True)["signatures"]
 old,new=parse(oldraw,signatures),parse(newraw,signatures)
 need(old["header"]==new["header"],"entire ABI/effects unchanged")
 a=oldraw.index(b'  off_21:u64 = const() {"value":344}\n')
 b=oldraw.index(b"block version(")
 need(newraw[:a]==oldraw[:a]and newraw[newraw.index(b"block version("):]==oldraw[b:],"all unchanged prefix/suffix bytes")
 orig=symbolic(old);candidate=symbolic(new)
 need(orig==candidate,"arbitrary pointer/independent getw returns/state transitions/final predicate")
 need([e["arguments"][1][1]for e in orig["external_trace"]]==OFFSETS and len(OFFSETS)==61,"all61 original reads in exact order")
 need(orig["frontier"]=={"predicate":("zero_OR",tuple(range(61))),"true":["version",["S",("p",)]],"false":["bad",[]]},"whole61-value OR predicate and original successors")
 traps=[]
 for i in range(61):
  o,n=symbolic(old,i),symbolic(new,i);need(o==n,"all symbolic external trap prefixes")
  traps.append(o)
 records=[]
 for name,c in cases():
  o,os=concrete(old,c);n,ns=concrete(new,c)
  need(o==n,"whole original/new concrete behavior: "+name)
  records.append({"name":name,"input":c,"result":o["result"],"call_count":len(o["external_trace"]),"exact_trace":pin(enc(o["external_trace"])),"old_assignments_executed":os,"new_assignments_executed":ns,"whole_public_observation_equal":True})
 baseline,_=concrete(old,{})
 need(len(baseline["external_trace"])==68 and baseline["result"]=={"kind":"return","values":[1]},"complete success path and68 calls")
 fulltraps=[]
 for i in range(68):
  c={"p":MASK-336};o,_=concrete(old,c,i);n,_=concrete(new,c,i)
  need(o==n,"all68 whole-function external traps")
  fulltraps.append({"at":i,"whole_observation":o})
 mutations=[
 ("skip-first",b'metadata_first:u64 = const() {"value":344}',b'metadata_first:u64 = const() {"value":352}'),
 ("wrong-gap",b'metadata_gap:u64 = const() {"value":568}',b'metadata_gap:u64 = const() {"value":560}'),
 ("read-576",b'metadata_sixteen:u64 = const() {"value":16}',b'metadata_sixteen:u64 = const() {"value":8}'),
 ("skip-every-other",b'metadata_eight:u64 = const() {"value":8}',b'metadata_eight:u64 = const() {"value":16}'),
 ("drop-final",b'metadata_last:u64 = const() {"value":664}',b'metadata_last:u64 = const() {"value":656}'),
 ("drop-OR-contribution",b'bit.or(fm,metadata_word)',b'bit.or(fm,fm)'),
 ("wrong-address",b'call(sm,metadata_at) {"function":"getw"}',b'call(sm,pm) {"function":"getw"}'),
 ("extra-final-read",b'compare.lt(om,metadata_last)',b'compare.le(om,metadata_last)'),
 ("reverse-result",b'compare.eq(fd,metadata_zero)',b'compare.ne(fd,metadata_zero)'),
 ("reverse-select",b'select(metadata_skip,metadata_sixteen,metadata_eight)',b'select(metadata_skip,metadata_eight,metadata_sixteen)'),
 ("drop-prefix-value",b'bit.or(flags_19,word_20)',b'bit.or(flags_19,flags_19)'),
 ("duplicate-prefix-read",b'call(s3,at_20) {"function":"getw"}',b'call(s3,at_19) {"function":"getw"}'),
 ("reverse-version",b'compare.ne(row4,zero4)',b'compare.eq(row4,zero4)')]
 rejected=[]
 for label,span,replacement in mutations:
  need(newraw.count(span)==1,"unique complete mutant span")
  mutant=newraw.replace(span,replacement,1);p=parse(mutant,signatures)
  why=None
  if symbolic(p)!=orig:why="independent symbolic read/order/predicate mismatch"
  if why is None:
   for c in ({},{"version_live":0},{"words":{"328":1}},{"words":{"600":1}},{"p":MASK-336}):
    if concrete(old,c)[0]!=concrete(p,c)[0]:why="whole-function external observation differs";break
  need(why is not None,"typed semantic mutant must be rejected: "+label)
  rejected.append({"name":label,"whole_utf8":mutant.decode(),"identity":pin(mutant),"typed_SSA_ABI_CFG_passed":True,"rejection":why})
 import zlib
 payloads={}
 for name,value in(("COMPLETE_CASE_RESULTS",records),("COMPLETE_SYMBOLIC_PROOF",{"before":orig,"after":candidate,"all61_trap_prefixes":traps}),("COMPLETE_WHOLE_FUNCTION_TRAPS",fulltraps),("COMPLETE_TYPED_MUTANTS",rejected)):
  raw=enc(value);packed=zlib.compress(raw,9);need(zlib.decompress(packed)==raw,"lossless evidence")
  payloads[name]={"decoded":pin(raw),"compressed":write(name+".json.zlib",packed)}
 r={"schema":"heptatorch.capacity-leaf40.semantic-check.v2","status":"PASS_NEW_V2_FULL_TYPED_BOUNDARY_CHECK",
    "before":pin(oldraw),"after":pin(newraw),"whole_typed_SSA_CFG_and_actual_callee_ABI":True,
    "concrete_cases":len(records),"all_u64_single_bits_times61_metadata_fields":3904,"whole_function_trap_prefixes":len(fulltraps),
    "symbolic_read_trap_prefixes":len(traps),"typed_mutants_rejected":len(rejected),
    "all61_arbitrary_getw_values":True,"arbitrary_u64_wrapped_pointer":True,"opaque_external_state_transition_order_equal":True,
    "unchanged_helpers_modeled_as_explicit_external_functions":True,"full_helper_bodies_executed":False,
    "old_v1_checks_inherited":False,"native_executed":False,"machine_size_measured":False,"qualification":None,
    "complete_evidence":payloads,"elapsed_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,
    "maxrss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
 write("REPORT.json",r);print(json.dumps(r,sort_keys=True))
if __name__=="__main__":main()
