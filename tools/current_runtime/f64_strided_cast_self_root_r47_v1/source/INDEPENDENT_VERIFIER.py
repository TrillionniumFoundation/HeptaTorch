"""Independent exact predicate projection, local SSA/types, and complete root-domain proof."""
import hashlib,json,re
NAME="rankn_cast_ad_low_scatter_valid_r46_v1"
BEFORE_SHA="94660156b29705532c7621635c9a7a09b2e32cf4f63e967004f2bb9532252de9"
OLD="  frootok:bool = compare.eq(froot,fparent)\n"
NEW="  froot_parent:bool = compare.eq(froot,fparent)\n  froot_f64:bool = compare.eq(fdtype,ffour)\n  froot_self:bool = compare.eq(froot,fn)\n  froot_f64_self:bool = bool.and(froot_f64,froot_self)\n  frootok:bool = bool.or(froot_parent,froot_f64_self)\n"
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
def verify(before,after,signatures):
 need(pin(before)["sha256"]==BEFORE_SHA and len(before)==7040,"complete original body")
 need(before.count(OLD.encode())==1 and after.count(NEW.encode())==1,"unique predicate replacement")
 need(after.replace(NEW.encode(),OLD.encode(),1)==before,"all other whole-function bytes identical")
 need(after.count(b" = ")-before.count(b" = ")==4,"four pure boolean comparisons only")
 old,new=typed(before,signatures),typed(after,signatures)
 need(old["blocks"]==new["blocks"]and old["calls"]==new["calls"],"exact CFG and ordered whole call sites")
 # Equality is the only observation of dtype/root/node/parent in this delta.
 # Enumerate all consistent equality relations of three arbitrary u64 words,
 # and the two dtype==4 classes. Execute the actual five HIA instructions.
 from itertools import product
 pure=NEW.splitlines();classes={};partitions=[]
 for dtype,node,parent,root in product((0,4,2**64-1),(0,1,2**64-1),(0,1,2**64-1),(0,1,2**64-1)):
  env={"fdtype":dtype,"ffour":4,"fn":node,"fparent":parent,"froot":root}
  for line in pure:
   m=re.fullmatch(r"  ("+N+r"):bool = (compare.eq|bool.and|bool.or)\(("+N+r"),("+N+r")\)",line)
   need(m is not None,"pure predicate has only equality and boolean operations")
   a,b=env[m[3]],env[m[4]]
   env[m[1]]=(a==b)if m[2]=="compare.eq"else(a and b)if m[2]=="bool.and"else(a or b)
  old_value=root==parent;new_value=env["frootok"]
  need(not old_value or new_value,"old accepted domain retained")
  need((new_value and not old_value)==(dtype==4 and root==node and root!=parent),"exact additional F64 self identity")
  if dtype!=4:need(old_value==new_value,"all non-F64 root predicates unchanged")
  key=(dtype==4,root==node,root==parent,node==parent)
  result=(old_value,new_value)
  need(key not in classes or classes[key]==result,"class independent of representative numeric values")
  classes[key]=result
  partitions.append(dict(dtype=dtype,node=node,parent=parent,root=root,old=old_value,new=new_value))
 need(len(classes)==10,"all five consistent three-word equality relations and both dtype classes")
 equality_classes=[dict(dtype_is_f64=k[0],root_is_node=k[1],root_is_parent=k[2],node_is_parent=k[3],old=r[0],new=r[1])for k,r in sorted(classes.items())]
 return dict(status="PASS_EXACT_F64_SELF_ROOT_PREDICATE_STATIC",before=pin(before),after=pin(after),
  delta_instructions=4,blocks_unchanged=old["blocks"],ordered_call_sites_unchanged=len(old["calls"]),
  equality_partitions=partitions,equality_classes=equality_classes,all_other_bytes_identical=True,
  unchanged_fields=["48 parent","56 secondary edge","72 saved-enabled","80 secondary enabled","640 retained root","Storage","VersionCounter","dtype equality","rank","count","offset","row span","metadata and reference counts","flags664","geometry"],
  compiler_executed=False,native_executed=False)
