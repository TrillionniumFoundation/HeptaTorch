#!/usr/bin/env python3
"""Relink the entire original45-object short32 request once; no object compilation or native application call."""
import argparse
import hashlib
import importlib.util
import os
from pathlib import Path
import struct
import subprocess
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
_raw=(HERE/"binding.py").read_bytes()
if hashlib.sha256(_raw).hexdigest()!="2393846c285e840935f55d67b9e63dc04400d85142c118834eec2fbecd48e3da":
    raise AssertionError("whole isolated short32 binding")
_spec=importlib.util.spec_from_file_location("short32_relink_full_binding",HERE/"binding.py")
b=importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(HERE/"binding.py"),"exec",dont_inherit=True,optimize=0),b.__dict__)
if (HERE/"binding.py").read_bytes()!=_raw:
    raise AssertionError("whole current binding unchanged during import")
require=b.need
sha=lambda raw: hashlib.sha256(raw).hexdigest()


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("root","preflight","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "literal isolated Python with all original assertions")
    value=b.contract()
    lock=b.enabled(value)
    root=args.root.resolve(strict=True)
    preflight_path=args.preflight.resolve(strict=True)
    pre=b.preflight(preflight_path)
    repository=value["repository"]
    require(pre["contract"]["repository"]==repository
            and os.environ.get("GITHUB_REPOSITORY",repository)==repository,
            "repository context agrees with the complete fixed contract and preflight")
    os.environ["GITHUB_REPOSITORY"]=repository
    out=args.output.absolute()
    require(out==root/"relink" and not out.exists(),"fresh isolated exact relink evidence root")
    out.mkdir(parents=True,exist_ok=False)
    b.snapshot(out,pre["sources"])
    received=root/"received"
    before=b.facts(received)
    original=b.parse(b.read(received/"report.json"))
    require(original["status"]=="PASS_COMPLETE_ORIGINAL_SHORT32_AND_LOCKED_DEDICATED_TOOL_RECEIPTS"
            and original["original_request"]==value["original_request"]["identity"]
            and original["preflight"]==b.identity(b.read(preflight_path))
            and original["sources"]==pre["sources"],"entire preceding actual receiving report")
    receiver=b.module(ROOT/value["original_receiver"]["path"],value["original_receiver"]["sha256"],
        "short32_unchanged_recovery_receiver_before_actual_link")
    source_directory=out/"original-source-replay"
    source_directory.mkdir()
    original_contract,helper,retained=receiver.sources(source_directory)
    receive=b.module(HERE/"receive.py","c58932a0fec6bb8aca003f1dde3742e875383983e82c4df39c1fffd0f4ab9306","short32_current_complete_receiving_predicates")
    complete_original=receive.original_inputs(received/"original",value,helper,receiver,
        original_contract,retained,b.parse(b.read(received/"original/complete-ZIP-readback.json")))
    require(all(original[key]==item for key,item in complete_original.items()),
            "all original complete request/object/source/stack/failed-receipt predicates repeated")
    dedicated,tool_raw=receive.discovery_inputs(received/"discovery",value,lock,
        b.parse(b.read(received/"discovery/complete-archive-readback.json")))
    require(dedicated==original["complete_dedicated_discovery"]
            and tool_raw==b.read(received/"dedicated-linker",lock["candidate_native"]),
            "whole independently received locked two-cold tool admission repeated")
    request=b.read(received/b.normalized(value["original_request"]["retained_path"]),
                   value["original_request"]["identity"])
    with (out/"link.request.bin").open("xb") as stream:
        require(stream.write(request)==len(request),"all original link stdin bytes copied")
    (out/"toolchain").mkdir()
    tool=out/"toolchain/linker-short-entry"
    with tool.open("xb") as stream:
        require(stream.write(tool_raw)==len(tool_raw),"whole locked new dedicated native tool")
    tool.chmod(0o500)
    tool_before=b.physical(tool)
    report=dict(schema="heptatorch.explicit2492.short32-relink.v1",status="LINKING",
        original_request=b.identity(request),original_objects=complete_original["complete_original_objects"],
        complete_stack=complete_original["complete_stack"],complete_received_inputs=original,
        received_physical_inventory=before,complete_original_readback=complete_original,
        complete_actual_dedicated_discovery=dedicated,selected_linker=lock["candidate_native"],
        selected_linker_path=str(tool),processes=[],preflight=b.identity(b.read(preflight_path)),
        sources=pre["sources"],original_objects_recompiled=False,compiler_executed=False,
        original_failed_run_remains="failure",short63_executed=False,
        native_application_executed=False,Torch_executed=False,
        original_production_linker_replaced=False,runtime_qualified=False,public_qualification="HOLD")

    def save():
        b.replace_report(out/"report.json",report)

    def run(tool, payload, label, stdout_path):
        record = {"name": label, "input_sha256": sha(payload), "input_bytes": len(payload),
                  "started": False, "stdout_EOF": False, "stderr_EOF": False}
        report["processes"].append(record)
        save()
        started = time.monotonic()
        try:
            process = subprocess.run([str(tool)], input=payload, capture_output=True,
                                     cwd=out, env={"PATH": ""}, timeout=120)
            record.update(started=True, exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
            stdout, stderr = process.stdout, process.stderr
        except subprocess.TimeoutExpired as error:
            record.update(started=True, timed_out=True, elapsed_seconds=time.monotonic() - started)
            stdout_path.write_bytes(error.stdout or b"")
            (out / (label + ".stderr")).write_bytes(error.stderr or b"")
            raise
        stdout_path.write_bytes(stdout)
        (out / (label + ".stderr")).write_bytes(stderr)
        record.update(elapsed_seconds=time.monotonic() - started, stdout_bytes=len(stdout),
                      stdout_sha256=sha(stdout), stderr_bytes=len(stderr), stderr_sha256=sha(stderr))
        save()
        require(process.returncode == 0 and not stderr, "native tool refused: " + label)
        require(len(stdout) >= 64 and stdout[:6] == b"\x7fELF\x02\x01"
                and struct.unpack_from("<H", stdout, 18)[0] == 62, "invalid x86-64 ELF: " + label)
        return stdout


    save()
    try:
        image=run(tool,request,"link",out/"link.stdout")
        require(len(image)<=value["limits"]["image_bytes"]
                and struct.unpack_from("<H",image,16)[0]==2,
                "original whole16MiB actual executable limit")
        if complete_original["original_expected_native_sha256"] is not None:
            require(sha(image)==complete_original["original_expected_native_sha256"],
                    "unchanged optional original native image expectation")
        target=out/"heptatorch-short32"
        with target.open("xb") as stream:
            require(stream.write(image)==len(image),"entire new experimental application ELF")
        target.chmod(0o500)
        require(b.read(target)==image and b.read(out/"link.stdout")==image
                and b.read(tool,lock["candidate_native"])==tool_raw and b.physical(tool)==tool_before
                and b.read(out/"link.request.bin",value["original_request"]["identity"])==request,
                "all original input/tool and complete actual output bytes unchanged")
        receiver.source_recheck(retained,source_directory)
        b.recheck_facts(received,before)
        b.source_recheck(out,pre["sources"])
        report.update(status="PASS_COMPLETE_ORIGINAL_SHORT32_OBJECT_RELINK_ONLY",
            binary=b.identity(image),native_link_processes=1,native_compile_processes=0,
            complete_original_objects=45,original_objects_recompiled=False,
            all_original_inputs_unchanged=True,all_output_and_stderr_bytes_retained=True)
    except BaseException:
        report["status"]="FAIL_ORIGINAL_SHORT32_ISOLATED_RELINK"
        report["traceback"]=traceback.format_exc()
        raise
    finally:
        save()
    print(b.canonical(dict(status=report["status"],binary=report["binary"],
        original_objects=45,native_compile_processes=0,native_link_processes=1,
        native_application_executed=False,original_failed_run_remains="failure",
        public_qualification="HOLD")).decode(),flush=True)


if __name__=="__main__":
    main()
