#!/usr/bin/env python3
"""Compose exact singleton1433 bodies over immutable1443; recover both complete sources."""
from pathlib import Path
import hashlib,json,re,stat
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
PARENT=B/"rankn-i64-cumextrema-draft-v1/source-v2/aggregate.hepta"
PARENT_DIRECTORY=HERE.parent/"rankn_i64_cumextrema_v2"
CUMPROD_DIRECTORY=HERE.parent/"rankn_i64_cumprod_v1"
COMPONENT1433=B/"rankn152-singleton-copy1433-draft-v1/source-v1/aggregate.hepta"
CONFIG=json.loads(r'''{"parent_source_sha256":"fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0","parent_source_bytes":4693287,"parent_functions":1443,"parent_compose_sha256":"2837a02f90a2c39cc215f18d79b00456e1268eee972a7fb0f91eaaccb3cfa968","parent_contract_sha256":"ba0ba59cf1d2afdadb3dbdbd372cc30a438987b90cff54033f741454adf7af5f","changed":["rankn_i64_dims_fill"],"added":["rankn_i64_dims_previous_fill","rankn_i64_dims_singleton_copy"],"functions":1445,"atoms":{"before/rankn_i64_dims_fill.hepta":"9f8d15a7c4a8eac34f2b3c9a175193c5d2019dd59eb8c2e7772b125e7ab58a9d","after/rankn_i64_dims_fill.hepta":"de28080df496eecaf94e953a8cb44e5d7cc8e721f2ee3f350859ad460c9e062b","added/rankn_i64_dims_previous_fill.hepta":"0bf8e3bfaa4ea1e5374a6ed65b4ee909106e9ee8b7ba546fcaf94307935dc37f","added/rankn_i64_dims_singleton_copy.hepta":"6bc736c4e826e8bfead9687fe30b569d9eff31025f67a0ec629fe38c144211d3"},"component1433_source_sha256":"87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685","component1433_contract_sha256":"a2663013cdbf989192d90376e708be27364b1de411d614d7c043ff1cdefa994a","component1433_project_sha256":"4bbc52e15c5cf0796c1da7eadcccd04a053c3df643393a7a8d977169d7fe34e7"}''')
PATTERN=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
 path=Path(path);before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"regular single-link whole source")
 raw=path.read_bytes();after=path.lstat()
 fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_mode)
 need(fields(before)==fields(after) and len(raw)==before.st_size,"stable complete source")
 need(expected is None or sha(raw)==expected,"whole source SHA "+str(path));return raw
