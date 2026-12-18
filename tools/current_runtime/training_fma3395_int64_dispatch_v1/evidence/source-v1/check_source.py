import ast,hashlib,json,pathlib,sys,tty
tty.setraw(sys.stdin.fileno());print("READY_EXACT_DISPATCH_SOURCE",flush=True)
files=json.loads(sys.stdin.buffer.readline());root=pathlib.Path("/tmp/HeptaTorch-I64-dispatch-source-preflight-v1");root.mkdir(exist_ok=False);here=root/"package";here.mkdir()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for name,text in files.items():
 assert pathlib.Path(name).name==name
 path=here/name;raw=text.encode()
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o644);assert path.read_bytes()==raw
 if name.endswith(".py"):ast.parse(raw,filename=str(path));compile(raw,str(path),"exec",dont_inherit=True)
config=json.loads((here/"config.json").read_bytes())
for name,want in config["local"].items():assert pin((here/name).read_bytes())==want
pairs=(("command_dispatch.py","command_dispatch_r147.py","command-dispatch-r150-inverse.json"),("command_dispatch_r147.py","command_dispatch_r146.py","command-dispatch-r147-inverse.json"),("binary_prefix.py","binary-prefix-r147.py","binary-prefix-r150-inverse.json"),("publisher_domain.py","publisher-domain-r149.py","publisher-domain-r150-inverse.json"),("f64_clone_guard.py","previous-f64-clone-guard.py","f64-helper-inverse.json"),("basis-driver-r150.py","previous-driver-r147.py","driver-r150-inverse.json"),("run.py","basis-driver-r150.py","driver-I64-inverse.json"))
reports=[]
for current,prior,journal in pairs:
 new=(here/current).read_bytes();old=(here/prior).read_bytes();j=json.loads((here/journal).read_bytes())
 assert pin(new)==j["derived"] and pin(old)==j.get("original",j.get("previous"))
 restored=new.decode()
 for e in reversed(j["edits"]):
  if "offset" in e:
   at=e["offset"];assert restored[at:at+len(e["after"])]==e["after"];restored=restored[:at]+e["before"]+restored[at+len(e["after"]):]
  else:
   assert restored.count(e["after"])==e.get("count",1);restored=restored.replace(e["after"],e["before"])
 assert restored.encode()==old
 replay=old.decode()
 for e in j["edits"]:
  if "offset" in e:
   at=e["offset"];assert replay[at:at+len(e["before"])]==e["before"];replay=replay[:at]+e["after"]+replay[at+len(e["before"]):]
  else:
   assert replay.count(e["before"])==e.get("count",1);replay=replay.replace(e["before"],e["after"])
 assert replay.encode()==new
 reports.append(dict(current=current,prior=prior,current_pin=pin(new),prior_pin=pin(old),complete_inverse=True,complete_forward=True))
def def_ast(name):
 return {node.name:ast.dump(node,include_attributes=False) for node in ast.parse((here/name).read_bytes()).body if isinstance(node,ast.FunctionDef)}
olddefs=def_ast("command_dispatch_r147.py");newdefs=def_ast("command_dispatch.py")
names=("retained_bodies","command_prefixes","command_family_suffix","frame_family_induction","entry_protocol","lookup_domains","command_argument_domain")
assert all(newdefs[n]==olddefs[n] for n in names)
result=dict(status="PASS_ALL_ORIGINAL_DISPATCH_SOURCE_AND_SEVEN_COMPLETE_INVERSES",files={n:pin((here/n).read_bytes()) for n in files},whole_inverses=reports,unchanged_predicate_ASTs=list(names),native_executed=False,Torch_executed=False,actual13_not_yet_executed=True,original33_qualified=False,original35_qualified=False)
(root/"preflight.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print(json.dumps(result,sort_keys=True),flush=True)
