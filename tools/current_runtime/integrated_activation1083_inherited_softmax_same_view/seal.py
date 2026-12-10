#!/usr/bin/env python3
"""Seal the independent expanded diagnostic; restore every original observer byte."""
import hashlib,importlib.util,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ORIGINAL_CONTRACT="1e030785922d4b3543e9bf7d7146aa69b1bea1738764af0b5f393d2e736d5ce3"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise AssertionError(message)
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and "torch" not in sys.modules,"source-only isolated CPython3.12")
 identity_proof=json.loads((HERE/"candidate-derivation.json").read_bytes())
 allowed={
  "integrated_activation1052_inherited_same_view":"a5761dc4d53aa7e2e2fb5470f7a19eeb9809c2d1b70b889c492370c6f7acbb96",
  "integrated_activation1052_inherited_softmax_same_view":"5c17677a0c291376de2b81ee94ad6ab4e50474fecd9a494fac536a4fbb5a83be"}
 old_name=identity_proof["original_directory"]
 need(old_name in allowed,"one complete fixed inherited fixture package")
 original_inherited=HERE.with_name(old_name)
 old_contract=(original_inherited/"source-contract.json").read_bytes()
 need(sha(old_contract)==allowed[old_name]==identity_proof["original_contract_sha256"],"complete old diagnostic contract")
 restored_sources={}
 for name,row in identity_proof["members"].items():
  raw=(HERE/name).read_bytes();need(sha(raw)==row["derived_sha256"],"complete candidate-bound local source")
  text=raw.decode()
  for edit in reversed(row["changes"]):
   i=edit["offset"];need(text[i:i+len(edit["after"])]==edit["after"],"exact inverse byte position")
   text=text[:i]+edit["before"]+text[i+len(edit["after"]):]
  need(text.encode()==(original_inherited/name).read_bytes()==row["original_utf8"].encode()
       and sha(text.encode())==row["original_sha256"],"complete original inherited source inverse")
  restored_sources[name]=text.encode()
 for name,pin in json.loads(old_contract)["inputs"].items():
  raw=restored_sources.get(name,(HERE/name).read_bytes())
  need(sha(raw)==pin and raw==(original_inherited/name).read_bytes(),"all and only explicit candidate-binding changes")
 need(sha((HERE/"identity-adapter.py").read_bytes())==identity_proof["generator_sha256"],"whole executed identity adapter")
 reader_raw=(HERE/"evidence/read_record.py").read_bytes()
 reader_proof=json.loads((HERE/"evidence/read_record.derivation.json").read_bytes())
 need(sha(reader_raw)==reader_proof["derived_sha256"],"predeclared complete inherited pure reader")
 text=reader_raw.decode()
 for edit in reversed(reader_proof["changes"]):
  i=edit["offset"];need(text[i:i+len(edit["after"])]==edit["after"],"exact pure reader framework inverse")
  text=text[:i]+edit["before"]+text[i+len(edit["after"]):]
 need(text.encode()==reader_proof["original_utf8"].encode()
      and sha(text.encode())==reader_proof["original_sha256"]=="d83c98381b8a39f61b1ed8cfe54d4b8cade17bdf1a5f5ae45ecea9032f852331"
      and text.encode()==(HERE.parent/"integrated_activation1052_same_view_v2/evidence/read_record.py").read_bytes(),
      "complete frozen original pure replay framework preserved")
 original=HERE.with_name("integrated_activation1052_same_view_v2")
 need(sha((original/"source-contract.json").read_bytes())==ORIGINAL_CONTRACT,"unchanged original24 source contract")
 proof=json.loads((HERE/"source-derivation.json").read_bytes())
 need(proof["original_contract_sha256"]==ORIGINAL_CONTRACT and set(proof["members"])=={"gate.py","qualify.py"},"explicit complete original gate/producer inverses")
 for name,row in proof["members"].items():
  raw=restored_sources.get(name,(HERE/name).read_bytes());need(sha(raw)==row["derived_sha256"],"complete derived source")
  text=raw.decode()
  for operation in reversed(row["changes"]):
   need(text.count(operation["after"])==operation["count"],"unique explicit inverse edit")
   text=text.replace(operation["after"],operation["before"])
  need(text.encode()==(original/name).read_bytes()==row["original_utf8"].encode()
       and sha(text.encode())==row["original_sha256"],"every original24 observer and assertion byte restored")
 identity=json.loads((HERE/"kernel-inputs/manifest.json").read_bytes())
 need(identity["status"]=="STATIC_COMPLETE_TARGET_KERNEL_AND_WRAPPER_IDENTITIES_ONLY"
      and len(identity["members"])==18 and len(identity["sources"])==2,"actual complete predeclared kernel identity proof")
 tables=[]
 for source in identity["sources"]:
  raw=Path(source["path"]).read_bytes()
  need(sha(raw)==source["sha256"] and len(raw)==source["bytes"],"complete actual old1052/new1063 sources")
  table={m.group(1):m.group(0).encode() for m in re.finditer(r"(?m)^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",raw.decode())}
  need(len(table)==source["functions"],"complete source function census")
  tables.append(table)
 for name,row in identity["members"].items():
  raw=(HERE/"kernel-inputs"/(name+".hepta")).read_bytes()
  need(raw==tables[0][name]==tables[1][name] and sha(raw)==row["sha256"] and len(raw)==row["bytes"],
       "every target kernel/wrapper complete body is actually equal")
 spec=importlib.util.spec_from_file_location("frozen_inherited_source_cases",HERE/"gate.py")
 gate=importlib.util.module_from_spec(spec);sys.modules[spec.name]=gate
 exec(compile((HERE/"gate.py").read_bytes(),str(HERE/"gate.py"),"exec",dont_inherit=True,optimize=0),gate.__dict__)
 rows=gate.cases("all")
 need(len(gate.OPERATORS)==2 and len(rows)==12 and all(sum(x["operator"]==n for x in rows)==6 for n in gate.OPERATORS),"both complete softmax and log-softmax six-case groups")
 registry=json.loads((HERE/"registry.json").read_bytes())
 need(set(registry["candidates"])=={"all"},"one actual admitted native pair")
 entry=registry["candidates"]["all"]
 candidate=ROOT/entry["directory"];admission=ROOT/entry["admission_directory"]
 need(candidate.name=="integrated_activation1083" and admission.name=="integrated_activation1052_mixed_ownership1083","only the predeclared final1083 identity")
 for path,key in ((candidate/"project.py","project_sha256"),(candidate/"source-contract.json","contract_sha256"),
                  (admission/"source-contract.json","admission_contract_sha256"),(admission/"qualify.py","qualifier_sha256")):
  need(sha(path.read_bytes())==entry[key],"all predeclared original admission/source inputs")
 for path,key in ((entry["build"],"first_build_sha256"),(entry["second_build"],"second_build_sha256")):
  p=Path(path);need(sha((p/"build.json").read_bytes())==entry[key]
       and sha((p/"heptatorch").read_bytes())==entry["native_sha256"],"two actual source-bound old native receipts and images")
 inputs={str(p.relative_to(HERE)):sha(p.read_bytes()) for p in sorted(HERE.rglob("*")) if p.is_file() and p.name!="source-contract.json"}
 need(set(inputs)>={"gate.py","qualify.py","seal.py","run.py","registry.json","source-derivation.json","kernel-inputs/manifest.json"},"complete explicit local source set")
 own=dict(schema="heptatorch.inherited-same-view-mutation-reforward.source.v1",inputs=inputs,
  generated_cases_sha256={"all":sha(gate.data(rows))},operators=list(gate.OPERATORS),cases_per_operator=6,total_cases=12,
  old24_source_contract_sha256=ORIGINAL_CONTRACT,complete_gate_and_producer_inverse_verified=True,
  old_graph_allow_or_saved_version_refusal_decided_by_actual_pinned_Torch=True,
  complete_native_Owner_rollback_required_for_reference_saved_version_refusal=True,
  no_view_metadata_query_between_mutation_and_immediate_reforward=True,
  all_inputs_frozen_before_Torch=True,native_executed=False,Torch_executed=False,
  older_candidate_diagnostics_only=False,historical_kernel_identity_proof_only=True,
  qualification_transferred=False,full_native_qualification_claimed=False)
 raw=data(own)
 with (HERE/"source-contract.json").open("xb") as stream:stream.write(raw)
 print(json.dumps(dict(status="SEALED_COMPLETE_INHERITED_SAME_VIEW_SOURCE_ONLY",source_contract_sha256=sha(raw),cases=12,inputs=len(inputs)),sort_keys=True),flush=True)
if __name__=="__main__":main()
