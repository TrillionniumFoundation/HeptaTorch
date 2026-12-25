"""Whitelisted F32 transparent CFG projection; no arithmetic or opaque effect rewrite."""
import copy,hashlib,itertools,json,re
from collections import OrderedDict
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def parse(body,name):
 text=body.decode("utf-8");lines=text.splitlines(keepends=True)
 assert lines[0].startswith("fn "+name+"(")and lines[-1]=="end\n"
 head=lines[0];m=re.search(r"entry\((\w+)\)\n$",head);assert m;entry=m[1]
 blocks=OrderedDict();current=None
 for line in lines[1:-1]:
  m=re.fullmatch(r"block (\w+)\(([^()]*)\)\n",line)
  if m:
   n=m[1];assert n not in blocks
   params=[tuple(z.split(":"))for z in m[2].split(",")if z]
   assert all(len(z)==2 for z in params)
   blocks[n]={"header":line,"params":params,"lines":[]};current=n
  else:
   assert current and line.startswith("  ");blocks[current]["lines"].append(line)
 assert entry in blocks and all(b["lines"]for b in blocks.values())
 return head,entry,blocks
def operation(line):
 m=re.fullmatch(r"  (\w+):(\w+) = (\S+)\(([^()]*)\)(?: (\{.*\}))?\n",line);assert m,line
 n,t,op,arg,annotation=m.groups()
 return n,t,op,arg.split(",")if arg else[],annotation
def edge(text):
 m=re.fullmatch(r"(\w+)\(([^()]*)\)",text);assert m,text
 return {"edge":m[1],"args":m[2].split(",")if m[2]else[]}
def term(text):
 t=text.strip()
 if t.startswith("jump "):return edge(t[5:])
 if t.startswith("branch "):
  m=re.fullmatch(r"branch (\w+) (\w+\([^()]*\)) (\w+\([^()]*\))",t);assert m,t
  return {"condition":m[1],"true":edge(m[2]),"false":edge(m[3])}
 m=re.fullmatch(r"ret\((\w+)\)",t);assert m,t
 return {"return":m[1]}
def children(tree):
 if "edge"in tree:return[tree["edge"]]
 if "return"in tree:return[]
 return children(tree["true"])+children(tree["false"])
def typed(blocks):
 all_types={};environments={}
 for name,b in blocks.items():
  env=dict(b["params"]);assert len(env)==len(b["params"])
  for n,t in b["params"]:
   assert n not in all_types;all_types[n]=t
  for line in b["lines"][:-1]:
   n,t,op,args,ann=operation(line);assert n not in env and n not in all_types
   assert all(a in env for a in args),(name,line,env)
   if op=="const":assert t=="u64"and not args and set(json.loads(ann))=={"value"}
   if op=="call":assert set(json.loads(ann))=={"function"}
   env[n]=t;all_types[n]=t
  def check(tree):
   if "return"in tree:assert env[tree["return"]]=="u64";return
   if "edge"in tree:
    assert tree["edge"]in blocks
    dest=blocks[tree["edge"]]["params"];assert len(dest)==len(tree["args"])
    assert all(a in env and env[a]==t for a,(_,t)in zip(tree["args"],dest)),(name,tree);return
   assert env[tree["condition"]]=="bool";check(tree["true"]);check(tree["false"])
  check(term(b["lines"][-1]));environments[name]=env
 return all_types,environments
def dominators(blocks,entry):
 succ={n:children(term(b["lines"][-1]))for n,b in blocks.items()}
 seen=set();todo=[entry]
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n);todo.extend(succ[n])
 assert seen==set(blocks),sorted(set(blocks)-seen)
 pred={n:set()for n in blocks}
 for n,ss in succ.items():
  for s in ss:pred[s].add(n)
 d={n:({entry}if n==entry else set(blocks))for n in blocks};change=True
 while change:
  change=False
  for n in blocks:
   if n==entry:continue
   assert pred[n],n
   q={n}|set.intersection(*(d[p]for p in pred[n]))
   if q!=d[n]:d[n]=q;change=True
 return {n:sorted(v)for n,v in d.items()}
