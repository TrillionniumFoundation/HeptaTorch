"""Explicit frozen joint-v6 constructor/ViewInfo source additions.
Every original27 root, original owner field and original guard budget remains.
"""
from pathlib import Path
import hashlib,json,re
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError("joint-v6 constructor/viewinfo domain: "+m)
def identity(b):return dict(bytes=len(b),sha256=sha(b))
def block(body,name):
 found=re.findall(rb"^block "+name.encode()+rb"\([^\n]*\)\n.*?(?=^block |^end\n)",body,re.M|re.S)
 need(len(found)==1,"one complete block "+name);return found[0]
def inverse(old,new,reason):
 return dict(original=identity(old),actual=identity(new),edits=[dict(old=old.decode(),new=new.decode())],
  whole_body_inverse_exact=True,whole_forward_round_trip_exact=True,reason=reason)
def projection(body,name,callee):
 old=block(body,name);header=old.splitlines(True)[0]
 params=re.fullmatch(rb"block \w+\((.*)\)\n",header)[1]
 names=[p.split(b":")[0]for p in params.split(b",")if p]
 new=header+b'  proof_return:u64 = call('+b",".join(names)+b') {"function":"'+callee.encode()+b'"}\n  ret(proof_return)\n'
 need(body.count(old)==1,"unique proof block cutpoint")
 out=body.replace(old,new,1)
 need(out.count(new)==1 and out.replace(new,old,1)==body,"whole proof cutpoint inverse")
 return out,dict(before=old.decode(),after=new.decode(),whole_inverse_exact=True,
  synthetic_source_projection_not_native_source=True,actual=identity(body),projection=identity(out))

def geometry_delta(actual,historical,previous,G,old_pins,joint_pins):
 """The original read-only inventory remains authoritative; two new dtype
 selectors return exactly the original width4 on the original dtype0 domain."""
 current={k:dict(v)if isinstance(v,dict)else v for k,v in old_pins.items()}
 changes={}
 allowed={"geometry":{"dtype_width"},"private_chain":{"rankn_adview_common_private_base","strided60015_header"},
          "changed_and_aliases":{"to_view_base_node","to_view_base_release"}}
 for group in allowed:
  for name,pin in old_pins[group].items():
   if group=="private_chain"and name=="private_tensor":continue
   need(name in previous and sha(previous[name])==pin,"whole separately preserved previous pinned body "+name)
   if sha(actual[name])!=pin:
    need(name in allowed[group] and sha(actual[name])==joint_pins["current"][name],"explicit changed helper "+name)
    changes[name]=inverse(previous[name],actual[name],"complete newly admitted helper body")
    current[group][name]=sha(actual[name])
 need(set(changes)==set().union(*allowed.values()),"all and only five new pinned helper bodies")
 vm=G.GuardVM(actual,inline={"dtype_width"})
 need(vm.run("dtype_width",(0,))==4,"actual F32 element width remains4")
 old=G.GuardVM(historical,inline={"dtype_width"})
 need(old.run("dtype_width",(0,))==4,"whole canonical F32 width")
 return current,dict(complete_previous_pins=old_pins,explicit_new_helper_inverses=changes,
  original_F32_width=dict(actual=vm.evidence(),historical=old.evidence(),width=4),
  all_other_original_private_and_geometry_body_pins_preserved=True)

