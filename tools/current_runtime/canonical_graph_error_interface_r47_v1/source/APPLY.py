"""Reversible canonical graph ABI and two public-error method changes."""
import ast,hashlib
EXPECTED_METHODS = [{"class_name":"TensorSession","method_name":"from_bytes","before":{"bytes":660,"sha256":"385af54639e29a72c09cd033cd753f4fec9bb2e0c2f72a31ddb70872ae780241"},"after":{"bytes":875,"sha256":"c1fb777743a866873a513fe7bca96a99a9d8ac1cd2b0ef72b1bbcb4853778d17"}},{"class_name":"Tensor","method_name":"backward","before":{"bytes":491,"sha256":"900d98c49cecdf133159b40d00ba9dafc182d1a3e3652b6682cbb7429f33f82e"},"after":{"bytes":781,"sha256":"6584585f614781cdf1a6d86a93949c0e288d17fd3d8516f1ea49b4daae4d4a35"}}]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def method(raw,cn,mn):
 tree=ast.parse(raw);cs=[n for n in tree.body if isinstance(n,ast.ClassDef)and n.name==cn];assert len(cs)==1
 fs=[n for n in cs[0].body if isinstance(n,ast.FunctionDef)and n.name==mn];assert len(fs)==1;f=fs[0]
 return "".join(raw.decode().splitlines(keepends=True)[min([f.lineno]+[n.lineno for n in f.decorator_list])-1:f.end_lineno]).encode()
def unchanged_projection(raw):
 tree=ast.parse(raw)
 for c in tree.body:
  if isinstance(c,ast.ClassDef):
   c.body=[n for n in c.body if not(isinstance(n,ast.FunctionDef)and(c.name,n.name)in{("TensorSession","from_bytes"),("Tensor","backward")})]
 return ast.dump(tree,include_attributes=False)
def apply(before,GT,GV,GS,ES):
 assert set(before)=={"source82","client14","canonical_client14"}
 clients={g:before[g]for g in("client14","canonical_client14")}
 graph=GT.forward(clients,GS);assert GT.inverse(graph,GS)==clients
 graph_proof=GV.verify(clients,graph,GS)
 source=graph["canonical_client14"]["heptatorch/_tensor.py"];text=source.decode()
 assert len(ES["edits"])==len(EXPECTED_METHODS)==2
 for e,p in zip(ES["edits"],EXPECTED_METHODS):
  assert e["class_name"]==p["class_name"]and e["method_name"]==p["method_name"]
  assert pin(e["before"].encode())==p["before"]and pin(e["after"].encode())==p["after"]
  assert method(source,e["class_name"],e["method_name"])==e["before"].encode()
  assert text.count(e["before"])==1;text=text.replace(e["before"],e["after"],1)
 final=text.encode()
 assert unchanged_projection(source)==unchanged_projection(final)
 assert method(before["client14"]["heptatorch/_tensor.py"],"TensorSession","from_bytes")==method(final,"TensorSession","from_bytes")
 for e in ES["edits"]:assert method(final,e["class_name"],e["method_name"])==e["after"].encode()
 for e in reversed(ES["edits"]):
  assert text.count(e["after"])==1;text=text.replace(e["after"],e["before"],1)
 assert text.encode()==source
 after=dict(source82=dict(before["source82"]),client14=dict(graph["client14"]),canonical_client14=dict(graph["canonical_client14"]))
 after["canonical_client14"]["heptatorch/_tensor.py"]=final
 restored={g:dict(after[g])for g in("client14","canonical_client14")};restored["canonical_client14"]["heptatorch/_tensor.py"]=source
 assert GT.inverse(restored,GS)==clients
 assert after["source82"]==before["source82"]and after["client14"]==before["client14"]
 for g in("canonical_client14","client14"):
  for n,b in after[g].items():compile(b,n,"exec")
 return after,dict(status="PASS_CANONICAL_GRAPH_AND_ERROR_METHOD_FORWARD_INVERSE",graph=graph_proof,methods=EXPECTED_METHODS,whole110_forward_inverse=True,all82_HIA_sources_unchanged=True,matching14_unchanged=True,native_executed=False,Torch_executed=False)
