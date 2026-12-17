#!/usr/bin/env python3
"""Pure controls for exact joins to the actual original59 group ledger."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import stat
import sys
import traceback
import types
ROOT=Path("/tmp/heptatorch-generator-original-group-join-c10d-v1")
PREVIOUS=Path("/tmp/heptatorch-generator-independent-population-c10d-v1")
ORIGINAL=Path("/tmp/heptatorch-new-tools-original59-c10d-v1")
INDEX=Path(str(ROOT)+"-inputs.json")
PIN="1f9fa1cf3a18de2a769d6379f6dd398c6a6222f52d9b54485d86c1cb893df29a"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
    if not ok:raise ValueError(message)
def encoded(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(raw)
def module(path,raw,name):
    m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
    ROOT.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.generator131.original-ledger-join-controls.v1",status="FAIL",
        positives=[],refusals=[],native_executed=False,Torch_executed=False,full131_qualified=False,
        full35_qualified=False,source_is_original59_ledger_projection=True)
    inputs={}
    def read(path,pin=None):
        path=Path(path).resolve(strict=True);raw=path.read_bytes()
        row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))
        need(pin is None or row["sha256"]==pin,"whole input identity")
        need(inputs.setdefault(str(path),row)==row,"whole input unchanged")
        return raw
    def refuse(label,fn):
        try:fn()
        except Exception as e:result["refusals"].append(dict(label=label,error=type(e).__name__,message=str(e)));return
        raise AssertionError("unexpected pass: "+label)
    try:
        data=json.loads(read(INDEX,PIN));save(ROOT/"inputs.json",read(INDEX,PIN))
        for name,text in data["files"].items():save(ROOT/"helpers"/name,text.encode())
        need(sha(data["predecessor_population"].encode())=="b07620b7355e8fe75e99ed609282e5bae4e65ed3e7020ee59a6d53773d5c7ea2"
             and sha(data["predecessor_source"].encode())=="609bcf2dbbd30cb6511884fbdf00d5382a26d0474a7c51be411e6a18c574d65f",
             "whole published predecessor sources")
        before=module(ROOT/"previous-source.py",data["predecessor_source"].encode(),"before")
        after=module(ROOT/"helpers/source.py",read(ROOT/"helpers/source.py"),"after")
        P=module(ROOT/"helpers/process_population.py",read(ROOT/"helpers/process_population.py"),"population")
        old_defs=before.definitions(data["predecessor_population"].encode())
        new_defs=after.definitions(data["files"]["process_population.py"].encode())
        need(set(new_defs)-set(old_defs)=={"original_population"}
             and {k for k in old_defs if old_defs[k]!=new_defs[k]}=={"readback_population"},
             "only full original-ledger join and its reader call changed")
        result["positives"].append("all actual capture, original execution and raw-reader functions otherwise preserved")
        manifest=json.loads(read(PREVIOUS/"generated/package-manifest.json"))
        files={name:read(PREVIOUS/"generated"/name,pin["sha256"]) for name,pin in manifest["files"].items()}
        modes={name:stat.S_IMODE((PREVIOUS/"generated"/name).stat().st_mode) for name in files}
        plain,plain_modes,plain_manifest=before.restore_portable(files,modes,manifest)
        derived,dmodes,dmanifest=after.portable(plain,plain_modes,plain_manifest,read)
        need(after.restore_portable(derived,dmodes,dmanifest)==(plain,plain_modes,plain_manifest),
             "entire new source overlay and complete original inverse")
        result["positives"].append("entire final helper pins and complete original source inverse")
        original=json.loads(read(ORIGINAL/"report.json",
            "e79cf2e00338c0036165eea56e2f4e4c3ff63da5943b5f9fdcf5c42e2b43a098"))
        need(original["status"]=="PASS_COMPLETE_ORIGINAL59_SUBSET_ONLY","entire actual original59 result")
        group=original["original_entry59_result"];need(group["cases"]==59 and group["status"]=="PASS","all original cases")
        a=module(PREVIOUS/"generated/admission.py",read(PREVIOUS/"generated/admission.py"),"original_admission")
        tool_images={a.COMPILER,a.LINKER,a.RUNTIME_LINKER,a.OLD_LINKER}
        report={"groups":{"entry59":group}}
        index=dict(selected_group="entry59",
            audits=[dict(relative_directory="entry59/native",rows=copy.deepcopy(group["native_children"]))],
            tools=[dict(relative_directory="entry59/tool-and-probe-processes",
                        rows=copy.deepcopy(group["tool_and_probe_processes"]))],
            tool_images=sorted(tool_images),oracle_definition_calls=[])
        joined=P.original_population(index,report,tool_images)
        need(joined==dict(original_groups=["entry59"],whole_group_audits=1,whole_original_tool_records=71),
             "complete actual original2 native and71 tool/probe records")
        result["positives"].append("whole actual original59 native and tool/probe group ledgers joined")
        cases=[
            ("missing audit",lambda x:x["audits"].clear()),
            ("duplicate audit",lambda x:x["audits"].append(copy.deepcopy(x["audits"][0]))),
            ("foreign audit directory",lambda x:x["audits"][0].update(relative_directory="native11/native")),
            ("missing original child",lambda x:x["audits"][0]["rows"].pop()),
            ("reordered original children",lambda x:x["audits"][0]["rows"].reverse()),
            ("mutated original child PID",lambda x:x["audits"][0]["rows"][0].update(pid=-1)),
            ("mutated original frame request",lambda x:x["audits"][0]["rows"][0]["frames"][0].update(request_sha256="0"*64)),
            ("missing original tool row",lambda x:x["tools"][0]["rows"].pop()),
            ("duplicate original tool row",lambda x:x["tools"][0]["rows"].append(copy.deepcopy(x["tools"][0]["rows"][0]))),
            ("reordered original tool rows",lambda x:x["tools"][0]["rows"].reverse()),
            ("mutated original probe bytes",lambda x:x["tools"][0]["rows"][-1].update(input_sha256="0"*64)),
            ("foreign tool directory",lambda x:x["tools"][0].update(relative_directory="tools")),
            ("missing tool image",lambda x:x["tool_images"].pop()),
            ("application counted as tool",lambda x:x["tool_images"].append(a.IMAGE)),
            ("unexecuted oracle inserted",lambda x:x["oracle_definition_calls"].append({"source":{}})),
        ]
        for label,mutate in cases:
            changed=copy.deepcopy(index);mutate(changed)
            refuse(label,lambda changed=changed:P.original_population(changed,report,tool_images))
        altered=copy.deepcopy(report);altered["groups"]["dispatch"]={}
        refuse("unexecuted original group added",lambda:P.original_population(index,altered,tool_images))
        save(ROOT/"original-ledger-join.json",encoded(dict(joined=joined,index=index,source_report_sha256=
            "e79cf2e00338c0036165eea56e2f4e4c3ff63da5943b5f9fdcf5c42e2b43a098",
            reconstructed_projection_only=True,actual_original131_run=False)))
        for path,row in list(inputs.items()):read(path,row["sha256"])
        result.update(status="PASS_COMPLETE_ORIGINAL_LEDGER_JOIN_CONTROLS_ONLY",inputs=inputs,
                      all_original_inputs_unchanged=True,complete_original71_tool_records=True)
    except BaseException:result["error"]=traceback.format_exc()
    save(ROOT/"report.json",encoded(result))
    print(json.dumps(dict(status=result["status"],positive=len(result["positives"]),refusals=len(result["refusals"]),
                         error=result.get("error")),sort_keys=True))
    return 0 if result["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
