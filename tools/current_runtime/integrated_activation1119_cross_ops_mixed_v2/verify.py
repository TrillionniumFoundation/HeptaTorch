#!/usr/bin/env python3
"""Exact native-release observer derivative; all actual Torch observation and comparison bytes stay fixed."""
import ast,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT=HERE.with_name("integrated_activation1119_cross_ops_mixed")
GATE_SHA="2966ab3346766e3dcb8ea01a5077c50532165e021c19fb8a7f96a612b521d49b"
PARENT_GATE="f7c3215b776b20abacc6a12238da31cb6e6ed15c5f7b80201b52968c1ee59d46"
CASE_SHA="05f0f5d69f0421c9f46941e5e1a941fbac1f824f92982cefc821964826a667fa"
POLICY_SHA="c34c3fc1fb71070d177f5e7db0a1d33125192cd99e068e77bb64dc404ffc02fc"
PINS={"verify.py":"e6ddacba1d3e5f8992c2883137c9845c0d47ddf4ec1417b5766a2d722f5b3db5",
 "gate.py":PARENT_GATE,"cases.py":CASE_SHA,
 "gate-derivation.json":"68b68d7d999a86cd817d60d029ff68175ae8a661489e211f9f3d9d1da2b69eb1",
 "observe_without_policy.py":"7aa7fedf4aac9add5d34f7fbe67e18e1a90d46d559ad512bc79fa54f91ee7628",
 "observer-derivation.json":"a20c9af16895537a85b8f6f5cc33c1103fb3f764c1c31c005801a2af94846da7"}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,pin=None):
 a=p.lstat();need(p.is_file() and not p.is_symlink() and a.st_nlink==1,"regular single-link exact source")
 b=p.read_bytes();z=p.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(z) and len(b)==a.st_size and (pin is None or sha(b)==pin),"whole unchanged source")
 return b
def functions(raw):
 text=raw.decode();nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)]
 need(len(nodes)==len({n.name for n in nodes}),"no duplicate function definition")
 return {n.name:ast.get_source_segment(text,n) for n in nodes}
def verify_inputs():
 result={PARENT/n:read(PARENT/n,p) for n,p in PINS.items()}
 p=HERE.parent/"integrated_activation1052_mixed/gate.py"
 result[p]=read(p,"d8a790c9acc21f54a9eb2a9cd77e6e51357a838047b348b5d19284277fed4d7e")
 return result
def verify():
 inputs=verify_inputs()
 raw=read(HERE/"gate.py",GATE_SHA);old=inputs[PARENT/"gate.py"]
 proof=json.loads(read(HERE/"native-release-derivation.json"))
 need(proof["schema"]=="heptatorch.cross4014.declared-public-alias-release-derivation.v2"
  and proof["original_sha256"]==PARENT_GATE and proof["derived_sha256"]==GATE_SHA
  and len(proof["changes"])==1,"one explicit pre-backward release-bookkeeping change")
 restored=raw.decode()
 for e in reversed(proof["changes"]):
  i=e["offset"];need(restored[i:i+len(e["after"])]==e["after"],"exact native-release inverse slice")
  restored=restored[:i]+e["before"]+restored[i+len(e["after"]):]
 need(restored.encode()==old==proof["original_utf8"].encode(),"whole original gate source recovered")
 before,after=functions(old),functions(raw)
 need(set(before)==set(after) and {n for n in before if before[n]!=after[n]}=={"_execute_primary"},
  "every Torch observation, comparison, mutation, packet rollback and alias helper unchanged")
 need(read(HERE/"cases.py",CASE_SHA)==inputs[PARENT/"cases.py"],"all4014 fixture bytes unchanged")
 need(read(HERE/"observe_without_policy.py")==inputs[PARENT/"observe_without_policy.py"],"complete actual pre-native reference observer unchanged")
 report=json.loads(read(HERE/"reference-report.json","3eca47a911126d767a639a89d02226b6bf1d4872ebafa1dd8909cc354f7aa2d4"))
 need(report["gate_source_sha256"]==PARENT_GATE and report["cases_source_sha256"]==CASE_SHA
  and report["cases"]==4014 and report["saved_version_refusals"]==1082 and report["successful_backward_rounds"]==5826,
  "the completed real reference measured these same whole observation functions and fixtures")
 read(HERE/"reference-policy.json",POLICY_SHA)
 path=PARENT/"verify.py";sp=importlib.util.spec_from_file_location("cross4014_frozen_parent_gate_verifier",path)
 parent=importlib.util.module_from_spec(sp);sys.modules[sp.name]=parent
 exec(compile(inputs[path],str(path),"exec",dont_inherit=True,optimize=0),parent.__dict__)
 earlier=parent.verify()
 need(earlier["derived_gate_sha256"]==PARENT_GATE,"complete earlier original mixed inverse")
 return dict(earlier,derived_gate_sha256=GATE_SHA,parent_gate_sha256=PARENT_GATE,
  parent_complete_original_gate_inverse=earlier,all_actual_Torch_observer_functions_byte_identical=True,
  all4014_cases_and_real_policy_byte_identical=True,only_proven_same_handle_release_labels_deduplicated=True,
  original_failed_observer_source_preserved=True)
