#!/usr/bin/env python3
"""Derive the complete SOURCE147 static helper from the immutable unified helper."""
import ast,copy,hashlib,json
from pathlib import Path
BASE=Path(__file__).parent
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
R="/heptatorch/current110-source147-inputs-v1"
STAGE=H+"/r56-current110-source147-controls-v1"
UNIT="heptatorch-r47-c188-r56-current110-source147-ci-v1-followupv2.service"
NAME="r56-current110-source147-ci-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def row(path,b):return dict(path=path,**pin(b))
def load(name):return(BASE/name).read_bytes()
def build():
 original=load("original-v2/stage/CURRENT_TARGET_INTEGRATION.py")
 assert pin(original)==dict(bytes=59166,sha256="5131a53e919870de8dd2d28ae3a08c1c2c91b2ae8da7aa02f11f73a26901c50c")
 original_request=load("original-v2/stage/CURRENT_STATIC_REQUEST.json");old=json.loads(original_request)
 query=json.loads(load("query147/materializer/PRODUCER_CONTRACT.json"))
 metadata={n:load("query147/metadata/"+n)for n in("PROFILE.json","SOURCE_INDEX.json","ORIGIN_SOURCE_INDEX.json","MEMBER_PATH_MAP.json")}
 bridge=load("components/semantic/CURRENT110_OWNER_SEMANTIC_BRIDGE.py")
 gate=load("components/CURRENT110_PHYSICAL_GATE.py")
 revision=dict(schema="heptatorch.current110.source147.complete-static-revision.v1",
  previous_request=row(R+"/PRIOR_UNIFIED_STATIC_REQUEST.json",original_request),
  previous_helper=old["helper"],previous_physical_gate=old["physical_gate"],
  canonical_profile=row(R+"/PROFILE.json",metadata["PROFILE.json"]),
  semantic_bridge=row(R+"/CURRENT110_OWNER_SEMANTIC_BRIDGE.py",bridge),
  semantic_relation=dict(path=R+"/COMPLETE_SOURCE_RELATION.json",bytes=5854320,sha256="9e9343ad024be2db2105ccaef2f1b25040852469e2e059dca33c47801babdc5f"),
  current_semantic=dict(path=R+"/CURRENT_SEMANTIC_VIEW.hepta",bytes=15713632,sha256="45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c"),
  current_union=dict(path=R+"/OWNER147_UNION_SPEC.json",bytes=5745332,sha256="e910dcfc2ca990b5c4b10da2e6f5c5731f76874e1787368501eb0524164e0181"),
  current_endpoint=query["current_endpoint"],current_physical_gate=row(R+"/CURRENT110_PHYSICAL_GATE.py",gate),
  current_physical_base=json.loads(metadata["SOURCE_INDEX.json"])["source82"]["tools/current_runtime/source/runtime.hepta"]["path"].split("/source82/")[0],
  complete_current_byte_count=32967803,original110_and1192_input_scope_retained=True,
  full_SOURCE_admission=None,original32_admission=None)
 constants={"CI147_REVISION":revision,"CI147_REVISION_PIN":pin(enc(revision)),
  "CI147_OLD_HELPER":pin(original),"CI147_OLD_REQUEST":pin(original_request)}
 constants_raw=("\n# Canonical current110 explicit source147 extension; prior helper is retained above.\n"+
  "\n".join(name+"=json.loads("+repr(json.dumps(value,sort_keys=True,separators=(",",":")))+")"for name,value in constants.items())+"\n").encode()
 addition=load("STATIC_HELPER147_ADDITION.py")
 source=original+constants_raw+addition
 ast.parse(source)
 tree=ast.parse(original);tail={}
 for n in tree.body:
  if isinstance(n,ast.FunctionDef):tail[n.name]=ast.get_source_segment(original.decode(),n).encode()
 def current_function(name,changes):
  b=tail[name]
  for a,z in changes:
   assert b.count(a)==1,(name,a);b=b.replace(a,z)
  return b+b"\n"
 semantic=current_function("verify_semantic_construction",[
  (b'whole actual current semantic and134plus14',b'whole actual current semantic and147plus14'),
  (b'len(product["union"]["functions"])==134',b'len(product["union"]["functions"])==147'),
  (b'need(proof_value["physical_delta_counts"]==dict(changed=69,added=9,removed=0,unchanged=4392),"all current whole-body relation counts")',b'need(proof_value["physical_delta_counts"]==ci147_delta_counts(prepared["prior47_function_delta"]) and proof_value["previous134_relation"]["physical_delta_counts"]==dict(changed=69,added=9,removed=0,unchanged=4392),"all current and original134 whole-body relation counts")'),
  (b'owner_function_rows=134,owner_helper_rows=14,',b'owner_function_rows=147,owner_helper_rows=14,'),
  (b'complete_current134_plus14_union=product["union"]',b'complete_current147_plus14_union=product["union"]'),
  (b'complete_original24_construction_negatives=product["negative_controls"],all_original130_and132_relations_reexecuted=True,',
   b'complete_original24_construction_negatives=product["negative_controls"],complete_current147_construction_negatives=product["current147_negative_controls"],complete_current147_pin_cache_controls=product["current147_pin_cache_controls"],all_original130_and132_relations_reexecuted=True,all_original134_relations_reexecuted=True,'),
 ])
 final=current_function("finalize_static_endpoint",[(b'owner_function_rows=134,owner_helper_rows=14,',b'owner_function_rows=147,owner_helper_rows=14,')])
 source+=b"\n"+semantic+b"\n"+final
 ast.parse(source)
 original_defs={n.name:ast.get_source_segment(original.decode(),n)for n in ast.parse(original).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 prefix=source[:len(original)]
 assert prefix==original
 out=BASE/"prepared";out.mkdir(exist_ok=True)
 (out/"CURRENT_TARGET_INTEGRATION.py").write_bytes(source)
 (out/"CURRENT_STATIC_REVISION.json").write_bytes(enc(revision))
 q=copy.deepcopy(old);q["helper"]=row(STAGE+"/CURRENT_TARGET_INTEGRATION.py",source)
 q["current_endpoint"]=revision["current_endpoint"];q["physical_gate"]=revision["current_physical_gate"]
 q["physical_base"]=revision["current_physical_base"]
 q["ci_revision"]=revision;q["current_relation"]["factory"]=revision["semantic_bridge"]
 q["current_relation"]["semantic"]=revision["current_semantic"];q["current_relation"]["union"]=revision["current_union"]
 (out/"CURRENT_STATIC_REQUEST.json").write_bytes(enc(q))
 proof=dict(schema="heptatorch.current110.source147.static-helper-complete-inverse.v1",
  before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(source),whole_utf8=source.decode()),
  edits=[dict(before="",after=source[len(original):].decode(),offset=len(original),whole_before=pin(original),whole_after=pin(source))],
  original59166_byte_prefix_retained=True,original_complete_helper_definitions=list(original_defs),
  original_request=pin(original_request),current_request=pin(enc(q)),new_revision=pin(enc(revision)),
  original_runtime_execution=False,full_SOURCE_admission=None,original32_admission=None)
 (out/"STATIC_HELPER_WHOLE_INVERSE.json").write_bytes(enc(proof))
 (out/"STATIC_REQUEST_ENDPOINT_INVERSE.json").write_bytes(enc(dict(schema="heptatorch.complete-metadata-endpoints.v1",before=dict(**pin(original_request),whole_utf8=original_request.decode()),after=dict(**pin(enc(q)),whole_utf8=enc(q).decode()),explicit_added_revision=True)))
 print(json.dumps(dict(helper=pin(source),request=pin(enc(q)),revision=pin(enc(revision))),sort_keys=True))
if __name__=="__main__":build()
