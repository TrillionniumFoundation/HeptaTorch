"""Independent typed cut-point relation for one existing query96 block.
Opaque calls retain order, arguments, arbitrary u64 results, and every trap prefix.
No Owner model, native code or SOURCE gate is executed by this component verifier."""
import copy,hashlib,itertools,json,re
MASK=(1<<64)-1
NAME="native_f32_graph_external_owner_r46_v1"
ENTRY="life_owner_scan"
EXITS=("life_owner_loop","life_owner_lease")
CALLS={"dptr":("mutbuf","u64"),"r43_local_getw_scan3920v1_27":("mutbuf","u64")}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
def params(s):
 if not s:return []
 out=[]
 for part in s.split(","):
  m=re.fullmatch(r"(\w+):(mutbuf|u64|bool)",part);need(m is not None,"typed block parameter");out.append((m[1],m[2]))
 need(len({n for n,t in out})==len(out),"unique block parameters");return out
def parse(body):
 h=re.match(r"fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\((\w+)\)\n",body)
 need(h is not None and h[1]==NAME and body.endswith("end\n"),"complete original function")
 matches=list(re.finditer(r"^block (\w+)\(([^\n]*)\)\n",body,re.M));need(matches and matches[0].start()==h.end(),"complete block domain")
 blocks={}
 for i,m in enumerate(matches):
  stop=matches[i+1].start()if i+1<len(matches)else len(body)-4
  raw=body[m.start():stop];need(m[1]not in blocks,"unique whole block")
  lines=body[m.end():stop].splitlines();need(lines and all(x.startswith("  ")for x in lines),"whole indented block")
  blocks[m[1]]=dict(parameters=params(m[2]),lines=[x.strip()for x in lines],whole_utf8=raw)
 return dict(header=body[:h.end()],entry=h[5],blocks=blocks)
def instr(line):
 m=re.fullmatch(r"(\w+):(u64|bool) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line);need(m is not None,"complete typed instruction "+line)
 return m[1],m[2],m[3],m[4].split(",")if m[4]else[],json.loads(m[5])if m[5]else None
def term(line):
 m=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line)
 if m:return("jump",m[1],m[2].split(",")if m[2]else[])
 m=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
 need(m is not None,"complete branch/jump")
 return("branch",m[1],m[2],m[3].split(",")if m[3]else[],m[4],m[5].split(",")if m[5]else[])
def execute(P,assignment=None,concrete=None,trap_at=None):
 values=[("arg",i,t)for i,(n,t)in enumerate(P["blocks"][ENTRY]["parameters"])]if concrete is None else concrete["arguments"]
 incoming=[t for n,t in P["blocks"][ENTRY]["parameters"]];target=ENTRY;blocks=[];trace=[];atoms=set();visited=set()
 def uconst(n):return("const",n,"u64")if concrete is None else n
 while target not in EXITS:
  need(target in(ENTRY,"life_owner_next")and target not in visited,"only bounded declared cut region")
  visited.add(target);blocks.append(target);block=P["blocks"][target];decl=block["parameters"]
  need([t for n,t in decl]==incoming and len(decl)==len(values),"exact block input ABI")
  env=dict(zip((n for n,t in decl),values));types=dict(decl)
  for line in block["lines"][:-1]:
   name,typ,op,args,attrs=instr(line);need(name not in env and all(n in env for n in args),"whole SSA references")
   vals=[env[n]for n in args];ts=[types[n]for n in args]
   if op=="const":
    need(typ=="u64"and not vals and type(attrs)is dict and set(attrs)=={"value"}and type(attrs["value"])is int and 0<=attrs["value"]<=MASK,"exact u64 constant")
    value=uconst(attrs["value"])
   elif op=="call":
    need(typ=="u64"and type(attrs)is dict and set(attrs)=={"function"}and attrs["function"]in CALLS and tuple(ts)==CALLS[attrs["function"]],"exact original callee ABI")
    event=(attrs["function"],tuple(vals));ordinal=len(trace);trace.append(event)
    if trap_at==ordinal:return dict(outcome={"trap":ordinal},calls=trace,blocks=blocks),atoms
    value=("return",ordinal,event,"u64")if concrete is None else concrete["returns"][ordinal]
    if concrete is not None:need(type(value)is int and 0<=value<=MASK,"arbitrary u64 call return")
   elif op=="int.add.wrap":
    need(typ=="u64"and attrs is None and ts==["u64","u64"],"total u64 wrapping addition")
    value=("add.wrap",tuple(vals),"u64")if concrete is None else(vals[0]+vals[1])&MASK
   elif op=="compare.eq":
    need(typ=="bool"and attrs is None and ts==["u64","u64"],"typed equality")
    key=canonical((op,tuple(vals)));atoms.add(key)
    if concrete is None:
     need(assignment is not None and key in assignment,"complete independent comparison assignment");value=assignment[key]
    else:value=vals[0]==vals[1]
   elif op in("bool.and","bool.or"):
    need(typ=="bool"and attrs is None and ts==["bool","bool"]and all(type(x)is bool for x in vals),"total boolean operation")
    value=all(vals)if op=="bool.and"else any(vals)
   else:raise AssertionError("unrecognized or potentially effectful opcode "+op)
   env[name]=value;types[name]=typ
  t=term(block["lines"][-1])
  if t[0]=="jump":target,names=t[1],t[2]
  else:
   need(types[t[1]]=="bool"and type(env[t[1]])is bool,"branch boolean")
   target,names=(t[2],t[3])if env[t[1]]else(t[4],t[5])
  need(target in P["blocks"]and all(n in env for n in names),"complete target and outgoing SSA")
  values=[env[n]for n in names];incoming=[types[n]for n in names]
  need(incoming==[t for n,t in P["blocks"][target]["parameters"]],"whole target ABI")
 return dict(outcome=dict(target=target,arguments=values,types=incoming),calls=trace,blocks=blocks),atoms
