#!/usr/bin/env python3
"""Bind a native entry closure by adding the entire original Owner close body.
The unchanged private27 model remains the semantic prerequisite. No model or native
process is run here and no new claim about arbitrary Owner behavior is made.
"""
from pathlib import Path
UNIT={"bytes":39452,"sha256":"617bf2ac8f2777d5493130a8ebbf37684b86826c2147eab5dbf87c280eab0e4f"}
RELATION={"bytes":85747,"sha256":"fba1b36906a8237fa4400d76eb92afbafc17a5c66e5dff7b8df55233e49265d3"}
def admit(C,root,inputs):
 native=C.read(root/"NATIVE_UNIT_WITH_ORIGINAL_CLOSE.hepta",UNIT)
 relation_raw=C.read(root/"COMPLETE_NATIVE_CLOSE_COMPOSITION.json",RELATION);relation=C.parse(relation_raw)
 parent=root/"parent-component"
 B=C.module(inputs["parent-component/ORIGINAL_BUILDER.py"],parent/"ORIGINAL_BUILDER.py","private_native_entry_original_builder")
 DU=C.module(inputs["parent-component/ORIGINAL_DECLARATIONS.py"],parent/"ORIGINAL_DECLARATIONS.py","private_native_entry_original_declarations")
 CFG=C.module(inputs["parent-component/ORIGINAL_CFG.py"],parent/"ORIGINAL_CFG.py","private_native_entry_original_CFG")
 SSA=C.module(inputs["parent-component/ORIGINAL_SSA.py"],parent/"ORIGINAL_SSA.py","private_native_entry_original_SSA")
 original=inputs["DIAGNOSTIC_UNIT.hepta"];owner=inputs["ORIGINAL_OWNER_ABI_SOURCE.hepta"]
 old=B.parse_source(original,unit=True);up=B.parse_source(native,unit=True);own=B.parse_source(owner,unit=True)
 C.need(B.LIMITS==C.LIMITS and len(old["definitions"])==27 and len(up["definitions"])==28,"original14 limits and exact27 plus original close")
 C.need("close"not in old["definitions"]and set(up["definitions"])==set(old["definitions"])|{"close"}and all(up["definitions"][n]==b for n,b in old["definitions"].items()),"every original27 body byte identical")
 close=own["definitions"]["close"];C.need(up["definitions"]["close"]==close and up["signatures"]["close"]==own["signatures"]["close"],"entire original close body and ABI")
 C.need(close==b'fn close(state:buffer) -> () effects(alloc,trap) entry(b0)\nblock b0(state:buffer)\n  _ = owner.drop(state)\n  ret()\nend\n',"exact original cleanup operation and first-effect order")
 C.need(up["imports"]=={}and set(up["exports"])==set(up["definitions"]),"one closed exported28 function unit")
 oldexports=b"exports("+",".join(old["definitions"]).encode()+b")\n";newexports=oldexports[:-2]+b",close)\n"
 C.need(original.count(oldexports)==1 and native==original.replace(oldexports,newexports,1)+close,"entire native source derivation")
 C.need(native[:-len(close)].replace(newexports,oldexports,1)==original,"whole original27 unit reverse")
 C.need(relation["original_unit"]["whole_utf8"].encode()==original and relation["native_unit"]["whole_utf8"].encode()==native and relation["whole_original_close"]["whole_utf8"].encode()==close,"complete frozen composition endpoints")
 C.need(C.pin(owner)=={k:relation["original_owner"][k]for k in("bytes","sha256")}and owner[relation["whole_original_close"]["original_owner_offset"]:][:len(close)]==close,"exact original Owner role and full source span")
 edits=relation["edits"];C.need(len(edits)==2 and edits[0]==dict(kind="export_original_close",offset=original.index(oldexports),before_utf8=oldexports.decode(),after_utf8=newexports.decode())and edits[1]==dict(kind="append_entire_original_close",offset=len(original)+6,before_utf8="",after_utf8=close.decode()),"both complete source edits and exact positions")
 C.need(relation["original_semantic_component_functions"]==27 and relation["native_entry_closure_functions"]==28 and relation["all27_original_bodies_unchanged"]is True,"explicit semantic and native closure populations")
 rows=[]
 for name,body in up["definitions"].items():
  d=DU.inspect_function(body);c=CFG.inspect(body);s=SSA.highest_slot(body)
  C.need(d["status"]=="PASS_UNIQUE_DECLARATIONS"and not c["unreachable"]and s<=2047,"all28 original declaration/CFG/SSA predicates")
  rows.append(dict(name=name,body=C.pin(body),declarations=d,CFG=CFG.summary(c),highest_slot=s,signature=[[v.decode()for v in part]for part in up["signatures"][name]]))
 C.need(C.read(root/"NATIVE_UNIT_WITH_ORIGINAL_CLOSE.hepta",UNIT)==native and C.read(root/"COMPLETE_NATIVE_CLOSE_COMPOSITION.json",RELATION)==relation_raw,"native closure inputs remain whole and unchanged")
 report=dict(schema="heptatorch.private27.exact-original-close-native-entry-source.v1",status="PASS_COMPLETE_NATIVE28_ENTRY_SOURCE_CLOSURE",original_unit=C.pin(original),native_unit=UNIT,complete_relation=RELATION,original_Owner_source=C.pin(owner),original_close_body=C.pin(close),semantic_component_functions=27,native_entry_closure_functions=28,all27_original_bodies_byte_identical=True,original_close_body_and_ABI_byte_identical=True,complete_source_forward_and_inverse=True,source_counts={k:up[k]for k in("functions","blocks","instructions")},original14_limits=C.LIMITS,complete28_source_rows=rows,original27_model_still_required=True,new_Owner_algorithm=False,Owner_operation_executed=False,source_model_executed=False,native_tool_executed=False,native_application_executed=False,runtime_qualified=False)
 return native,report,set(up["definitions"])
