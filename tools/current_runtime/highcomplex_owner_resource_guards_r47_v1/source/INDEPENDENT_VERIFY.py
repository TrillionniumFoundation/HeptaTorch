"""Independent finite symbolic CFG equivalence for three exact read guards.
Calls are opaque, ordered events with fresh return symbols. Pure typed operations
must be total. Every assignment to all observed comparison atoms is explored."""
import copy,hashlib,itertools,json,re
MASK=(1<<64)-1
NAMES=("so_slot_lookup","so_storage_live","private_hold")
ABI={"so_uget":("mutbuf","u64"),"so_slot_at":("mutbuf","u64","u64"),"so_slot_lookup":("mutbuf","u64","u64"),"so_storage_live":("mutbuf","u64")}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
def decls(text):
 result=[]
 for atom in text.split(",")if text else[]:
  m=re.fullmatch(r"(\w+):(mutbuf|u64|bool)",atom);need(m is not None,"exact named typed parameter");result.append((m[1],m[2]))
 need(len({n for n,t in result})==len(result),"unique parameter names")
 return result
def parse(body):
 need(type(body)is str and body.endswith("\nend\n"),"complete one function")
 h=re.match(r"fn (\w+)\(([^)]*)\) -> \(u64\) effects\(read,write,trap\) entry\((\w+)\)\n",body)
 need(h is not None,"exact original ABI/effects")
 matches=list(re.finditer(r"^block (\w+)\(([^)]*)\)\n",body,re.M));need(matches and matches[0].start()==h.end(),"first block follows full header")
 blocks={};declared=set();formal=decls(h[2])
 for i,m in enumerate(matches):
  need(m[1]not in blocks,"unique block");params=decls(m[2])
  if m[1]==h[3]:need(params==formal,"formal/entry exact aliases")
  for name,typ in params:need(name not in declared,"globally unique block binding");declared.add(name)
  z=matches[i+1].start()if i+1<len(matches)else len(body)-4
  lines=[x.strip()for x in body[m.end():z].splitlines()if x.strip()]
  need(lines,"nonempty full block");instructions=[]
  for j,line in enumerate(lines):
   jump=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line)
   branch=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
   ret=re.fullmatch(r"ret\((\w+)\)",line)
   if jump or branch or ret:
    need(j==len(lines)-1,"terminal is last")
    op=("jump",jump[1],jump[2])if jump else("branch",*branch.groups())if branch else("ret",ret[1])
   else:
    x=re.fullmatch(r"(\w+):(u64|bool) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line);need(x is not None,"whole typed instruction")
    name,typ,opcode,args,attrs=x.groups();need(name not in declared,"globally unique result");declared.add(name)
    op=("value",name,typ,opcode,args,json.loads(attrs)if attrs else None)
   instructions.append(op)
  need(instructions[-1][0]in("ret","jump","branch"),"complete terminal")
  blocks[m[1]]=(params,instructions)
 need(h[3]in blocks,"entry exists")
 for params,lines in blocks.values():
  last=lines[-1]
  for target in([last[1]]if last[0]=="jump"else[last[2],last[4]]if last[0]=="branch"else[]):
   need(target in blocks,"whole target exists")
 return dict(name=h[1],formal=formal,entry=h[3],blocks=blocks,signature=body[:h.end()])
def execute(P,assignment=None,discover=False):
 atoms=set();trace=[];path=[];visited=set()
 values=[("arg",i,t)for i,(n,t)in enumerate(P["formal"])];target=P["entry"]
 incoming_types=[t for n,t in P["formal"]]
 while True:
  need(target not in visited and len(visited)<32,"acyclic bounded guard");visited.add(target);path.append(target)
  params,lines=P["blocks"][target];need([t for n,t in params]==incoming_types and len(params)==len(values),"exact incoming block ABI")
  env=dict(zip((n for n,t in params),values));types=dict(params)
  def take(text):return [env[n]for n in text.split(",")]if text else[]
  def argtypes(text):return [types[n]for n in text.split(",")]if text else[]
  for line in lines:
   if line[0]=="ret":
    need(types[line[1]]=="u64","one u64 return")
    return dict(value=env[line[1]],calls=trace,blocks=path),atoms
   if line[0]=="jump":
    target=line[1];values=take(line[2]);incoming_types=argtypes(line[2]);break
   if line[0]=="branch":
    need(types[line[1]]=="bool"and type(env[line[1]])is bool,"exact branch boolean")
    target,text=(line[2],line[3])if env[line[1]]else(line[4],line[5]);values=take(text);incoming_types=argtypes(text);break
   _,name,typ,op,args,attrs=line;a=take(args);ts=argtypes(args)
   need(name not in env,"original SSA binding")
   if op=="const":
    need(not a and typ=="u64"and type(attrs)is dict and set(attrs)=={"value"}and type(attrs["value"])is int and 0<=attrs["value"]<=MASK,"exact u64 constant")
    value=("const",attrs["value"],"u64")
   elif op=="call":
    need(typ=="u64"and type(attrs)is dict and set(attrs)=={"function"}and attrs["function"]in ABI,"fixed original callee")
    need(tuple(ts)==ABI[attrs["function"]],"full callee ABI")
    event=(attrs["function"],tuple(a));value=("return",len(trace),event);trace.append(event)
   elif op.startswith("compare."):
    need(attrs is None and typ=="bool"and ts==["u64","u64"]and op in("compare.eq","compare.ne","compare.gt"),"exact pure comparison")
    key=enc((op,tuple(a)));atoms.add(key)
    if discover:value=False
    else:need(key in assignment,"all comparison atoms enumerated");value=assignment[key]
   elif op=="bit.or"and typ=="bool":
    need(attrs is None and ts==["bool","bool"]and all(type(x)is bool for x in a),"exact total boolean OR")
    value=a[0]or a[1]
   elif op in("bit.and","int.add.wrap","int.shr.checked"):
    need(attrs is None and typ=="u64"and ts==["u64","u64"],"exact pure u64 operation")
    if op=="int.shr.checked":need(type(a[1])is tuple and a[1][0]=="const"and 0<=a[1][1]<64,"only statically total checked shift")
    value=(op,tuple(a),"u64")
   elif op=="select":
    need(attrs is None and typ=="u64"and ts==["bool","u64","u64"]and type(a[0])is bool,"exact pure select")
    value=a[1]if a[0]else a[2]
   else:raise AssertionError("unsupported or possibly effectful opcode "+op)
   env[name]=value;types[name]=typ
def relation(before,after):
 A=parse(before);B=parse(after)
 need(A["name"]==B["name"]and A["formal"]==B["formal"]and A["signature"]==B["signature"],"unchanged full function ABI")
 _,aa=execute(A,discover=True);_,ba=execute(B,discover=True)
 need(aa==ba and len(aa)<=12,"same finite pure comparison atom domain")
 atoms=sorted(aa);records=[];seen_a=set();seen_b=set()
 for bits in itertools.product((False,True),repeat=len(atoms)):
  assignment=dict(zip(atoms,bits));a,seen_atoms_a=execute(A,assignment);b,seen_atoms_b=execute(B,assignment)
  need(seen_atoms_a<=aa and seen_atoms_b<=aa,"all possible comparison atoms covered")
  need(a["calls"]==b["calls"],"exact ordered external-call event and argument trace")
  need(a["value"]==b["value"],"exact symbolic u64 result")
  need(len(b["blocks"])<=len(a["blocks"]),"candidate dynamic CFG path no longer")
  seen_a.update(a["blocks"]);seen_b.update(b["blocks"])
  records.append(dict(assignment=list(bits),before=a,after=b,all_external_call_prefixes_equal=True,all_other_operations_statically_total=True))
 need(seen_a==set(A["blocks"])and seen_b==set(B["blocks"]),"whole before/after CFG reachable and covered")
 return dict(name=A["name"],before=pin(before.encode()),after=pin(after.encode()),atoms=atoms,assignments=records,complete_before_blocks=sorted(seen_a),complete_after_blocks=sorted(seen_b),same_ordered_calls_and_all_prefixes=True,identical_results_for_all_assignments=True,pure_total_typed_operations_only=True)
def verify(S):
 need(S["schema"]=="r47.owner-read-guard-control-flow-candidate.v1"and set(S["functions"])==set(NAMES),"fixed three-guard domain")
 results=[];topological=set(S["dependencies"])
 for name in NAMES:
  e=S["functions"][name];a=e["before"]["whole_utf8"];b=e["after"]["whole_utf8"]
  need(pin(a.encode())=={k:e["before"][k]for k in("bytes","sha256")}and pin(b.encode())=={k:e["after"][k]for k in("bytes","sha256")},"complete exact body pins")
  need(e["exact_edits"]==[dict(before=a,after=b)]and a.replace(a,b,1)==b and b.replace(b,a,1)==a,"whole single-span forward/inverse")
  for body in(a,b):
   calls=set(re.findall(r'"function":"(\w+)"',body));need(calls<=topological,"acyclic complete unchanged/proved callee basis")
  results.append(relation(a,b));topological.add(name)
 for name,e in S["dependencies"].items():need(pin(e["whole_utf8"].encode())=={k:e[k]for k in("bytes","sha256")},"whole unchanged dependency")
 need([len(r["assignments"])for r in results]==[256,16,16],"all288 independent comparison assignments")
 return dict(schema="r47.owner-guard-total-pure-control-flow-proof.v1",status="PASS_EXHAUSTIVE_SYMBOLIC_RELATIONS_ONLY",functions=results,total_assignments=288,proof_scope="Same typed u64 inputs; all effectful calls treated as arbitrary ordered events with fresh return symbols. Calls are identical on every truth assignment and every prefix. Pure operations are total at their checked widths. Callee equivalence composes in the declared topological order. This is not native execution or Owner196 qualification.",native_qualification=None)
def negative_controls(S):
 original={n:S["functions"][n]["after"]["whole_utf8"]for n in NAMES}
 changes=[
  (NAMES[0],"boolean union narrowed","bit.or(a_type_bad,a_index_zero)","bit.or(a_kind_bad,a_index_zero)"),
  (NAMES[0],"wrong token tag shift",'"value":24','"value":23'),
  (NAMES[0],"invalid generation returns row","branch r_empty bad() generation","branch r_empty live(r_owner,r_row) generation"),
  (NAMES[0],"wrong live offset",'"value":8}\n  l_offset','"value":16}\n  l_offset'),
  (NAMES[1],"last ownership flag ignored","select(f_bad,f_zero,f_row)","select(f_bad,f_row,f_row)"),
  (NAMES[2],"wrong held length offset",'"value":24}\n  l_offset','"value":16}\n  l_offset')]
 rows=[]
 for name,label,before,after in changes:
  body=original[name];need(body.count(before)==1,"one explicit semantic mutation")
  mutated=body.replace(before,after,1);error=None
  try:relation(S["functions"][name]["before"]["whole_utf8"],mutated)
  except (AssertionError,KeyError,TypeError,ValueError)as e:error=dict(type=type(e).__name__,text=str(e))
  need(error is not None,"independent relation detects mutation")
  rows.append(dict(function=name,label=label,before=before,after=after,whole_mutant=mutated,mutation=pin(mutated.encode()),detected=True,error=error))
 return rows