def comparison_atoms(P):
 block=P["blocks"][ENTRY];values=[("arg",i,t)for i,(n,t)in enumerate(block["parameters"])];env=dict(zip((n for n,t in block["parameters"]),values));calls=[];atoms=[]
 for line in block["lines"][:-1]:
  name,typ,op,args,attrs=instr(line);a=[env[n]for n in args]
  if op=="const":v=("const",attrs["value"],"u64")
  elif op=="call":
   event=(attrs["function"],tuple(a));v=("return",len(calls),event,"u64");calls.append(event)
  elif op=="int.add.wrap":v=("add.wrap",tuple(a),"u64")
  elif op=="compare.eq":atoms.append(canonical((op,tuple(a))));v=False
  elif op in("bool.and","bool.or"):v=False
  else:raise AssertionError("unsupported comparison discovery")
  env[name]=v
 need(len(atoms)==2 and len(set(atoms))==2,"exact two independent read comparisons")
 return sorted(atoms)
def relation(before,after):
 A=parse(before);B=parse(after);need(A["header"]==B["header"],"unchanged full function ABI")
 atoms=comparison_atoms(A);need(atoms==comparison_atoms(B),"same whole symbolic comparison atoms")
 rows=[]
 for bits in itertools.product((False,True),repeat=2):
  assignment=dict(zip(atoms,bits));a,aa=execute(A,assignment);b,ba=execute(B,assignment)
  need(aa==ba==set(atoms),"both exact comparisons executed")
  need(a["calls"]==b["calls"]and a["outcome"]==b["outcome"],"all ordered call events and complete exit state")
  expected=1 if a["outcome"]["target"]=="life_owner_loop"else 0
  need(len(a["blocks"])-len(b["blocks"])==expected,"exact one nonlease block removed")
  prefixes=[]
  for i in range(3):
   at,_=execute(A,assignment,trap_at=i);bt,_=execute(B,assignment,trap_at=i)
   need(at["calls"]==bt["calls"]and at["outcome"]==bt["outcome"],"every opaque-call failure prefix")
   prefixes.append(dict(ordinal=i,calls=at["calls"],outcome=at["outcome"]))
  rows.append(dict(assignment=list(bits),before=a,after=b,all_call_failure_prefixes=prefixes))
 return dict(status="PASS_ALL_FOUR_SYMBOLIC_CUT_RELATIONS",atoms=atoms,assignments=rows,all_arbitrary_u64_results_and_mutbuf_aliases=True,all_call_arguments_order_and_trap_prefixes_equal=True)
