#!/usr/bin/env python3
"""Isolated whole-source singleton-axis I64 reduction copy over immutable1431."""
from pathlib import Path
import hashlib,json,re,stat
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
PARENT=B/"rankn-i64-cumsum-draft-v1/source-v1/aggregate.hepta"
PARENT_DIRECTORY=HERE.parent/"rankn_i64_cumsum_v1"
CONFIG=json.loads(r'''{"parent_source_sha256":"64fc2b62ff5d0057be6b5718b62fc72faad097876ad5f41fcdd6adb34823034a","parent_source_bytes":4650256,"parent_functions":1431,"parent_compose_sha256":"f9cf90bad2d3f9949ec5473da296582210b4fb4d515d952d5487947b8c9e2241","parent_contract_sha256":"bfe5e4b2f974be8b923bc6991b6339a6ee8260c63475da3bd6e52b2eea2e1fc7","changed":["rankn_i64_dims_fill"],"added":["rankn_i64_dims_previous_fill","rankn_i64_dims_singleton_copy"],"functions":1433,"atoms":{"before/rankn_i64_dims_fill.hepta":"9f8d15a7c4a8eac34f2b3c9a175193c5d2019dd59eb8c2e7772b125e7ab58a9d","after/rankn_i64_dims_fill.hepta":"de28080df496eecaf94e953a8cb44e5d7cc8e721f2ee3f350859ad460c9e062b","added/rankn_i64_dims_previous_fill.hepta":"0bf8e3bfaa4ea1e5374a6ed65b4ee909106e9ee8b7ba546fcaf94307935dc37f","added/rankn_i64_dims_singleton_copy.hepta":"6bc736c4e826e8bfead9687fe30b569d9eff31025f67a0ec629fe38c144211d3"}}''')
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
 need(parent_contract["source_sha256"]==CONFIG["parent_source_sha256"] and parent_contract["functions"]==CONFIG["parent_functions"],"real1431 parent contract")
 for name,pin in parent_contract["local_inputs"].items():capture(PARENT_DIRECTORY/name,pin)
 parent=capture(PARENT,CONFIG["parent_source_sha256"]);need(len(parent)==CONFIG["parent_source_bytes"],"complete1431 bytes")
 component_directory=HERE.parent/"rankn_i64_dims_singleton_copy_v1"
 component_contract_raw=capture(component_directory/"source-contract.json","6b028eeb1a2e4565e5e6f1c3e400fbc4a7c63c6765db1de8f7e5fb1a3869e996")
 component_contract=json.loads(component_contract_raw)
 need(component_contract["source_sha256"]=="2d67b07f1099ea4b65f2ef55ea69d8e404ff38dc67de74ba32bd8d64d27db668" and component_contract["functions"]==1411,"complete original1411 component contract")
 for name,pin in component_contract["local_inputs"].items():capture(component_directory/name,pin)
 for name,pin in CONFIG["atoms"].items():need(captured[component_directory/name]==captured[HERE/name],"complete original1411 HIA component unchanged")
 need(capture(HERE/"origins/original1411-project.py","6ccd531f208245aca12705ffb6b7ddda8dd937d7bc067c193f397f40874ef1f8")==captured[component_directory/"project.py"],"whole original component project")
 need(capture(HERE/"origins/original1411-contract.json","6b028eeb1a2e4565e5e6f1c3e400fbc4a7c63c6765db1de8f7e5fb1a3869e996")==component_contract_raw,"whole original component contract")
 need(capture(HERE/"origins/original1411-PRECONDITIONS.md","dcaecbf6fdd98a8dde80a13ad38ccc20e79f7351142b9332c9e57d26953d32a4")==captured[component_directory/"PRECONDITIONS.md"],"whole original component preconditions")
 derivation=json.loads(capture(HERE/"project-derivation.json"));restored=captured[Path(__file__)]
 for edit in reversed(derivation["edits"]):
  before_edit=edit["before"].encode();after_edit=edit["after"].encode()
  need(restored.count(after_edit)==edit["count"],"complete original project inverse occurrences")
  restored=restored.replace(after_edit,before_edit)
 need(restored==captured[component_directory/"project.py"] and derivation["original_complete_text"].encode()==restored,"whole original project byte inverse")
 origin=json.loads(capture(HERE/"composition-origin.json"))
 need(origin["parent_source_sha256"]==CONFIG["parent_source_sha256"] and origin["component_source_sha256"]==component_contract["source_sha256"],"explicit two-source composition identity")
 old_parent=capture(B/"rankn-i64-dims-reduce-draft-v1/native-build-v1/runtime.hepta","5c43e415e0a83df16c35dadba1f205bb2417db9fdd47d5a9db3d1eda44d73642")
 old_candidate=capture(B/"rankn152-singleton-copy-draft-v1/source-v2/aggregate.hepta","2d67b07f1099ea4b65f2ef55ea69d8e404ff38dc67de74ba32bd8d64d27db668")
 old_bodies,current_bodies=functions(old_parent),functions(parent)
 need(len(old_bodies)==1409 and len(current_bodies)==1431 and set(old_bodies)<=set(current_bodies),"all original1409 functions remain present")
 need([name for name in old_bodies if old_bodies[name]!=current_bodies[name]]==["command"],"all1408 original math,admission,allocation,release,transaction bodies unchanged; only outer dispatcher extends")
 before=captured[HERE/"before/rankn_i64_dims_fill.hepta"];after=captured[HERE/"after/rankn_i64_dims_fill.hepta"]
 need(old_parent.count(before)==1 and old_bodies["rankn_i64_dims_fill"]==before,"complete original1409 fill identity")
 projected=old_parent.replace(before,after,1)+b"".join(captured[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 need(projected==old_candidate and len(old_candidate)==4609212,"complete original1411 projection; no qualification transfer")
 for path,raw in captured.items():need(read(path,sha(raw))==raw,"all complete inputs unchanged")
 return captured
def recover_previous(candidate,bind=None):
 inputs=verify_inputs(bind);before=inputs[HERE/"before/rankn_i64_dims_fill.hepta"];after=inputs[HERE/"after/rankn_i64_dims_fill.hepta"]
 tail=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 need(type(candidate)is bytes and candidate.endswith(tail),"complete new suffix")
 body=candidate[:-len(tail)];need(body.count(after)==1,"one complete new fill body")
 previous=body.replace(after,before,1);need(previous==inputs[PARENT],"whole immutable1431 inverse")
 old,new=functions(previous),functions(candidate)
 need(len(old)==1431 and len(new)==1433 and set(new)-set(old)==set(CONFIG["added"]),"complete1433 population")
 need([n for n in old if old[n]!=new[n]]==CONFIG["changed"],"all1430 other1431 bodies unchanged")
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
def compose():
 inputs=verify_inputs();candidate=construct(inputs[PARENT])
 need(recover_previous(candidate)==inputs[PARENT],"complete parent inverse")
 return candidate,verify_source(candidate)
def verify_source(candidate,bind=None):
 inputs=verify_inputs(bind);expected=construct(inputs[PARENT]);need(candidate==expected,"whole singleton-copy candidate")
 previous=recover_previous(candidate);old,new=functions(previous),functions(candidate)
 return dict(schema="heptatorch.rankn-i64-dims-singleton-copy.source-proof.v1",
  status="SOURCE_IDENTITY_AND_WHOLE1431_INVERSE_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=len(new),
  parent_source_sha256=sha(previous),parent_functions=len(old),changed_parent_functions=CONFIG["changed"],added_functions=CONFIG["added"],
  unchanged_parent_functions=1430,complete_parent_inverse=True,complete_general_fill_previous_alias=True,
  original_admission_extents_mask_shape_allocation_final_validation_dispatch_and_transactions_unchanged=True,
  original_component_source_sha256="2d67b07f1099ea4b65f2ef55ea69d8e404ff38dc67de74ba32bd8d64d27db668",complete_original1411_projection=True,
  all_shared1409_math_allocation_ownership_bodies_unchanged=True,
  upstream_physical_source_ancestry_reexecuted=False,native_executed=False,compiler_executed=False,native_qualification_transferred=False,
  inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()})