def canonical_terminal(b):
 if "return"not in term(b["lines"][-1]):return None
 env={n:"p"+str(i)for i,(n,t)in enumerate(b["params"])};ops=[]
 for i,line in enumerate(b["lines"][:-1]):
  n,t,op,args,ann=operation(line)
  assert all(a in env for a in args)
  ops.append({"result_type":t,"opcode":op,"arguments":[env[a]for a in args],"annotation_exact":ann})
  env[n]="r"+str(i)
 return {"parameter_types":[t for n,t in b["params"]],"ordered_operations":ops,"return":env[term(b["lines"][-1])["return"]]}
def substitute(tree,env):
 if "edge"in tree:return {"edge":tree["edge"],"args":[env.get(x,x)for x in tree["args"]]}
 if "return"in tree:return {"return":env.get(tree["return"],tree["return"])}
 return {"condition":env.get(tree["condition"],tree["condition"]),"true":substitute(tree["true"],env),"false":substitute(tree["false"],env)}
def expand(tree,blocks,pure,aliases,facts=None,visited=()):
 facts={}if facts is None else facts
 if "return"in tree:return tree
 if "edge"in tree:
  n=tree["edge"]
  if n in aliases:return {"edge":aliases[n],"args":tree["args"]}
  if n not in pure:return tree
  assert n not in visited,("transparent_cycle",n)
  b=blocks[n];assert len(b["lines"])==1
  env=dict(zip((p[0]for p in b["params"]),tree["args"]))
  assert len(env)==len(b["params"])==len(tree["args"])
  return expand(substitute(term(b["lines"][0]),env),blocks,pure,aliases,facts,visited+(n,))
 cond=tree["condition"]
 if cond in facts:return expand(tree["true"]if facts[cond]else tree["false"],blocks,pure,aliases,facts,visited)
 left=expand(tree["true"],blocks,pure,aliases,{**facts,cond:True},visited)
 right=expand(tree["false"],blocks,pure,aliases,{**facts,cond:False},visited)
 if left==right:return left
 return {"condition":cond,"true":left,"false":right}
def render_tree(t):
 if "edge"in t:return t["edge"]+"("+",".join(t["args"])+")"
 if "return"in t:return "ret("+t["return"]+")"
 assert "edge"in t["true"]and "edge"in t["false"],("nonlocal_branch",t)
 return "branch "+t["condition"]+" "+render_tree(t["true"])+" "+render_tree(t["false"])
def terminator(t):
 s=render_tree(t)
 if "edge"in t:s="jump "+s
 return "  "+s+"\n"
def independent_boundary(blocks,start,pure,aliases,valuation):
 # This interpreter does not use the symbolic expand/substitute implementation.
 b=blocks[start];env={n:valuation.get(n,("SSA",n))for n,t in b["params"]}
 for line in b["lines"][:-1]:
  n,t,op,args,ann=operation(line);env[n]=valuation.get(n,("SSA",n))
 n=start;vis=set()
 while True:
  raw=blocks[n]["lines"][-1].strip()
  if raw.startswith("ret("):return ("return",env[raw[4:-1]])
  if raw.startswith("jump "):chosen=raw[5:]
  else:
   z=re.fullmatch(r"branch (\w+) (\w+\([^()]*\)) (\w+\([^()]*\))",raw);assert z
   cond=env[z[1]];assert type(cond)is bool,(start,n,cond)
   chosen=z[2]if cond else z[3]
  e=edge(chosen);args=[env[a]for a in e["args"]];dest=e["edge"]
  if dest in aliases:return ("edge",aliases[dest],args)
  if dest not in pure:return ("edge",dest,args)
  assert dest not in vis;vis.add(dest);n=dest
  assert len(blocks[n]["lines"])==1
  env=dict(zip((p[0]for p in blocks[n]["params"]),args))
