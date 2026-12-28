"""Independent structural verification of the finite high-real admission increment."""
import hashlib,json,re,itertools
NAMES=("rankn_to_copy_tensor","rankn_cast_ad_header_r46_v1","normalization_cast_real_gradient_layout_r47_v1")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def blocks(t):
 out={};name=None
 for line in t.splitlines(keepends=True):
  if line.startswith("block "):
   name=line.split("(",1)[0][6:];need(name not in out,"unique block");out[name]=[line]
  elif name is not None and line!="end\n":out[name].append(line)
 return {n:"".join(v)for n,v in out.items()}
def names(t):
 first=t.splitlines()[0];formal=first.split("(",1)[1].split(")",1)[0];entry=re.search(r" entry\((\w+)\)$",first)[1]
 declared={};bs=blocks(t)
 for n,b in bs.items():
  pars=b.splitlines()[0].split("(",1)[1].split(")",1)[0]
  if n==entry:need(pars==formal,"entry parameters equal whole ABI")
  for item in pars.split(",")if pars else []:
   name,typ=item.split(":");need(name!="_" and name not in declared,"unique parameter "+name);declared[name]=typ
  for line in b.splitlines()[1:]:
   if " = "not in line:continue
   left=line.strip().split(" = ",1)[0]
   for item in left.strip("()").split(","):
    if item=="_":continue
    name,typ=item.split(":")
    if name=="_":continue
    need(name not in declared,"unique SSA "+name);declared[name]=typ
 return declared
def check_spec(spec):
 need(tuple(spec["functions"])==NAMES or set(spec["functions"])==set(NAMES),"exact3")
 need(not spec["new_functions"]and not spec["import_additions"]and not spec["client_changes"],"no declarations/client changes")
 allowed={"rankn_to_copy_tensor":{"cast_options","cast_record_gate"},"rankn_cast_ad_header_r46_v1":{"cast_parent"},"normalization_cast_real_gradient_layout_r47_v1":{"hho_layout_parent"}}
 rows=[]
 for n in NAMES:
  r=spec["functions"][n];a=r["before"]["text"];b=r["after"]["text"]
  for side,t in(("before",a),("after",b)):need(pin(t.encode())=={k:r[side][k]for k in("bytes","sha256")},"full "+side)
  need(a.splitlines()[0]==b.splitlines()[0],"whole ABI/effects")
  A=blocks(a);B=blocks(b);need(list(A)==list(B),"block order and membership")
  need({k for k in A if A[k]!=B[k]}==allowed[n],"exact changed block set")
  before_names=names(a);after_names=names(b);need(len(after_names)<=2048,"original SSA slot bound")
  need(all(after_names.get(k)==v for k,v in before_names.items()),"all old declarations retained")
  need(re.findall(r"^  .* = call\(.*$",a,re.M)==re.findall(r"^  .* = call\(.*$",b,re.M),"all calls/order/args unchanged")
  need(re.findall(r"^  (?:branch|jump|ret)\b.*$",a,re.M)==re.findall(r"^  (?:branch|jump|ret)\b.*$",b,re.M),"all terminations and branch conditions unchanged")
  x=a
  for e in r["exact_edits"]:need(x.count(e["before"])==1,"unique forward span");x=x.replace(e["before"],e["after"],1)
  need(x==b,"complete forward")
  for e in reversed(r["exact_edits"]):need(x.count(e["after"])==1,"unique reverse span");x=x.replace(e["after"],e["before"],1)
  need(x==a,"complete inverse")
  added=[]
  for block in allowed[n]:
   oldlines=set(A[block].splitlines())
   for line in B[block].splitlines()[1:]:
    if line in oldlines:continue
    m=re.fullmatch(r"  (\w+):(u64|bool) = (const|compare\.eq|compare\.le|bool\.or|bool\.and)\([^)]*\)(?: \{\"value\":(?:0|64)\})?",line)
    need(m is not None,"only exact integer/boolean admission changes");added.append(line)
  rows.append(dict(function=n,before=pin(a.encode()),after=pin(b.encode()),ssa_before=len(before_names),ssa_after=len(after_names),changed_blocks=sorted(allowed[n]),new_declarations=sorted(set(after_names)-set(before_names)),added_or_replaced_pure_lines=added))
 domain=[]
 for source,rank,target,req,ng in itertools.product(range(20),(0,1,4,5,6,64,65),(0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18),(0,1,2),(0,1,2)):
  old_high=rank>4 and source in(5,6)
  new_high=rank>4 and(source in(5,6)or source in(0,4)and rank<=64)
  extra=target in(5,6,7,8,13,14,15,16,17)
  selected=source in(0,4)or rank>4 and source in(5,6)
  existing=target in(0,4,1,2,9,10,11,12)or ng==1 and target<=17 and target!=3
  old=selected and req==1 and(existing or old_high and extra)
  new=selected and req==1 and(existing or new_high and extra)
  need(not old or new,"no prior cast admission removed")
  need((new and not old)==(source in(0,4)and 5<=rank<=64 and req==1 and ng!=1 and extra),"exact added high real domain")
  domain.append((source,rank,target,req,ng,int(old),int(new)))
 need(sum(len(r["new_declarations"])for r in rows)==24,"exact24 pure instructions")
 return dict(schema="r47.real-high120.independent-structural-proof.v1",status="PASS_EXACT_THREE_BODY_REAL_HIGH_ADMISSION",functions=rows,finite_domain_controls=len(domain),domain_sha256=hashlib.sha256(json.dumps(domain,separators=(",",":")).encode()).hexdigest(),added_instructions=24,added_blocks=0,added_calls=0,new_helpers=0,client_changes=0,native=None)
