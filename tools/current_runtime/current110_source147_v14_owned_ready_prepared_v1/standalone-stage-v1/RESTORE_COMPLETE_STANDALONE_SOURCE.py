#!/usr/bin/env python3
"""Restore complete SOURCE v14 data without installation or model execution."""
from pathlib import Path
import base64,hashlib,json,os
R=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gs(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
code=(R/"prepared/MATERIALIZE_SOURCE147.v14.py").read_bytes();qraw=(R/"prepared/MATERIALIZATION_REQUEST.v14.json").read_bytes();q=json.loads(qraw)
assert pin(code)==dict(bytes=246934,sha256="d11ebb7a4364a233f885d661623d2c2ed6cb774bdd9cbe84a78d89d6cbd7bed9")=={k:q["controller"][k]for k in("bytes","sha256")}
assert pin(qraw)==dict(bytes=18949,sha256="6935a21f45bf0e13fcbbe24116f24563ae67cd647e140f1754771a09a0271e1f")
parts=[];observed=[];offset=0
for i,row in enumerate(q["bundle_parts"]):
 original=(R/"original-envelopes"/("BUNDLE.part%03d.json"%i)).read_bytes();e=json.loads(original);b=base64.b64decode(e["data_base64"],validate=True)
 assert e["part"]==i and e["offset"]==offset and e["source"]==row and pin(b)=={k:row[k]for k in("bytes","sha256")}
 parts.append(b);offset+=len(b);observed.append(dict(index=i,envelope=pin(original),envelope_git_blob_sha=gs(original),binary=pin(b)))
ns={"__name__":"_pure_frozen_v14_reconstruction_no_install_no_SOURCE","__file__":q["controller"]["path"]}
exec(compile(code,ns["__file__"],"exec"),ns)
original=ns["decode_bundle"](parts,q);assert len(original)==88
values,derivation=ns["derive_source147_retry"](original,q);assert len(values)==90 and pin(ns["enc"](derivation))==q["retry_derivation"]
spec,review=ns["preflight"](values,q)
assert len(spec["fixed_inputs"])==2564 and len(spec["closed_directories"])==54 and review["source_stage_files"]==27 and len(review["AST"])==16
expected={"SOURCE_CURRENT.py":dict(bytes=58191,sha256="8626d045e38c2b634231c678ba77c4b005a75b98b19420a5a5761e83b9227223"),"CORE_GROUP_TASK_CURRENT.py":dict(bytes=40188,sha256="8b618ba43b3bc6a2f8a6bd6ff3c0eda4cba7991d8093ef262e00c840cf39a031")}
for name,want in expected.items():assert pin(values["stage/"+name])==want
for name,b in original.items():put(R/"original-values"/name,b)
for name,b in values.items():put(R/"derived-values"/name,b)
put(R/"COMPLETE_DERIVATION.json",ns["enc"](derivation));put(R/"COMPLETE_PREFLIGHT.json",ns["enc"](review))
result=dict(schema="heptatorch.source147.v14.complete-frozen-standalone-source-reconstruction.v1",status="PASS_COMPLETE_ORIGINAL13_ENVELOPES_88_TO90_AND_ORIGINAL_PREFLIGHT",materializer=dict(pin(code),git_blob_sha=gs(code)),request=dict(pin(qraw),git_blob_sha=gs(qraw)),parts=observed,compressed_bytes=offset,original_members=88,derived_members=90,derived_bytes=sum(map(len,values.values())),derived_inventory=[dict(name=n,**pin(b),git_blob_sha=gs(b))for n,b in sorted(values.items())],fixed_inputs=2564,closed_directories=54,stage_members=27,compiled_control_files=16,complete_derivation=pin(ns["enc"](derivation)),complete_preflight=pin(ns["enc"](review)),source_executed=False,model_executed=False,native_executed=False,remote_inputs_modified=False,installation_executed=False,full_SOURCE_admission=None,original32_admission=None)
put(R/"COMPLETE_STANDALONE_RECONSTRUCTION.json",enc(result))
print(json.dumps(dict(status=result["status"],derived_bytes=result["derived_bytes"],source=pin(values["stage/SOURCE_CURRENT.py"]),core_task=pin(values["stage/CORE_GROUP_TASK_CURRENT.py"])),sort_keys=True))