def readonly_leaf(actual,G,pins):
 expected=pins["leaf_closure"];pending=["scanad3845_leaf_strict"];seen=set();definitions={};cycles={}
 allowed={"call","const","select","buffer.load","int.cast","bit.and","bit.or","bool.and","bool.or",
 "int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.rem.checked",
 "int.shl.checked","int.shr.checked","compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge"}
 while pending:
  name=pending.pop()
  if name in seen:continue
  seen.add(name);need(name in actual and name in expected and sha(actual[name])==expected[name],
   "complete additional read-only source body "+name)
  parsed,entry,blocks=G.parse(actual[name]);need(parsed==name,"actual declaration")
  calls=[];ops=set();edges={}
  for label,(_,lines)in blocks.items():
   for i,line in enumerate(lines):
    m=G.ASSIGN.fullmatch(line)
    if m:
     need(m[3]in allowed,"unadmitted state mutation or operation "+m[3]);ops.add(m[3])
     if m[3]=="call":
      extra=json.loads(m[5]);need(set(extra)=={"function"},"one exact callee");calls.append(extra["function"])
    else:need(i==len(lines)-1 and(G.EDGE.fullmatch(line)or re.fullmatch(r"  ret\(\w+\)\n",line)),
      "all read-only instructions parsed")
   edge=G.EDGE.fullmatch(lines[-1]);edges[label]=([edge[1]]if edge and edge[1]else[edge[4],edge[6]]if edge else[])
  definitions[name]=dict(sha256=sha(actual[name]),calls=sorted(set(calls)),operations=sorted(ops))
  pending.extend(calls)
  index={};low={};stack=[];active=set();components=[]
  def visit(v):
   index[v]=low[v]=len(index);stack.append(v);active.add(v)
   for w in edges[v]:
    need(w in blocks,"defined read-only edge")
    if w not in index:visit(w);low[v]=min(low[v],low[w])
    elif w in active:low[v]=min(low[v],index[w])
   if low[v]==index[v]:
    comp=[]
    while True:
     w=stack.pop();active.remove(w);comp.append(w)
     if w==v:break
    if len(comp)>1 or v in edges[v]:components.append(sorted(comp))
  for v in edges:
   if v not in index:visit(v)
  if components:cycles[name]=sorted(components)
 need(seen==set(expected),"every additional leaf callee present, none omitted")
 def acyclic(n,active,done):
  need(n not in active,"no read-only recursion")
  if n in done:return
  for child in definitions[n]["calls"]:acyclic(child,active|{n},done)
  done.add(n)
 acyclic("scanad3845_leaf_strict",set(),set())
 expected_cycles={
 "getw":[["b1","b2"]],"so_uget":[["b1","b2"]],
 "native_f32_empty_byte_offset_live":[["dimension","scan"]],
 "native_half_empty_byte_offset_live":[["dimension","scan"]],
 "rankn_geometry_count":[["extent","extent_axis","g46","g59","stride_check"],
 ["g23","prefix","prefix_check","prefix_product","scan","scan_axis"]],
 "ranknmmad3128_shape_equal":[["axis","loop"]],
 "scanad3845_basic":[["roots_candidate","roots_next","roots_scan","roots_validate"]]}
 need(cycles==expected_cycles,"all and only original six plus two explicitly proved loops")
 shape=actual["ranknmmad3128_shape_equal"];basic=actual["scanad3845_basic"]
 shape_facts=[
 b'  v24:u64 = const() {"value":0}\n  jump loop(begin_s,v22,v23,begin_rank,v24)\n',
 b'  v25:bool = compare.lt(loop_axis,loop_rank)\n',
 b'  v33:u64 = const() {"value":1}\n  v34:u64 = int.add.wrap(axis_axis,v33)\n'
 b'  branch v32 loop(axis_s,axis_ashape,axis_bshape,axis_rank,v34) no()\n']
 root_facts=[
 b'  rc_eight:u64 = const() {"value":8}\n  rc_end:u64 = call(rc_s,rc_eight) {"function":"getw"}\n',
 b'  rp_one:u64 = const() {"value":1}\n  rp_zero:u64 = const() {"value":0}\n'
 b'  jump roots_scan(rp_s,rp_node,rp_expected,rp_generation,rp_storage,rp_version_handle,rp_counter,rp_end,rp_one,rp_zero)\n',
 b'  rt_more:bool = compare.lt(rt_index,rt_end)\n',
 b'  rn_one:u64 = const() {"value":1}\n  rn_next:u64 = int.add.wrap(rn_index,rn_one)\n'
 b'  jump roots_scan(rn_s,rn_node,rn_expected,rn_generation,rn_storage,rn_version,rn_counter,rn_end,rn_next,rn_count)\n']
 need(all(shape.count(x)==1 for x in shape_facts),"whole rank0..4 shape-loop induction")
 need(all(basic.count(x)==1 for x in root_facts),"whole1..next root-loop induction")
 # All new strict-helper return paths are tested over complete equivalence
 # classes. The two opaque fields occur only in a zero/nonzero OR test.
 strict=actual["scanad3845_leaf_strict"].decode()
 region=('  a7:u64 = call(state_s,a6) {"function":"getw"}\n'
 '  a8:u64 = const() {"value":296}\n'
 '  a9:u64 = int.add.wrap(a4,a8)\n'
 '  a10:u64 = call(state_s,a9) {"function":"getw"}\n'
 '  a11:u64 = bit.or(a7,a10)\n')
 need(strict.count(region)==1,"complete two-field def-use source region")
 for name in("a7","a10"):need(not re.search(r"\b"+name+r"\b",strict.replace(region,"")),"no hidden field use")
 traces=[];state=G.Symbol("whole-original-state");node=G.Symbol("original-node",maximum=65535)
 pointer=G.Symbol("original-full-descriptor",minimum=1,maximum=G.U64_MAX-672)
 for body_return in(0,1):
  for bits in range(4):
   def ptr(args):need(args==(state,node),"same original node");return pointer
   def word(args):
    need(args[0]==state and args[1]in(G.add(pointer,176),G.add(pointer,296)),"only the two strict fields")
    return (bits>>(0 if args[1]==G.add(pointer,176)else 1))&1
   def leaf(args):need(args==(state,node),"same complete read-only leaf input");return body_return
   vm=G.GuardVM(actual,inline={"scanad3845_leaf_strict"},readers={"dptr":ptr,"getw":word},
    delegates={"scanad3845_leaf_body":leaf})
   value=vm.run("scanad3845_leaf_strict",(state,node));need(value in(0,1),"all returns Boolean")
   traces.append(dict(body_return_class=body_return,field_zero_nonzero_class=bits,value=value,evidence=vm.evidence()))
 return dict(complete_read_only_closure=definitions,complete_cyclic_block_components=cycles,
  original_geometry_six_loop_obligations_still_required=True,
  additional_shape_loop=dict(whole_source_obligations=[x.decode()for x in shape_facts],
   invariant="0<=axis<=rank<=4; every backedge increments1",ranking_function="rank-axis",maximum_iterations=4),
  additional_root_loop=dict(whole_source_obligations=[x.decode()for x in root_facts],
   invariant="1<=index<=next<=65536; every backedge increments1",ranking_function="next-index",maximum_iterations=65535),
  original_full84word_owner_rank_and_highwater_bounds_required=True,
  complete_return_classes=traces,all_nonzero_word_values_covered=True,state_writes=0,
  external_calls=0,call_graph_acyclic=True,result_abstract_domain=[0,1],
  abstract_success_not_assumed=True,guard_language_and_budgets_unchanged=True)

