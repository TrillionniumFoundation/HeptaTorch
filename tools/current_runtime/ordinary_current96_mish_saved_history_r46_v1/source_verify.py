"""Independent whole-owner/block/typed-edge verifier; does not run HIA."""
import hashlib,json,re
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def blocks(body):
 rows=list(re.finditer(rb"(?m)^block ([A-Za-z_][A-Za-z_0-9]*)\(([^\\\n]*)\)\n",body))
 assert rows and body.endswith(b"end\n")
 return {m[1].decode():body[m.start():rows[i+1].start() if i+1<len(rows) else len(body)-4] for i,m in enumerate(rows)}
def typed_edges(body,signatures):
 lines=body.decode().splitlines(); head=lines[0]
 entry=re.search(r"entry\((\w+)\)$",head)[1]
 pars={};bodies={};order=[];cur=None
 for line in lines[1:]:
  if line.startswith("block "):
   m=re.fullmatch(r"block (\w+)\(([^()]*)\)",line);assert m
   cur=m[1];assert cur not in pars;order.append(cur)
   pars[cur]=[tuple(x.split(":")) for x in m[2].split(",") if x];bodies[cur]=[]
   assert len(pars[cur])<=16
  elif line=="end": pass
  else: assert cur and line.startswith("  ");bodies[cur].append(line.strip())
 assert entry in pars and len(pars)<=256
 function_pars=re.match(r"fn \w+\(([^()]*)\)",head)[1]
 assert pars[entry]==[tuple(x.split(":"))for x in function_pars.split(",")if x]
 all_defs={};edge_count=0;op_count=0
 for name in order:
  local={}
  for var,typ in pars[name]:
   assert var not in all_defs,(name,var,"duplicate definition")
   local[var]=typ;all_defs[var]=typ
  terminated=False
  def args(s):return s.split(",")if s else[]
  def edge(target,actual):
   nonlocal edge_count
   assert target in pars and len(actual)==len(pars[target]),(name,target)
   for var,(_,typ)in zip(actual,pars[target]):assert local.get(var)==typ,(name,target,var,typ)
   edge_count+=1
  for line in bodies[name]:
   assert not terminated
   if line.startswith("branch "):
    m=re.fullmatch(r"branch (\w+) (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)",line);assert m and local.get(m[1])=="bool"
    edge(m[2],args(m[3]));edge(m[4],args(m[5]));terminated=True
   elif line.startswith("jump "):
    m=re.fullmatch(r"jump (\w+)\(([^()]*)\)",line);assert m;edge(m[1],args(m[2]));terminated=True
   elif line.startswith("ret("):
    m=re.fullmatch(r"ret\(([^()]*)\)",line);assert m and len(args(m[1]))==1
    assert local.get(args(m[1])[0])=="u64";terminated=True
   else:
    m=re.fullmatch(r"(\w+):(\w+) = ([A-Za-z0-9_.]+)\(([^()]*)\)(?: (.*))?",line);assert m,line
    var,typ,op,operand,attrs=m.groups();actual=args(operand)
    assert var not in all_defs,(name,var,"duplicate SSA")
    assert all(v in local for v in actual),(name,op,actual)
    if op=="const":
     a=json.loads(attrs);assert not actual and typ in("u64","bool")
     if typ=="u64":assert type(a["value"])is int and 0<=a["value"]<1<<64
    elif op=="call":
     target=json.loads(attrs)["function"];assert target in signatures
     p,r,_=signatures[target];assert [local[v].encode()for v in actual]==list(p) and (typ.encode(),)==tuple(r),(name,target)
    elif op.startswith("compare."):assert len(actual)==2 and local[actual[0]]==local[actual[1]] and typ=="bool"
    elif op in("bool.and","bool.or"):assert len(actual)==2 and typ=="bool"and all(local[v]=="bool"for v in actual)
    elif op=="select":assert len(actual)==3 and local[actual[0]]=="bool"and local[actual[1]]==local[actual[2]]==typ
    else:assert (op.startswith("int.")or op.startswith("bit.")) and typ=="u64"and all(local[v]=="u64"for v in actual),line
    local[var]=typ;all_defs[var]=typ;op_count+=1
  assert terminated,name
 return dict(blocks=len(pars),operations=op_count,edges=edge_count,SSA_definitions=len(all_defs))
