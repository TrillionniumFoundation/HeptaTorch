"""Reconstruct the combined client from three complete, frozen component deltas."""
import ast,json,pathlib
from common import read,pin,enc,members,put,stable,watch
def materialize(P,parent,out,native):
 P=pathlib.Path(P);parent=pathlib.Path(parent);out=pathlib.Path(out);native=pathlib.Path(native)
 H=json.loads(read(P/"source/hardsigmoid.json"));A=json.loads(read(P/"source/assign.json"));M=json.loads(read(P/"source/methods.json"));S=json.loads(read(P/"source/merge.json"));L=json.loads(read(P/"SOURCE_LAYOUT.json"))
 assert not out.exists() and members(parent)==sorted(H["client_after"]) and len(H["client_after"])==14
 hard={n:read(parent/n,p)for n,p in H["client_after"].items()}
 deltas=[]
 for d in L["hardsigmoid"]:
  b=read(P/d["before"]);a=read(P/d["after"]);original=next(v for v in H["client_deltas"]if v["label"]==d["label"])
  assert pin(b)=={k:original["before"][k]for k in("bytes","sha256")}and pin(a)=={k:original["after"][k]for k in("bytes","sha256")}
  deltas.append((d["module"],b,a))
 base=dict(hard)
 for n,b,a in reversed(deltas):
  assert base[n].count(a)==1;base[n]=base[n].replace(a,b,1)
 assert {n:pin(b)for n,b in base.items()}==H["client_before"]==M["before"]
 assert all(pin(base[n])=={k:p[k]for k in("bytes","sha256")}for n,p in A["client_before"].items())
 assignment=[]
 for name,d in L["assign"].items():
  b=read(P/d["before"]);a=read(P/d["after"]);original=A["whole_methods"][name]
  assert pin(b)=={k:original["before"][k]for k in("bytes","sha256")}and pin(a)=={k:original["after"][k]for k in("bytes","sha256")}
  assignment.append((name,b,a))
 def add_assignment(files):
  result=dict(files);n="heptatorch/nn.py"
  for name,b,a in assignment:
   assert result[n].count(b)==1 and a not in result[n];result[n]=result[n].replace(b,a,1)
  return result
 assert all(pin(b)=={k:A["client_after"][n][k]for k in("bytes","sha256")}for n,b in add_assignment(base).items())
 added=read(P/L["tensor_methods"]);assert added==M["whole_added_block"].encode() and len(added)==402
 def add_methods(files):
  result=dict(files);n="heptatorch/_tensor.py";body=result[n];tree=ast.parse(body);cls=next(x for x in tree.body if isinstance(x,ast.ClassDef)and x.name=="Tensor")
  assert not any(isinstance(x,ast.FunctionDef)and x.name in("softmax","log_softmax")for x in cls.body)
  anchor=next(x for x in cls.body if isinstance(x,ast.FunctionDef)and x.name=="copy_")
  lines=body.splitlines(keepends=True);result[n]=b"".join(lines[:anchor.lineno-1])+added+b"".join(lines[anchor.lineno-1:])
  assert result[n].count(added)==1 and result[n].replace(added,b"",1)==body
  return result
 assert {n:pin(b)for n,b in add_methods(base).items()}==M["after"]
 final=add_methods(add_assignment(hard));inverse=dict(final)
 inverse["heptatorch/_tensor.py"]=inverse["heptatorch/_tensor.py"].replace(added,b"",1)
 for name,b,a in reversed(assignment):
  assert inverse["heptatorch/nn.py"].count(a)==1;inverse["heptatorch/nn.py"]=inverse["heptatorch/nn.py"].replace(a,b,1)
 assert inverse==hard
 canonical=add_methods(add_assignment(base))
 for n,b,a in deltas:
  assert canonical[n].count(b)==1;canonical[n]=canonical[n].replace(b,a,1)
 assert canonical==final and set(final)==set(S["after"])
 assert all(pin(b)=={k:S["after"][n][k]for k in("bytes","sha256")}for n,b in final.items())
 def strip(raw,cls,names):
  tree=ast.parse(raw);node=next(x for x in tree.body if isinstance(x,ast.ClassDef)and x.name==cls)
  node.body=[x for x in node.body if not(isinstance(x,ast.FunctionDef)and x.name in names)]
  return ast.dump(tree,include_attributes=False)
 assert strip(final["heptatorch/_tensor.py"],"Tensor",("softmax","log_softmax"))==ast.dump(ast.parse(hard["heptatorch/_tensor.py"]),include_attributes=False)
 names=tuple(name for name,b,a in assignment)
 assert strip(final["heptatorch/nn.py"],"Module",names)==strip(hard["heptatorch/nn.py"],"Module",names)
 image=read(native,S["native"]);out.mkdir(parents=True);client=out/"client14";after={}
 for n,b in final.items():
  compile(b,str(client/n),"exec",dont_inherit=True,optimize=0)
  after[n]=put(client/n,b,(parent/n).stat().st_mode&0o777)
 assert members(client)==sorted(final)
 stable()
 proof={"schema":"heptatorch.combined-client.public-reconstruction.r46.v1","status":"PASS_COMPLETE_CLIENT14_SOURCE_MERGE","client14":str(client),"before":{n:{"path":str(parent/n),**pin(b)}for n,b in hard.items()},"after":after,"native":{"path":str(native),**pin(image)},"complete_parent_inverse":True,"all_three_complete_component_deltas_commute":True,"all12_other_hardsigmoid_client_files_unchanged":True,"all_other_Tensor_and_Module_AST_unchanged":True,"byte_identical_to_original_root_client14":True,"native_image_modified":False,"runtime_arithmetic_added_in_Python":False,"native_execution_performed":False,"full_pytorch_rewrite_complete":False,"source_proof":pin(read(P/"source/merge.json"))}
 return put(out/"SOURCE_PROOF.json",enc(proof))