def view_inverses(actual,historical):
 result={}
 name="to_view_base_node";raw=actual[name];old=historical[name]
 begin=b'  branch v85 b11(v80) component_select(v80,v82,v83,v84)\n'
 end=b'block b11(v91:mutbuf)\n'
 need(raw.count(begin)==raw.count(end)==1,"one complete complex component insertion")
 region=raw[raw.index(begin):raw.index(end)]
 recovered=raw.replace(region,b'  branch v85 b11(v80) b12(v80,v82,v83,v84)\n',1)
 need(recovered.count(b'"function":"rankn_adview_common_private_base"')==1,"one old private boundary")
 recovered=recovered.replace(b'"function":"rankn_adview_common_private_base"',b'"function":"private_tensor"',1)
 need(recovered==old,"every original to_view_base_node byte recovered")
 result[name]=dict(inverse(old,raw,"original body plus explicit read-only flags5 component branch"),
  removed_actual_region=region.decode(),actual_sha256=sha(raw),historical_sha256=sha(old),
  all_other_instructions_and_old_writes_unchanged=True,
  complete_original_instructions_preserved_after_explicit_guard_and_alias_inverse=True)
 name="to_view_base_release";raw=actual[name];old=historical[name];r=raw
 edits=[
 (b',ng_root_b0:u64',b'',2),(b',ng_root_b2:u64',b'',1),(b',ng_root_b10:u64',b'',1),
 (b'b2(v0,v2,ng_root_b0)',b'b2(v0,v2)',1),
 (b'b10(v11,v13,ng_root_b2)',b'b10(v11,v13)',1)]
 for before,after,count in edits:
  need(r.count(before)==count,"complete ng_root parameter propagation");r=r.replace(before,after)
 begin=b'  ng_pre_zero:u64 = const() {"value":0}\n';end=b'block b11(v76:mutbuf,v78:u64,v79:u64,v80:u64)\n'
 old_begin=b'  v73:u64 = call(v62,v69,v72) {"function":"private_tensor"}\n'
 need(r.count(begin)==r.count(end)==old.count(old_begin)==old.count(end)==1,"one entire release dispatcher")
 region=r[r.index(begin):r.index(end)];old_region=old[old.index(old_begin):old.index(end)]
 r=r.replace(region,old_region,1);need(r==old,"every original release instruction and write recovered")
 result[name]=dict(inverse(old,raw,"three-argument release with complete legacy/private dispatch inverse"),
  parameter_edits=[dict(before=x.decode(),after=y.decode(),count=c)for x,y,c in edits],
  actual_dispatch=region.decode(),original_dispatch=old_region.decode(),
  actual_sha256=sha(raw),historical_sha256=sha(old),
  all_other_instructions_and_old_writes_unchanged=True,
  complete_original_instructions_preserved_after_explicit_parameter_and_dispatch_inverse=True)
 return result

