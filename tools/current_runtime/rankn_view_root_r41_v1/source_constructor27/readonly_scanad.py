"""Read-only and finite closure proof for the added private-base leaf guard."""
import hashlib
import json
import re

ROOT = "scanad3845_leaf_strict"
EXPECTED_CYCLES = {
 "getw":[["b1","b2"]], "so_uget":[["b1","b2"]],
 "r41_rankn_getw_f64":[["b1","b2"]],
 "ranknmmad3128_shape_equal":[["axis","loop"]],
 "scanad3845_basic":[["roots_candidate","roots_next","roots_scan","roots_validate"]],
 "rankn_geometry_count":[["extent","extent_axis","g46","g59","stride_check"],
  ["g23","prefix","prefix_check","prefix_product","scan","scan_axis"]],
 "native_f32_empty_byte_offset_live":[["dimension","scan"]],
 "native_half_empty_byte_offset_live":[["dimension","scan"]],
}
ALLOWED = {"call","const","select","buffer.load","buffer.len","int.cast",
 "bit.and","bit.or","bit.xor","bool.and","bool.or","bool.not",
 "int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.rem.checked",
 "int.shl.checked","int.shr.checked","compare.eq","compare.ne","compare.lt",
 "compare.le","compare.gt","compare.ge"}

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError("complete private-base read-only guard: "+msg)

def components(edges):
 index={};low={};stack=[];active=set();result=[]
 def visit(n):
  index[n]=low[n]=len(index);stack.append(n);active.add(n)
  for child in edges[n]:
   need(child in edges,"all call/branch destinations defined")
   if child not in index:visit(child);low[n]=min(low[n],low[child])
   elif child in active:low[n]=min(low[n],index[child])
  if low[n]==index[n]:
   block=[]
   while True:
    child=stack.pop();active.remove(child);block.append(child)
    if child==n:break
   if len(block)>1 or n in edges[n]:result.append(sorted(block))
 for n in edges:
  if n not in index:visit(n)
 return sorted(result)

def block(raw,name):
 text=raw.decode();start=text.index("block "+name+"(")
 stop=text.find("\nblock ",start+1)
 if stop<0:stop=text.index("\nend\n",start)
 return text[start:stop+1]

def exact(raw,fragment,label):
 need(raw.count(fragment.encode())==1,label)

