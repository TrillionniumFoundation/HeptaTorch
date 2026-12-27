"""Independent exact control/effect projection for direct complex-leaf seed copies."""
import hashlib,json,re
NAME="complex_ad_backward_r46_v1"
BEFORE_SHA="cad5f94ab5c24d3c6bdf29cf841b9efb05acc59c1ae3e4ca6330c6a42d991957"
OLD="block g160(v160:mutbuf,v161:u64,v163:u64,v164:u64,v165:u64)\n  v166:u64 = const() {\"value\":1}\n  v167:u64 = int.add.checked(v161,v166)\n  jump execute(v160,v161,v165,v163,v164,v167)\n"
NEW="block g160(v160:mutbuf,v161:u64,v163:u64,v164:u64,v165:u64)\n  v166:u64 = const() {\"value\":1}\n  v167:u64 = int.add.checked(v161,v166)\n  civ_root:u64 = call(v160,v161) {\"function\":\"dptr\"}\n  civ_kind_offset:u64 = const() {\"value\":40}\n  civ_kind_at:u64 = int.add.wrap(civ_root,civ_kind_offset)\n  civ_kind:u64 = call(v160,civ_kind_at) {\"function\":\"getw\"}\n  civ_zero:u64 = const() {\"value\":0}\n  civ_leaf:bool = compare.eq(civ_kind,civ_zero)\n  branch civ_leaf civ_first(v160,v161,v165,v163,v164,v167) execute(v160,v161,v165,v163,v164,v167)\nblock civ_first(civ_s:mutbuf,civ_node:u64,civ_in:u64,civ_retain:u64,civ_before:u64,civ_budget:u64)\n  civ_grad:u64 = call(civ_s,civ_node) {\"function\":\"gradient_binding\"}\n  civ_empty:u64 = const() {\"value\":0}\n  civ_new:bool = compare.eq(civ_grad,civ_empty)\n  branch civ_new civ_copy(civ_s,civ_node,civ_in,civ_retain,civ_before,civ_budget) execute(civ_s,civ_node,civ_in,civ_retain,civ_before,civ_budget)\nblock civ_copy(civ2_s:mutbuf,civ2_node:u64,civ2_in:u64,civ2_retain:u64,civ2_before:u64,civ2_budget:u64)\n  civ_bumped:u64 = call(civ2_s,civ2_in) {\"function\":\"bump_version\"}\n  civ_one:u64 = const() {\"value\":1}\n  civ_ok:bool = compare.eq(civ_bumped,civ_one)\n  branch civ_ok execute(civ2_s,civ2_node,civ2_in,civ2_retain,civ2_before,civ2_budget) zero()\n"
N=r"[A-Za-z_][A-Za-z_0-9]*"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def params(s):return []if not s else[tuple(x.split(":"))for x in s.split(",")]
def typed(raw,signatures):
 text=raw.decode()
 h=re.match(r"fn ("+N+r")\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(("+N+r")\)\n",text)
 need(h and h[1]==NAME and text.endswith("end\n"),"whole fixed function")
 matches=list(re.finditer(r"(?m)^block ("+N+r")\(([^\n]*)\)\n",text));blocks={}
 for i,m in enumerate(matches):
  end=matches[i+1].start()if i+1<len(matches)else len(text)-4
  blocks[m[1]]=(params(m[2]),text[m.end():end].splitlines())
 need(params(h[2])==blocks[h[5]][0],"compiler function/entry argument identity")
 seen=set();operations=[]
 for label,(ps,lines)in blocks.items():
  env=dict(ps);need(len(env)==len(ps),"unique block parameters")
  for name in env:need(name not in seen,"global SSA parameter");seen.add(name)
  for line in lines[:-1]:
   m=re.fullmatch(r"  ("+N+r"):("+N+r") = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
   need(m is not None,"whole instruction syntax")
   dest,typ,op,astr=m[1],m[2],m[3],m[4];args=[]if not astr else astr.split(",");attrs=json.loads(m[5])if m[5]else{}
   need(all(x in env for x in args),"same-block defined operands")
   ts=[env[x]for x in args]
   need(dest not in env and dest not in seen,"unique SSA definition")
   if op=="call":
    sig=signatures[attrs["function"]];need(ts==[x.decode()for x in sig[0]]and[typ]==[x.decode()for x in sig[1]],"original typed call")
   elif op=="const":need(not args and typ=="u64"and set(attrs)=={"value"}and type(attrs["value"])is int and 0<=attrs["value"]<2**64,"u64 literal")
   elif op.startswith("compare."):need(len(ts)==2 and ts[0]==ts[1]and typ=="bool","comparison types")
   elif op.startswith("bool."):need(ts==["bool","bool"]and typ=="bool","boolean types")
   elif op.startswith("int.")or op.startswith("bit."):need(ts==["u64","u64"]and typ=="u64","integer types")
   elif op=="select":need(ts==["bool",typ,typ],"select types")
   else:raise AssertionError("unhandled operator "+op)
   env[dest]=typ;seen.add(dest);operations.append((label,line))
  last=lines[-1];j=re.fullmatch(r"  jump ("+N+r")\(([^)]*)\)",last);b=re.fullmatch(r"  branch ("+N+r") ("+N+r")\(([^)]*)\) ("+N+r")\(([^)]*)\)",last);r=re.fullmatch(r"  ret\(([^)]*)\)",last)
  edges=[]
  if j:edges=[(j[1],j[2])]
  elif b:need(env.get(b[1])=="bool","branch type");edges=[(b[2],b[3]),(b[4],b[5])]
  elif r:need([env[x]for x in r[1].split(",")]==h[3].split(","),"return type")
  else:raise AssertionError("terminator")
  for target,astr in edges:
   av=[]if not astr else astr.split(",");need(target in blocks and[env[x]for x in av]==[t for n,t in blocks[target][0]],"typed CFG edge")
 return dict(blocks=len(blocks),instructions=len(operations),calls=[l for bl,l in operations if" = call("in l])

def blockmap(text):
 ms=list(re.finditer(r"(?m)^block ("+N+r")\(([^\n]*)\)\n",text))
 return {m[1]:(params(m[2]),text[m.end():ms[i+1].start()if i+1<len(ms)else len(text)-4].splitlines())for i,m in enumerate(ms)}
def run_segment(body,node,kind,bound,bump,retain):
 blocks=blockmap(body);label="g160";vals=["S",node,retain,500,1000];trace=[];counter=0
 for step in range(8):
  ps,lines=blocks[label];env=dict(zip([n for n,t in ps],vals))
  for line in lines[:-1]:
   m=re.fullmatch(r"  ("+N+r"):("+N+r") = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?",line);need(m is not None,"actual segment instruction")
   dest,typ,op,astr=m[1],m[2],m[3],m[4];args=[]if not astr else[env[v]for v in astr.split(",")];attrs=json.loads(m[5])if m[5]else{}
   if op=="const":value=attrs["value"]
   elif op=="int.add.checked":
    value=args[0]+args[1];need(0<=value<2**64,"original checked add preserved")
   elif op=="int.add.wrap":value=(args[0]+args[1])%(2**64)
   elif op=="compare.eq":value=args[0]==args[1]
   elif op=="call":
    fn=attrs["function"];trace.append(dict(function=fn,args=args))
    if fn=="dptr":need(args==["S",node],"read original target");value=4096
    elif fn=="getw":need(args==["S",4136],"read only target kind40");value=kind
    elif fn=="gradient_binding":need(args==["S",node],"read original target gradient binding");value=bound
    elif fn=="bump_version":
     need(args==["S",1000],"bump only newly allocated internal incoming")
     if bump==1:counter+=1
     value=bump
    else:raise AssertionError("new call outside allowed set")
   else:raise AssertionError("new opcode outside exact reviewed set")
   env[dest]=value
  term=lines[-1];j=re.fullmatch(r"  jump ("+N+r")\(([^)]*)\)",term);br=re.fullmatch(r"  branch ("+N+r") ("+N+r")\(([^)]*)\) ("+N+r")\(([^)]*)\)",term)
  if j:target,astr=j[1],j[2]
  else:
   need(br is not None,"segment terminator");target,astr=(br[2],br[3])if env[br[1]]else(br[4],br[5])
  vals=[]if not astr else[env[v]for v in astr.split(",")]
  if target in("execute","zero"):return dict(target=target,args=vals,calls=trace,new_incoming_version_increment=counter)
  label=target
 raise AssertionError("unexpected segment loop")
def verify(before,after,signatures):
 need(pin(before)==dict(bytes=8678,sha256=BEFORE_SHA),"complete original backward")
 need(before.count(OLD.encode())==1 and after.count(NEW.encode())==1,"one original transition")
 need(after.replace(NEW.encode(),OLD.encode(),1)==before,"all other whole-body bytes and error branches unchanged")
 ob,nb=typed(before,signatures),typed(after,signatures)
 need(nb["instructions"]==ob["instructions"]+12 and nb["blocks"]==ob["blocks"]+2,"twelve instructions and two private blocks")
 om,nm=blockmap(before.decode()),blockmap(after.decode())
 need(set(nm)-set(om)=={"civ_first","civ_copy"},"only two new blocks")
 need(all(nm[k]==v for k,v in om.items()if k!="g160"),"every original block outside g160 is whole identical")
 need(NEW.startswith(OLD.rsplit("  jump execute",1)[0]),"preserve original checked-add prefix")
 oldcalls=ob["calls"];newcalls=[l for l in nb["calls"]if not re.match(r"  civ_",l)]
 need(newcalls==oldcalls,"all ordered original call sites preserved")
 extra=[l for l in nb["calls"]if re.match(r"  civ_",l)]
 need([json.loads(l.split(") ",1)[1])["function"]for l in extra]==["dptr","getw","gradient_binding","bump_version"],"bounded original native helpers only")
 need(set(re.findall(r'\{"function":"([^"]+)"\}',after.decode()))==set(re.findall(r'\{"function":"([^"]+)"\}',before.decode()))|{"gradient_binding","bump_version"},"exact additional callees")
 rows=[]
 for node in(1,65535):
  for kind in(0,3,7,2**64-1):
   for bound in(0,1,2**64-1):
    for bump in(0,1,2):
     for retain in(0,1):
      a=run_segment(before.decode(),node,kind,bound,bump,retain);b=run_segment(after.decode(),node,kind,bound,bump,retain)
      want_args=["S",node,1000,retain,500,node+1]
      need(a["target"]=="execute"and a["args"]==want_args and not a["calls"]and a["new_incoming_version_increment"]==0,"whole original segment")
      fresh=kind==0 and bound==0
      need(b["target"]==("zero"if fresh and bump!=1 else"execute"),"exact fresh/direct-leaf gate and original failure return")
      need(b["args"]==([]if b["target"]=="zero"else want_args),"original execute ABI preserved")
      need(b["new_incoming_version_increment"]==int(fresh and bump==1),"one fresh incoming bump only")
      need(sum(x["function"]=="gradient_binding"for x in b["calls"])==int(kind==0),"non-leaf graphs bypass binding check")
      need(sum(x["function"]=="bump_version"for x in b["calls"])==int(fresh),"existing gradient bypasses fresh bump")
      rows.append(dict(node=node,kind=kind,binding=bound,bump_result=bump,retain=retain,original=a,candidate=b))
 return dict(status="PASS_STATIC_DIRECT_COMPLEX_LEAF_COPY_VERSION",
  before=pin(before),after=pin(after),delta_instructions=12,delta_blocks=2,
  whole_original_blocks_unchanged_except=["g160"],whole_original_ordered_calls_retained=len(oldcalls),additional_calls=extra,
  control_partitions=rows,control_partitions_count=len(rows),
  semantic_scope="After original graph/required-grad/seed/saved checks and successful initial private gradient map, only original kind0 with no gradient binding bumps that new private copy once. Original graph propagation, later accumulation, source/seed Versions, values, layout, ownership and error suffixes are unchanged.",
  reference_scope="Fixed dense/empty externally-held seed observations and exact fixed-commit AccumulateGrad/clone_obey_contract source; no broad PyTorch qualification.",
  native_executed=False,compiler_executed=False)