def view_prefix_proofs(actual,historical,previous,G):
 s=G.Symbol("original-state");node=G.Symbol("original-view-node",minimum=1,maximum=65535)
 p=G.Symbol("original-view-descriptor",minimum=1,maximum=G.U64_MAX-672)
 base=G.Symbol("original-base-node",minimum=1,maximum=65535)
 bp=G.Symbol("original-base-descriptor",minimum=1,maximum=G.U64_MAX-672)
 inc=G.Symbol("original-base-incarnation",minimum=1)
 out=G.Symbol("opaque-original-continuation-return")
 caller_names=sorted(n for n,b in actual.items()if b'"function":"to_view_base_release"'in b)
 need(caller_names==["tad218_previous_tensor_row_release","tb221_previous_tensor_row_release","ua2019_tensor_row_release"],
  "all actual release callers inventoried")
 callers=[]
 for name in caller_names:
  raw=actual[name];old=previous[name]
  cut,receipt=projection(raw,"b0","proof_caller_continuation")
  for is_null in(False,True):
   for flags in(0,1,3):
    n=0 if is_null else node;seen=[]
    def ptr(args):need(args==(s,n)and not is_null,"same nonnull original view");return p
    def word(args):
     need(args[0]==s and isinstance(args[1],G.Symbol)and args[1].name==p.name,"complete original view read")
     field=args[1].offset
     need(field in(0,576,664),"only original rank/dtype/ViewInfo marker read")
     return G.Symbol("original-rank",maximum=4)if field==0 else 0 if field==576 else flags
    def frontier(args):
     need(args==(s,n,0),"new third argument is exactly zero on the complete original domain")
     seen.append(args);return out
    vm=G.GuardVM({name:cut},inline={name},readers={"dptr":ptr,"getw":word},
     delegates={"proof_caller_continuation":frontier})
    need(vm.run(name,(s,n))==out and len(seen)==1,"actual whole added caller prefix")
    callers.append(dict(caller=name,node_is_null=is_null,ViewInfo_marker=flags,ng_root=0,evidence=vm.evidence(),cutpoint=receipt))
  suffix=raw[raw.index(b"block b0("):]
  restored=old.splitlines(True)[0]+suffix
  for before,after in(
   (b",ng_root_b0:u64",b""),(b",ng_root_b2:u64",b""),(b",ng_root_b3:u64",b""),
   (b"b2(v0,v1,v2,ng_root_b0)",b"b2(v0,v1,v2)"),
   (b"b3(v8,v9,ng_root_b2)",b"b3(v8,v9)"),
   (b"call(v18,v19,ng_root_b3)",b"call(v18,v19)")):
   need(restored.count(before)==1,"one complete caller argument propagation");restored=restored.replace(before,after,1)
  need(restored==old,"entire original caller continuation unchanged")
 component,component_cut=projection(actual["to_view_base_node"],"b12","proof_component_old")
 component_rows=[]
 for flags in(0,1,3):
  def read(args):need(args==(s,G.add(p,664)),"same original ViewInfo marker");return flags
  def frontier(args):need(args==(s,p,base,bp),"all four original component continuation arguments");return out
  vm=G.GuardVM({"to_view_base_node":component},inline={"to_view_base_node"},readers={"getw":read},
   delegates={"proof_component_old":frontier})
  need(vm.run("to_view_base_node",(s,p,base,bp),entry="component_select")==out,
   "all original markers bypass only the new complex branch")
  component_rows.append(dict(marker=flags,evidence=vm.evidence()))
 release,release_cut=projection(actual["to_view_base_release"],"ng_join","proof_release_old")
 release_rows=[]
 for present in(False,True):
  previous_return=bp if present else 0;seen=[]
  def read(args):
   need(args[0]==s and args[1]in(G.add(p,640),G.add(p,648)),"same original root identity fields")
   return base if args[1]==G.add(p,640)else inc
  def private(args):need(args==(s,base,inc),"all old private lookup arguments");seen.append(args);return previous_return
  def frontier(args):need(args==(s,p,base,previous_return),"same original release continuation tuple");return out
  vm=G.GuardVM({"to_view_base_release":release},inline={"to_view_base_release"},readers={"getw":read},
   delegates={"rankn_adview_common_private_base":private,"proof_release_old":frontier})
  need(vm.run("to_view_base_release",(s,p,0),entry="b10")==out and len(seen)==1,
   "proven zero third argument reaches exact original private boundary")
  release_rows.append(dict(historical_private_result_nonzero=present,evidence=vm.evidence()))
 return dict(all_original_markers=[0,1,3],original_rank_bounds=[0,4],original_dtype=0,
  all_actual_release_callers=caller_names,complete_added_caller_prefixes=callers,
  ng_root_is_zero_from_actual_callers_not_assumed=True,
  actual_component_prefix=dict(cutpoint=component_cut,partitions=component_rows),
  actual_release_prefix=dict(cutpoint=release_cut,partitions=release_rows),
  original_private_result_equivalence_required=True,
  every_original_continuation_instruction_and_write_retained=True,
  no_complex_flag5_or_new_F64_flag9_input_in_original_domain=True,
  new_native_branches_not_removed_from_source=True,source_admission_only=True)

