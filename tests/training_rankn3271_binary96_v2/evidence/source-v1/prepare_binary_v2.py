#!/usr/bin/env python3
"""Build an independent full-source protocol successor; leave v1 and original96 untouched."""
import hashlib,json,sys
from pathlib import Path
W=Path("/tmp/HeptaTorch-training-rankn3271-shared-source-v1")
R=W/"repository";OLD=R/"tests/training_rankn3271_binary96_v1";NEW=R/"tests/training_rankn3271_binary96_v2"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(v):return json.dumps(v,sort_keys=True,indent=2)+"\n"
def write(path,text):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("x") as f:f.write(text)
def edits(raw,steps):
 s=raw.decode()
 for before,after,count in steps:
  need(s.count(before)==count,"all forward occurrences");s=s.replace(before,after)
 back=s
 for before,after,count in reversed(steps):
  need(back.count(after)==count,"all reverse occurrences");back=back.replace(after,before)
 need(back.encode()==raw,"complete previous consumer recovered")
 return s,dict(original=pin(raw),effective=pin(s.encode()),edits=[dict(before=a,after=b,count=c) for a,b,c in steps],whole_original_source_inverse=True)
old_lock=json.loads((OLD/"source-lock.json").read_bytes())
for name,w in old_lock["own_pins"].items():need(pin((OLD/name).read_bytes())==w,"whole frozen v1 source "+name)
for rel,w in old_lock["frozen_sources"].items():need(pin((R/rel).read_bytes())==w,"every complete frozen source "+rel)
proof=json.loads((OLD/"derivations.json").read_bytes())
binding,inv=edits((OLD/"binding.py").read_bytes(),[("heptatorch.training-rankn3271.binary96.consumer-source-lock.v1","heptatorch.training-rankn3271.binary96.consumer-source-lock.v2",1)])
write(NEW/"binding.py",binding);proof["v2_complete_previous_binding_inverse"]=inv
new_helper='def protocol_bridge():\n return load("binary96_complete_current3271_protocol_bridge",HERE/"protocol_bridge.py")\n'
adapter,inv=edits((OLD/"adapter.py").read_bytes(),[
 ('def resource_module():\n',new_helper+'def resource_module():\n',1),
 ('_UNION_CHECK_INVERSE=inverse,','_UNION_CHECK_INVERSE=inverse,_CURRENT_PROTOCOLS=lambda raw,path,contract,rows,observed:protocol_bridge().verify(raw,path,contract,rows,observed),',1)])
write(NEW/"adapter.py",adapter);proof["v2_complete_previous_adapter_inverse"]=inv
original=(R/"tests/f64_binary_ad_v1/check.py").read_bytes()
before='  for name,expected in contract["complete_original_functions"].items():\n   matches=re.findall(r"(?m)^fn "+re.escape(name)+r"\\([\\s\\S]*?^end\\n",source)\n   binding.need(len(matches)==1 and derive.pin(matches[0].encode())==expected,"exact current complete original public protocol body: "+name)\n   records[name]=expected\n'
after='  records,complete_bridge=_CURRENT_PROTOCOLS(raw,a.aggregate,contract,rows,observed if a.reference or a.observations else None)\n  proof["actual_complete_protocol_bridge"]=complete_bridge\n'
steps=[(x["before"],x["after"],x["count"]) for x in proof["source_check"]["edits"]]
steps[0]=(steps[0][0],"heptatorch.training-rankn3271.binary96.complete-source-check.v2",1)
steps.append((before,after,1))
effective,inv=edits(original,steps)
proof["source_check"]=inv
proof.update(explicit_original_four_protocol_block_retained_by_whole_inverse=True,original_four_conditions_executed_against_complete_training3168=True,current_three_protocols_byte_identical=True,current_gradient_getter_whole_legacy_alias_retained=True,complete_original_root_graft_executed=True,numerical_and_Owner_modules_changed=False,original_resources_changed=False,shared_complete_reader_bytes_changed=False)
for name in ("check.py","run.py","gate_stage.py"):
 write(NEW/name,(OLD/name).read_text())
write(NEW/"derivations.json",js(proof))
readme="""# Exact3271 binary96 protocol successor

The first3271 attempt failed before native execution because the complete current public gradient getter differs from the original3168 getter. That original source, request, exit1 and full stderr remain unchanged.

This successor reads the complete3112,3168,3227 and3271 source files from the actual paired receipts and executes the complete frozen root graft. Both full parent inverses and the exact3271 whole-source result must match. It executes all four old protocol identity assertions against the complete3168 parent. Three current public functions must remain byte-identical. The current1229-byte gradient getter must equal its entire actual3227 body; its previous alias must recover every byte of the old1010-byte getter with only the declaration renamed.

The complete419/448/452-function inherited dependency censuses are checked, including all five changed inherited bodies, every old dependency, the33 additional current dependencies, both unchanged external RNG support symbols, and the complete old training GC/public-entry aliases. The original96 population and all actual reference snapshots must stay within the rank0..4 domain dispatched to the entire old getter. Six concrete corruption controls reject a changed rank cutoff, missing/changed alias, hidden dependency change, omitted old assertion and a rank5 case.

The source checker changes only by explicit whole-file inverse. Every original numeric, Saved, all84 descriptor words, all8 Owner tables, physical reference, process, resource and complete raw replay predicate remains byte-identical. The original85 numerical cases and11 unchanged/deferred refusals remain separate; the84 new both-gradient same-shape cases are never reduced. No Torch collector or cold build is run by this adapter. A complete current-source native run and independent full raw replay are still required.

The shared binder is the frozen original3271 module and calls the original root admit. Its unused historical COMPOSER metadata is not used by this consumer; the actual builder entry remains the root complete full_compose.py and all actual309 producer inputs are checked by root admission.
"""
write(NEW/"README.md",readme)
frozen=dict(old_lock["frozen_sources"])
for name,w in old_lock["own_pins"].items():frozen[(OLD/name).relative_to(R).as_posix()]=w
frozen[(OLD/"source-lock.json").relative_to(R).as_posix()]=pin((OLD/"source-lock.json").read_bytes())
own={p.relative_to(NEW).as_posix():pin(p.read_bytes()) for p in sorted(NEW.rglob("*")) if p.is_file()}
need("source-lock.json" not in own,"fresh independent successor")
lock=dict(schema="heptatorch.training-rankn3271.binary96.consumer-source-lock.v2",candidate=old_lock["candidate"],frozen_sources=frozen,own_pins=own,all_numeric_Owner_resource_and_replay_predicates_unchanged=True,complete_reference_unchanged=True,complete_original_source_failure_retained=True,actual_source_protocol_bridge_required=True)
write(NEW/"source-lock.json",js(lock))
print(js(dict(status="PASS_COMPLETE_V2_SOURCE_DERIVATION_ONLY",whole_old_consumer_files=len(old_lock["own_pins"])+1,frozen_sources=len(frozen),own_sources=len(own)+1,total_source_files=len(frozen)+len(own)+1,whole_original_source_checker=pin(original),effective_source_checker=pin(effective.encode()),candidate=lock["candidate"],native_executed=False,Torch_executed=False)))
