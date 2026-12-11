#!/usr/bin/env python3
"""Verify complete frozen five-file preparation inverse before any new admission."""
import json
from pathlib import Path
OLD=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_exact_binding_v1")
NEW=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/original35_activation1247_exact_binding_v2")
ORIGINALS={"prepare.py":{"bytes":48444,"sha256":"a1099c7a54541a7a70a6ae05a2f22d398f324bd81790bd4ccce603fdc54333e9","mode":384},"basis.json":{"bytes":10218,"sha256":"3c936378718aae29f48f60edb384dad0c991ffe5f578c697386d7aea8e0efd22","mode":384},"README.md":{"bytes":1969,"sha256":"aed939bb4751e57fc6d11fbd9d99df3bda0dd85449ba5ed6f3c9f64ae62f3dc3","mode":384},"source_checks.py":{"bytes":12819,"sha256":"d4445b446a10c9cc39d47a6be387835d3b3260beee911200e320b357b01d1a8a","mode":384},"run_source_checks.py":{"bytes":11060,"sha256":"aef9086b1afc2c546407e0ad113ffa24996c77010d796dd6186caf06b0d56d5e","mode":384}}
BRIDGE="softmax_exact1247_source_protocol_bridge_v2"
PROJECT="7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a"
JOB="1a2658f0f51-10ced-9794"
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
def inverse(p,raw,edits):
    p.need(type(edits)is list,"complete explicit inverse edits");text=raw.decode()
    for e in reversed(edits):
        p.need(type(e)is dict and set(e)=={"before","after","count"} and type(e["count"])is int and e["count"]>0
            and type(e["before"])is type(e["after"])is str and e["before"]and e["after"]
            and text.count(e["after"])==e["count"],"exact full preparation inverse anchor")
        text=text.replace(e["after"],e["before"],e["count"])
    return text.encode()
def check(p,document=None):
    raw=p.read(NEW/"source-rebinding.json");d=json.loads(raw)if document is None else document
    p.need(type(d)is dict and set(d)=={"schema","old_directory","new_directory","old_source_job_id","new_source_job_id","bridge_directory","bridge_project_sha256","math_project_sha256","math_contract_sha256","source_sha256","functions","files","unchanged_original_files","original_case_denominators","actual_math_completion_admitted","native_executed","old_unknown_completion_used"},"whole explicit original35 recovery source declaration")
    p.need(d["schema"]=="heptatorch.original35-exact1247-preparation-recovery.v2"
        and d["old_directory"]==str(OLD)and d["new_directory"]==str(NEW)==str(p.HERE)
        and d["old_source_job_id"]=="1a2654939e4-10ced-9428"and d["new_source_job_id"]==JOB
        and d["bridge_directory"]==BRIDGE and d["bridge_project_sha256"]==PROJECT
        and d["math_project_sha256"]=="0b5622b96e1f3444e5c2e0196dac11296532797bd532844b50e325ca7c558d6e"
        and d["math_contract_sha256"]=="44726b8272aa5edeaae4c399438649240b953b3e59a14549919f3eb89f5a51b9"
        and d["source_sha256"]==SOURCE and type(d["functions"])is int and d["functions"]==1247,"distinct completed-math and bridge identities remain exact")
    p.need(d["actual_math_completion_admitted"]is d["native_executed"]is d["old_unknown_completion_used"]is False,"preparation cannot admit mathematical completion")
    p.need(type(d["files"])is dict and set(d["files"])==set(ORIGINALS),"all five old preparation files")
    values={NEW/"source-rebinding.json":raw};count=0
    for name,pin in ORIGINALS.items():
        r=d["files"][name]
        p.need(type(r)is dict and set(r)=={"original_sha256","original_bytes","original_mode","derived_sha256","derived_bytes","edits"}
            and r["original_sha256"]==pin["sha256"]and r["original_bytes"]==pin["bytes"]and r["original_mode"]==pin["mode"],"whole fixed original file identity")
        old=p.read(OLD/name,pin["sha256"]);saved=p.read(NEW/"previous9428"/name,pin["sha256"]);current=p.read(NEW/name,r["derived_sha256"])
        p.need(old==saved and len(old)==r["original_bytes"]and len(current)==r["derived_bytes"]
            and inverse(p,current,r["edits"])==old,"whole prior preparation bytes recovered")
        for path,data in ((OLD/name,old),(NEW/"previous9428"/name,saved),(NEW/name,current)):values[path]=data
        count+=len(r["edits"])
    before=json.loads(values[OLD/"basis.json"]);after=json.loads(values[NEW/"basis.json"])
    p.need(d["unchanged_original_files"]==before["original_files"]==after["original_files"]
        and len(d["unchanged_original_files"])==56
        and d["original_case_denominators"]==before["unchanged_denominators"]==after["unchanged_denominators"],"all56 original sources and every original denominator")
    p.need(after["bridge_project_sha256"]==PROJECT and after["bridge_directory"]==BRIDGE
        and after["source_job_id"]==JOB and after["math_project_sha256"]==d["math_project_sha256"]
        and after["math_contract_sha256"]==d["math_contract_sha256"],"actual prepared basis matches both fixed roles")
    return dict(status="PASS_WHOLE5_PREPARATION_RECOVERY_AND56_UNCHANGED_SOURCE_IDENTITIES_ONLY",
        files=5,original_production_files=56,inverse_edits=count,actual_math_completion_admitted=False,
        native_executed=False),values
