#!/usr/bin/env python3
"""Relink all fixed2831 objects with the lookup-hoisted HIA tool.

The original cold tree is read only. The new tree contains a newly linked
application, copied original objects/source, and an explicit new link record.
No object compilation or earlier qualification is relabelled as a new build.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys
import traceback

HERE=Path(__file__).resolve().parent
AUDIT=HERE.parents[1]/"ci/linker_lookup_hoist_v1/audit.py"
_spec=importlib.util.spec_from_file_location("generator_hoist_actual_audit",AUDIT)
_audit=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_audit)
Audit,need,sha,identity,save=(_audit.Audit,_audit.need,_audit.sha,_audit.identity,_audit.save)
IMAGE="adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
SOURCE="b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
LINKER="02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33"
REQUEST="28fef23469600295e7729b90c95c252269baed9544b3f82ea4b219a1c45d4b44"
ABI="6bfd8a8bd62e76ad68c42dd525214d88833b5af45fe52593c50f5b319cbabc10"


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("cold","linker","abi-reader","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated assertion-enabled Python")
    audit=Audit(a.output);out=audit.output
    report=dict(schema="heptatorch.generator131-image16.hoisted-production-link.v1",
        status="FAIL_NEW_PRODUCTION_LINK",inputs=audit.inputs,processes=audit.processes,
        original_cold_read_only=True,actual_compile_processes=0,complete_cold_qualification=False,
        original30second_deadline_unchanged=True,full_pytorch_rewrite_complete=False)
    error=None
    try:
        audit.bind(Path(__file__));audit.bind(AUDIT)
        raw=audit.bind(a.abi_reader.resolve(strict=True),ABI)
        spec=importlib.util.spec_from_file_location("full_fixed2831_entry_abi",a.abi_reader)
        abi=importlib.util.module_from_spec(spec);exec(compile(raw,str(a.abi_reader),"exec"),abi.__dict__)
        base=abi.audit(a.cold.resolve(strict=True))
        need(base["native"]["sha256"]==IMAGE and base["source"]["sha256"]==SOURCE
             and base["objects_count"]==54 and base["relocations_recomputed"]==25737,
             "entire original fixed2831 ELF/source/object binding")
        save(out/"original-entry-abi.json",base)
        for path,row in base["inputs_before"].items():audit.bind(path,row["sha256"])
        old=a.cold.resolve(strict=True)/"native"
        manifest_raw=audit.bind(old/"manifest.json")
        manifest=json.loads(manifest_raw)
        audit.retain("native/manifest.json",manifest_raw)
        audit.retain("provenance/original-build.json",audit.bind(old/"build.json"))
        aggregate=audit.bind(a.cold.resolve(strict=True)/"aggregate.hepta",SOURCE)
        audit.retain("aggregate.hepta",aggregate)
        audit.retain("native/runtime.hepta",aggregate)
        units=[]
        for unit in manifest["units"]:
            name=unit["name"];need(re.fullmatch(r"[A-Za-z0-9_.-]+",name) is not None,"safe whole unit name")
            for suffix in (".hepta",".o"):
                original=old/(name+suffix);data=audit.bind(original)
                mode=audit.inputs[str(original)]["mode"]
                audit.retain("native/"+name+suffix,data,mode)
                if suffix==".o":units.append(dict(name=name,object_bytes=len(data),object_sha256=sha(data)))
        need(len(units)==54 and len({x["name"] for x in units})==54,"whole original object population")
        request=audit.bind(old/"link.request.bin",REQUEST)
        need(len(request)==13600076,"entire exact original 54-object request")
        audit.retain("native/link.request.bin",request,0o400)
        linker=audit.bind(a.linker.resolve(strict=True),LINKER)
        need(len(linker)==450560,"complete independently built lookup-hoisted tool")
        tool=audit.retain("native/toolchain/stack-linker-session",linker,0o700)
        produced,stderr,row=audit.native("link-fixed2831",tool,request,30)
        need(row["exit_code"]==0 and not row["timed_out"] and not stderr
             and row["elapsed_seconds"]<=30,"new production link within the unchanged deadline")
        need(len(produced)==10674176 and sha(produced)==IMAGE
             and produced==audit.bind(old/"heptatorch",IMAGE),
             "entire newly linked ELF equals the original qualified profile image")
        image=audit.retain("native/heptatorch",produced,0o700)
        build=dict(schema="heptatorch.generator131-image16.new-link-record.v1",
            status="PASS_NEW_54_OBJECT_LINK_ONLY",native_sha256=IMAGE,source_sha256=SOURCE,
            linker_sha256=LINKER,functions=2831,units=units,units_planned=54,
            global_exports=json.loads(audit.bind(old/"build.json"))["global_exports"],
            actual_compile_processes=0,reused_original_objects=54,actual_native_link_processes=1,
            original_cold=str(a.cold.resolve(strict=True)),original_build_record="provenance/original-build.json",
            complete_cold_build_qualified=False,source_and_objects_byte_identical=True,
            application_executed=False,full_pytorch_rewrite_complete=False,
            original_request_sha256=REQUEST,actual_process=row)
        save(out/"native/build.json",build)
        actual=abi.audit(out)
        need(actual["native"]==base["native"] and actual["source"]==base["source"]
             and actual["objects_count"]==base["objects_count"]==54
             and actual["relocations_recomputed"]==base["relocations_recomputed"]==25737,
             "newly linked tree independently binds every original relocation")
        save(out/"new-entry-abi.json",actual)
        for path,row2 in actual["inputs_before"].items():audit.bind(path,row2["sha256"])
        report.update(status="PASS_NEW_FIXED2831_LINK_AND_COMPLETE_ENTRY_ABI",
            native=identity(produced),source=identity(aggregate),linker=identity(linker),
            actual_native_link_processes=1,reused_original_objects=54,
            complete_relocations_recomputed=25737,all_original_inputs_unchanged=audit.stable(),
            original_application_image_byte_equal=True)
        # Keep the complete bytes behind every recorded input. Repeated bytes
        # share one content-addressed snapshot, with original modes in the join.
        snapshots={}
        for path,row2 in list(audit.inputs.items()):
            data=audit.bind(path,row2["sha256"])
            name="input-snapshots/"+row2["sha256"]+".bin"
            destination=out/name
            if destination.exists():need(destination.read_bytes()==data,"equal duplicate input snapshot")
            else:audit.retain(name,data,0o400)
            snapshots[path]=dict(path=name,**row2)
        report["complete_input_snapshots"]=snapshots
    except BaseException:
        error=traceback.format_exc();report["error"]=error
    finally:
        try:report["all_original_inputs_unchanged"]=audit.stable()
        except BaseException:
            report["input_stability_error"]=traceback.format_exc()
            error=error or report["input_stability_error"];report["status"]="FAIL_NEW_PRODUCTION_LINK"
        save(out/"production-link.json",report);custody=audit.custody()
    print(json.dumps({k:report.get(k) for k in
        ("status","actual_native_link_processes","reused_original_objects","native","error")},sort_keys=True))
    return 1 if error else 0


if __name__=="__main__":raise SystemExit(main())