def linear_admission(actual,historical,payload):
 proof=json.loads(payload["linear/proof.json"])
 helper=payload["linear/command_delta.py"];normalized=payload["linear/normalized-linear.hepta"]
 source=payload["pytorch_session_oracle.py"]
 need(len(helper)==5532 and sha(helper)=="44d80f56a9666ab9ca546c80df945567b144b314dbabb40747da15be229b8ddf",
  "complete independently executed linear proof source")
 need(len(payload["linear/proof.json"])==5658 and sha(payload["linear/proof.json"])=="15e7b3809a4d5c401188f154e3507fd396b75dd42bdaf1aa0f0981355e9cee20",
  "complete already executed frozen linear proof")
 need(proof["status"]=="PASS_CURRENT_LINEAR_SOURCE_ON_EXACT_ORIGINAL35_MATRIX_DOMAIN"
  and proof["whole_source_inverse_exact"]and proof["whole_source_forward_round_trip_exact"],
  "complete linear source proof endpoint")
 need(sha(actual["linear"])==proof["actual_sha256"]and historical["linear"]==normalized
  and sha(normalized)==proof["canonical_sha256"],"exact actual and entire canonical linear source")
 need(sha(source)==proof["original_session_source_sha256"],"entire unchanged original session cases")
 need(proof["original_linear_calls"]==48 and proof["original_iterations"]==24
  and proof["required_actual_input_dtype"]==0 and proof["required_actual_input_rank"]==2
  and proof["required_actual_network_matrix_shapes"]==[[6,2],[6,4]]
  and proof["original_all48_actual_linear_matrix_inputs_must_be_physically_checked"],
  "all exact original linear obligations")
 need(sha(actual["linear_bias_output_version"])==proof["unchanged_bias_version_helper_sha256"]
  and actual["linear_bias_output_version"]==historical["linear_bias_output_version"],
  "entire original version helper")
 return dict(already_executed_source_proof=proof,source_proof_and_helper_bound_exactly=True,
  frozen_result_reused_only_for_identical_actual_source=True,
  original_all35_and6344_physical_frame_checks_still_required=True,
  additional_all48_physical_matrix_inputs_required=True,
  actual_current_journals_not_yet_observed_by_source_gate=True,numerical_qualification_transferred=False)

