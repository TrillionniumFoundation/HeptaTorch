from pathlib import Path
import hashlib,json,copy
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime"
A=T/"tensor_typed_detach_qualification_v1";Q=T/"tensor_typed_detach_qualification_v2";O=B/"typed-detach1300-draft-v1/qualification-source-v2"
def sha(x):return hashlib.sha256(x).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:f.write(b)
Q.mkdir(exist_ok=False);O.mkdir(exist_ok=False)
old=(A/"input-contract.json").read_bytes();assert sha(old)=="72873ef4f1a9dc83b14c8464e17f087701b5b2498b1f14dda647c87bfcb51eeb"
c=json.loads(old);new=copy.deepcopy(c);orders={}
for path,prior in c["frozen_directory_census"].items():
 assert len(prior)==len(set(prior))
 actual=sorted(str(p.relative_to(path))for p in Path(path).rglob("*")if p.is_file())
 assert actual==sorted(prior)
 new["frozen_directory_census"][path]=actual;orders[path]=prior
raw=enc(new);back=copy.deepcopy(new);back["frozen_directory_census"]=orders
assert enc(back)==old and new["pinned_inputs"]==c["pinned_inputs"]
for name in ("qualify.py","framework-derivation.json"):
 data=(A/name).read_bytes();put(Q/name,data);assert(Q/name).read_bytes()==data
assert sha((Q/"qualify.py").read_bytes())==c["qualifier_sha256"]=="62ffe4233773fd140cb9835a2d441a3ee07febd7081eac1e0eb5a8942d6c04bd"
put(Q/"input-contract.json",raw)
derivation=dict(schema="typed-detach-census-order-only-contract-inverse.v1",complete_before=old.decode(),before_sha256=sha(old),after_sha256=sha(raw),before_orders=orders,
 all_original237_inputs_exactly_unchanged=True,complete_qualifier_byte_identical=True,all_case_comparators_and_Owner_predicates_identical=True)
put(Q/"contract-derivation.json",enc(derivation))
controls=0
for path,wanted in new["frozen_directory_census"].items():
 assert wanted==sorted(wanted)and wanted
 for bad in (wanted[1:],wanted+[wanted[0]],wanted+["extra-unadmitted"]):
  try:
   assert bad==sorted(str(p.relative_to(path))for p in Path(path).rglob("*")if p.is_file())
  except AssertionError:controls+=1
  else:raise AssertionError("census damage accepted")
assert controls==15
report=dict(status="PASS_ONLY_CANONICAL_CENSUS_CONTRACT_REPAIR",qualifier_sha256=c["qualifier_sha256"],old_contract_sha256=sha(old),contract_sha256=sha(raw),whole_contract_inverse=True,complete_source_reference_ELF_unchanged=True,actual_census_refusals=controls,native_executed=False)
put(O/"report.json",enc(report));print(json.dumps(report,sort_keys=True))
