"""Independent complete-function typed and symbolic check for the omitted-Mean repair."""
import hashlib,json,re
MASK=(1<<64)-1
MARK=1<<56
LOW=(1<<19)-1
PREFIX=MARK|(1<<20)|(5<<21)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def blocks(raw):
 text=raw.decode();starts=list(re.finditer(r"(?m)^block ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\)\n",text));out={}
 for i,m in enumerate(starts):
  end=starts[i+1].start()if i+1<len(starts)else text.rindex("end\n")
  name=m[1];need(name not in out,"unique block")
  out[name]={"params":[tuple(x.split(":"))for x in m[2].split(",")if x],
   "text":text[m.start():end],"lines":text[m.end():end].splitlines()}
 return out
def parse_instruction(line):
 m=re.fullmatch(r"  ([A-Za-z_][A-Za-z_0-9]*):([A-Za-z0-9_]+) = ([A-Za-z0-9_.]+)\(([^()]*)\)(?: (\{.*\}))?",line)
 need(m is not None,"full instruction: "+line)
 return m[1],m[2],m[3],[x for x in m[4].split(",")if x],json.loads(m[5])if m[5]else{}
def typed(raw,signatures):
 bb=blocks(raw);assigned=set();edges=[];calls=[];instructions=0
 for name,b in bb.items():
  env={}
  for n,t in b["params"]:
   need(n not in env and n not in assigned,"unique block parameter");env[n]=t;assigned.add(n)
  need(len(env)<=16,"original block parameter limit")
  for line in b["lines"][:-1]:
   n,t,op,args,attrs=parse_instruction(line);instructions+=1
   need(n not in env and n not in assigned and all(x in env for x in args),"SSA defined-use")
   ts=tuple(env[x]for x in args)
   if op=="const":need(t=="u64"and not args and set(attrs)=={"value"}and type(attrs["value"])is int and 0<=attrs["value"]<=MASK,"typed const")
   elif op=="call":
    need(set(attrs)=={"function"}and attrs["function"]in signatures,"declared call")
    sig=signatures[attrs["function"]];need(all(type(x)is bytes for x in(*sig[0],*sig[1])),"original builder ABI is bytes")
    need(ts==tuple(x.decode("ascii")for x in sig[0])and(t,)==tuple(x.decode("ascii")for x in sig[1]),"complete call ABI")
    calls.append(dict(block=name,callee=attrs["function"],args=args,result=n))
   elif op.startswith("compare."):need(op in("compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge")and ts==("u64","u64")and t=="bool"and not attrs,"typed compare")
   elif op.startswith("bool."):need(op in("bool.and","bool.or")and ts==("bool","bool")and t=="bool"and not attrs,"typed bool")
   elif op=="select":need(ts==("bool","u64","u64")and t=="u64"and not attrs,"typed select")
   else:need(op in("int.add.wrap","int.sub.wrap","int.mul.wrap","int.shl.checked","int.shr.checked","bit.and","bit.or")and ts==("u64","u64")and t=="u64"and not attrs,"typed integer")
   env[n]=t;assigned.add(n)
  term=b["lines"][-1]
  r=re.fullmatch(r"  ret\(([^()]*)\)",term)
  if r:
   args=r[1].split(",")if r[1]else[];need(tuple(env[x]for x in args)==("u64",),"return ABI");continue
  j=re.fullmatch(r"  jump ([A-Za-z_][A-Za-z_0-9]*)\(([^()]*)\)",term)
  br=re.fullmatch(r"  branch ([A-Za-z_][A-Za-z_0-9]*) ([A-Za-z_][A-Za-z_0-9]*)\(([^()]*)\) ([A-Za-z_][A-Za-z_0-9]*)\(([^()]*)\)",term)
  need(j is not None or br is not None,"full terminator")
  if j:targets=[(j[1],j[2])]
  else:need(env[br[1]]=="bool","typed branch condition");targets=[(br[2],br[3]),(br[4],br[5])]
  for target,words in targets:
   args=words.split(",")if words else[];need(target in bb,"target exists")
   need(tuple(env[x]for x in args)==tuple(t for _,t in bb[target]["params"]),"edge exact typed ABI")
   edges.append((name,target,args))
 return dict(blocks=len(bb),instructions=instructions,edges=edges,calls=calls,global_SSA_definitions=len(assigned))
def operation(op,x):
 if op=="select":return x[1]if x[0]else x[2]
 if op=="int.add.wrap":return(x[0]+x[1])&MASK
 if op=="int.sub.wrap":return(x[0]-x[1])&MASK
 if op=="int.mul.wrap":return(x[0]*x[1])&MASK
 if op=="int.shl.checked":need(x[1]<64,"checked shift");return(x[0]<<x[1])&MASK
 if op=="int.shr.checked":need(x[1]<64,"checked shift");return x[0]>>x[1]
 if op=="bit.and":return x[0]&x[1]
 if op=="bit.or":return x[0]|x[1]
 if op=="bool.and":return x[0]and x[1]
 if op=="bool.or":return x[0]or x[1]
 if op=="compare.eq":return x[0]==x[1]
 if op=="compare.ne":return x[0]!=x[1]
 if op=="compare.lt":return x[0]<x[1]
 if op=="compare.le":return x[0]<=x[1]
 if op=="compare.gt":return x[0]>x[1]
 if op=="compare.ge":return x[0]>=x[1]
 raise ValueError(op)
