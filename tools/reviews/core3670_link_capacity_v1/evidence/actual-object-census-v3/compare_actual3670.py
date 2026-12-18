#!/usr/bin/env python3
"""Read complete fixed ordinary compiler reports; never execute the compiler or runtime."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
PINS={
 "actual3670-object-census.json":(100479,"f16d0f454783f9e628c568ff433119794a1c95a7cfc03f78bce06377580804b3"),
 "3670-build.json":(42716,"709f747582f285bc0ff0ef49edf07515edf119cc132e42a5a6dd308445062580"),
 "source-partition-capacity.json":(17747,"22200e046d3e45121aebadd9e12c84f5cb70c0f4fbb61502ab47fe16b80c91a0")
}
def read(name):
 b=(ROOT/name).read_bytes();assert (len(b),hashlib.sha256(b).hexdigest())==PINS[name],name
 return json.loads(b)
m=read("actual3670-object-census.json");b=read("3670-build.json")
s=next(x for x in read("source-partition-capacity.json")["candidates"] if x["candidate"]=="3670")
assert b["status"]=="FAIL" and b["error"]=="native tool refused: link"
assert b["source_sha256"]==s["source_sha256"]=="a0e5eda426372c0b7b76e8edb5c7809ee26ddd6f321c9a56cbae4b9b2a259db5"
assert m["status"]=="PASS_COMPLETE_METADATA_READ" and m["all_inputs_unchanged"] and m["original_failure_preserved"]
assert not any(m[x] for x in ("machine_instructions_decoded","compiler_executed","linker_executed","candidate_executed","numerical_qualification"))
assert len(m["object_tables"])==len(s["units"])==len(b["units"])==32
rows=[]
for a,x,p in zip(m["object_tables"],s["units"],b["units"]):
 assert a["unit"]==x["name"]==p["name"]
 assert x["sha256"]==p["source_sha256"]
 assert a["allocated_relocation_rows"]==a["relocation_rows"]==x["external_call_sites"],x["name"]
 facts=[v for k,v in m["inputs"].items() if k.endswith("/"+p["name"]+".o")]
 assert len(facts)==1 and facts[0]["bytes"]==p["object_bytes"] and facts[0]["sha256"]==p["object_sha256"]
 rows.append({"name":x["name"],"source_sha256":x["sha256"],"object_sha256":p["object_sha256"],"actual_allocated_relocations":a["allocated_relocation_rows"],"source_external_calls":x["external_call_sites"]})
total=sum(x["actual_allocated_relocations"] for x in rows)
assert total==s["declared_external_call_sites"]==m["totals"]["allocated_relocation_rows"]==32951
failed=[k for k,v in m["source_declared_limits"].items() if not v["within"]]
assert failed==["allocated_relocation_rows"]
assert m["source_declared_limits"]["allocated_relocation_rows"]==dict(actual=32951,maximum=32768,within=False)
result=dict(schema="heptatorch.core3670.complete-object-source-join.v1",status="PASS_COMPLETE_READ_ONLY_JOIN",
 inputs={k:dict(bytes=v[0],sha256=v[1]) for k,v in PINS.items()},objects=32,
 rows=rows,total_external_calls_and_actual_relocations=total,original_patch_capacity=32768,
 excess_rows=total-32768,only_declared_capacity_exceeded=failed,
 complete_source_and_object_pins_agree=True,all32_per_object_counts_agree=True,
 original_link_failure_unchanged=True,compiler_executed=False,linker_executed=False,
 candidate_executed=False,numerical_qualification=False)
out=ROOT/"actual3670-complete-source-object-join.json"
with out.open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps({"status":result["status"],"objects":32,"actual_relocations":total,"capacity":32768,"excess":183,"result":str(out),"result_bytes":out.stat().st_size,"result_sha256":hashlib.sha256(out.read_bytes()).hexdigest()}))
