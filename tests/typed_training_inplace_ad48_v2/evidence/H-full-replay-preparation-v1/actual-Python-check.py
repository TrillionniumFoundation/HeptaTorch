import ast,hashlib,json,sys,time
from pathlib import Path
root=Path(__file__).resolve().parent
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def config(raw):
 tree=ast.parse(raw)
 node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=="CONFIG" for x in n.targets))
 return json.loads(ast.literal_eval(node.value.args[0]))
start=time.monotonic()
old=(root/"original-H-full-replay-request.py").read_bytes()
new=(root/"H-pure-request.py").read_bytes()
native=(root/"H-native-request.py").read_bytes()
spec=json.loads((root/"complete-pure-request-inverse.json").read_bytes())
for name,raw in [("original-pure",old),("derived-pure",new),("derived-native",native)]:
 compile(raw,name,"exec",dont_inherit=True,optimize=0)
assert pin(old)==dict(bytes=10775,sha256="9e39910630c69d2ccdaf31b2fe4ac636d763b8d4696837f906444b3cfbc1570e")
work=old.decode()
for edit in spec["edits"]:
 assert work.count(edit["before"])==edit["count"]
 work=work.replace(edit["before"],edit["after"],edit["count"])
assert work.encode()==new
for edit in reversed(spec["edits"]):
 assert work.count(edit["after"])==edit["count"]
 work=work.replace(edit["after"],edit["before"],edit["count"])
assert work.encode()==old
a,b,n=config(old),config(new),config(native)
assert b["inputs"]==n["inputs"] and len(b["inputs"])==41
lookup={x["path"]:x for x in b["inputs"]}
assert len(lookup)==41 and all(lookup[x["path"]]==x for x in a["inputs"])
assert b["root"]==a["root"]==n["root"] and b["preflight"]==a["preflight"]==n["preflight"]
assert b["argv"][4]==n["argv"][4] and b["argv"][:4]==a["argv"][:4]
assert b["argv"][b["argv"].index("--mode")+1]=="replay"
assert b["argv"][b["argv"].index("--output")+1]==b["group"]
assert b["argv"][b["argv"].index("--evidence")+1]==n["group"]+"/execution"
for flag in ["--binary","--build-report","--parent-source","--build-repository","--reference"]:
 assert b["argv"][b["argv"].index(flag)+1]==a["argv"][a["argv"].index(flag)+1]==n["argv"][n["argv"].index(flag)+1]
assert b["group"] not in (a["group"],n["group"])
assert b["launch"] not in (a["launch"],n["launch"])
report=dict(schema="heptatorch.ad48.observer-v2.actual-H-replay-request-source-check.v1",
 status="PASS_COMPLETE_ORIGINAL_REPLAY_REQUEST_INVERSE_AND_PYTHON_COMPILE",
 original=pin(old),derived=pin(new),bound_native_request=pin(native),
 original_31_declared_inputs_preserved=True,all_41_declared_inputs_equal_native=True,
 only_fresh_v2_native_capture_replayed=True,all_original_reference_candidate_resource_and_terminal_predicates_unchanged=True,
 interpreter=dict(path=sys.executable,version=sys.version,isolated=sys.flags.isolated,no_site=sys.flags.no_site,dont_write_bytecode=sys.flags.dont_write_bytecode),
 native_executed=False,pure_executed=False,Torch_executed=False,H_RPC_executed=False,
 elapsed_seconds=time.monotonic()-start)
with (root/"report.json").open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