def root_retain_domain(actual,historical,G):
 name="to_view_root_retain";raw=actual[name];old=historical[name]
 head=raw[:raw.index(b"block b0(")]
 tail_at=b'  ng_end_zero:u64 = const() {"value":0}\n'
 need(raw.count(tail_at)==1,"one entire added root-retain tail")
 tail=raw[raw.index(tail_at):-4]
 middle=raw[raw.index(b"block b0("):raw.index(tail_at)]
 # Only block parameters and edge argument lists may carry the new word.
 # It is neither assigned nor used by an old instruction or call.
 declarations=[]
 for line in middle.splitlines(True):
  tokens=re.findall(rb"\bng_b[0-9]+\b",line)
  if tokens:
   need(line.startswith(b"block ")or line.startswith(b"  branch ")or line.startswith(b"  jump "),
    "no new state word participates in any old instruction")
   if line.startswith(b"block "):
    label=re.match(rb"block (b[0-9]+)",line)[1]
    need(tokens==[b"ng_"+label] and line.endswith(b",ng_"+label+b":u64)\n"),"exact appended block parameter")
    declarations.append(label.decode())
   else:
    need(all(x==tokens[0]for x in tokens),"same inherited word on every edge")
 normalized=re.sub(rb",ng_b[0-9]+(?::u64)?",b"",middle)
 restored=old.splitlines(True)[0]+normalized+b"  ret(v317)\nend\n"
 need(restored==old,"every original root-retain instruction, edge and write byte exact")
 old_name,old_entry,old_blocks=G.parse(old)
 need(set(declarations)==set(old_blocks),"all old blocks retain the same added word")
 for label,(_,lines)in G.parse(raw)[2].items():
  if label not in old_blocks:continue
  token="ng_"+label
  for line in lines:
   if re.search(r"\bng_b[0-9]+\b",line):
    if label=="b33" and line.startswith(("  ng_end_","  branch ng_end_")):continue
    need(line.startswith(("  jump ","  branch "))and set(re.findall(r"\bng_b[0-9]+\b",line))=={token},
     "the zero inheritance word is never changed on any old edge")
 need(b'  v317:u64 = const() {"value":1}\n' in block(old,"b33"),"original final return is literal one")
 cut,receipt=projection(raw,"b0","proof_old_retain")
 state=G.Symbol("original-state");result=G.Symbol("original-new-view");parent=G.Symbol("original-parent")
 pointer=G.Symbol("original-parent-descriptor",minimum=1,maximum=G.U64_MAX-672)
 output=G.Symbol("original-continuation-return");rows=[]
 for flags in(0,1,3):
  calls=[]
  def ptr(args):need(args==(state,parent),"original parent descriptor");return pointer
  def read(args):
   need(args[0]==state and args[1]in(4080,G.add(pointer,664)),"only original parent flags and explicit session mode")
   return 0 if args[1]==4080 else flags
  def old_cont(args):need(args==(state,result,parent,0),"same three original arguments and proved zero inheritance word");calls.append(args);return output
  vm=G.GuardVM({name:cut},inline={name},readers={"dptr":ptr,"getw":read},delegates={"proof_old_retain":old_cont})
  need(vm.run(name,(state,result,parent))==output and len(calls)==1,"whole actual root-retain prefix on every original flag")
  rows.append(dict(parent_ViewInfo_marker=flags,gradient_mode_disabled=0,evidence=vm.evidence()))
 tail_header=(b"fn to_view_root_retain(v307:mutbuf,v310:u64,v311:u64,ng_b33:u64,v317:u64) -> (u64) effects(read,write,trap) entry(proof_tail)\n"
 b"block proof_tail(v307:mutbuf,v310:u64,v311:u64,ng_b33:u64,v317:u64)\n")
 tail_projection=tail_header+tail+b"end\n"
 vm=G.GuardVM({name:tail_projection},inline={name})
 need(vm.run(name,(state,G.Symbol("original-output-pointer"),pointer,0,1))==1 and vm.calls==[],
  "all old successful writes followed by the identical return, no added reads/writes/calls")
 # The actual command dispatcher reaches the legacy session dispatcher for
 # every original opcode, including rejected0; opcode60130 cannot be selected.
 command,command_cut=projection(actual["command"],"session_mode_command","proof_original_mode_continuation")
 r=G.Symbol("original-request");o=G.Symbol("original-response");rec=G.Symbol("original-record")
 at=G.Symbol("original-output-offset");floor=G.Symbol("original-floor");dispatch=[]
 for opcode in range(57):
  seen=[]
  def request(args):need(args==(r,rec),"only actual command opcode");return opcode
  def continuation(args):
   need(args==(r,o,state,rec,at,floor),"entire original command arguments unchanged");seen.append(args);return output
  check=G.GuardVM({"command":command},inline={"command"},readers={"getr":request},
   delegates={"proof_original_mode_continuation":continuation})
  need(check.run("command",(r,o,state,rec,at,floor))==output and len(seen)==1,
   "every original0..56 opcode bypasses new gradient-mode setter")
  dispatch.append(dict(opcode=opcode,evidence=check.evidence()))
 setter_callers=sorted(n for n,b in actual.items()if b'"function":"runtime_grad_mode_command_v1"'in b)
 need(setter_callers==["command"],"entire3950-definition direct setter call inventory")
 return dict(whole_root_inverse=inverse(old,raw,"complete component/gradient-mode/multiview source additions"),
  actual_sha256=sha(raw),historical_sha256=sha(old),whole_body_inverse_exact=True,
  all_other_instructions_and_old_writes_unchanged=True,
  complete_original_instructions_preserved_after_explicit_guard_parameter_and_tail_inverse=True,
  added_prefix=head.decode(),added_tail=tail.decode(),all_old_block_parameter_propagation=declarations,
  zero_word_propagated_on_every_original_edge=True,original_prefix_partitions=rows,prefix_cutpoint=receipt,
  added_tail_projection=dict(source=tail_projection.decode(),actual_region=tail.decode(),
   every_actual_tail_instruction_preserved=True,synthetic_source_projection_not_native_source=True,evidence=vm.evidence()),
  command_mode_dispatch=dict(all_original57_opcode_partitions=dispatch,cutpoint=command_cut,
   only_native_setter_callers=setter_callers,setter_opcode=60130),
  mandatory_current_physical_domain=dict(all35_journals=True,all6344_frames=True,
   every_live_owner_gradient_mode_word4080=0,all_actual_wire_opcodes_within_original0_56=True,
   all_original84word_markers_in=[0,1,3]),
  no_mode_or_original_journal_observation_claimed_by_source_gate=True)

