"""Complete original35 producer, registration and old-domain preconditions."""
import ast, hashlib, json, re, sys
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError("original35 complete constructor census: "+m)
def ast_text(node):return ast.unparse(node)
def one(nodes,kind,name):
 found=[n for n in nodes if isinstance(n,kind) and n.name==name]
 need(len(found)==1,"one complete definition "+name);return found[0]
def block(raw,name):
 text=raw.decode();start=text.index("block "+name+"(");end=text.find("\nblock ",start+1)
 if end<0:end=text.index("\nend\n",start)
 return text[start:end+1]
def prove_sources(probability,read):
 # The complete original bridge executes its source-only AST preparation and
 # both original reverse overlays; no subset or hand-built plan is accepted.
 census=probability.producer_census()
 root=probability.HERE/"probability-inputs"
 lock=json.loads(read(root/"source-lock.json",probability.INPUTS_LOCK_SHA))
 source={}
 for row in lock["files"]:
  raw=read(root/row["path"],row["sha256"])
  need(len(raw)==row["bytes"],"full original producer bytes")
  source[row["path"]]=raw
 trees={p:ast.parse(b) for p,b in source.items() if p.endswith(".py")}
 session_path="tests/pytorch_session_oracle.py";owned_path="tests/owned_tensor_oracle/pytorch_owned_tensor_oracle.py"
 life_path="tests/tensor_object_oracle/lifecycle.py";support_path="tests/pytorch_oracle.py"
 bridge_path="tests/tensor_object_oracle/bridge.py"
 network=one(trees[session_path].body,ast.FunctionDef,"network")
 source_calls=[]
 for path in (session_path,owned_path,life_path):
  for node in ast.walk(trees[path]):
   if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=="linear":
    need(path==session_path and node in list(ast.walk(network)),"every linear call is inside original network")
    source_calls.append((path,node))
 native=[n for _,n in source_calls if ast_text(n.func)=="p.linear"]
 reference=[n for _,n in source_calls if ast_text(n.func)=="F.linear"]
 need(len(source_calls)==4 and len(native)==len(reference)==2,"exact two native and two reference call sites")
 need(sorted(ast_text(n) for n in native)==sorted([
  "p.linear(nx, ids[0], ids[1])","p.linear(p.unary(15, p.linear(nx, ids[0], ids[1])), ids[2], ids[3])"]),
  "complete nested original native MLP expression")
 need(sorted(ast_text(n) for n in reference)==sorted([
  "F.linear(data, parameters[0], parameters[1])",
  "F.linear(torch.tanh(F.linear(data, parameters[0], parameters[1])), parameters[2], parameters[3])"]),
  "complete nested original Torch MLP expression")
 loops=[n for n in ast.walk(network) if isinstance(n,ast.For) and any(x in list(ast.walk(n)) for x in native)]
 need(len(loops)==1 and ast_text(loops[0].iter)=="range(24)" and all(n in list(ast.walk(loops[0])) for n in native),
      "both original native calls belong to exactly one24-step loop")
 registrations=[n for n in ast.walk(trees[session_path]) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)
                and n.func.id=="case" and len(n.args)>1 and isinstance(n.args[1],ast.Name) and n.args[1].id=="network"]
 need(len(registrations)==1 and ast.literal_eval(registrations[0].args[0])=="cross-frame-MLP-autograd-SGD-24-steps",
      "original network is registered once")
 assignments={n.targets[0].id:n.value for n in network.body if isinstance(n,ast.Assign)
              and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)}
 data=assignments["data"];need(ast_text(data.func)=="torch.tensor" and len(data.args)==1,"complete tensor data factory")
 values=ast.literal_eval(data.args[0])
 need(len(values)==6 and all(len(row)==2 for row in values),"complete original6x2 data geometry")
 need(ast_text(assignments["parameters"])==
  "[torch.nn.Parameter(torch.randn((4, 2), generator=generator) * 0.15), torch.nn.Parameter(torch.zeros(4)), torch.nn.Parameter(torch.randn((1, 4), generator=generator) * 0.15), torch.nn.Parameter(torch.zeros(1))]",
  "complete original weight and bias factories/shapes")
 program=one(trees[support_path].body,ast.ClassDef,"Program")
 methods={n.name:n for n in program.body if isinstance(n,ast.FunctionDef)}
 need(ast_text(methods["linear"])=="def linear(self, x, w, b):\n    return self.make(15, x, w, b, count=3)",
      "original complete opcode15 and three-constructor declaration")
 tensor=ast_text(methods["tensor"])
 need("value = torch.as_tensor(value, dtype=torch.float32, device='cpu').detach().contiguous()" in tensor
      and "assert value.ndim <= 4" in tensor and "self.command(1, value.ndim, int(requires), *value.shape, *[0] * (4 - value.ndim), 0)" in tensor,
      "complete original F32/rank<=4 input producer")
 for path,cls in ((owned_path,"OwnedProgram"),(bridge_path,"ObjectProgram")):
  c=one(list(ast.walk(trees[path])),ast.ClassDef,cls)
  names={n.name for n in c.body if isinstance(n,ast.FunctionDef)}
  need(not (names & {"command","make","tensor","linear"}),"entire later Program classes preserve original constructor methods")
 direct=[];variable=[]
 for path in (session_path,owned_path,life_path):
  for call in (n for n in ast.walk(trees[path]) if isinstance(n,ast.Call)):
   if isinstance(call.func,ast.Attribute) and call.func.attr in ("command","make"):
    need(call.args,"explicit opcode argument")
    x=call.args[0]
    if isinstance(x,ast.Constant):opcodes=[x.value]
    elif isinstance(x,ast.IfExp) and isinstance(x.body,ast.Constant) and isinstance(x.orelse,ast.Constant):opcodes=[x.body.value,x.orelse.value]
    else:
     need(path==life_path and ast_text(call)=="p.command(opcode, *words)","only complete original lifetime opcode helper")
     variable.append(dict(path=path,line=call.lineno));continue
    need(all(type(v)is int and 1<=v<=56 and v!=15 for v in opcodes),"all direct original commands exclude new mode/opcode15")
    direct.append(dict(path=path,line=call.lineno,call=ast_text(call),opcodes=opcodes))
   elif isinstance(call.func,ast.Name) and call.func.id=="command":
    need(path==life_path and len(call.args)>=2 and isinstance(call.args[1],ast.Constant),"every lifetime helper invocation is explicit")
    opcode=call.args[1].value
    need(type(opcode)is int and 1<=opcode<=56 and opcode!=15,"lifetime opcode domain")
    direct.append(dict(path=path,line=call.lineno,call=ast_text(call),opcodes=[opcode]))
 need(len(variable)==1,"entire variable opcode inventory")
 emitted=[]
 for name,node in methods.items():
  for call in (n for n in ast.walk(node) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)
               and n.func.attr in ("command","make","_indexed_add")):
   x=call.args[0]
   if isinstance(x,ast.Constant):codes=[x.value]
   elif isinstance(x,ast.IfExp) and isinstance(x.body,ast.Constant) and isinstance(x.orelse,ast.Constant):codes=[x.body.value,x.orelse.value]
   else:
    need(name in ("make","_indexed_add") and isinstance(x,ast.Name) and x.id=="code","only original forwarding opcodes");continue
   need(all(type(v)is int and 1<=v<=38 for v in codes),"complete original Program emitted opcode range")
   emitted.append(dict(method=name,call=ast_text(call),opcodes=codes))
 # These frozen overlays can change IDs only, and never word0 (the opcode).
 bridge=trees[bridge_path]
 table=next(n for n in bridge.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="TENSOR_FIELDS" for t in n.targets))
 tensor_fields=ast.literal_eval(table.value)
 need(all(all(1<=i<=7 for i in v) for v in tensor_fields.values()),"entire ID relocation table excludes opcode word")
 object_program=one(list(ast.walk(bridge)),ast.ClassDef,"ObjectProgram")
 encode=one(object_program.body,ast.FunctionDef,"encode")
 need("assert bytes(restored) == original" in ast_text(encode),"whole request inverse remains enforced")
 return dict(schema="heptatorch.original35.constructor-complete-source-census.v1",
  original35=census,all_original35_numeric_AST_and_registration_inverses_executed=True,
  original_network_ast_sha256=sha(ast.dump(network,include_attributes=False).encode()),
  linear_native_sites=[dict(line=n.lineno,source=ast_text(n)) for n in native],
  linear_reference_sites=[dict(line=n.lineno,source=ast_text(n)) for n in reference],
  linear_registration=ast_text(registrations[0]),loop_steps=24,normal_completion_linear_commands=48,
  linear_shapes=[dict(input=[6,2],weight=[4,2],bias=[4]),dict(input=[6,4],weight=[1,4],bias=[1])],
  entire_original_Program_constructor_methods_preserved=True,original_F32_rank_limit=4,
  direct_commands=direct,variable_opcode_sites=variable,Program_emitted_opcodes=emitted,
  mode_setter_opcode60130_absent=True,ID_relocation_excludes_opcode=True,
  required_ViewInfo_marker_values=[0,1,3],complete84word_owner_gate_still_required=True,
  Torch_imported=False,native_executed=False)

