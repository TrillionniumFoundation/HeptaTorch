from pathlib import Path
import ast,base64,hashlib,json
ROOT=Path("/run/heptatorch-root-workbench/wave49-evidence")
P=ROOT/"checkout/tools/current_runtime/combined_core3700_adam_order_v1"
PATCH=Path("/run/heptatorch-root-workbench/adam-order3700/source-package")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def js(p):return json.loads(p.read_bytes())
source=P/"source-package";lock=js(source/"source-lock.json")
assert len(lock["files"])==4 and {p.name for p in source.iterdir()}==set(lock["files"])|{"source-lock.json"}
for name,want in lock["files"].items():assert pin((source/name).read_bytes())==want
composer=(source/"compose.py").read_bytes();ast.parse(composer)
contract=js(source/"contract.json")
assert contract["functions"]==3700 and contract["changed_functions"]==["owned_adam_element","owned_amsgrad_element4"] and contract["unchanged_functions"]==3698 and not contract["added_functions"]
assert contract["original_global_patch_capacity"]==32768 and contract["original_SSA_ceiling"]==2047 and contract["original_max_block_arguments"]==16
assert contract["source_input_populations"]==dict(focused=5,common_native=16,basis_native=364,Adam=12,MSE=25,patch=9)
v1=(P/"evidence/H-source-request-v1/stage-and-check.py").read_bytes()
v2=(P/"evidence/H-source-request-v2/stage-and-check.py").read_bytes()
derivation=js(P/"evidence/H-source-request-v2/stage-derivation.json")
assert pin(v1)==derivation["original"] and pin(v2)==derivation["derived"]
out=v1.decode()
for c in derivation["changes"]:
 assert out.count(c["before"])==c["count"];out=out.replace(c["before"],c["after"],c["count"])
assert out.encode()==v2
for c in reversed(derivation["changes"]):
 assert out.count(c["after"])==c["count"];out=out.replace(c["after"],c["before"],c["count"])
assert out.encode()==v1 and len(derivation["changes"])==2
tree=ast.parse(v2)
payload=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(a,ast.Name) and a.id=="PAYLOAD" for a in x.targets))
rows=json.loads(base64.b64decode(payload,validate=True));assert len(rows)==14
seen=set()
for row in rows:
 path=Path(row["path"]);assert len(path.parts)>=2 and path.parts[0] in ("source-package","patch-package") and ".." not in path.parts and row["path"] not in seen
 raw=base64.b64decode(row["base64"],validate=True);assert pin(raw)=={k:row[k] for k in ("bytes","sha256")}
 expected=source.joinpath(*path.parts[1:]) if path.parts[0]=="source-package" else PATCH.joinpath(*path.parts[1:])
 assert expected.read_bytes()==raw;seen.add(row["path"])
assert len([p for p in seen if p.startswith("source-package/")])==5 and len([p for p in seen if p.startswith("patch-package/")])==9
assert pin((P/"evidence/source-prepared-v1/original-focused-patch-report.json").read_bytes())==dict(bytes=3735,sha256="ba60a1b8f0141ab1a88143c1b6859bd07aff4dd596f9dda42b499fa5fdaf8963")
request=js(P/"evidence/H-source-request-v2/request.json");launch=js(P/"evidence/H-source-request-v2/launch-sdk.json");identity=js(P/"evidence/H-source-request-v2/identity.json")
assert request["timeout_seconds"]==1200 and request["args"][:4]==["-I","-S","-B","-c"]
for key in ("args","executable","cwd","host","idempotency_key"):assert request[key]==launch["job"][key]
assert launch["job"]["id"]==identity["job_id"]=="1a28c54c7f6-774e-7261" and launch["job"]["request_digest"]==identity["request_digest"]=="647ba3f12b7383540b4df18f456bc1661534cda6e7c2a5bd7296bb63e140754d"
assert launch["launch"]["ok"] and launch["job"]["launch_state"]=="launched" and not launch["reused"]
assert pin(v2)["sha256"] in request["args"][-1] and str(len(v2)) in request["args"][-1]
result=dict(schema="heptatorch.root-adam3700-source-prepared.v1",status="PASS_COMPLETE14_FROZEN_PAYLOAD_AND_TWO_STAGE_INVERSES",source_package_files=5,unchanged_focused_patch_files=9,functions=3700,whole_bodies_changed=2,other_bodies_required_unchanged=3698,original_source_populations=contract["source_input_populations"],whole_composer=pin(composer),whole_stage_v1=pin(v1),whole_stage_v2=pin(v2),stage_changes=2,original_phase_timeout_seconds=1200,global_patch_capacity=32768,actual_launch=identity,root_full_source_composition_executed=False,new_native_qualification=False,full_pytorch_acceptance="HOLD")
(ROOT/"adam-successor-source-root-review.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True))
