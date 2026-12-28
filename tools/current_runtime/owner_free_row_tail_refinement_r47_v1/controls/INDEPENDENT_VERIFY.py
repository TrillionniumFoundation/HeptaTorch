"""Exact six-word free-row tail relation. Calls are opaque ordered effects here.
The original unchanged HIA interpreter separately checks physical byte reads."""
import copy,hashlib,itertools,json,re
MASK=(1<<64)-1
NAME="so_audit_records"
BEFORE={"bytes":15688,"sha256":"44d1a037597c2fb1c7de5bbd300ccf157b0df1980d728818017b7c7ff0b2efd8"}
OLD={"b9","b11","b12","b15"}
NEW={"b9","free24","free32","free40","free48","free56"}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def parse(body):
 head=body.splitlines(keepends=True)[0];need(head.startswith("fn "+NAME+"(")and body.endswith("end\n"),"whole function")
 ms=list(re.finditer(r"^block (\w+)\(([^\n]*)\)\n",body,re.M));out={}
 for i,m in enumerate(ms):
  z=ms[i+1].start()if i+1<len(ms)else body.rfind("end\n");need(m[1]not in out,"unique block")
  params=[];types={}
  for p in m[2].split(",")if m[2]else[]:
   n,t=p.split(":");need(n not in types and t in("mutbuf","u64","bool"),"typed parameter");params.append(n);types[n]=t
  out[m[1]]=dict(whole=body[m.start():z],params=params,types=types,lines=[x.strip()for x in body[m.end():z].splitlines()if x.strip()])
 return head,out
def edges(line):
 if line.startswith("jump "):
  m=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line);need(m is not None,"whole jump");return[(m[1],[]if not m[2]else m[2].split(","))]
 if line.startswith("branch "):
  m=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line);need(m is not None,"whole branch")
  return[(m[2],[]if not m[3]else m[3].split(",")),(m[4],[]if not m[5]else m[5].split(","))]
 need(re.fullmatch(r"ret\([^)]*\)",line)is not None,"whole terminal");return[]
def structure(before,after):
 ah,A=parse(before);bh,B=parse(after);need(ah==bh,"full ABI")
 need(set(A)-OLD==set(B)-NEW,"only declared free-tail block domain")
 need(all(A[n]["whole"]==B[n]["whole"]for n in set(A)-OLD),"all other68 complete blocks exact")
 need(len(A)==72 and len(B)==74,"full block counts")
 need(after.count(" = ")-before.count(" = ")==21,"original builder assignment count")
 incoming_before={n:[]for n in A};incoming_after={n:[]for n in B};declaration_counts=[]
 for D,incoming in((A,incoming_before),(B,incoming_after)):
  declared=set()
  for n,row in D.items():
   for param in row["params"]:need(param not in declared,"global block binding unique");declared.add(param)
   for line in row["lines"][:-1]:
    m=re.match(r"(\w+):(?:u64|bool) = ",line);need(m is not None,"typed result");need(m[1]not in declared,"all declarations unique");declared.add(m[1])
   for target,args in edges(row["lines"][-1]):
    need(target in D and len(args)==len(D[target]["params"]),"whole CFG targets and arity");incoming[target].append(n)
  need(len(declared)<=2048,"original native2048 declaration capacity");declaration_counts.append(len(declared))
  seen=set();todo=["b0"]
  while todo:
   n=todo.pop()
   if n in seen:continue
   seen.add(n);todo.extend(t for t,_ in edges(D[n]["lines"][-1]))
  need(seen==set(D),"whole CFG reachable")
 need([(n,t)for n in A if n not in OLD for t,_ in edges(A[n]["lines"][-1])if t in OLD]==[("b8","b9")],"one original external entry")
 need([(n,t)for n in B if n not in NEW for t,_ in edges(B[n]["lines"][-1])if t in NEW]==[("b8","b9")],"one replacement external entry")
 for D,cut in((A,OLD),(B,NEW)):need(sorted(set(t for n in cut for t,_ in edges(D[n]["lines"][-1])if t not in cut))==["b7","b99"],"two original exits")
 need(set(re.findall(r'"function":"([^"]+)"',before))==set(re.findall(r'"function":"([^"]+)"',after)),"same callee domain")
 return dict(original_blocks=72,candidate_blocks=74,unchanged_whole_blocks=68,old_internal=sorted(OLD),new_internal=sorted(NEW),one_external_entry=["b8","b9"],exits=["b7","b99"],all_full_CFG_targets_reachable=True,all_global_declarations_unique=True,assignment_delta=21,declaration_counts=declaration_counts,highest_slots=[x-1 for x in declaration_counts],incoming_before=incoming_before,incoming_after=incoming_after)
