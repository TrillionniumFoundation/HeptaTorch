import ast,hashlib,json,os,stat,sys
from pathlib import Path
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
O=Path("/home/qian-qi/heptatorch-1b03-index866-final-remote-archive-source-v2");os.umask(0o077);O.mkdir(exist_ok=False);(O/"prepare.py").write_text(sys.argv[1])
raw=sys.stdin.buffer.read();(O/"prepare-input.json").write_bytes(raw);p=json.loads(raw);s=p["source"];up=p["upstream"]
assert hashlib.sha256(up.encode()).hexdigest()=="3cbd245771ec662054d3595f7ebf399b96aaf4f15d59c6e706db1cf56bdc0a50"
assert len(s.encode())==p["pin"]["bytes"]and hashlib.sha256(s.encode()).hexdigest()==p["pin"]["sha256"]
inverse=s
for e in reversed(p["edits"]):
 assert inverse.count(e["after"])==e["count"];inverse=inverse.replace(e["after"],e["before"])
assert inverse==up and len(p["edits"])==8
tree=ast.parse(s);compile(tree,"complete-index866-range-census-v2","exec")
(O/"reader.py").write_text(s);(O/"upstream-source-only-v1.py").write_text(up)
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in("need","physical","complete_tree_census")];assert len(nodes)==3
scope=dict(os=os,stat=stat,Path=Path)
exec(compile(ast.Module(body=nodes,type_ignores=[]),"exact-source-census-functions","exec"),scope)
guards=[n for n in ast.walk(tree)if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=="need"and any(isinstance(x,ast.Constant)and x.value=="all and only every actual request, receipt, successful or failed body, and per-object report"for x in n.value.args)]
assert len(guards)==1;guard=compile(ast.Module(body=guards,type_ignores=[]),"exact-source-census-admission","exec")
controls=[]
for name,extra in(("complete",None),("unreferenced-failed-response","body"),("unreferenced-empty-directory","directory")):
 root=O/"census-controls"/name/"requests";folder=root/"0000";folder.mkdir(parents=True);files=set()
 for leaf in("report.json","000000000000-attempt-0.request.json","000000000000-attempt-0.receipt.json","000000000000-attempt-0.body"):
  f=folder/leaf;f.write_bytes(b"");files.add(str(f))
 if extra=="body":(folder/"unreferenced-failure.body").write_bytes(b"retained")
 if extra=="directory":(root/"unreferenced-directory").mkdir()
 scope.update(request_census=scope["complete_tree_census"](root),request_files=files,expected_request_directories={str(root),str(folder)})
 caught=None
 try:exec(guard,scope)
 except AssertionError as e:caught=str(e)
 assert(caught is None)==(extra is None)
 controls.append(dict(name=name,expected_accept=extra is None,actual_accept=caught is None,error=caught,actual_census=scope["request_census"]))
producer=Path("/home/qian-qi/heptatorch-1b03-index866-archive-v2/producer.py").read_bytes();assert hashlib.sha256(producer).hexdigest()=="8c985c16291bf1f3ef6a3016634b17f19181de0eefe78333116b3ce57c39b7c2"
text=producer.decode();fragment=text[text.index(" seen=set();count=0;total=0;lookup="):text.index(" actual=inspect(archive);parts=[]")]
assert len(fragment.encode())==726 and hashlib.sha256(fragment.encode()).hexdigest()=="4b7f9468b7de4a801b6648de97adf4d3e840b72bba1d86f99c3928029f5fd2cf"
(O/"upstream-archive-producer.py").write_bytes(producer);(O/"whole-original-member-reader.py").write_text(fragment)
r=dict(status="PASS_SOURCE_AND_EXACT_REQUEST_CENSUS_CONTROLS",source=p["pin"],whole_source_v1_inverse=True,edits=p["edits"],controls=controls,negative_controls=2,complete_positive_control=True,standalone_syntax_compile=True,whole_original_member_reader_sha256=hashlib.sha256(fragment.encode()).hexdigest(),actual_range_or_archive_reader_executed=False,native_executed=False,Torch_executed=False)
(O/"source-admission.json").write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:r[k]for k in("status","source","whole_source_v1_inverse","negative_controls","complete_positive_control","actual_range_or_archive_reader_executed")},sort_keys=True),flush=True)