def concrete(bb,entry,values,call,stops=()):
 name=entry;params=values;events=[]
 for step in range(1000):
  if name in stops:return dict(target=name,args=params,events=events)
  b=bb[name];need(len(params)==len(b["params"]),"entry arity")
  env={n:v for(n,t),v in zip(b["params"],params)}
  for line in b["lines"][:-1]:
   n,t,op,args,attrs=parse_instruction(line);x=[env[a]for a in args]
   if op=="const":v=attrs["value"]
   elif op=="call":
    events.append((attrs["function"],x));v=call(attrs["function"],x,events)
   else:v=operation(op,x)
   env[n]=v
  term=b["lines"][-1]
  r=re.fullmatch(r"  ret\(([^()]*)\)",term)
  if r:return dict(ret=[env[x]for x in r[1].split(",")if x],events=events)
  j=re.fullmatch(r"  jump ([A-Za-z_][A-Za-z_0-9]*)\(([^()]*)\)",term)
  br=re.fullmatch(r"  branch ([A-Za-z_][A-Za-z_0-9]*) ([A-Za-z_][A-Za-z_0-9]*)\(([^()]*)\) ([A-Za-z_][A-Za-z_0-9]*)\(([^()]*)\)",term)
  if j:name,words=j[1],j[2]
  else:name,words=(br[2],br[3])if env[br[1]]else(br[4],br[5])
  params=[env[x]for x in words.split(",")if x]
 raise ValueError("bounded IR traversal did not finish")
def symbolic_region(bb):
 out=[]
 def walk(name,values,events,conditions):
  if name in("b5","b6"):
   out.append(dict(target=name,args=values,events=events,conditions=conditions));return
  b=bb[name];env=dict(zip([n for n,t in b["params"]],values));ev=list(events)
  for line in b["lines"][:-1]:
   n,t,op,args,attrs=parse_instruction(line);x=[env[a]for a in args]
   if op=="const":v=attrs["value"]
   elif op=="call":
    fn=attrs["function"];ev.append((fn,x))
    if fn=="r43_local_getw_scan3920v1_02":
     need(x in([("arg","s"),("int.add.wrap",("arg","ptr"),184)],[("arg","s"),("int.add.wrap",("arg","ptr"),40)]),"exact added opaque read")
     v=("opaque","word184"if x[1][-1]==184 else"kind40")
    else:need(fn=="sd_validate_original_dimensions","only original dimension validation");v=("opaque","validation_return")
   else:v=(op,*x)
   env[n]=v
  term=b["lines"][-1]
  j=re.fullmatch(r"  jump ([A-Za-z_][A-Za-z_0-9]*)\(([^()]*)\)",term)
  if j:walk(j[1],[env[x]for x in j[2].split(",")if x],ev,conditions);return
  br=re.fullmatch(r"  branch ([A-Za-z_][A-Za-z_0-9]*) ([A-Za-z_][A-Za-z_0-9]*)\(([^()]*)\) ([A-Za-z_][A-Za-z_0-9]*)\(([^()]*)\)",term);need(br is not None,"symbolic region branch")
  for flag,target,words in[(True,br[2],br[3]),(False,br[4],br[5])]:
   walk(target,[env[x]for x in words.split(",")if x],ev,conditions+[(env[br[1]],flag)])
 walk("b4",[("arg",n)for n in("s","node","ptr","rank","mask","keep","implicit")],[],[])
 return out