def prove(actual,G,D,geometry_pins):
 # The original entire geometry proof is rerun, including all six old loops,
 # Boolean return inventory, call graph, division and field-origin obligations.
 geometry=D.read_only_geometry(actual,G,geometry_pins)
 pending=[ROOT];items={};all_cycles={}
 while pending:
  name=pending.pop()
  if name in items:continue
  need(name in actual,"entire callee present")
  body=actual[name];decl,entry,blocks=G.parse(body);need(decl==name,"exact declaration")
  calls=set();ops=set();edges={}
  for label,(params,lines) in blocks.items():
   for i,line in enumerate(lines):
    m=G.ASSIGN.fullmatch(line)
    if m:
     need(m[3] in ALLOWED,"no mutation, allocation, I/O or unknown instruction: "+name+"/"+m[3])
     ops.add(m[3])
     if m[3]=="call":
      extra=json.loads(m[5]);need(set(extra)=={"function"},"explicit callee only")
      calls.add(extra["function"])
    else:need(i==len(lines)-1 and (G.EDGE.fullmatch(line) or re.fullmatch(r"  ret\(\w+\)\n",line)),"every terminator parsed")
   e=G.EDGE.fullmatch(lines[-1]);edges[label]=[e[1]] if e and e[1] else [e[4],e[6]] if e else []
  cyc=components(edges)
  if cyc:all_cycles[name]=cyc
  items[name]=dict(bytes=len(body),sha256=sha(body),calls=sorted(calls),
                   operations=sorted(ops),cyclic_components=cyc)
  pending.extend(calls)
 need(len(items)==32 and sum(r["bytes"] for r in items.values())==138128,
      "the complete reviewed 32-function actual closure")
 need(not components({n:r["calls"] for n,r in items.items()}),"no recursion")
 need(all_cycles==EXPECTED_CYCLES,"all and only the nine reviewed cyclic components")

 # Exact extra byte-reader declaration inverse; the original eight-iteration
 # proof and all pointer access preconditions are inherited without a new read.
 reader=actual["r41_rankn_getw_f64"];prefix=b"fn r41_rankn_getw_f64("
 need(reader.startswith(prefix) and b"fn getw("+reader[len(prefix):]==actual["getw"],
      "complete added byte reader is original getw with declaration rename only")

 # Shape comparison: root rank is already bounded by geometry before binding.
 shape=actual["ranknmmad3128_shape_equal"]
 need(block(shape,"loop")==(
  "block loop(loop_s:mutbuf,loop_ashape:u64,loop_bshape:u64,loop_rank:u64,loop_axis:u64)\n"
  "  v25:bool = compare.lt(loop_axis,loop_rank)\n"
  "  branch v25 axis(loop_s,loop_ashape,loop_bshape,loop_rank,loop_axis) yes()\n"),"whole shape loop guard")
 for fragment in (
  '  v24:u64 = const() {"value":0}\n  jump loop(begin_s,v22,v23,begin_rank,v24)\n',
  '  v33:u64 = const() {"value":1}\n  v34:u64 = int.add.wrap(axis_axis,v33)\n'
  '  branch v32 loop(axis_s,axis_ashape,axis_bshape,axis_rank,v34) no()\n',
  '  v3:u64 = call(start_s,v1) {"function":"getw"}\n',
  '  branch v21 begin(start_s,start_a,start_b,v3) no()\n'):
  exact(shape,fragment,"whole shape initialization/rank/backedge")

 # Root-retain census: every SCC edge preserves end/index except the one
 # verified +1 backedge. Removing that edge leaves no cyclic component.
 basic=actual["scanad3845_basic"]
 _,_,bb=G.parse(basic);cyc=set(EXPECTED_CYCLES["scanad3845_basic"][0]);cut={}
 for n in cyc:
  raw=block(basic,n);m=re.match(r"block \w+\(([^)]*)\)",raw)
  params=[x.split(":")[0] for x in m[1].split(",")]
  need(len(params)>=10,"complete census parameter tuple")
  last=bb[n][1][-1];e=G.EDGE.fullmatch(last);targets=[]
  if e[1]:targets=[(e[1],e[2])]
  else:targets=[(e[4],e[5]),(e[6],e[7])]
  cut[n]=[]
  for dest,argtext in targets:
   if dest not in cyc:continue
   argv=argtext.split(",") if argtext else []
   need(argv[:8]==params[:8],"all census identities, handles and end preserved")
   wanted="rn_next" if n=="roots_next" and dest=="roots_scan" else params[8]
   need(argv[8]==wanted,"only one +1 progress update")
   if not(n=="roots_next" and dest=="roots_scan"):cut[n].append(dest)
 need(not components(cut),"every census iteration is acyclic after cutting sole progress backedge")
 need(block(basic,"roots_next")==(
  "block roots_next(rn_s:mutbuf,rn_node:u64,rn_expected:u64,rn_generation:u64,rn_storage:u64,rn_version:u64,rn_counter:u64,rn_end:u64,rn_index:u64,rn_count:u64)\n"
  '  rn_one:u64 = const() {"value":1}\n'
  "  rn_next:u64 = int.add.wrap(rn_index,rn_one)\n"
  "  jump roots_scan(rn_s,rn_node,rn_expected,rn_generation,rn_storage,rn_version,rn_counter,rn_end,rn_next,rn_count)\n"),"whole census progress block")
 for fragment in (
  "  rt_more:bool = compare.lt(rt_index,rt_end)\n",
  '  rp_one:u64 = const() {"value":1}\n  rp_zero:u64 = const() {"value":0}\n'
  "  jump roots_scan(rp_s,rp_node,rp_expected,rp_generation,rp_storage,rp_version_handle,rp_counter,rp_end,rp_one,rp_zero)\n",
  '  rc_eight:u64 = const() {"value":8}\n'
  '  rc_end:u64 = call(rc_s,rc_eight) {"function":"r41_rankn_getw_f64"}\n'):
  exact(basic,fragment,"census initialization, bound and strict condition")
 # No other entry can bypass roots_prepare: inspect all parsed CFG edges.
 incoming=[]
 for n,(_,lines) in bb.items():
  e=G.EDGE.fullmatch(lines[-1])
  if e:
   dests=[e[1]] if e[1] else [e[4],e[6]]
   if "roots_scan" in dests:incoming.append(n)
 need(sorted(incoming)==["roots_next","roots_prepare"],"all census entries accounted for")

 # Checked arithmetic newly reached by this closure has fixed nonzero width.
 # All remaining division/shift operations are in the old complete geometry
 # closure or the exact declaration-only byte-reader alias.
 geo=actual["scanad3845_geometry"]
 for fragment in (
  '  v21:u64 = const() {"value":64}\n  v22:bool = compare.le(v20,v21)\n'
  "  branch v22 g23(s_g19,node_g19,p_g19,v20) bad()\n",
  '  v360:u64 = const() {"value":6}\n  v361:bool = compare.le(v359,v360)\n'
  '  v362:u64 = const() {"value":3}\n  v363:bool = compare.ne(v359,v362)\n'
  "  v364:bool = bool.and(v361,v363)\n"
  "  branch v364 g365(s_data,node_data,p_data,rank_data,v359) bad()\n",
  '  v366:u64 = call(dtype_g365) {"function":"dtype_width"}\n'):
  exact(geo,fragment,"whole rank/dtype guard and width origin")
 checked={}
 for name in items:
  lines=[line for line in actual[name].decode().splitlines()
         if any(op in line for op in ("int.div.checked","int.rem.checked","int.shl.checked","int.shr.checked"))]
  if lines:checked[name]=lines
 old_names=set(geometry["complete_read_only_closure"])
 need(set(checked)-old_names=={"scanad3845_geometry","r41_rankn_getw_f64","native_softmin_protocol_public_count"},"all newly reached checked arithmetic accounted for")
 need(checked["native_softmin_protocol_public_count"]==["  v6:u64 = int.shr.checked(v4,v5)"],"the whole extra public-count checked operator inventory")
 exact(actual["native_softmin_protocol_public_count"],'  v5:u64 = const() {"value":32}\n  v6:u64 = int.shr.checked(v4,v5)\n',"public-count shift is the constant32 in the same block")
 need(checked["scanad3845_geometry"]==[
  "  v407:u64 = int.rem.checked(v404,width_g398)",
  "  v410:u64 = int.rem.checked(v401,width_g398)",
  "  v438:u64 = int.div.checked(length_g435,width_g435)",
  "  v439:u64 = int.div.checked(offset_g435,width_g435)"],"all four new width denominators")
 for value in (0,1,2,4,5,6):
  vm=G.GuardVM(actual);need(vm.run("dtype_width",(value,)) in(1,2,4,8),"all guarded dtypes have positive width")
 # Whole leaf-strict return inventory is literal 0 or select(bool,1,0).
 leaf=actual[ROOT]
 need(set(G.parse(leaf)[2])=={"start","state","no"},"entire leaf-strict block set")
 for fragment in (
  '  a14:u64 = const() {"value":1}\n  a15:u64 = const() {"value":0}\n'
  "  a16:u64 = select(a13,a14,a15)\n  ret(a16)\n",
  'block no()\n  a17:u64 = const() {"value":0}\n  ret(a17)\n'):
  exact(leaf,fragment,"all Boolean return paths")
 need(len(re.findall(rb"(?m)^  ret\(",leaf))==2,"no other leaf-strict return")
 return dict(schema="heptatorch.root64.private-guard-readonly-closure.v1",
  complete_functions=items,function_count=32,source_bytes=138128,call_graph_acyclic=True,
  complete_cyclic_components=all_cycles,old_geometry_proof=geometry,
  byte_reader_full_declaration_inverse=True,
  termination=dict(byte_readers="8 iterations",shape_equal="axis starts0; +1; axis<root_rank<=64",
   root_census="index starts1; sole +1 backedge; index<state[8]<=65536; no wrap",
   original_geometry="unchanged complete six-loop proof; original rank0..4"),
  required_original_owner_domain=dict(complete_state_and_backing_tables=True,
   descriptor_count_min=1,descriptor_count_max=65536,original_root_rank_min=0,original_root_rank_max=4,
   all_referenced_descriptor_and_backing_rows_valid=True),
  checked_arithmetic=checked,state_writes=0,allocation=0,external_calls=0,
  complete_abstract_result=[0,1],native_execution_performed=False,numerical_qualification_transferred=False)