def cut(body,words,trap=None):
 _,blocks=parse(body);internal=OLD if "b11"in blocks else NEW
 env0=(("buffer",),("kind",),("index",),("row",0));target="b9";values=list(env0);calls=[];steps=0
 while target in internal:
  steps+=1;need(steps<=24,"finite exact six-read tail")
  row=blocks[target];need(len(values)==len(row["params"]),"cut arity");env=dict(zip(row["params"],values))
  def take(s):return[]if not s else[env[x]for x in s.split(",")]
  for line in row["lines"]:
   if line.startswith("jump "):
    t,aa=edges(line)[0];target=t;values=[env[x]for x in aa];break
   if line.startswith("branch "):
    m=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
    need(type(env[m[1]])is bool,"exact bool branch");target=m[2]if env[m[1]]else m[4];values=take(m[3]if env[m[1]]else m[5]);break
   m=re.fullmatch(r"(\w+):(u64|bool) = ([\w.]+)\(([^)]*)\)(?: (.*))?",line);need(m is not None,"complete supported pure cut instruction")
   dest,typ,op,aa,attr=m.groups();a=take(aa)
   if op=="const":v=json.loads(attr)["value"];need(type(v)is int and 0<=v<=MASK,"u64 const")
   elif op=="int.add.wrap":
    need(len(a)==2,"binary add")
    if type(a[0])is tuple:
     need(a[0][0]=="row"and type(a[1])is int,"only modular affine row address");v=("row",(a[0][1]+a[1])&MASK)
    else:need(all(type(x)is int for x in a),"integer addition");v=(a[0]+a[1])&MASK
   elif op=="compare.lt":need(all(type(x)is int for x in a),"constant loop comparison");v=a[0]<a[1]
   elif op=="compare.ne":need(len(a)==2 and type(a[0])is int and a[1]==0,"read result compared only with zero");v=a[0]!=0
   elif op=="call":
    need(attr=='{"function":"so_uget"}'and len(a)==2 and a[0]==env0[0]and type(a[1])is tuple and a[1][0]=="row","one opaque ordered reader")
    k=len(calls);calls.append(dict(function="so_uget",arguments=a));need(k<6,"at most six original reads")
    if k==trap:return dict(outcome=dict(trap_at=k),calls=calls,steps=steps)
    v=words[k]
   else:raise AssertionError("unsupported or nonpure cut operation "+op)
   need(dest not in env,"SSA local unique");need((type(v)is bool)if typ=="bool"else(type(v)is int or type(v)is tuple and v[0]=="row"),"typed symbolic scalar");env[dest]=v
  else:raise AssertionError("missing cut terminator")
 need(target in("b7","b99"),"unchanged boundary only")
 return dict(outcome=dict(target=target,arguments=values),calls=calls,steps=steps)