def verify(before,after,spec,builder):
 old=spec["whole_before"].encode();new=spec["whole_after"].encode()
 assert pin(old)==spec["before_function"] and pin(new)==spec["after_function"]
 assert before.count(old)==after.count(new)==1
 assert before.replace(old,b"",1)==after.replace(new,b"",1)
 bo=builder.parse_source(before,unit=True);ao=builder.parse_source(after,unit=True)
 name="dropout_saved_failure_source32_r46_v1"
 assert list(bo["definitions"])==list(ao["definitions"])
 assert bo["signatures"]==ao["signatures"]and bo["imports"]==ao["imports"]and bo["exports"]==ao["exports"]and bo["calls"]==ao["calls"]
 assert bo["definitions"][name]==old and ao["definitions"][name]==new
 assert all(bo["definitions"][n]==ao["definitions"][n]for n in bo["definitions"]if n!=name)
 ob,nb=blocks(old),blocks(new)
 assert len(ob)==31 and len(nb)==34 and list(nb)[:31]==list(ob)
 assert set(nb)-set(ob)=={"mish_history_owner","mish_history_source","mish_history_leaf"}
 replacements={
 "owner_structure":(
 b"  branch dr71 cache(owner_structure_s,owner_structure_h,owner_structure_limit,owner_structure_p,owner_structure_index,owner_structure_i) bad(owner_structure_s)\n",
 b"  branch dr71 cache(owner_structure_s,owner_structure_h,owner_structure_limit,owner_structure_p,owner_structure_index,owner_structure_i) mish_history_owner(owner_structure_s,owner_structure_h,owner_structure_limit,owner_structure_i,owner_structure_p,owner_structure_index)\n"),
 "maxpool_previous":(
 b"  branch mp_ok avgpool_cached_kind(mp_s,mp_h,mp_n,mp_p,mp_current,mp_owner,mp_cache) zero()\n",
 b"  branch mp_ok mish_history_source(mp_s,mp_h,mp_n,mp_p,mp_current,mp_owner,mp_cache) zero()\n")}
 for block,b in ob.items():
  if block in replacements:
   a,z=replacements[block];assert b.endswith(a)and nb[block]==b[:-len(a)]+z
  else:assert nb[block]==b,block
 added=b"".join(nb[n]for n in("mish_history_owner","mish_history_source","mish_history_leaf"))
 calls=re.findall(rb'\{"function":"([^"]+)"\}',added)
 assert calls and set(calls)=={b"getw"}
 assert not any(x in added for x in(b"putw",b"opaque.",b"float.",b"alloc",b"release",b"retain"))
 assert b"cache(mho_s,mho_h,mho_limit,mho_p,mho_index,mho_node) bad(mho_s)"in added
 assert b"bindings(mhl_s,mhl_h,mhl_node,mhl_p,mhl_current) bad(mhl_s)"in added
 for off in(64,192,200,240,296,328,360,384,392,664):
  assert ('mho_clean%d_off:u64 = const() {"value":%d}'%(off,off)).encode()in added
  assert ("mho_clean%d:u64 = call(mho_s,mho_clean%d_at)"%(off,off)).encode()in added
 for atom in(
 "compare.eq(mho_kind,mho_three)","compare.eq(mho_union664,mho_zero)",
 "compare.gt(mho_order,mho_zero)","compare.lt(mho_order,mho_birth)","compare.le(mho_birth,mho_clock)",
 "compare.gt(mho_refs,mho_zero)","compare.eq(mho_status,mho_zero)",
 "compare.eq(mhl_node,mhl_current)","compare.eq(mhl_kind,mhl_zero)","compare.eq(mhl_req,mhl_one)",
 "compare.eq(mhl_dtype,mhl_zero)","compare.le(mhl_rank,mhl_four)"):
  assert atom.encode()in added,atom
 typed=typed_edges(new,ao["signatures"])
 return dict(status="PASS_BOUNDED_STATIC_OWNER_AND_QUERY_CONTROL",only_changed_function=name,
  all_original31_blocks_preserved_except_two_final_edges=True,
  new_blocks=3,new_blocks_calls_only_getw=True,original_Saved_private_cache_and_source_binding_checks_preserved=True,
  ABI_imports_exports_calls_unchanged=True,other_functions=len(bo["definitions"])-1,
  typed=typed,before=pin(before),after=pin(after),native_behavior=None)
