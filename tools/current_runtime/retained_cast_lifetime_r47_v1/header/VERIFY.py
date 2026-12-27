"""Independent full-block, binding-state, whole-source and original-builder verification."""
import hashlib,json,re
RT="tools/current_runtime/source/runtime.hepta"
MR="tools/current_runtime/source/manifest.json"
OWNER="tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta"
NAME="rankn_cast_ad_header_r46_v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def blocks(raw):
 text=raw.decode();heads=list(re.finditer(r"(?m)^block ([A-Za-z0-9_]+)\(([^\n]*)\)\n",text));return {m[1]:text[m.start():heads[i+1].start()if i+1<len(heads)else text.rfind("\nend\n")+1]for i,m in enumerate(heads)}
def evaluate(blocks0,start,args,memory,live_rows,shape_bases):
 current=start;values=list(args);steps=0
 def num(x,env):return env[x]
 while True:
  steps+=1;assert steps<10000
  lines=blocks0[current].splitlines();m=re.fullmatch(r"block ([A-Za-z0-9_]+)\((.*)\)",lines[0]);params=[x.split(":")[0]for x in m[2].split(",")]if m[2]else[];assert len(params)==len(values);env=dict(zip(params,values))
  for line in lines[1:]:
   if line.startswith("  ")and" = "in line:
    mm=re.fullmatch(r"  ([A-Za-z0-9_]+):([A-Za-z0-9]+) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?",line);assert mm,line
    name,typ,op,argstr,extra=mm.groups();a=[num(x,env)for x in argstr.split(",")]if argstr else[];meta=json.loads(extra)if extra else{}
    if op=="const":v=meta["value"]
    elif op=="call":
     fn=meta["function"]
     if fn=="dptr":v=a[1]*1024
     elif fn=="getw":v=memory.get(a[1],0)
     elif fn=="so_tensor_live":v=live_rows.get(a[1],0)
     elif fn=="rankn_shape_base":v=shape_bases[a[1]]
     elif fn=="rankn_previous_private_tensor":v=evaluate(blocks0,"b0",a,memory,live_rows,shape_bases)
     else:raise AssertionError(fn)
    elif op=="compare.eq":v=a[0]==a[1]
    elif op=="compare.ne":v=a[0]!=a[1]
    elif op=="compare.gt":v=a[0]>a[1]
    elif op=="compare.ge":v=a[0]>=a[1]
    elif op=="compare.lt":v=a[0]<a[1]
    elif op=="compare.le":v=a[0]<=a[1]
    elif op=="bool.and":v=a[0]and a[1]
    elif op=="bool.or":v=a[0]or a[1]
    elif op=="bit.or":v=a[0]|a[1]
    elif op=="int.add.wrap":v=(a[0]+a[1])&((1<<64)-1)
    elif op=="int.mul.wrap":v=(a[0]*a[1])&((1<<64)-1)
    elif op=="select":v=a[1]if a[0]else a[2]
    else:raise AssertionError(op)
    assert name not in env;env[name]=v
   elif line.startswith("  ret("):
    return env[line[6:-1]]
   elif line.startswith("  jump "):
    m=re.fullmatch(r"  jump ([A-Za-z0-9_]+)\((.*)\)",line);current=m[1];values=[env[x]for x in m[2].split(",")]if m[2]else[];break
   elif line.startswith("  branch "):
    m=re.fullmatch(r"  branch ([A-Za-z0-9_]+) ([A-Za-z0-9_]+)\(([^)]*)\) ([A-Za-z0-9_]+)\(([^)]*)\)",line);assert m,line
    current,argstr=(m[2],m[3])if env[m[1]]else(m[4],m[5]);values=[env[x]for x in argstr.split(",")]if argstr else[];break
   elif line.strip():raise AssertionError(line)
  else:raise AssertionError("unterminated")
