import hashlib,json,re
from collections import OrderedDict
TARGET="batchnorm_eval"
REMOVED=("b6","b8","b12","b16")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def parse(body):
 text=body.decode("utf-8");lines=text.splitlines(keepends=True)
 assert lines[0].startswith("fn "+TARGET+"(")and lines[-1]=="end\n"
 blocks=OrderedDict();head=lines[0];current=None
 for line in lines[1:-1]:
  m=re.fullmatch(r"block (\w+)\(([^()]*)\)\n",line)
  if m:
   name=m[1];assert name not in blocks
   params=[tuple(z.split(":"))for z in m[2].split(",")if z]
   assert all(len(z)==2 for z in params)
   blocks[name]={"header":line,"params":params,"lines":[]};current=name
  else:
   assert current and line.startswith("  ");blocks[current]["lines"].append(line)
 for b in blocks.values():assert b["lines"]
 return head,blocks
def edge(text):
 m=re.fullmatch(r"(\w+)\(([^()]*)\)",text);assert m,text
 return {"edge":m[1],"args":m[2].split(",")if m[2]else[]}
def term(text):
 t=text.strip()
 if t.startswith("jump "):return edge(t[5:])
 if t.startswith("branch "):
  m=re.fullmatch(r"branch (\w+) (\w+\([^()]*\)) (\w+\([^()]*\))",t);assert m,t
  return {"condition":m[1],"true":edge(m[2]),"false":edge(m[3])}
 assert re.fullmatch(r"ret\(\w+\)",t),t
 return {"return":t}
def typed(blocks):
 all_types={}
 for name,b in blocks.items():
  env=dict(b["params"]);assert len(env)==len(b["params"])
  for n,t in b["params"]:
   assert n not in all_types;all_types[n]=t
  for line in b["lines"][:-1]:
   m=re.fullmatch(r"  (\w+):(\w+) = (\S+)\(([^()]*)\)(?: (\{.*\}))?\n",line);assert m,(name,line)
   n,t,op,argument,annotation=m.groups();assert n not in env and n not in all_types
   args=argument.split(",")if argument else[];assert all(a in env for a in args),(name,line,env)
   if op=="const":assert t=="u64"and not args and set(json.loads(annotation))=={"value"}
   elif op.startswith("compare."):assert t=="bool"and len(args)==2 and env[args[0]]==env[args[1]]=="u64"
   elif op=="int.add.wrap":assert t=="u64"and len(args)==2 and all(env[a]=="u64"for a in args)
   elif op=="call":assert t=="u64"and set(json.loads(annotation))=={"function"}
   else:raise AssertionError((name,op))
   env[n]=t;all_types[n]=t
  def check_tree(tree):
   if "return"in tree:
    v=tree["return"][4:-1];assert env[v]=="u64";return
   if "edge"in tree:
    assert tree["edge"]in blocks
    dest=blocks[tree["edge"]]["params"];assert len(dest)==len(tree["args"])
    assert all(a in env and env[a]==t for a,(_,t)in zip(tree["args"],dest)),(name,tree);return
   assert env[tree["condition"]]=="bool";check_tree(tree["true"]);check_tree(tree["false"])
  check_tree(term(b["lines"][-1]))
 return all_types
def children(tree):
 if "edge"in tree:return [tree["edge"]]
 if "return"in tree:return []
 return children(tree["true"])+children(tree["false"])
def dominators(blocks):
 succ={n:children(term(b["lines"][-1]))for n,b in blocks.items()}
 seen=set();todo=["b0"]
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n);todo.extend(succ[n])
 assert seen==set(blocks)
 pred={n:set()for n in blocks}
 for n,ss in succ.items():
  for s in ss:pred[s].add(n)
 d={n:({"b0"}if n=="b0"else set(blocks))for n in blocks};change=True
 while change:
  change=False
  for n in blocks:
   if n=="b0":continue
   q={n}|set.intersection(*(d[p]for p in pred[n]))
   if q!=d[n]:d[n]=q;change=True
 return {n:sorted(v)for n,v in d.items()}
def substitute(tree,env):
 if "edge"in tree:return {"edge":tree["edge"],"args":[env.get(x,x)for x in tree["args"]]}
 if "return"in tree:return tree
 return {"condition":env.get(tree["condition"],tree["condition"]),"true":substitute(tree["true"],env),"false":substitute(tree["false"],env)}
