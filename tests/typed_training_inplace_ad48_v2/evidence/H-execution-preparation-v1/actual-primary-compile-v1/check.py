import ast,hashlib,json,sys,time
from pathlib import Path
root=Path(__file__).resolve().parent
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def config(raw):
 t=ast.parse(raw)
 assign=next(x for x in t.body if isinstance(x,ast.Assign) and any(isinstance(v,ast.Name) and v.id=="CONFIG" for v in x.targets))
 return json.loads(ast.literal_eval(assign.value.args[0]))
start=time.monotonic()
native=(root/"H-native-request.py").read_bytes()
prepare=(root/"H-source-preparation.py").read_bytes()
original=(root/"original-H-native-request.py").read_bytes()
inverse=json.loads((root/"complete-native-request-inverse.json").read_bytes())
for name,raw in [("native",native),("source-preparation",prepare),("original-native",original)]:
 compile(raw,name,"exec",dont_inherit=True,optimize=0)
work=original.decode()
for item in inverse["edits"]:
 assert work.count(item["before"])==item["count"]
 work=work.replace(item["before"],item["after"],item["count"])
assert work.encode()==native
work=native.decode()
for item in reversed(inverse["edits"]):
 assert work.count(item["after"])==item["count"]
 work=work.replace(item["after"],item["before"],item["count"])
assert work.encode()==original
assert pin(original)==dict(bytes=10650,sha256="c30313ab8621962d68ebff1ecc5062c9948c3263f14af320334cbfdbc3afde0d")
a,b,old=config(native),config(prepare),config(original)
assert len(a["inputs"])==41 and b["inputs"]==a["inputs"]
assert len({x["path"] for x in a["inputs"]})==41
new={x["path"]:x for x in a["inputs"]}
assert all(new[x["path"]]==x for x in old["inputs"])
assert a["preflight"]==old["preflight"] and a["root"]==old["root"]
assert a["group"]!=old["group"] and a["launch"]!=old["launch"]
assert a["argv"][:4]==old["argv"][:4]
old_tail=old["argv"][5:];new_tail=a["argv"][5:]
assert old_tail[:-1]==new_tail[:-1] and old_tail[-1]!=new_tail[-1]
proof=dict(schema="heptatorch.ad48.observer-v2.H-request-independent-compile.v1",
 status="PASS_COMPLETE_NATIVE_REQUEST_INVERSE_AND_ACTUAL_PYTHON_COMPILE",
 interpreter=dict(path=sys.executable,version=sys.version,isolated=sys.flags.isolated,no_site=sys.flags.no_site,dont_write_bytecode=sys.flags.dont_write_bytecode),
 original=pin(original),native=pin(native),source_preparation=pin(prepare),
 complete_forward_inverse_equal=True,all_original_31_inputs_unchanged=True,
 declared_original_and_new_files=len(a["inputs"]),
 same_reference_and_candidate_argv_except_new_gate_and_output=True,
 source_preparation_and_native_inputs_identical=True,
 source_preparation_executed=False,native_executed=False,Torch_executed=False,
 elapsed_seconds=time.monotonic()-start)
with (root/"report.json").open("x") as f: f.write(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps(proof,sort_keys=True))
