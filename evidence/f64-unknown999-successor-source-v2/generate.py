#!/usr/bin/env python3
"""Derive one independent F64 entry; change only its two intended unknown suffixes."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re

OLD="tools/ci/f64_view2077_successor_v1/"
NEW="tools/ci/f64_view2077_unknown_suffix_v2/"
OLD_WORKFLOW=".github/workflows/f64-view2077-original1124.yml"
NEW_WORKFLOW=".github/workflows/f64-view2077-original1124-unknown-v2.yml"
OLD_STEM="f64-view2077-original1124"
NEW_STEM="f64-view2077-original1124-unknown-v2"
FAILURE_MASTER={"bytes":5243,"sha256":"007f791b93b9502d4c318404a4d512e0a167900531728201a927a61827f74acc","git_blob_sha1":"42faacdbb2a01951834c2554f3259de8dd3b1b23"}
FAILURE_RESULT={"bytes":104029,"sha256":"b9f67b21fb14b61e258e154e2ac3b0729db62c4c45075fc013e088a8e2762a30","git_blob_sha1":"b48dda4e2e55cf3fc044a8be6ab77b249b548fa4"}
CAUSE={"bytes":299273,"sha256":"42077dc03bad64c9745263664a64127eca5c455cc7c72ce682a0c638e151e0b5","git_blob_sha1":"361246286647cb808165fd9c18e367a8f0299069"}

def pin(raw):
    if isinstance(raw,str):raw=raw.encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def dumps(obj):
    return json.dumps(obj,ensure_ascii=False,indent=2)+"\n"

def replace(text,before,after,count=1):
    assert text.count(before)==count,(before[:80],text.count(before),count)
    return text.replace(before,after)

def whole(before,after,edits):
    current=before
    for e in edits:current=replace(current,e["before"],e["after"],e.get("count",1))
    assert current==after
    for e in reversed(edits):current=replace(current,e["after"],e["before"],e.get("count",1))
    assert current==before

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--parent-review",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    parent_raw=a.parent_review.read_bytes()
    assert pin(parent_raw)=={"bytes":2374710,"sha256":"9372432b0d366c046ce98e29f22bd68f59c370ea594b5c5fcaac32ccf4202a32","git_blob_sha1":"ef8dcc5040da2e40fe6485016dc3371b16943c49"}
    review=json.loads(parent_raw)
    inherited=review["complete_inputs"]
    parent=inherited["publication_files"]
    assert len(parent)==15 and len(inherited["original_sources"])==72
    files={k.replace(OLD,NEW):v for k,v in parent.items() if k!=OLD_WORKFLOW}
    native_before=parent[OLD+"overrides/native.py"]
    literal_edits=[
        {"before":"commands += struct.pack('<8Q', 125, wire.reference(2), 0, 0, 0, 0, 0, 0)",
         "after":"commands += struct.pack('<8Q', 999, wire.reference(2), 0, 0, 0, 0, 0, 0)"},
        {"before":"n.wire.packet([(111, root, n.wire.Payload(view_config(operation)), 80), (125, root)])",
         "after":"n.wire.packet([(111, root, n.wire.Payload(view_config(operation)), 80), (999, root)])"},
    ]
    native=native_before
    for e in literal_edits:native=replace(native,e["before"],e["after"])
    whole(native_before,native,literal_edits)
    files[NEW+"overrides/native.py"]=native
    files[NEW+"overrides/admission2077.py"]=replace(files[NEW+"overrides/admission2077.py"],
        OLD+"readonly_pair.py",NEW+"readonly_pair.py")
    inverse=json.loads(parent[OLD+"whole-module-inverse.json"])
    row=inverse["files"]["tests/f64_view/native.py"]
    assert row["after_text"]==native_before
    row["edits"].extend(literal_edits)
    row["after_text"]=native;row["after"]=pin(native)
    whole(row["before_text"],row["after_text"],row["edits"])
    files[NEW+"whole-module-inverse.json"]=dumps(inverse)
    contract=json.loads(parent[OLD+"source-contract2077.json"])
    contract["files"]={k.replace(OLD,NEW) if k.startswith(OLD) else k:v for k,v in contract["files"].items()}
    for stage_name,source_name in (
        ("tests/f64_view/native.py","overrides/native.py"),
        ("tests/f64_view/admission2077.py","overrides/admission2077.py")):
        contract["files"][stage_name]=dict(pin(files[NEW+source_name]),mode=contract["files"][stage_name]["mode"])
    files[NEW+"source-contract2077.json"]=dumps(contract)
    plan=json.loads(parent[OLD+"stage-files.json"])
    mapped={}
    for name,value in plan["files"].items():
        dest=name.replace(OLD,NEW) if name.startswith(OLD) else name
        src=value["source"].replace(OLD,NEW) if value["source"].startswith(OLD) else value["source"]
        mapped[dest]={"source":src,"identity":pin(files[src]) if src in files else value["identity"]}
    plan["files"]=mapped
    plan["contract"]=pin(files[NEW+"source-contract2077.json"])
    plan["whole_module_inverse"]={"source":NEW+"whole-module-inverse.json","identity":pin(files[NEW+"whole-module-inverse.json"])}
    for name,row in mapped.items():
        assert row["identity"]=={k:contract["files"][name][k] for k in ("bytes","sha256","git_blob_sha1")}
    files[NEW+"stage-files.json"]=dumps(plan)
    files[NEW+"README.md"]=parent[OLD+"README.md"]+"""