def verify(before,after,signatures,original_dimensions,actual):
 need(before.splitlines()[0]==after.splitlines()[0],"unchanged function ABI and entry")
 b,a=blocks(before),blocks(after);need(set(a)==set(b)|{"r46_mean_marker_validate","r46_original_dimensions_validate"},"exact added blocks")
 need(all(b[k]["text"]==a[k]["text"]for k in b if k!="b4"),"every original other block byte identical")
 tb,ta=typed(before,signatures),typed(after,signatures)
 sb,sa=symbolic_region(b),symbolic_region(a);need(len(sb)==2 and len(sa)==4,"complete symbolic paths including arbitrary return")
 W=("opaque","word184");K=("opaque","kind40");base=[("arg","s"),("arg","rank"),W,("arg","mask"),("arg","implicit")]
 cond=("bool.and",("compare.eq",K,63324),("compare.eq",("bit.and",W,MASK^LOW),PREFIX))
 norm=("select",cond,("bit.and",W,MASK^MARK),W)
 readword=("r43_local_getw_scan3920v1_02",[("arg","s"),("int.add.wrap",("arg","ptr"),184)])
 readkind=("r43_local_getw_scan3920v1_02",[("arg","s"),("int.add.wrap",("arg","ptr"),40)])
 guard=("compare.ne",("bit.and",W,MARK),0)
 for row in sb:need(row["events"]==[readword,("sd_validate_original_dimensions",base)],"original ordered calls")
 for row in sa:
  marked=row["conditions"][0][1];need(row["conditions"][0][0]==guard,"exact marker branch")
  exp=[readword,readkind,("sd_validate_original_dimensions",[base[0],base[1],norm,base[3],base[4]])]if marked else[readword,("sd_validate_original_dimensions",base)]
  need(row["events"]==exp,"all-u64 symbolic normalized call and read order")
  original=next(x for x in sb if x["target"]==row["target"])
  need(row["args"]==original["args"]and row["conditions"][-1]==original["conditions"][-1],"original continuation, every opaque return")
 def observed(k,w):
  def call(fn,x,events):
   if fn=="r43_local_getw_scan3920v1_02":return w if x[1]==1184 else k
   need(fn=="sd_validate_original_dimensions","original helper");return 1
  row=concrete(a,"b4",[0,1,1000,0,0,0,1],call,("b5","b6"))
  dim=[x for fn,x in row["events"]if fn=="sd_validate_original_dimensions"];need(len(dim)==1,"one dimensions call")
  return dim[0][2],row
 tests=[]
 headers=[0,1<<19,1<<20,5<<21,(1<<20)|(5<<21),(1<<20)|(1<<21),(1<<20)|(5<<21)|(1<<24)]
 lows=[0,1,2,262144,262145,LOW]
 for high in range(256):
  for kind in(0,7,8,19,47,63324,MASK):
   for header in headers:
    for low in lows:
     word=(high<<56)|header|low
     got,row=observed(kind,word)
     allowed=kind==63324 and(word&~LOW)==PREFIX
     expected=word-MARK if allowed else word
     need(got==expected,"independent exact bit partition")
 tests.append(dict(partition_count=256*7*len(headers)*len(lows),all_u64_symbolic_normalizer=True,
   legal_metadata="kind63324 and exact bit56|implicit_all|count5 above low19; keepdim0, all original dim bytes0, bits57..63zero",
   other_kinds_and_high_bits_pass_original_word=True,stored_descriptor_unmodified=True))
 db=blocks(original_dimensions)
 def original_result(rank,word,mask,implicit):
  def call(fn,x,ev):need(fn=="terror"and x[1]==9,"only original error9");return 0
  return concrete(db,"b0",[0,rank,word,mask,implicit],call)
 real_kind=int(actual["kind"]);real_word=int(actual["word184"]);rank=int(actual["rank"]);mask=int(actual["mask"]);implicit=int(actual["implicit"])
 got,_=observed(real_kind,real_word);old=original_result(rank,real_word,mask,implicit);new=original_result(rank,got,mask,implicit)
 need(old["ret"]==[0]and old["events"]==[("terror",[0,9])]and new["ret"]==[1]and new["events"]==[],"original actual failure and repaired subvalidator path")
 counterexamples=[]
 for word in[real_word|(1<<b)for b in range(57,64)]+[real_word|(1<<19),real_word^(1<<20),real_word|(1<<24),real_word^(1<<21)]:
  w,_=observed(63324,word);r=original_result(rank,w,mask,implicit);need(w==word and r["events"]==[("terror",[0,9])],"all illegal marked headers still rejected")
  counterexamples.append(dict(kind=63324,word=word,normalized=w,original_error=9))
 for kind in(0,7,8,19,47,MASK):
  w,_=observed(kind,real_word);r=original_result(rank,w,mask,implicit);need(w==real_word and r["events"]==[("terror",[0,9])],"other nodes retain rejection")
  counterexamples.append(dict(kind=kind,word=real_word,normalized=w,original_error=9))
 return dict(status="PASS_FULL_FUNCTION_TYPED_AND_EXACT_OMITTED_MEAN_MARKER_CONTRACT",
   before=pin(before),after=pin(after),typed_before=tb,typed_after=ta,
   all_other_blocks_whole_equal=len(b)-1,original_region_paths=sb,repaired_region_paths=sa,
   all_u64_contract=tests,actual_original_sample=dict(input=actual,original=old,repaired=new,normalized_word=got),
   illegal_high_bit_and_other_node_counterexamples=counterexamples,
   original_common_dimension_validator_unchanged=pin(original_dimensions),
   new_read_only_when_marker_present="actual descriptor40 kind is one distinct opaque read, never cached or invented",
   numeric_FP_and_backward_arithmetic_unchanged=True,native_or_Torch_executed=False)
