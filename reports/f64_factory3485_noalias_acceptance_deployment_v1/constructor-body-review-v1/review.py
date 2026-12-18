"""Readonly complete body identity audit for the original constructor domain."""
import hashlib,json,re,stat
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-noalias-acceptance-plan-c10d-v1/constructor-review-v1")
SOURCE=Path("/tmp/heptatorch-factory3485-noalias-c10d-v1/actual-source-controls-v1/source/aggregate.hepta")
CANONICAL=Path("/tmp/heptatorch-noalias-original35-components-c10d-v1/repository/tools/current_runtime/source/runtime.hepta")
sha=lambda b:hashlib.sha256(b).hexdigest()
fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
inputs={}
def read(path):
 before=path.lstat();assert stat.S_ISREG(before.st_mode)and path.resolve()==path
 raw=path.read_bytes();after=path.lstat();assert all(getattr(before,k)==getattr(after,k)for k in fields)
 inputs[str(path)]=dict(bytes=len(raw),sha256=sha(raw),physical={k:getattr(after,k)for k in fields});return raw
raw=read(SOURCE);canonical=read(CANONICAL)
assert(len(raw),sha(raw))==(11598882,"e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d")
assert(len(canonical),sha(canonical))==(2664217,"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
def bodies(value,count):
 matches=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",value,re.M|re.S))
 result={m[1].decode():m[0]for m in matches};assert len(matches)==len(result)==count
 assert b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"+b"".join(result.values())==value
 return result
actual=bodies(raw,3485);old=bodies(canonical,800)
contract_raw=read(ROOT/"source-contract.json");pins_raw=read(ROOT/"constructor-domain-pins.json")
assert(len(contract_raw),sha(contract_raw))==(7800,"0a2f4d699a7c4269b15edfc17f4e798d84357aeb281516861d93feaed8402840")
assert sha(pins_raw)=="7384461d4812308a4301cceecb675d0a37fc39b22d534f0126a2f678cbbf02fc"
contract=json.loads(contract_raw);pins=json.loads(pins_raw)
changed=("graph_reset","to_view_base_node","to_view_base_release")
selected={}
for name,digest in contract["body_pins"].items():
 assert sha(old[name])==digest
 if name not in changed:assert actual[name]==old[name]
 selected[name]=dict(actual_bytes=len(actual[name]),actual_sha256=sha(actual[name]),canonical_bytes=len(old[name]),canonical_sha256=sha(old[name]),whole_actual_equals_canonical=actual[name]==old[name])
assert len(selected)==27 and sum(r["whole_actual_equals_canonical"]for r in selected.values())==24
pinned={}
for group in ("private_chain","geometry","changed_and_aliases"):
 for name,digest in pins[group].items():
  assert sha(actual[name])==digest,(group,name,digest,sha(actual[name]))
  pinned[name]=dict(groups=[*pinned.get(name,{}).get("groups",[]),group],bytes=len(actual[name]),sha256=digest)
inverses={}
for name in changed[1:]:
 before=b'"function":"rankn_adview_common_private_base"';after=b'"function":"private_tensor"'
 assert actual[name].count(before)==1 and after not in actual[name]
 restored=actual[name].replace(before,after,1);assert restored==old[name]
 inverses[name]=dict(whole_body_inverse_exact=True,actual_sha256=sha(actual[name]),canonical_sha256=sha(restored),before=before.decode(),after=after.decode())
for alias,name in (("rankn_previous_private_tensor","private_tensor"),("softmin_protocol_previous_graph_reset","graph_reset")):
 before=b"fn "+alias.encode()+b"(";after=b"fn "+name.encode()+b"("
 assert actual[alias].startswith(before)and actual[alias].count(before)==1
 assert after+actual[alias][len(before):]==old[name]
 inverses[alias]=dict(original_name=name,whole_body_inverse_exact=True,only_function_declaration_changed=True,actual_sha256=sha(actual[alias]),canonical_sha256=sha(old[name]))
for path,row in inputs.items():
 p=Path(path);s=p.lstat();assert p.read_bytes()and all(getattr(s,k)==v for k,v in row["physical"].items());assert sha(p.read_bytes())==row["sha256"]
report=dict(schema="heptatorch.e48.original-constructor-complete-body-readonly-review.v1",
 status="PASS_ORIGINAL_CONSTRUCTOR_BODY_IDENTITIES_ONLY",source_sha256=sha(raw),functions=3485,
 original_selected_bodies=27,original_unchanged_bodies=24,original_changed_bodies=list(changed),
 selected=selected,complete_original_pinned_domain=pinned,complete_original_pinned_domain_bodies=len(pinned),
 actual_body_inverses=inverses,all_complete_inputs_postread_unchanged=True,inputs=inputs,
 constructor_semantic_domain_executed=False,original33_executed=False,compiler_executed=False,native_executed=False,
 Torch_executed=False,numerical_qualification_transferred=False,
 scope="complete actual E48 bodies and original whole body/alias inverses only; original partitioned semantic proof and physical owner observations remain required")
(ROOT/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:report[k]for k in ("status","source_sha256","original_selected_bodies","original_unchanged_bodies","complete_original_pinned_domain_bodies")},sort_keys=True))
