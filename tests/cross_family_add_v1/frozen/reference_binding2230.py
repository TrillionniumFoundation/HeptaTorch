#!/usr/bin/env python3
"""Bind all fixed88 actual records and all17482 private installation custody."""
import json
from pathlib import Path
import custody,model,support
need=support.need
PREFIX=Path("/data/heptatorch-1b03-original35/private-v2")
MANIFEST=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
PRIOR=Path("/data/heptatorch-1b03-owned-sgd2191-v1/source")
CHECKER=PRIOR/"tests/common2019_base270_v1/reference.py"
SUPERVISOR=PRIOR/"tests/current_runtime_process.py"
DELEGATE=PRIOR/"tests/rankn_float_copysign_v1/reference_environment.py"
PINS={str(CHECKER):"3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954",
      str(SUPERVISOR):"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
      str(MANIFEST):"95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3"}
def bind(directory):
    root=Path(directory).resolve(strict=True);outer=json.loads((root/"report.json").read_bytes())
    need(outer["schema"]=="heptatorch.cross-family-views.reference88-custody.v1"and
        outer["status"]=="PASS_ACTUAL_PRIVATE_TORCH88_WITH_FULL_CUSTODY"and
        outer["complete_private_reference_custody"]and outer["whole17482_private_unchanged"],"complete actual fixed88 custody")
    expected={"report.json","producer.py","payload.json","quiet.stdout","quiet.stderr",
              "private-before.json","private-after.json","installation-before.json","installation-after.json",
              "reference/report.json","reference/observations.jsonl"}
    need(set(outer["producer_files"])=={"cases.py","reference.py","snapshot.py","recipes.jsonl"},"entire executed producer population")
    for name,wanted in outer["producer_files"].items():
        need(custody.record(root/"source"/name)==wanted and custody.identity(root/"source"/name)==custody.identity(support.HERE/name),
             "whole actual executed source and exact local frozen producer "+name)
        expected.add("source/"+name)
    need(set(outer["external_inputs"])==set(PINS),"exact original custodian/supervisor/manifest inputs")
    for name,wanted in outer["external_inputs"].items():
        need(custody.record(name)==wanted and wanted["sha256"]==PINS[name],"complete unchanged original custody input")
    delegate=custody.identity(DELEGATE)
    need(delegate["sha256"]=="04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1","whole delegate byte-pinned by original wrapper")
    private_raw=(root/"private-before.json").read_bytes()
    need(private_raw==(root/"private-after.json").read_bytes()and custody.record(root/"private-before.json")==outer["private_before"],
         "all17482 complete captured private file facts before and after")
    private=json.loads(private_raw);need(len(private)==17482 and custody.census(PREFIX)==private,"all17482 actual private bytes modes and physical identities remain exact")
    install_raw=(root/"installation-before.json").read_bytes()
    need(install_raw==(root/"installation-after.json").read_bytes(),"entire original custodian receipts equal")
    install=json.loads(install_raw)
    need(install["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"and install["wheel_members"]==12567
        and install["installation_files"]==17482 and install["copied_dependency_and_python_files"]==4914
        and install["complete_wheel_member_bytes_and_modes_verified"]and install["all_private_inodes_unique"]
        and install["all_regular_files"]and install["all_single_link"]
        and install["copied_manifest_sha256"]==PINS[str(MANIFEST)]
        and install["wheel"]["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3","all immutable wheel and copied Python dependency predicates")
    stages=("installation-before","actual-Torch88","installation-after")
    need([x["stage"]for x in outer["processes"]]==list(stages),"exact actual three supervised requests")
    for stage,entry in zip(stages,outer["processes"]):
        folder=root/"processes"/stage;p=folder/"runner.json"
        need(Path(entry["receipt"])==p and custody.record(p)==entry["receipt_identity"],"whole retained actual process authority")
        receipt=json.loads(p.read_bytes());argv=[str(PREFIX/"bin/python3.12"),"-I","-B"]
        if stage=="actual-Torch88":argv += [str(root/"source/reference.py"),"--output",str(root/"reference")]
        else:argv += [str(CHECKER),"--prefix",str(PREFIX),"--manifest",str(MANIFEST),"--output",str(root/(stage+".json"))]
        need(receipt["argv"]==argv and receipt["started"]and receipt["exit_code"]==0
             and receipt["stdout_EOF"]and receipt["stderr_EOF"]and not receipt.get("timed_out")
             and not receipt.get("execution_error")and not receipt["forced_cleanup"]and not receipt["cleanup_errors"]
             and not receipt["running_descendants_after_cleanup"]and not receipt["terminated_process_groups"],
             "exact argv complete EOF clean process tree "+stage)
        for ch in("stdout","stderr"):
            need(custody.identity(folder/("runner."+ch))==dict(bytes=receipt[ch+"_bytes"],sha256=receipt[ch+"_sha256"]),"every original full process stream")
            expected.add("processes/"+stage+"/runner."+ch)
        need(receipt["stderr_bytes"]==0,"no discarded reference stderr")
        if stage!="actual-Torch88":need(json.loads((folder/"runner.stdout").read_bytes())==install,"actual original custodian stdout equals full installation record")
        expected.add("processes/"+stage+"/runner.json")
    actual=json.loads((root/"reference/report.json").read_bytes())
    need(actual["status"]=="PASS_ACTUAL_PRIVATE_TORCH88_CAPTURE"and actual["cases"]==88 and actual["supported"]==80
         and actual["torch_version"]=="2.15.0+cpu"and actual["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and actual["cpu_capability"]=="AVX2"and actual["thread_count"]==1
         and actual["sys_prefix"]==actual["sys_base_prefix"]==str(PREFIX)
         and actual["python"]==str(PREFIX/"bin/python3.12")
         and all(Path(p).is_relative_to(PREFIX)for p in actual["initial_sys_path"]),"actual complete private interpreter Torch and CPU policy")
    need(actual["producer_files"]=={name:custody.identity(root/"source"/name)for name in outer["producer_files"]},
         "whole source census actually observed inside private Torch process")
    need(custody.record(root/"reference/report.json")==outer["reference_report"]
         and custody.record(root/"reference/observations.jsonl")==outer["observations"],"whole actual output observations")
    raw=(root/"reference/observations.jsonl").read_bytes();recipes=(support.HERE/"recipes.jsonl").read_bytes()
    validation=model.validate(raw,actual,recipes)
    need(json.loads((root/"processes/actual-Torch88/runner.stdout").read_bytes())==
         {k:actual[k]for k in("status","cases","backwards","full17_snapshots","fields")},"whole actual reference process denominator")
    files=custody.census(root);need(set(files)==expected and len(files)==24,"all reference evidence and no unexplained files")
    return dict(report=custody.identity(root/"report.json"),original_cases=88,implementation_supported=80,implementation_refusals=8,
        wheel_members=12567,private_files=17482,complete_fresh_reference_custody=True,
        complete_reference_validation=validation,files={n:{k:v[k]for k in("bytes","sha256")}for n,v in files.items()},
        physical_files=files,delegate=delegate,delegate_byte_bound_by_original_wrapper_each_execution=True,
        delegate_physical_identity_captured_by_original_outer=False,actual_Torch_backward_and_leaf_grad=True,
        all_complete_input_images_unchanged=True)