def probability_source_addition(old,derived,actual,previous):
 edits=[
 ("fields={0:2,304:1,576:0}",
  "fields={0:2,304:1,576:0,8:guard.Symbol('original-rank2-positive-count',minimum=1,maximum=12),96:guard.Symbol('original-rank2-positive-extent0',minimum=1,maximum=4),104:guard.Symbol('original-rank2-positive-extent1',minimum=1,maximum=4)}"),
 ("inline={'cross_entropy_probs','valid_f32','valid','rankn_previous_valid','tensor_dtype'},",
  "inline={'cross_entropy_probs','valid_f32','valid','rankn_previous_valid','tensor_dtype','resize_inplace_geometry_admit_v1'},")]
 text=old.decode()
 for a,b in edits:need(text.count(a)==1 and b not in text,"one explicit probability geometry extension");text=text.replace(a,b,1)
 need(text.encode()==derived,"entire original probability proof preserved with only complete extra geometry execution")
 reverse=derived.decode()
 for a,b in reversed(edits):need(reverse.count(b)==1,"unique inverse probability addition");reverse=reverse.replace(b,a,1)
 need(reverse.encode()==old,"every original probability predicate and all five controls retained byte exactly")
 need(sha(actual["valid"])=="9d69519ecdcba64c13aa5b7bd53ffd5c7de263da669ae770a42db1eca1e1d504"
  and sha(actual["resize_inplace_geometry_admit_v1"])=="ed7f03853fa8135d1f38c5fe23581bc62b7f00fecbec6f8253bf53d41f7ddeb6",
  "whole actual changed validator and complete new geometry helper")
 return dict(whole_proof_source_inverse=inverse(old,derived,"execute complete additional resize geometry helper"),
  original_probability_guard_and_control_predicates_unchanged=True,original_bounds=dict(max_steps=4096,maximum_leaves=64,maximum_attempts=255),
  complete_actual_valid_inverse=inverse(previous["valid"],actual["valid"],"additional nonnegative extent validation"),
  complete_actual_geometry_source=actual["resize_inplace_geometry_admit_v1"].decode(),
  original_source_censused_shapes=[[3,4],[1,3]],all_source_censused_counts_positive_at_most12=True,
  all_source_censused_extents_positive_at_most4=True,additional_geometry_loop_executes_for_both_complete_rank2_inputs=True,
  no_dtype_or_shape_or_count_expected_value_changed=True)