def relation(before,after):
 rows=[]
 for bits in itertools.product((0,1),repeat=6):
  a=cut(before,bits);b=cut(after,bits)
  need(a["outcome"]==b["outcome"]and a["calls"]==b["calls"],"all zero/nonzero classes and affine ordered-call arguments")
  k=next((i for i,x in enumerate(bits)if x),None);delta=14 if k is None else 2+2*k
  need(a["steps"]-b["steps"]==delta,"exact per-path block refinement")
  rows.append(dict(zero_nonzero_classes=list(bits),outcome=a["outcome"],complete_opaque_calls=a["calls"],before_steps=a["steps"],after_steps=b["steps"]))
 traps=[]
 for k in range(6):
  a=cut(before,[0]*6,k);b=cut(after,[0]*6,k)
  need(a["outcome"]==b["outcome"]and a["calls"]==b["calls"]and a["steps"]-b["steps"]==2+2*k,"same first arbitrary call trap and exact prefix")
  traps.append(dict(trap_at=k,outcome=a["outcome"],complete_opaque_calls=a["calls"],before_steps=a["steps"],after_steps=b["steps"]))
 return dict(symbolic_row_address="row + offset modulo 2**64 for every u64 row",arbitrary_read_word_classes="zero versus any nonzero u64; words consumed only by exact compare.ne(word,0)",assignments=rows,trap_prefixes=traps)
def verify(S):
 need(S["schema"]=="r47.owner-free-slot-tail-unroll.v1"and set(S["functions"])=={NAME},"one existing function")
 e=S["functions"][NAME];before=e["before"]["whole_utf8"];after=e["after"]["whole_utf8"]
 need(pin(before.encode())==BEFORE=={k:e["before"][k]for k in("bytes","sha256")}and pin(after.encode())=={k:e["after"][k]for k in("bytes","sha256")},"complete endpoints")
 current=before
 for x in e["exact_edits"]:
  p=x["offset"];need(current[p:p+len(x["before_utf8"])]==x["before_utf8"],"exact forward offset");current=current[:p]+x["after_utf8"]+current[p+len(x["before_utf8"]):]
 need(current==after,"whole forward")
 for x in reversed(e["exact_edits"]):
  p=x["offset"];need(current[p:p+len(x["after_utf8"])]==x["after_utf8"],"exact reverse offset");current=current[:p]+x["before_utf8"]+current[p+len(x["after_utf8"]):]
 need(current==before,"whole inverse")
 st=structure(before,after);rel=relation(before,after);mutants=[]
 changes=[("wrong first offset",'free16_offset:u64 = const() {"value":16}','free16_offset:u64 = const() {"value":17}'),("wrong later offset",'free32_offset:u64 = const() {"value":32}','free32_offset:u64 = const() {"value":40}'),("inverted first refusal","compare.ne(free16_word,free16_zero)","compare.eq(free16_word,free16_zero)"),("skipped final read","free56(free48_s,free48_kind,free48_index,free48_row)","b99(free48_s,free48_kind,free48_index)"),("wrong success index","b99(free56_s,free56_kind,free56_index)","b99(free56_s,free56_kind,free56_kind)"),("eager second read",'  free16_zero:u64 = const() {"value":0}', '  eager_offset:u64 = const() {"value":24}\n  eager_address:u64 = int.add.wrap(v51,eager_offset)\n  eager_word:u64 = call(v48,eager_address) {"function":"so_uget"}\n  free16_zero:u64 = const() {"value":0}')]
 for label,a,b in changes:
  need(after.count(a)==1,"unique explicit mutation");m=after.replace(a,b,1);reason=None
  try:relation(before,m)
  except AssertionError as ex:reason=str(ex)
  need(reason is not None,"detect complete observable relation mutation "+label);mutants.append(dict(label=label,before_span=a,after_span=b,whole_mutant=m,reason=reason,detected=True))
 return dict(schema="r47.free-tail.exact-cut-relation.v1",status="PASS_COMPOSITIONAL_FREE_ROW_TAIL_ONLY",whole_before=pin(before.encode()),whole_after=pin(after.encode()),structure=st,relation=rel,negative_controls=mutants,all_unchanged_blocks_preserved=True,all_dynamic_call_prefixes_retained=True,semantics="The whole functions differ only in a single-entry subgraph. For arbitrary buffer/kind/index/row and arbitrary ordered so_uget results or first trap, the same unchanged exit is reached with the same arguments and call prefix. All live-row paths and other whole blocks are identical.",Owner196_qualification=None,native_qualification=None)
