#!/usr/bin/env python3
"""Exact1433 current source/cold admission, with the completed independent SOURCE receipt."""
from pathlib import Path
import hashlib,importlib.util,json,sys
HERE=Path(__file__).resolve().parent
Q=HERE.parent/"rankn_i64_dims_singleton1433_admission_v1"
B=HERE.parents[3];O=B/"rankn152-singleton1433-current-admission-source-v1"
PIN="721fb650811ba747134fc204dd5baf1280cce8acd7cea543e2b691f66e80e93c"
CONTRACT="a4df219aca1ad1ba2341af41ec808973d65c0b0ffb16cc81ebeae0bace450ad2"
def admit():
 raw=(Q/"admit.py").read_bytes()
 if hashlib.sha256(raw).hexdigest()!=PIN:raise AssertionError("whole shared current1433 admission source")
 m=importlib.util.module_from_spec(importlib.util.spec_from_file_location("role7_current1433_shared_admission",Q/"admit.py"));sys.modules[m.__name__]=m
 exec(compile(raw,str(Q/"admit.py"),"exec",dont_inherit=True,optimize=0),m.__dict__)
 profile,_=m.admit(CONTRACT)
 report=json.loads(m.read(O/"report.json","99e36b7da68adac173a802a3531bf9630c2e73215ff0f1df809684e0e427c79b"))
 request=m.authority(O/"actual-authority-raw-v1.json","c91a90721eae4afb6a6b11f28cf82234c4a7ac2f92d9633558f7267ea7d93a97","1a26a5fbdfa-10ced-f00d",report,("terminal","output","launch","request"))
 wrapper=B/"continuation-inputs/prepare-rankn152-singleton1433-current-admission-source-v1.py"
 m.read(wrapper,"120d4c4e69043ccd582fd7f81afa092e6caa9b7a7b91e57a1ee39b1b68d78ef6")
 m.need(request==dict(host="ai395",executable=str(B/"native-activation-oracle-v1/python-base/bin/python3.12"),args=["-I","-S","-B",str(wrapper)],cwd=str(B/"HeptaTorch"),env=dict(PYTHONDONTWRITEBYTECODE="1",PYTHONHASHSEED="0"),idempotency_key="native-ops-rankn152-singleton1433-readonly-admission-source-v1-20261212",timeout_seconds=600,cpu_quota_percent=200,memory_max_bytes=4294967296),"complete actual current SOURCE request")
 m.need(report["status"]=="PASS_EXACT1433_READONLY_SOURCE_COLD_ADMISSION_AND_REAL_AUTHORITY_CONTROLS"and report["source_sha256"]==profile["source_sha256"]and report["native_sha256"]==profile["native_sha256"]and report["functions"]==1433 and report["units"]==27
  and report["source_inputs"]==242 and report["actual_authority_refusals"]==42 and report["actual_authority_positive"]==1 and report["total_refusals"]==81
  and report["native_executed"]is report["Torch_executed"]is report["compiler_executed"]is report["native_qualification_transferred"]is False,"complete independent current SOURCE scope")
 for name,key in(("input-inventory.json","input_inventory_sha256"),("current-source-cold-profile.json","source_profile_sha256"),("source-controls.json","source_controls_report_sha256")):m.read(O/name,report[key])
 return dict(profile,admission_source_job="1a26a5fbdfa-10ced-f00d",admission_source_report_sha256="99e36b7da68adac173a802a3531bf9630c2e73215ff0f1df809684e0e427c79b"),dict(m.WATCH)
