#!/usr/bin/env python3
"""Materialize and check the complete frozen160 capsule without executing its modules."""
import ast,hashlib,json,pathlib,sys
R=pathlib.Path("/dev/shm/heptatorch-ng6-singlelinear160-native-prep-r156-v1")
W={"bytes":1074218,"sha256":"2f4c5ffed531f0232233068df9aa90335f0fd828280fc0006a1ae847a75b62b4"}
def need(q,m):
 if not q:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"complete create-only readback")
def inverse(raw,edits,reverse=False):
 s=raw.decode()
 for e in (list(reversed(edits)) if reverse else edits):
  a,b=(e["after"],e["before"]) if reverse else (e["before"],e["after"])
  need(s.count(a)==e["count"],"complete edit occurrence count");s=s.replace(a,b)
 return s.encode()
raw=b"".join(p.read_bytes() for p in sorted((R/"incoming").glob("part-*.bin")));need(pin(raw)==W,"complete74 packet bytes")
D=json.loads(raw);save(R/"packet.json",raw);F={}
asts=[]
for name,row in D["files"].items():
 rel=pathlib.PurePosixPath(name);need(not rel.is_absolute() and ".." not in rel.parts,"literal capsule path")
 b=row["text"].encode();need(pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"]),"whole packet file pin")
 F[name]=b;save(R/"capsule"/name,b)
 if name.endswith(".py"):ast.parse(b.decode(),filename=name);asts.append(name)
idx=json.loads(F["probe/source-index.json"])
need(pin(F["probe/source-index.json"])==D["source_manifest"] and set(idx["files"])=={n[6:] for n in F if n.startswith("probe/") and n!="probe/source-index.json"},"complete65 source census")
for name,want in idx["files"].items():need(pin(F["probe/"+name])==want,"whole source-index binding")
counts={}
for file in ("whole-source-inverses.json","whole-immediate-inverses.json"):
 proof=json.loads(F["probe/"+file]);need(len(proof["files"])==9,"all original nine reader chains")
 for name,row in proof["files"].items():
  before=F["probe/"+row["basis"]];after=F["probe/"+name]
  need(pin(before)==row["original"] and pin(after)==row["effective"],"complete module endpoints")
  need(inverse(before,row["edits"])==after and inverse(after,row["edits"],True)==before,"whole module forward/inverse")
 counts[file]=sum(len(r["edits"]) for r in proof["files"].values())
for fn,basis in (("controller-inverse.json","original-div48-controller.py"),("controller-immediate-inverse.json","original-singlediv80-controller.py")):
 p=json.loads(F[fn]);need(pin(F[basis])==p["original"] and pin(F["controller.py"])==p["effective"],"whole controller endpoints")
 need(inverse(F[basis],p["edits"])==F["controller.py"] and inverse(F["controller.py"],p["edits"],True)==F[basis],"all original controller predicates preserved")
need(F["probe/engine.py"]==F["probe/basis-singlediv80-engine.py"],"entire original80 engine unchanged")
need(pin(F["probe/model.py"])==dict(bytes=2040,sha256="dd403d47104a8b02b11418bbb9a00fed5fba727866fdf2e549516c152db567da"),"entire original80 graph model unchanged")
C=json.loads(F["probe/runtime-config.json"]);cold=pathlib.Path("/dev/shm/heptatorch-ng6-singlelinear-existing-data-r156-v1/restored-cold-v1/files");ref=pathlib.Path("/dev/shm/heptatorch-ng6-singlelinear-existing-data-r156-v1/restored-reference-v1/files")
for name,want in C["cold_files"].items():need(pin((cold/name).read_bytes())==want,"complete actual H cold metadata")
for name,want in C["reference_source_files"].items():need(pin((ref/"source"/name).read_bytes())==want,"complete actual160 reference source")
for name,want in C["reference_files"].items():
 if (ref/name).is_file():need(pin((ref/name).read_bytes())==want,"complete actual small160 reference output")
rows=json.loads(F["probe/cases.json"]);need(len(rows)==160 and sum(len(r["actions"]) for r in rows)==480 and sum(r["error_events"] for r in rows)==0 and sum(sum(a.startswith("backward_") for a in r["actions"]) for r in rows)==408,"entire literal160 population")
need(all(r["operation"] in ("add","sub") and r["requires_grad"] in ([True,False],[False,True]) and not r["shared_parent"] for r in rows),"complete declared one-gradient domain")
out=dict(status="PASS_COMPLETE74_CAPSULE_AST_CENSUS_AND_ALL_SOURCE_INVERSES",packet=pin(raw),files=len(F),source_files=len(idx["files"]),python_asts=asts,inverse_edits=counts,cold_metadata_files=len(C["cold_files"]),reference_source_files=len(C["reference_source_files"]),cases=160,events=480,backward=408,errors=0,Torch_executed=False,native_executed=False,source_modules_executed=False,all_original_engine_model_bytes_unchanged=True)
b=(json.dumps(out,sort_keys=True,indent=2)+"\n").encode();save(R/"preparation-report.json",b);print(json.dumps(dict(status=out["status"],files=len(F),AST=len(asts),report=pin(b))))