def prefix_gate_proof(old,entry,gate,required):
 initial=[n for n,t in old[entry]["params"]]
 assert all(n in initial for n in required)and len(required)==len(set(required))
 rows=[];prefix_seen=set()
 for flags in itertools.product((False,True),repeat=len(required)):
  assignment=dict(zip(required,flags));env={n:("argument",n)for n in initial};node=entry;steps=[];calls=[]
  for count in range(32):
   if node==gate:break
   assert node not in steps;steps.append(node);prefix_seen.add(node)
   b=old[node]
   for line in b["lines"][:-1]:
    n,t,op,args,ann=operation(line);a=[env[x]for x in args]
    if op=="const":env[n]=json.loads(ann)["value"]
    elif op=="call":
     assert json.loads(ann)=={"function":"valid_f32"}and len(a)==2
     assert a[1][0]=="argument"and a[1][1]in assignment
     calls.append({"node":a[1][1],"block":node,"success":assignment[a[1][1]],"whole_operation":line})
     env[n]=29 if assignment[a[1][1]]else 0
    elif op=="compare.eq":env[n]=a[0]==a[1]
    elif op=="compare.ne":env[n]=a[0]!=a[1]
    else:raise AssertionError(("unreviewed_prefix_operation",node,line))
   tr=term(b["lines"][-1])
   if "return"in tr:node=None;break
   if "condition"in tr:tr=tr["true"]if env[tr["condition"]]else tr["false"]
   values=[env[x]for x in tr["args"]];node=tr["edge"];env=dict(zip((x for x,t in old[node]["params"]),values))
  else:raise AssertionError("prefix_bound")
  reached=node==gate
  assert reached==all(flags),(required,flags,steps,node)
  rows.append({"valid_f32_success_assignment":assignment,"prefix_path":steps,"calls_in_original_order":calls,"gate_reached":reached})
 return {"gate":gate,"required_original_tensor_arguments":required,"truth_rows":rows,"prefix_blocks":sorted(prefix_seen),"all_gate_paths_require_all_F32_success":True,"valid_returns_any_nonzero_success_representative":29}

def pool_rank4_prefix_proof(before,old,entry,gate):
 assert pin(before)==dict(bytes=14937,sha256="1d83fc8ea4e4fcb8a497a21bc0b714c4cadce2dd4c8d4648316ffc7804061a97")
 assert entry=="b0"and gate=="b14"
 assert old["b0"]["lines"]==[
  '  v7:u64 = const() {"value":0}\n',
  '  v8:u64 = call(v0,v2) {"function":"valid_f32"}\n',
  '  v9:bool = compare.eq(v8,v7)\n',
  '  branch v9 b1(v0) b2(v0,v1,v2,v3,v4,v5,v6,v7)\n']
 assert old["b1"]["lines"]==['  v28:u64 = const() {"value":0}\n','  ret(v28)\n']
 assert old["b12"]["lines"]==[
  '  v147:u64 = call(v136,v138) {"function":"dptr"}\n',
  '  v148:u64 = call(v136,v147) {"function":"r43_local_getw_scan3920v1_19"}\n',
  '  v149:u64 = const() {"value":4}\n',
  '  v150:bool = compare.ne(v148,v149)\n',
  '  branch v150 b13(v136) b14(v136,v137,v138,v139,v140,v141,v142,v144,v147)\n']
 assert old["b13"]["lines"]==[
  '  v171:u64 = const() {"value":2}\n',
  '  v172:u64 = call(v151,v171) {"function":"terror"}\n',
  '  ret(v172)\n']
 dom=dominators(old,entry);assert {"b0","b2","b12","b14"}<=set(dom[gate])
 def edges(t):
  if "return"in t:return []
  if "edge"in t:return [t]
  return edges(t["true"])+edges(t["false"])
 incoming={n:[]for n in old}
 for n,b in old.items():
  for e in edges(term(b["lines"][-1])):incoming[e["edge"]].append(n)
 assert incoming[gate]==["b12"]
 orig={n:{("entry",n)}for n,t in old[entry]["params"]}
 for b in old.values():
  for n,t in b["params"]:orig.setdefault(n,set())
  for line in b["lines"][:-1]:orig[operation(line)[0]]={("operation",operation(line)[0])}
 for iteration in range(len(orig)+1):
  changed=False
  for b in old.values():
   for e in edges(term(b["lines"][-1])):
    for arg,(dst,ty)in zip(e["args"],old[e["edge"]]["params"]):
     value=orig[dst]|orig[arg]
     if value!=orig[dst]:orig[dst]=value;changed=True
  if not changed:break
 else:raise AssertionError("scope_origin_fixedpoint")
 assert orig["v138"]==orig["v163"]=={("entry","v2")}and orig["v170"]=={("operation","v147")}
 protected=[n for n in old if gate not in dom[n]]
 assert protected==["b"+str(i)for i in range(14)]
 return dict(schema="heptatorch.ordinary-F32-pool-rank4-prefix.r46.v1",entry=entry,gate=gate,prefix_blocks=protected,required_actual_tensor_arguments=["v2"],
 arbitrary_valid_f32_return_partition=[dict(return_class="zero",next_block="b1",gate_reachable=False),dict(return_class="any nonzero u64",next_block="b2",gate_requires_additional_original_parameter_and_rank_checks=True)],
 complete_literal_zero_prefix=old["b0"]["header"]+"".join(old["b0"]["lines"]),
 actual_rank_descriptor_from_original_input=sorted(orig["v138"]),
 complete_rank4_test=old["b12"]["header"]+"".join(old["b12"]["lines"]),
 exact_rank_success_false_edge=term(old["b12"]["lines"][-1])["false"],
 complete_prefix_whole={n:old[n]["header"]+"".join(old[n]["lines"])for n in protected},
 original_unknown_parameter_check_results_not_assumed=True,all_changed_blocks_must_be_dominated_by_rank4_success=True,
 no_numeric_nonzero_representative_or_native_input_used=True)

