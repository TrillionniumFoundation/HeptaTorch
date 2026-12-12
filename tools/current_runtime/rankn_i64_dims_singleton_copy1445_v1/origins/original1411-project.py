#!/usr/bin/env python3
"""Isolated whole-source singleton-axis I64 reduction copy over immutable1409."""
from pathlib import Path
import hashlib,json,re,stat
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
PARENT=B/"rankn-i64-dims-reduce-draft-v1/native-build-v1/runtime.hepta"
PARENT_DIRECTORY=HERE.parent/"rankn_i64_dims_reduce_v1"
CONFIG=json.loads(r'''{"parent_source_sha256":"5c43e415e0a83df16c35dadba1f205bb2417db9fdd47d5a9db3d1eda44d73642","parent_source_bytes":4594947,"parent_functions":1409,"parent_compose_sha256":"64e5c9223f34ee38c0caeaafd6bed65cdb3e085fd99d34db713d9a292d56400f","parent_contract_sha256":"c625fb21937ca9f647837403b348f6bb80f88260e47f231859b1c8e827dbd590","changed":["rankn_i64_dims_fill"],"added":["rankn_i64_dims_previous_fill","rankn_i64_dims_singleton_copy"],"functions":1411,"atoms":{"before/rankn_i64_dims_fill.hepta":"9f8d15a7c4a8eac34f2b3c9a175193c5d2019dd59eb8c2e7772b125e7ab58a9d","after/rankn_i64_dims_fill.hepta":"de28080df496eecaf94e953a8cb44e5d7cc8e721f2ee3f350859ad460c9e062b","added/rankn_i64_dims_previous_fill.hepta":"0bf8e3bfaa4ea1e5374a6ed65b4ee909106e9ee8b7ba546fcaf94307935dc37f","added/rankn_i64_dims_singleton_copy.hepta":"6bc736c4e826e8bfead9687fe30b569d9eff31025f67a0ec629fe38c144211d3"}}''')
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
 need(parent_contract["source_sha256"]==CONFIG["parent_source_sha256"] and parent_contract["functions"]==CONFIG["parent_functions"],"real1409 parent contract")
 for name,pin in parent_contract["local_inputs"].items():capture(PARENT_DIRECTORY/name,pin)
 parent=capture(PARENT,CONFIG["parent_source_sha256"]);need(len(parent)==CONFIG["parent_source_bytes"],"complete1409 bytes")
 for path,raw in captured.items():need(read(path,sha(raw))==raw,"all complete inputs unchanged")
 return captured
def recover_previous(candidate,bind=None):
 inputs=verify_inputs(bind);before=inputs[HERE/"before/rankn_i64_dims_fill.hepta"];after=inputs[HERE/"after/rankn_i64_dims_fill.hepta"]
 tail=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 need(type(candidate)is bytes and candidate.endswith(tail),"complete new suffix")
 body=candidate[:-len(tail)];need(body.count(after)==1,"one complete new fill body")
 previous=body.replace(after,before,1);need(previous==inputs[PARENT],"whole immutable1409 inverse")
 old,new=functions(previous),functions(candidate)
 need(len(old)==1409 and len(new)==1411 and set(new)-set(old)==set(CONFIG["added"]),"complete1411 population")
 need([n for n in old if old[n]!=new[n]]==CONFIG["changed"],"all1408 other1409 bodies unchanged")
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
  status="SOURCE_IDENTITY_AND_WHOLE1409_INVERSE_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=len(new),
  parent_source_sha256=sha(previous),parent_functions=len(old),changed_parent_functions=CONFIG["changed"],added_functions=CONFIG["added"],
  unchanged_parent_functions=1408,complete_parent_inverse=True,complete_general_fill_previous_alias=True,
  original_admission_extents_mask_shape_allocation_final_validation_dispatch_and_transactions_unchanged=True,
  upstream_physical_source_ancestry_reexecuted=False,native_executed=False,compiler_executed=False,native_qualification_transferred=False,
  inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()})