## Separate unknown-opcode suffix correction

Original run 49486911778 remains FAILED. Its complete packet-controls record proves frame 65 requested [111,125], returned status 7 with zero records, and retained the complete 699,024-byte Owner. Opcode 125 is the defined conv_bias_forward command in the frozen 2077 runtime; it is not an unknown suffix. The original expected status 4 is not changed. The later factory suffix case did not execute after this first failure.

This independent successor changes exactly the two suffix literals intended to probe an unknown opcode from 125 to the dispatcher-proven unallocated 999. It preserves strict status 4, complete root-retention/Owner rollback, all numerical predicates, the original 1124/1175 plan, and the existing two explicit Half/BF16 wire111 supported successors. No HIA function or production image changes. Full before/after modules and the original failure evidence remain available. New SOURCE, two fresh cold builds, complete reference/native execution, replay and archive custody must pass under this new workflow identity; no old result supplies that qualification.
"""
    bootstrap=dict(inherited["original_sources"])
    bootstrap.update({k:pin(v) for k,v in files.items()})
    assert len(bootstrap)==86
    workflow=parent[OLD_WORKFLOW]
    workflow_edits=[]
    def edit(before,after,count):
        nonlocal workflow
        workflow=replace(workflow,before,after,count)
        workflow_edits.append(dict(before=before,after=after,count=count))
    edit(OLD,NEW,workflow.count(OLD))
    edit("workspace/"+OLD.rstrip("/")+" ","workspace/"+NEW.rstrip("/")+" ",2)
    edit(OLD_STEM,NEW_STEM,workflow.count(OLD_STEM))
    for name in ("stage-files.json","source-contract2077.json"):
        old_hash=pin(parent[OLD+name])["sha256"]
        edit(old_hash,pin(files[NEW+name])["sha256"],workflow.count(old_hash))
    m=re.search(r"expected=json.loads\(r'''(.*?)'''\)",workflow)
    assert m
    edit(m.group(0),"expected=json.loads(r'''"+json.dumps(bootstrap,separators=(",",":"))+"''')",1)
    firstline=workflow.splitlines()[0]
    edit(firstline,firstline+" - independent unknown-suffix correction",1)
    whole(parent[OLD_WORKFLOW],workflow,workflow_edits)
    files[NEW_WORKFLOW]=workflow
    inputs=copy.deepcopy(inherited)
    inputs["publication_files"]=files;inputs["bootstrap"]=bootstrap;inputs["module_inverse"]=inverse
    install=inputs["official_install_inverse"]
    for e in install["edits"]:e["after"]=e["after"].replace(OLD_STEM,NEW_STEM)
    install["after_text"]=install["after_text"].replace(OLD_STEM,NEW_STEM)
    whole(install["before_text"],install["after_text"],install["edits"])
    assert install["after_text"] in workflow
    inputs["final_readme_inverse"]={"schema":"heptatorch.f64-view2077.unknown-suffix.readme-inverse.v1",
        "before":parent[OLD+"README.md"],"after":files[NEW+"README.md"],
        "before_identity":pin(parent[OLD+"README.md"]),"after_identity":pin(files[NEW+"README.md"]),
        "product_modules_changed":False}
    inputs["final_workflow_inverse"]={"before":parent[OLD_WORKFLOW],"after":workflow,
        "edits":workflow_edits,"before_identity":pin(parent[OLD_WORKFLOW]),
        "after_identity":pin(workflow),"whole_inverse_exact":True,"production_steps_changed":False}
    original15={}
    for name,text in parent.items():
        target=NEW_WORKFLOW if name==OLD_WORKFLOW else name.replace(OLD,NEW)
        original15[name]={"new_path":target,"before_identity":pin(text),"after_identity":pin(files[target]),
            "before_text":text,"after_text":files[target],"text_unchanged":text==files[target]}
    inputs["unknown_suffix_repair"]={"schema":"heptatorch.f64-view2077.unknown-suffix-exact-repair.v1",
        "original15":original15,"only_native_literal_edits":literal_edits,
        "native_before":native_before,"native_after":native,
        "old_prefix":OLD,"new_prefix":NEW,"old_workflow":OLD_WORKFLOW,"new_workflow":NEW_WORKFLOW,
        "original_failure_master":FAILURE_MASTER,"original_failure_result":FAILURE_RESULT,
        "source_cause":CAUSE,"all_product_hia_unchanged":True,"new_product_result":None}
    inputs["actual_evidence"]={"historical_original_entry":inherited["actual_evidence"],
        "original_failed_current_entry":FAILURE_MASTER,"new_original1124_execution":None,
        "new_original1175_execution":None,"qualification_transferred":False}
    inputs["historical_failures"]={"original_draft":inherited["historical_failures"],
        "original_ci_failure":FAILURE_MASTER}
    output=a.output
    output.mkdir(parents=True,exist_ok=False)
    (output/"complete-inputs.json").write_text(dumps(inputs))
    (output/"parent-checker.py").write_text(review["complete_checker"]["source"])
    (output/"parent-assembler.py").write_text(review["assembler"]["source"])
    for relative,text in files.items():
        path=output/"files"/relative
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(text)
    report={"schema":"heptatorch.f64-view2077.unknown-suffix-generated.v1",
        "files":{k:pin(v) for k,v in files.items()},
        "whole_before_after":{k:{"new_path":v["new_path"],"before":v["before_identity"],
            "after":v["after_identity"],"unchanged":v["text_unchanged"]} for k,v in original15.items()},
        "original_inputs":72,"bootstrap":86,"stage_files":77,"workflow_steps":18,
        "native_literal_edits":literal_edits,"full_native_inverse":True,
        "full_three_module_inverse":True,"full_workflow_inverse":True,
        "original_failure_preserved":FAILURE_MASTER,"original_1124_executed":False,
        "original1175_executed":False,"Torch_executed":False,"new_CI_dispatched":False}
    (output/"generation-result.json").write_text(dumps(report))
    print(json.dumps({"status":"PASS_GENERATED_ONLY","files":len(files),
        "input":pin((output/"complete-inputs.json").read_bytes()),"report":pin((output/"generation-result.json").read_bytes()),
        "workflow":pin(workflow),"native":pin(native),"contract":pin(files[NEW+"source-contract2077.json"]),
        "plan":pin(files[NEW+"stage-files.json"])}))
if __name__=="__main__":
    main()