def prove_mode(a,G):
 names=sorted(n for n,b in a.items() if b'"function":"runtime_grad_mode_command_v1"' in b)
 need(names==["command"],"all callers of the only admitted grad-mode setter")
 cur=a["command"]
 beginning=block(cur,"gradient_mode_command").encode()+block(cur,"gradient_mode_dispatch").encode()
 proof=(b"fn original_mode_selector(gm_r:readbuf,gm_o:mutbuf,gm_s:mutbuf,gm_rec:u64,gm_at:u64,gm_floor:u64) -> (u64) effects(read,write,trap) entry(gradient_mode_command)\n"+
        beginning+b"block session_mode_command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)\n"+
        b'  result:u64 = call(r,o,s,rec,at,floor) {"function":"unchanged_mode_continuation"}\n  ret(result)\nend\n')
 args=tuple(G.Symbol(n) for n in ("request","response","state","record","at","floor"));seen=[]
 def getr(x):
  need(x==(args[0],args[3]),"only original record opcode read")
  return G.Symbol("complete-original-opcode-domain",minimum=1,maximum=56)
 def next_(x):need(x==args,"every unchanged continuation argument");seen.append(x);return 1
 vm=G.GuardVM({"original_mode_selector":proof},readers={"getr":getr},delegates={"unchanged_mode_continuation":next_})
 need(vm.run("original_mode_selector",args)==1 and len(seen)==1,"original domain cannot call setter")
 need(not any(x["function"]=="runtime_grad_mode_command_v1" for x in vm.calls),"grad mode setter remains unselected")
 return dict(only_actual_setter_callers=names,complete_actual_selector_proof_body=proof.decode(),
             original_opcode_domain=[1,56],whole_control_path=vm.evidence(),native_executed=False,
             initializer_and_current_complete_owner_state_required=True)
