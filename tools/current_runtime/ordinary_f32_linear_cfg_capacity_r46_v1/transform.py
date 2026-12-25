import re
FUNCTION="linear"
OWNER="scan3920v1_20"
ROOTS=("b0","b1","b4","b5","b11")
REMOVED=("b2","b6","b13")
REPLACEMENTS={
 "b0":("  branch v6 b2(v0,v1,v2,v3,v6) b1(v0,v1,v2,v3)","  branch v6 b3(v0) b1(v0,v1,v2,v3)"),
 "b1":("  jump b2(v7,v8,v9,v10,v19)","  branch v19 b3(v7) b4(v7,v8,v9,v10)"),
 "b4":("  branch v33 b6(v24,v25,v26,v27,v29,v30,v31,v33) b5(v24,v25,v26,v27,v29,v30,v31)","  branch v33 b7(v24) b5(v24,v25,v26,v27,v29,v30,v31)"),
 "b5":("  jump b6(v34,v35,v36,v37,v38,v39,v40,v52)","  branch v52 b7(v34) b8(v34,v35,v36,v37,v38,v39,v40)"),
 "b11":("  branch v118 b13(v99) b15(v99,v100,v101,v102)","  branch v118 b3(v99) b15(v99,v100,v101,v102)")
}
def _whole(header,rows):
 return header+"\n"+"\n".join("\n".join(lines)for name,params,lines in rows)+"\nend\n"
def _successors(lines):
 return [m[1]for m in re.finditer(r"(\w+)\(([^()]*)\)",lines[-1])] if not lines[-1].startswith("  ret(") else []
def _normalized(model,blocks,term,allowed,assumptions,active=()):
 def edge(row,conditions):
  name,args=row
  if name not in allowed:return ["jump",name,args]
  assert name not in active,("nonterminating transparent CFG",name)
  params,lines=blocks[name];events=[]
  child=model.execute(params,lines,args,events)
  assert events==[],("not transparent",name,events)
  return _normalized(model,blocks,child,allowed,conditions,active+(name,))
 if term[0]=="ret":return term
 if term[0]=="jump":
  assert len(term[1])==1
  return edge(term[1][0],assumptions)
 assert term[0]=="branch"and len(term[2])==2
 condition=term[1];constant=model.constants.get(condition)
 known=constant[1]if constant is not None else assumptions.get(condition)
 if constant is not None:assert constant[0]=="bool"
 if known is not None:
  assert type(known)is bool
  return edge(term[2][0 if known else 1],assumptions)
 return ["branch",condition,edge(term[2][0],{**assumptions,condition:True}),edge(term[2][1],{**assumptions,condition:False})]
def transform(before,T):
 header,rows=T.split_function(before)
 assert header=="fn linear(fls:mutbuf,flx:u64,flw:u64,flb:u64) -> (u64) effects(read,write,trap) entry(f64_start)"
 assert _whole(header,rows)==before
 original={name:(params,lines)for name,params,lines in rows}
 assert len(original)==len(rows)
 incoming={name:[]for name in original}
 for name,params,lines in rows:
  for target in _successors(lines):assert target in incoming;incoming[target].append(name)
 assert incoming["b2"]==["b0","b1"]and incoming["b6"]==["b4","b5"]and incoming["b13"]==["b11"]
 assert original["b2"][1][1:]==["  branch v16 b3(v12) b4(v12,v13,v14,v15)"]
 assert original["b6"][1][1:]==["  branch v49 b7(v42) b8(v42,v43,v44,v45,v46,v47,v48)"]
 assert original["b13"][1][1:]==['  v133:u64 = const() {"value":0}',"  ret(v133)"]
 assert original["b3"][1][1:]==['  v28:u64 = const() {"value":0}',"  ret(v28)"]
 changed=[]
 for name,params,lines in rows:
  if name in REMOVED:continue
  out=list(lines)
  if name in REPLACEMENTS:
   old,new=REPLACEMENTS[name];assert out[-1]==old;out[-1]=new
  changed.append((name,params,out))
 after=_whole(header,changed);ah,ar=T.split_function(after);actual={n:(p,l)for n,p,l in ar}
 assert ah==header and set(actual)==set(original)-set(REMOVED)
 assert all(actual[n]==original[n]for n in set(actual)-set(ROOTS))
 for name,params,lines in ar:assert not set(_successors(lines))&set(REMOVED)
 protected=[n for n in original if n.startswith("f64_")or n in("b3","b7","b9","b16","b18")]
 assert all(actual[n]==original[n]for n in protected)
 proof={}
 for name in ROOTS:
  op,ol=original[name];np,nl=actual[name];assert op==np and ol[:-1]==nl[:-1]
  model=T.FlowModel();values=[model.node(["arbitrary_original_block_parameter",i,ty])for i,(_,ty)in enumerate(op)]
  oe=[];ne=[];ot=model.execute(op,ol,values,oe);nt=model.execute(np,nl,values,ne)
  on=_normalized(model,original,ot,set(REMOVED)|{"b3"},{})
  nn=_normalized(model,actual,nt,{"b3"},{})
  assert oe==ne and on==nn,("whole ordered effects or branch semantics changed",name)
  proof[name]={"whole_original_block":"\n".join(ol)+"\n","whole_changed_block":"\n".join(nl)+"\n","ordered_opaque_events":oe,"original_terminator":ot,"changed_terminator":nt,"normalized_control":on,"symbolic_nodes":model.nodes,"arbitrary_parameters_and_opaque_results":True}
 inverse=[]
 for name,params,lines in rows:
  if name in REMOVED:inverse.append((name,params,lines));continue
  rebuilt=list(actual[name][1])
  if name in REPLACEMENTS:
   old,new=REPLACEMENTS[name];assert rebuilt[-1]==new;rebuilt[-1]=old
  inverse.append((name,params,rebuilt))
 assert _whole(header,inverse)==before
 return after,{"whole_before":before,"whole_after":after,"checkpoint_proofs":proof,"removed_transparent_blocks":{n:"\n".join(original[n][1])+"\n"for n in REMOVED},"exact_removed_block_predecessors":{n:incoming[n]for n in REMOVED},"all_other_blocks_whole_unchanged":sorted(set(actual)-set(ROOTS)),"all_F64_and_shared_blocks_whole_unchanged":protected,"all_ordered_FP_memory_calls_checks_traps_and_error_destinations_preserved":True,"complete_function_inverse":True,"symbolic_u64_exact_python_integers":True,"new_helpers_imports_or_ABIs":False,"native_or_Torch_or_handcrafted_memory_executed":False}