def verify_binding(after,private_body):
 bs=blocks(after);bs.update(blocks(private_body))
 assert "b0"in bs and all(" = call("not in line or any('"function":"'+n+'"'in line for n in("dptr","getw","so_tensor_live","rankn_previous_private_tensor","rankn_shape_base"))for n,b in bs.items()if n.startswith("cast_binding")for line in b.splitlines())
 cases=[]
 for rank in(0,1,2,4,5,6,64):
  for dtype in(0,4):
   for fault in("none","absent","empty-flag","empty-uid","wrong-flag","self-binding","out-of-range","zero-birth","wrong-birth","dead","row-unbound","row-dead","invalid-private-count","zero-refs","oversized-refs","wrong-rank","wrong-dtype","wrong-shape"):
    node,g=1,2;np,gp=1024,2048;shape=[2]*rank
    mem={8:5,np:rank,gp:rank,np+576:dtype,gp+576:dtype,np+360:1,np+384:g,np+392:22,gp+304:1,gp+320:22,gp+240:1,gp+192:101,gp+208:1,gp+312:0,gp+400:1}
    rows={101:7000};bases={node:10000,g:20000}
    for i,v in enumerate(shape):mem[10000+8*i]=v;mem[20000+8*i]=v
    if fault=="absent":mem[np+360]=mem[np+384]=mem[np+392]=0
    if fault=="empty-flag":mem[np+384]=mem[np+392]=0
    if fault=="empty-uid":mem[np+360]=mem[np+384]=0
    if fault=="wrong-flag":mem[np+360]=2
    if fault=="self-binding":mem[np+384]=node
    if fault=="out-of-range":mem[np+384]=5
    if fault=="zero-birth":mem[np+392]=0
    if fault=="wrong-birth":mem[np+392]=23
    if fault=="dead":mem[gp+304]=0
    if fault=="row-unbound":mem[gp+240]=0
    if fault=="row-dead":rows.clear()
    if fault=="invalid-private-count":mem[gp+312]=2
    if fault=="zero-refs":mem[gp+400]=0
    if fault=="oversized-refs":mem[gp+400]=1<<32
    if fault=="wrong-rank":mem[gp]=rank+1
    if fault=="wrong-dtype":mem[gp+576]=4-dtype
    if fault=="wrong-shape":
     if not rank:continue
     mem[20000+8*(rank-1)]=3
    before=dict(mem);result=evaluate(bs,"cast_binding",[0,node],mem,rows,bases)
    expected=1 if fault in("none","absent")else 0
    assert result==expected,(rank,dtype,fault,result);assert mem==before
    cases.append(dict(rank=rank,dtype=dtype,fault=fault,expected=expected,actual=result))
 return cases
def verify(before,after,spec,M,private_body):
 assert set(before)==set(after)and len(before)==82
 a=M.parse_source(before[RT]);b=M.parse_source(after[RT]);assert a["signatures"]==b["signatures"]
 assert [n for n in a["definitions"]if a["definitions"][n]!=b["definitions"][n]]==[NAME]
 old=a["definitions"][NAME];new=b["definitions"][NAME];assert pin(old)==spec["before"]and pin(new)==spec["after"]
 ob,nb=blocks(old),blocks(new)
 changed={n for n in ob if ob[n]!=nb[n]};assert changed=={"g149","cast_state","cast_counts"}
 assert all(nb[n]==ob[n]for n in ob if n not in changed)
 six=[
  ("v218","v214","v217","v150"),("v222","v218","v221","v150"),("v226","v222","v225","v150"),
  ("cs_forbidden19","cs_forbidden18","cs_w360","cs_zero"),("cs_forbidden21","cs_forbidden20","cs_w384","cs_zero"),("cs_forbidden22","cs_forbidden21","cs_w392","cs_zero")]
 for name in("g149","cast_state"):
  expected=ob[name]
  for dest,left,oldright,newright in six:expected=expected.replace(dest+":u64 = bit.or("+left+","+oldright+")",dest+":u64 = bit.or("+left+","+newright+")")
  assert nb[name]==expected
 assert nb["cast_counts"]==ob["cast_counts"].replace("  ret(cc_exact)\n",'  cc_one:u64 = const() {"value":1}\n  cc_valid:bool = compare.eq(cc_exact,cc_one)\n  branch cc_valid cast_binding(cc_s,cc_node) bad()\n')
 added=set(nb)-set(ob);assert added=={"cast_binding","cast_binding_absent","cast_binding_present","cast_binding_identity","cast_binding_shape","cast_binding_shapes","cast_binding_axis","cast_binding_axis_value","cast_binding_good"}
 assert not any(op in new for op in(b"store.",b'{"function":"putw"}',b'{"function":"terror"}'))
 assert b["calls"][NAME]-a["calls"][NAME]=={"rankn_previous_private_tensor"}and a["calls"][NAME]<=b["calls"][NAME]
 assert all(a["calls"][n]==b["calls"][n]for n in a["calls"]if n!=NAME)
 cases=verify_binding(new,private_body)
 return dict(status="PASS_EXACT_KIND43_RETAINED_GRADIENT_BINDING_STATIC_ONLY",function=NAME,whole_before=pin(old),whole_after=pin(new),changed_existing_blocks=sorted(changed),added_blocks=sorted(added),all_other_full_bodies_preserved=True,
  complete_binding_state_cases=cases,case_count=len(cases),storage_geometry_reference_checks_preserved=True,native_executed=False,compiler_executed=False)