def functions(raw):
 matches=list(PATTERN.finditer(raw));result={m[1].decode():m[0]for m in matches}
 need(len(result)==len(matches)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique function census")
 return result
def verify_inputs(bind=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path);raw=read(path,pin)
  if bind is not None:need(bind(path,pin)==raw,"explicit complete caller binding")
  need(path not in captured or captured[path]==raw,"one stable input");captured[path]=raw;return raw
 for name,pin in CONFIG["atoms"].items():capture(HERE/name,pin)
 capture(Path(__file__))
 capture(HERE/"PRECONDITIONS.md")
 parent_contract=json.loads(capture(PARENT_DIRECTORY/"source-contract.json",CONFIG["parent_contract_sha256"]))
 need(parent_contract["source_sha256"]==CONFIG["parent_source_sha256"] and parent_contract["functions"]==CONFIG["parent_functions"],"real1443 parent contract")
 for name,pin in parent_contract["local_inputs"].items():capture(PARENT_DIRECTORY/name,pin)
 need(sha(captured[PARENT_DIRECTORY/"compose.py"])==CONFIG["parent_compose_sha256"],"complete1443 composer identity")
 cumprod_contract=json.loads(capture(CUMPROD_DIRECTORY/"source-contract.json","e132669b26a72a7ec49d1489cafd3ca114531b9e2894f3d125ee58c30778c468"))
 need(cumprod_contract["source_sha256"]=="8a70a54369e2e41e2b74ca2ee1965032b0a2eeb89534f17e4114ec65792a20c9"and cumprod_contract["functions"]==1437,"exact inherited156 layer")
 for name,pin in cumprod_contract["local_inputs"].items():capture(CUMPROD_DIRECTORY/name,pin)
 retained_component=HERE/"origins/component1433"
 retained_contract_raw=capture(retained_component/"source-contract.json",CONFIG["component1433_contract_sha256"])
 retained_contract=json.loads(retained_contract_raw)
 need(retained_contract["source_sha256"]==CONFIG["component1433_source_sha256"]and retained_contract["functions"]==1433,"exact complete1433 component contract")
 for name,pin in retained_contract["local_inputs"].items():capture(retained_component/name,pin)
 for name,pin in CONFIG["atoms"].items():need(captured[HERE/name]==captured[retained_component/name],"all four complete1433 HIA atoms")
 retained_source=capture(COMPONENT1433,CONFIG["component1433_source_sha256"])
 need(len(retained_source)==4664521,"complete original1433 bytes")
 capture(HERE/"README.md")
 parent=capture(PARENT,CONFIG["parent_source_sha256"]);need(len(parent)==CONFIG["parent_source_bytes"],"complete1443 bytes")
 component_directory=HERE.parent/"rankn_i64_dims_singleton_copy_v1"
 component_contract_raw=capture(component_directory/"source-contract.json","6b028eeb1a2e4565e5e6f1c3e400fbc4a7c63c6765db1de8f7e5fb1a3869e996")
 component_contract=json.loads(component_contract_raw)
 need(component_contract["source_sha256"]=="2d67b07f1099ea4b65f2ef55ea69d8e404ff38dc67de74ba32bd8d64d27db668" and component_contract["functions"]==1411,"complete original1411 component contract")
 for name,pin in component_contract["local_inputs"].items():capture(component_directory/name,pin)
 for name,pin in CONFIG["atoms"].items():need(captured[component_directory/name]==captured[HERE/name],"complete original1411 HIA component unchanged")
 need(capture(HERE/"origins/original1411-project.py","6ccd531f208245aca12705ffb6b7ddda8dd937d7bc067c193f397f40874ef1f8")==captured[component_directory/"project.py"],"whole original component project")
 need(capture(HERE/"origins/original1411-contract.json","6b028eeb1a2e4565e5e6f1c3e400fbc4a7c63c6765db1de8f7e5fb1a3869e996")==component_contract_raw,"whole original component contract")
 need(capture(HERE/"origins/original1411-PRECONDITIONS.md","dcaecbf6fdd98a8dde80a13ad38ccc20e79f7351142b9332c9e57d26953d32a4")==captured[component_directory/"PRECONDITIONS.md"],"whole original component preconditions")
 composition_derivation=json.loads(capture(HERE/"composition-derivation.json"));restored=captured[Path(__file__)]
 for edit in reversed(composition_derivation["edits"]):
  old_text=edit["before"].encode();new_text=edit["after"].encode()
  need(restored.count(new_text)==edit["count"],"whole new1445 composer inverse occurrences");restored=restored.replace(new_text,old_text)
 need(restored==captured[retained_component/"project.py"]and sha(restored)==CONFIG["component1433_project_sha256"],"whole original1433 project recovered")
 need(composition_derivation["original_complete_text"].encode()==restored,"complete1433 original project record")
 derivation=json.loads(capture(HERE/"project-derivation.json"))
 need(captured[HERE/"project-derivation.json"]==captured[retained_component/"project-derivation.json"],"complete1433-to1411 earlier inverse unchanged")
 for edit in reversed(derivation["edits"]):
  before_edit=edit["before"].encode();after_edit=edit["after"].encode()
  need(restored.count(after_edit)==edit["count"],"complete original project inverse occurrences")
  restored=restored.replace(after_edit,before_edit)
 need(restored==captured[component_directory/"project.py"] and derivation["original_complete_text"].encode()==restored,"whole original project byte inverse")
 origin=json.loads(capture(HERE/"composition-origin.json"))
 need(origin["parent_source_sha256"]==CONFIG["parent_source_sha256"]and origin["component_source_sha256"]==CONFIG["component1433_source_sha256"]and origin["original1411_component_source_sha256"]==component_contract["source_sha256"],"explicit1443/1433/1411 source composition identities")
 old_parent=capture(B/"rankn-i64-dims-reduce-draft-v1/native-build-v1/runtime.hepta","5c43e415e0a83df16c35dadba1f205bb2417db9fdd47d5a9db3d1eda44d73642")
 old_candidate=capture(B/"rankn152-singleton-copy-draft-v1/source-v2/aggregate.hepta","2d67b07f1099ea4b65f2ef55ea69d8e404ff38dc67de74ba32bd8d64d27db668")
 old_bodies,current_bodies=functions(old_parent),functions(parent)
 need(len(old_bodies)==1409 and len(current_bodies)==1443 and set(old_bodies)<=set(current_bodies),"all original1409 functions remain present")
 need([name for name in old_bodies if old_bodies[name]!=current_bodies[name]]==["command"],"all1408 original math,admission,allocation,release,transaction bodies unchanged; only outer dispatcher extends")
 before=captured[HERE/"before/rankn_i64_dims_fill.hepta"];after=captured[HERE/"after/rankn_i64_dims_fill.hepta"]
 need(old_parent.count(before)==1 and old_bodies["rankn_i64_dims_fill"]==before,"complete original1409 fill identity")
 projected=old_parent.replace(before,after,1)+b"".join(captured[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 need(projected==old_candidate and len(old_candidate)==4609212,"complete original1411 projection; no qualification transfer")
 inherited1437=capture(B/"rankn-i64-cumprod-draft-v1/source-v1/aggregate.hepta","8a70a54369e2e41e2b74ca2ee1965032b0a2eeb89534f17e4114ec65792a20c9")
 common1431=capture(B/"rankn-i64-cumsum-draft-v1/source-v1/aggregate.hepta","64fc2b62ff5d0057be6b5718b62fc72faad097876ad5f41fcdd6adb34823034a")
 def peel(raw,directory,contract,expected):
  suffix=b"".join(captured[directory/("added/"+name+".hepta")]for name in contract["added_functions"])
  previous=captured[directory/"before/command.hepta"];current=captured[directory/"after/command.hepta"]
  need(raw.endswith(suffix)and raw[:-len(suffix)].count(current)==1,"whole inherited dispatcher/suffix boundary")
  recovered=raw[:-len(suffix)].replace(current,previous,1);need(recovered==expected,"complete intermediate parent inverse");return recovered
 peel(parent,PARENT_DIRECTORY,parent_contract,inherited1437)
 peel(inherited1437,CUMPROD_DIRECTORY,cumprod_contract,common1431)
 need(common1431.count(before)==1 and retained_source==common1431.replace(before,after,1)+b"".join(captured[HERE/("added/"+name+".hepta")]for name in CONFIG["added"]),"entire1433 component on common1431 ancestor")
 for path,raw in captured.items():need(read(path,sha(raw))==raw,"all complete inputs unchanged")
 return captured
def recover_previous(candidate,bind=None):
 inputs=verify_inputs(bind);before=inputs[HERE/"before/rankn_i64_dims_fill.hepta"];after=inputs[HERE/"after/rankn_i64_dims_fill.hepta"]
 tail=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 need(type(candidate)is bytes and candidate.endswith(tail),"complete new suffix")
 body=candidate[:-len(tail)];need(body.count(after)==1,"one complete new fill body")
 previous=body.replace(after,before,1);need(previous==inputs[PARENT],"whole immutable1443 inverse")
 old,new=functions(previous),functions(candidate)
 need(len(old)==1443 and len(new)==1445 and set(new)-set(old)==set(CONFIG["added"]),"complete1445 population")
 need([n for n in old if old[n]!=new[n]]==CONFIG["changed"],"all1442 other1443 bodies unchanged")
 need(new["rankn_i64_dims_previous_fill"]==before.replace(b"fn rankn_i64_dims_fill(",b"fn rankn_i64_dims_previous_fill(",1),"complete general fill retained under previous name")
 callers=[n for n,b in new.items()if b'{"function":"rankn_i64_dims_singleton_copy"}'in b]
 need(callers==["rankn_i64_dims_fill"],"fast helper reached only through strict wrapper")
 return previous
def construct(parent):
 need(sha(parent)==CONFIG["parent_source_sha256"],"exact full parent")
 a={name:read(HERE/name,pin)for name,pin in CONFIG["atoms"].items()}
 before=a["before/rankn_i64_dims_fill.hepta"];after=a["after/rankn_i64_dims_fill.hepta"]
 need(parent.count(before)==1 and functions(parent)["rankn_i64_dims_fill"]==before,"one complete old fill")
 return parent.replace(before,after,1)+b"".join(a["added/"+name+".hepta"]for name in CONFIG["added"])
def recover_component(candidate,bind=None):
 inputs=verify_inputs(bind);need(candidate==construct(inputs[PARENT]),"entire supplied1445 source before component projection")
 tail=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 need(candidate.endswith(tail),"complete singleton suffix");current=candidate[:-len(tail)]
 for directory in(PARENT_DIRECTORY,CUMPROD_DIRECTORY):
  contract=json.loads(inputs[directory/"source-contract.json"])
  suffix=b"".join(inputs[directory/("added/"+name+".hepta")]for name in contract["added_functions"])
  before=inputs[directory/"before/command.hepta"];after=inputs[directory/"after/command.hepta"]
  need(current.endswith(suffix)and current[:-len(suffix)].count(after)==1,"whole157/156 layer inverse while retaining singleton body")
  current=current[:-len(suffix)].replace(after,before,1)
 projected=current+tail;need(projected==inputs[COMPONENT1433],"entire original1433 component projection")
 component,combined=functions(projected),functions(candidate)
 need(len(component)==1433 and set(component)<=set(combined)and[n for n in component if component[n]!=combined[n]]==["command"],"all1432 component non-dispatch bodies retained")
 return projected
def recover_parent(candidate,bind=None):return recover_previous(candidate,bind)
def compose():
 inputs=verify_inputs();candidate=construct(inputs[PARENT])
 need(recover_previous(candidate)==inputs[PARENT],"complete parent inverse")
 return candidate,verify_source(candidate)
def verify_source(candidate,bind=None):
 inputs=verify_inputs(bind);expected=construct(inputs[PARENT]);need(candidate==expected,"whole singleton-copy candidate")
 component=recover_component(candidate,bind);need(sha(component)==CONFIG["component1433_source_sha256"],"complete1433 component identity")
 previous=recover_previous(candidate);old,new=functions(previous),functions(candidate)
 return dict(schema="heptatorch.rankn-i64-dims-singleton-copy.source-proof.v1",
  status="SOURCE_IDENTITY_AND_WHOLE1443_INVERSE_AND1433_PROJECTION_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=len(new),
  parent_source_sha256=sha(previous),parent_functions=len(old),changed_parent_functions=CONFIG["changed"],added_functions=CONFIG["added"],
  unchanged_parent_functions=1442,complete_parent_inverse=True,complete_general_fill_previous_alias=True,
  component1433_source_sha256=sha(component),complete_original1433_projection=True,all1432_component_nondispatch_bodies_unchanged=True,all155_156_157_dispatch_and_kernel_bodies_unchanged=True,
  original_admission_extents_mask_shape_allocation_final_validation_dispatch_and_transactions_unchanged=True,
  original_component_source_sha256="2d67b07f1099ea4b65f2ef55ea69d8e404ff38dc67de74ba32bd8d64d27db668",complete_original1411_projection=True,
  all_shared1409_math_allocation_ownership_bodies_unchanged=True,
  upstream_physical_source_ancestry_reexecuted=False,native_executed=False,compiler_executed=False,native_qualification_transferred=False,
  inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()})