def apply(before,spec):
 name=spec["name"];gate=spec["gate"];head,entry,old=parse(before,name)
 alltypes,envs=typed(old);old_dom=dominators(old,entry)
 assert gate in old and gate!=entry
 assert name=="pool2d"and gate=="b14"
 prefix=pool_rank4_prefix_proof(before,old,entry,gate)
 protected=set(prefix["prefix_blocks"])|{gate}
 terminal_index={};aliases={};terminal_proofs={}
 for n,b in old.items():
  c=canonical_terminal(b)
  if c is None:continue
  key=json.dumps(c,sort_keys=True,separators=(",",":"))
  if key not in terminal_index:terminal_index[key]=n;continue
  canonical=terminal_index[key]
  if n in protected or gate not in old_dom[n]:continue
  assert canonical not in aliases and canonical_terminal(old[canonical])==c
  aliases[n]=canonical
  terminal_proofs[n]={"canonical_block":canonical,"parameter_position_mapping":[{"source":a,"canonical":d,"type":t}for(a,t),(d,dt)in zip(b["params"],old[canonical]["params"])if t==dt],"complete_original_block":b["header"]+"".join(b["lines"]),"complete_canonical_block":old[canonical]["header"]+"".join(old[canonical]["lines"]),"ordered_alpha_normal_form":c,"arbitrary_parameters_same_reads_writes_calls_FP_checked_errors_and_return":True}
 pure=set();candidates=[n for n,b in old.items()if n not in protected and n not in aliases and len(b["lines"])==1 and "return"not in term(b["lines"][0])and gate in old_dom[n]]
 rejected={};changed=True
 while changed:
  changed=False
  for n in candidates:
   if n in pure:continue
   proposal=pure|{n}
   try:
    for bn,b in old.items():
     if bn not in proposal and bn not in aliases:terminator(expand(term(b["lines"][-1]),old,proposal,aliases))
   except AssertionError as e:rejected[n]=str(e);continue
   pure=proposal;changed=True;rejected.pop(n,None)
 removed=pure|set(aliases);assert removed,("no_change",name)
 routes={};chunks=[]
 for n,b in old.items():
  if n in removed:continue
  normalized=expand(term(b["lines"][-1]),old,pure,aliases);replacement=terminator(normalized)
  chunks.append(b["header"]+"".join(b["lines"][:-1])+replacement)
  if replacement!=b["lines"][-1]:
   assert gate in old_dom[n],(name,n,"outside_gate")
   routes[n]={"before":b["lines"][-1],"after":replacement,"expanded_boundary":normalized}
 after=(head+"".join(chunks)+"end\n").encode();h2,e2,new=parse(after,name)
 assert h2==head and e2==entry
 typed(new);new_dom=dominators(new,entry)
 assert list(new)==[n for n in old if n not in removed]
 for n,b in new.items():
  assert b["header"]==old[n]["header"]and b["lines"][:-1]==old[n]["lines"][:-1],(name,n)
 for n in protected:
  assert n in new
  if n!=gate:assert new[n]==old[n],("prefix_changed",name,n)
 for n in routes:assert gate in new_dom[n],(name,n,"new_scope")
 for n in old:
  if gate not in old_dom[n]:assert n in new and new[n]==old[n],("non_F32_block_changed",name,n)
 boundaries={};enumerations=[]
 for n,b in new.items():
  left=expand(term(old[n]["lines"][-1]),old,pure,aliases)
  right=expand(term(b["lines"][-1]),new,set(),{})
  assert left==right,(name,n,left,right);boundaries[n]=left
  bools=[v for v,t in envs[n].items()if t=="bool"];assert len(bools)<=12,(name,n,len(bools))
  rows=[]
  for values in itertools.product((False,True),repeat=len(bools)):
   valuation=dict(zip(bools,values))
   l=independent_boundary(old,n,pure,aliases,valuation);r=independent_boundary(new,n,set(),{},valuation)
   assert l==r,(name,n,valuation,l,r)
   if n in routes:rows.append({"booleans":valuation,"boundary":l})
  if n in routes:enumerations.append({"block":n,"rows":rows})
 reconstructed=head
 for n,b in old.items():
  if n in removed:reconstructed+=b["header"]+"".join(b["lines"])
  else:
   z=new[n];reconstructed+=z["header"]+"".join(z["lines"][:-1])+routes.get(n,{"before":z["lines"][-1]})["before"]
 reconstructed+="end\n";assert reconstructed.encode()==before
 old_calls=re.findall(rb'\{"function":"([^"]+)"\}',before);new_calls=re.findall(rb'\{"function":"([^"]+)"\}',after)
 assert set(old_calls)==set(new_calls),(name,"call_graph_changed")
 removed_calls=[line for n in aliases for line in old[n]["lines"][:-1]if ' = call('in line]
 proof={"schema":"heptatorch.F32-transparent-CFG-whole-boundary.r46.v1","target":name,"before":pin(before),"after":pin(after),"whole_before":before.decode(),"whole_after":after.decode(),"entry_and_ABI_preserved":True,"F32_gate":prefix,"pure_removed_blocks":[n for n in old if n in pure],"duplicate_terminal_aliases":aliases,"terminal_effect_bisimulation":terminal_proofs,"removed_whole_blocks":{n:old[n]["header"]+"".join(old[n]["lines"])for n in old if n in removed},"terminator_inverse":routes,"arbitrary_SSA_symbolic_boundaries":boundaries,"independent_boolean_enumeration":enumerations,"complete_function_inverse":True,"all_remaining_block_headers_and_nonterminator_lines_identical":True,"all_non_F32_prefix_and_other_blocks_whole_bytes_unchanged":True,"terminal_operations_shared_only_under_exact_ordered_alpha_equivalence":True,"dynamic_memory_FP_error_and_checked_operation_order_preserved":True,"all_call_target_names_unchanged":True,"static_call_sites_before":len(old_calls),"static_call_sites_after":len(new_calls),"shared_terminal_call_lines":removed_calls,"before_blocks":len(old),"after_blocks":len(new),"before_nonterminator_instructions":sum(len(b["lines"])-1 for b in old.values()),"after_nonterminator_instructions":sum(len(b["lines"])-1 for b in new.values()),"before_dominators":old_dom,"after_dominators":new_dom,"unexpanded_pure_candidates":rejected}
 return after,proof
