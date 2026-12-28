"""Offline exact package and fresh cut relation; no SOURCE/compiler/native execution."""
import base64,hashlib,json,resource,signal,sys,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(45)
P=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
mr=(P/"MANIFEST.json").read_bytes();assert pin(mr)==json.loads((P/"LOCK.json").read_bytes())["manifest"]
M=json.loads(mr);raw={}
for n,e in M["files"].items():
 q=Path(n);assert not q.is_absolute()and all(x not in(".","..")for x in q.parts)
 path=P/q;assert not any(x.is_symlink()for x in(path,*path.parents))
 raw[n]=path.read_bytes();assert pin(raw[n])==ident(e)
assert raw["READ_PACKAGE.py"]==Path(__file__).read_bytes()
R=json.loads(raw["records/REPORT.json"]);text=raw["records/COMPLETE_PROOF.json.zlib.b64"]
assert text.endswith(b"\n")and text.count(b"\n")==1
packed=base64.b64decode(text[:-1],validate=True);assert pin(packed)==ident(R["proof"]["file"])
d=zlib.decompressobj();data=d.decompress(packed)+d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(data)==R["proof"]["decoded"]
proof=json.loads(data);S=json.loads(raw["source/SPEC.json"])
V=types.ModuleType("_query96_portable_cut");exec(compile(raw["source/VERIFY.py"],"VERIFY.py","exec"),V.__dict__)
fresh=V.verify(S);assert canon(fresh)==canon(proof["cut"])
assert proof["source_relation"]["both_runtime_and_unit_composition_orders_equal"]and proof["source_relation"]["all_four_full_source_inverses"]
assert proof["source_relation"]["variants"]==R["variants"]
assert R["exit_code"]==0 and R["all_original_inputs_unchanged"]and R["all_control_inputs_unchanged"]
assert all(R[k]is None for k in("SOURCE_qualification","cold_qualification","native_qualification","performance_qualification"))
print(json.dumps(dict(status="PASS_OFFLINE_PACKAGE_AND_FRESH_QUERY96_CUT",symbolic_assignments=4,concrete_controls=2304,negative_controls=6,physical_source_relations_reexecuted=False,SOURCE_qualification=None,cold_qualification=None,native_qualification=None,performance_qualification=None),sort_keys=True))
