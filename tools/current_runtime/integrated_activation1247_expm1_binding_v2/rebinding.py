#!/usr/bin/env python3
"""Recover every frozen SOURCE9428 Expm preparation file; grant no completion."""
import json
from pathlib import Path
OLD_DIRECTORY=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/integrated_activation1247_expm1_binding_v1")
NEW_DIRECTORY=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/integrated_activation1247_expm1_binding_v2")
BRIDGE="softmax_exact1247_source_protocol_bridge_v2"
BRIDGE_PROJECT="7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a"
OLD_JOB="1a2654939e4-10ced-9428"
NEW_JOB="1a2658f0f51-10ced-9794"
NEW_SOURCE_OUTPUT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/softmax-exact1247-source-v2/recovery-v1")
NEW_CONTROLLER_SHA="a887d384147ce852a9fa707ecba2f38459dc6dda795aca4c3607d3532a6b83d0"
ORIGINALS={"basis.json":{"bytes":9928,"sha256":"dfeec337cc062c07cdca25f6b5e3d67ce16277610fdab5b05897ea7234e09da3","mode":420},"prepare.py":{"bytes":23687,"sha256":"7473ee00db5b13940ac6bc8580e0e3ea63002837fd7b9b26f69f32933139d346","mode":420},"validate.py":{"bytes":11208,"sha256":"9c9b28a973f359c1bca7825cfafa81e47116916ca28785a8aed338603f99c665","mode":420},"origin/basis.json":{"bytes":9928,"sha256":"7787a5517058b2f62dae09152f021c16bfb35739266a542d788464f3b5a19768","mode":420},"origin/prepare.py":{"bytes":28755,"sha256":"a5822cadfc25ed3a0d396a662da38637c5ae372cae554741154e15b7c23382bb","mode":420},"origin/validate.py":{"bytes":10439,"sha256":"81fb6e109a072b374c673da7f46c76bc5907d0c6c9856ad2f0c202db4f9607cf","mode":420},"derivation.json":{"bytes":38660,"sha256":"c7b0996484130ccd9124e3da328b4e0f34bac6ca4304df6ce6213d0031d7f57e","mode":420},"draft-construction-failure-v1.json":{"bytes":318,"sha256":"437d91975b43fc5821d44dc10bfc8ad097c6e550ae3a4cf04e3fdaafc4de6e5a","mode":420},"README.md":{"bytes":2821,"sha256":"1ab53da8c82312f2cbf74f1205fbf626393f48128008728894829531eab319cb","mode":420}}
def check(p, declaration=None):
    raw=p.read(p.HERE/"source-rebinding.json")
    value=json.loads(raw) if declaration is None else declaration
    p.need(type(value)is dict and set(value)=={"schema","old_directory","new_directory","old_source_job_id","new_source_job_id","new_source_output","new_source_controller_sha256","candidate_directory","candidate_project_sha256","source_sha256","functions","files","old_unknown_completion_used","actual_source_completion_admitted","native_executed"},"complete explicit Expm recovery declaration")
    p.need(value["schema"]=="heptatorch.exact1247.expm-recovery-full-byte-inverse.v2"
        and value["old_directory"]==str(OLD_DIRECTORY)
        and value["new_directory"]==str(NEW_DIRECTORY)==str(p.HERE)
        and value["old_source_job_id"]==OLD_JOB and value["new_source_job_id"]==NEW_JOB
        and value["new_source_output"]==str(NEW_SOURCE_OUTPUT)
        and value["new_source_controller_sha256"]==NEW_CONTROLLER_SHA
        and value["candidate_directory"]=="tools/current_runtime/"+BRIDGE==p.CANDIDATE
        and value["candidate_project_sha256"]==BRIDGE_PROJECT
        and value["source_sha256"]==p.SOURCE and type(value["functions"])is int and value["functions"]==p.FUNCTIONS==1247,"separate exact actual recovery identity without completion")
    p.need(value["old_unknown_completion_used"]is value["actual_source_completion_admitted"]is value["native_executed"]is False,"preparation carries no old or new completion")
    p.need(type(value["files"])is dict and set(value["files"])==set(ORIGINALS),"all nine frozen framework roles")
    captured={p.HERE/"source-rebinding.json":raw};count=0
    for name,fixed in ORIGINALS.items():
        row=value["files"][name]
        p.need(type(row)is dict and set(row)=={"original_bytes","original_sha256","original_mode","derived_bytes","derived_sha256","edits"}
            and row["original_bytes"]==fixed["bytes"] and row["original_sha256"]==fixed["sha256"]
            and row["original_mode"]==fixed["mode"],"whole original framework identity "+name)
        old=p.read(OLD_DIRECTORY/name,fixed["sha256"]);copy=p.read(p.HERE/"previous9428"/name,fixed["sha256"])
        current=p.read(p.HERE/name,row["derived_sha256"])
        p.need(old==copy and len(old)==row["original_bytes"] and len(current)==row["derived_bytes"],"all complete physical original and derived bytes")
        p.need(type(row["edits"])is list and p.inverse_text(current,row["edits"])==old,"entire frozen framework file recovered")
        for path,data in ((OLD_DIRECTORY/name,old),(p.HERE/"previous9428"/name,copy),(p.HERE/name,current)):captured[path]=data
        count+=len(row["edits"])
    ancestor=json.loads(captured[p.HERE/"derivation.json"])
    p.need(set(ancestor["files"])=={"basis.json","prepare.py","validate.py"},"all three original common framework inverses")
    for name,row in ancestor["files"].items():
        original=p.read(Path(row["original_path"]),row["original_sha256"])
        copied=p.read(p.HERE/"origin"/name,row["original_sha256"])
        current=captured[p.HERE/name]
        p.need(original==copied and p.sha(current)==row["derived_sha256"]
            and len(current)==row["derived_bytes"] and len(original)==row["original_bytes"]
            and p.inverse_text(current,row["edits"])==original,"entire common framework including every old budget and predicate")
        captured[Path(row["original_path"])]=original
    return dict(status="PASS_COMPLETE9_RECOVERY_AND3_ANCESTRAL_FRAMEWORK_INVERSES_ONLY",files=9,
        complete_common_framework_files=3,inverse_edits=count,old_source_job_id=OLD_JOB,
        new_source_job_id=NEW_JOB,old_unknown_completion_used=False,
        actual_source_completion_admitted=False,native_executed=False),captured
