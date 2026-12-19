from pathlib import Path
import hashlib,json,zlib
ROOT=Path("/tmp/heptatorch-contract-gaps-adam-tail3700-v1/source-proof-readback-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
g=b"".join(p.read_bytes() for p in sorted((ROOT/"chunks").glob("*.bin")))
assert pin(g)==dict(bytes=253192,sha256="8f3a24cddf66743a38e1084f1341f0279372ba6f60ad2b12c2aee69534422029")
z=zlib.decompressobj(31);raw=z.decompress(g)+z.flush()
assert z.eof and not z.unused_data and not z.unconsumed_tail
assert pin(raw)==dict(bytes=1852008,sha256="4aa61f33a5429ef08d848a5252c43c45b8bd967dc61fe8fa35344d131d9c4a1e")
d=json.loads(raw);assert enc(d)==raw
assert d["status"]=="PASS_COMPLETE_CORE3700_ADAM_ORDER_SOURCE_ONLY" and d["functions"]==3700
assert d["changed_functions"]==["owned_adam_element","owned_amsgrad_element4"] and d["added_functions"]==[] and d["unchanged_parent_functions"]==3698
assert len(d["all_seventeen_direct_whole_source_inverses"])==17 and all(x["complete_byte_inverse"] for x in d["all_seventeen_direct_whole_source_inverses"])
children=[]
for obj,key in [("complete_original_common3700_source_proof","original_common3700_source_proof_identity"),("complete_original_common3700_physical_admission","original_common3700_physical_identity"),("complete_focused_patch_proof","focused_patch_proof_identity")]:
 actual=pin(enc(d[obj]));assert actual==d[key];children.append(dict(complete_object=obj,actual_identity=actual,identity_field=key))
assert d["complete_original_common3700_physical_admission"]["source_proof"]==d["original_common3700_source_proof_identity"]
c=d["complete_original_partition_report"]["partition_capacity"]
assert c["units"]==32 and c["external_call_sites"]==32357 and c["global_patch_capacity"]==32768
assert len(d["negative_controls"])==5 and len(d["complete_focused_patch_proof"]["negative_controls"])==4
root="/tmp/HeptaTorch-combined-core3700-adam-order-source-H-v2/source"
occurrences=[]
def walk(v,p):
 if isinstance(v,dict):
  for k,x in v.items():
   if root in k:occurrences.append(dict(kind="key",parent=p,key=k))
   walk(x,p+[k])
 elif isinstance(v,list):
  for i,x in enumerate(v):walk(x,p+[i])
 elif isinstance(v,str) and root in v:occurrences.append(dict(kind="string",path=p,value=v))
walk(d,[])
inventory=dict(status="INVENTORY_ONLY_NOT_AN_ADMITTED_TRANSFORMATION",output_root=root,source_proof=pin(raw),occurrences=occurrences)
report=dict(status="PASS_COMPLETE_SOURCE_PROOF_CRC_EOF_LENGTH_SHA_CANONICAL_JSON_AND_CHILD_IDENTITIES",gzip=pin(g),raw=pin(raw),
 source=d["source"],functions=3700,changed_functions=d["changed_functions"],unchanged_functions=3698,
 direct_ancestor_inverses=17,units=32,external_call_sites=32357,capacity=32768,original_patch_controls=4,new_controls=5,
 complete_children_identity_checks=children,path_occurrences=len(occurrences),native_or_Torch_executed=False,
 numeric_qualification=False,complete_source_gate_reexecution_by_this_transfer=False)
for name,b in [("complete-source-proof.json.gz",g),("source-admission.json",raw),("output-path-field-inventory.json",enc(inventory)),("report.json",enc(report))]:
 with (ROOT/name).open("xb") as f:f.write(b)
print(json.dumps(report,sort_keys=True))