def verify(S):
 need(S["schema"]=="r47.query96-nonlease-direct-loop-component.v1"and S["function"]==NAME,"fixed component")
 a=S["before"]["whole_utf8"];b=S["after"]["whole_utf8"]
 for side,text in(("before",a),("after",b)):need(pin(text.encode())=={k:S[side][k]for k in("bytes","sha256")},"whole function endpoints")
 s=a
 for e in S["edits"]:need(s.count(e["before_utf8"])==1,"unique exact forward");s=s.replace(e["before_utf8"],e["after_utf8"],1)
 need(s==b,"whole forward")
 for e in reversed(S["edits"]):need(s.count(e["after_utf8"])==1,"unique exact inverse");s=s.replace(e["after_utf8"],e["before_utf8"],1)
 need(s==a,"whole inverse")
 A=parse(a);B=parse(b);need(set(A["blocks"])==set(B["blocks"]),"same entire block domain")
 changed=[n for n in A["blocks"]if A["blocks"][n]!=B["blocks"][n]];need(changed==[ENTRY],"one whole block changes")
 need(A["header"]==B["header"]and a.count(" = ")+1==b.count(" = "),"unchanged ABI and one added assignment")
 need(re.findall(r'"function":"(\w+)"',a)==re.findall(r'"function":"(\w+)"',b),"all full function callee sites identical")
 for n in("life_owner_lease","life_owner_count"):need("life_owner_next("in B["blocks"][n]["whole_utf8"],"original next block remains reachable")
 symbolic=relation(a,b);negative=[]
 def mutate(label,old,new):
  need(b.count(old)==1,"unique meaningful mutation");m=b.replace(old,new,1);error=None
  try:relation(a,m)
  except(AssertionError,KeyError,TypeError,ValueError)as e:error=dict(type=type(e).__name__,text=str(e))
  need(error is not None,"independent relation rejects mutation")
  negative.append(dict(label=label,whole_mutant=m,mutation=pin(m.encode()),detected=True,error=error))
 mutate("wrong increment constant","int.add.wrap(life_owner_scan_l_i,life_owner_scan_x53)","int.add.wrap(life_owner_scan_l_i,life_owner_scan_x55)")
 tail="life_owner_loop(life_owner_scan_l_s,life_owner_scan_l_n,life_owner_scan_l_p,life_owner_scan_l_limit,query96_scan_next_index,life_owner_scan_l_raw,life_owner_scan_l_enabled)"
 mutate("missing loop increment",tail,tail.replace("query96_scan_next_index","life_owner_scan_l_i"))
 mutate("first load offset changed",'life_owner_scan_x47:u64 = const() {"value":304}','life_owner_scan_x47:u64 = const() {"value":305}')
 mutate("lease predicate widened","bool.and(life_owner_scan_x54,life_owner_scan_x56)","bool.or(life_owner_scan_x54,life_owner_scan_x56)")
 lease="life_owner_lease(life_owner_scan_l_s,life_owner_scan_l_n,life_owner_scan_l_p,life_owner_scan_l_limit,life_owner_scan_l_i,life_owner_scan_l_raw,life_owner_scan_l_enabled)"
 mutate("lease index advanced",lease,lease.replace("life_owner_scan_l_i,","query96_scan_next_index,"))
 mutate("wrong nonlease exit",tail,tail.replace("life_owner_loop(","life_owner_lease("))
 concrete=[]
 for index,address,live,kind in itertools.product((0,1,(1<<63)-1,1<<63,MASK-1,MASK),(0,1,MASK-304,MASK-40,MASK,1<<63),(0,1,2,MASK),(0,63325,63326,MASK)):
  case=dict(arguments=[("mutbuf",0),17,MASK-7,65536,index,MASK,31],returns=[address,live,kind])
  for trap in(None,0,1,2):
   x,_=execute(A,concrete=case,trap_at=trap);y,_=execute(B,concrete=case,trap_at=trap)
   need(x["calls"]==y["calls"]and x["outcome"]==y["outcome"],"independent concrete u64 and failure relation")
   if trap is None:
    target="life_owner_lease"if live==1 and kind==63325 else"life_owner_loop";out=list(case["arguments"])
    if target=="life_owner_loop":out[4]=(index+1)&MASK
    need(x["outcome"]==dict(target=target,arguments=out,types=S["region"]["parameter_types"]),"independent logical exit oracle")
    need(len(x["blocks"])-len(y["blocks"])==(target=="life_owner_loop"),"exact concrete block refinement")
   concrete.append(dict(case=case,trap_at=trap,before=x,after=y))
 need(len(concrete)==2304 and len(negative)==6,"complete explicit case domain")
 return dict(schema="r47.query96-nonlease.complete-cut-proof.v1",status="PASS_EXACT_QUERY96_NONLEASE_CUT_ONLY",before=pin(a.encode()),after=pin(b.encode()),whole_function_blocks=len(A["blocks"]),unchanged_blocks=len(A["blocks"])-1,changed_block=ENTRY,static_instruction_delta=1,symbolic=symbolic,concrete_controls=concrete,negative_controls=negative,whole_function_callee_sites_unchanged=True,qualification=dict(SOURCE=None,cold=None,native=None,performance=None))