def expand(tree,blocks,removed,facts=None,visited=()):
 facts={}if facts is None else facts
 if "return"in tree:return tree
 if "edge"in tree:
  n=tree["edge"]
  if n not in removed:return tree
  assert n not in visited
  b=blocks[n];assert len(b["lines"])==1
  env=dict(zip((p[0]for p in b["params"]),tree["args"]))
  assert len(env)==len(b["params"])==len(tree["args"])
  return expand(substitute(term(b["lines"][0]),env),blocks,removed,facts,visited+(n,))
 cond=tree["condition"]
 if cond in facts:return expand(tree["true"]if facts[cond]else tree["false"],blocks,removed,facts,visited)
 return {"condition":cond,"true":expand(tree["true"],blocks,removed,{**facts,cond:True},visited),"false":expand(tree["false"],blocks,removed,{**facts,cond:False},visited)}
def render_tree(t):
 if "edge"in t:return t["edge"]+"("+",".join(t["args"])+")"
 if "return"in t:return t["return"]
 assert "edge"in t["true"]and "edge"in t["false"],t
 return "branch "+t["condition"]+" "+render_tree(t["true"])+" "+render_tree(t["false"])
def terminator(t):
 s=render_tree(t)
 if "edge"in t:s="jump "+s
 return "  "+s+"\n"
def apply(before):
 head,old=parse(before);typed(old);removed=set(REMOVED);assert removed<set(old)
 for n in REMOVED:assert len(old[n]["lines"])==1 and "condition"in term(old[n]["lines"][0])
 routes={};new=[];changed=[]
 for n,b in old.items():
  if n in removed:continue
  normalized=expand(term(b["lines"][-1]),old,removed);replacement=terminator(normalized)
  new.append(b["header"]+"".join(b["lines"][:-1])+replacement)
  if replacement!=b["lines"][-1]:
   changed.append(n);routes[n]={"before":b["lines"][-1],"after":replacement,"expanded":normalized}
 after=(head+"".join(new)+"end\n").encode()
 assert changed==["b4","b5","b7","b10","b11","b14","b15"]
 h2,current=parse(after);assert h2==head;typed(current)
 assert list(current)==[n for n in old if n not in removed]
 assert all(old[n]["header"]==current[n]["header"]and old[n]["lines"][:-1]==current[n]["lines"][:-1]for n in current)
 all_boundaries={}
 for n in current:
  left=expand(term(old[n]["lines"][-1]),old,removed);right=expand(term(current[n]["lines"][-1]),current,set())
  assert left==right,(n,left,right);all_boundaries[n]=left
 for n in REMOVED:assert old[n]["lines"][:-1]==[]
 old_dom=dominators(old);new_dom=dominators(current)
 for n in changed:assert {"b0","b2","b4"}<=set(old_dom[n])and {"b0","b2","b4"}<=set(new_dom[n])
 original_ops=[line for b in old.values()for line in b["lines"][:-1]];new_ops=[line for b in current.values()for line in b["lines"][:-1]]
 assert original_ops==new_ops
 reconstructed=head
 for n,b in old.items():
  if n in removed:reconstructed+=b["header"]+"".join(b["lines"])
  else:
   z=current[n];reconstructed+=z["header"]+"".join(z["lines"][:-1])+routes.get(n,{"before":z["lines"][-1]})["before"]
 reconstructed+="end\n";assert reconstructed.encode()==before
 proof={"schema":"heptatorch.batchnorm-f32.branch-only-forwarding.r46.v1","target":TARGET,"before":pin(before),"after":pin(after),"removed_blocks":list(REMOVED),"changed_terminator_blocks":changed,"whole_before":before.decode(),"whole_after":after.decode(),"removed_whole_blocks":{n:old[n]["header"]+"".join(old[n]["lines"])for n in REMOVED},"terminator_inverse":routes,"arbitrary_values_boundary_bisimulation":all_boundaries,"all_block_parameter_types_and_destinations_valid":True,"all_original_opaque_instructions_full_bytes_and_global_order_preserved":True,"no_removed_read_write_call_trap_FP_or_checked_operation":True,"all_remaining_headers_parameters_and_operation_lines_unchanged":True,"no_new_instruction_or_predicate":True,"whole_original_function_byte_inverse":True,"entry_signature_effects_unchanged":True,"before_blocks":len(old),"after_blocks":len(current),"before_nonterminator_instructions":len(original_ops),"after_nonterminator_instructions":len(new_ops),"before_dominators":old_dom,"after_dominators":new_dom}
 return after,proof
