#!/usr/bin/env python3
"""Re-run the byte-identical boundary40 native observer against the actual2822 ELF."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
BASIS=HERE/"basis-isolated-coordinator.py"
spec=importlib.util.spec_from_file_location("boundary40_original_isolated_coordinator",BASIS)
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
M.need(M.file_pin(BASIS)["sha256"]=="f51328a20d3ee4936393ad2ebfdb77e5012d74aa1b263cada5dbbfb67fcc3746","entire unchanged original coordinator")
SOURCE="606aae8a045e2e081916cbdbbed7e78c42bf9beb4578a66d4bdffbd648a723d3"
NATIVE="36db8fdc8f08e2f9377061a62cc24863ff89cc076653f3884365bbf22817aed4"
PARENT="fb55694be2e90d7b7bd214fd97d24c80b2909fe9fb7591d6b8bac62aba4a2871"
REFERENCE={"bytes":76021686,"sha256":"88020b70777a6f2c4a9948ad1077491eeac655b5217f47be6ede1c2d3c26430c"}
COMPOSER="5dda5bd55146d3bf5382b76404d6ee99ce5808e8cc89d419a595827839ac2bd6"
BUILDER="2424eda6dc80ed7b585f2a438bd342840b6e82345c74e49b7b2015eba2f1b852"

def admission(a):
    started=time.monotonic()
    cold=M.census(a.build)
    fixture=M.whole_fixture_inverse(a)
    top=json.loads((a.build/"build.json").read_bytes())
    M.need(top["status"]=="PASS_COMPLETE_NATIVE_BUILD_ONLY" and top["functions"]==2822
        and top["units"]==54 and top["native_processes"]==55,"entire actual2822 cold receipt")
    for label,path,sha in [("parent",a.parent,PARENT),("composer",a.composer,COMPOSER),
                          ("builder",a.composer.with_name("build.py"),BUILDER),
                          ("source",a.build/"aggregate.hepta",SOURCE),("native",a.build/"native/heptatorch",NATIVE)]:
        observed=M.file_pin(path)
        M.need(observed["sha256"]==sha and observed=={k:top[label][k] for k in ("bytes","sha256")},"fixed complete "+label)
    original_inputs=json.loads((a.build/"inputs-before.json").read_bytes())
    M.need(len(original_inputs)==14 and original_inputs==json.loads((a.build/"inputs-after.json").read_bytes()),
           "all fourteen original outer-build inputs")
    M.need({path:M.file_pin(Path(path)) for path in original_inputs}==original_inputs,"every complete original build input remains available")
    outer=[]
    M.need(len(top["processes"])==3,"exact original three outer processes")
    for index,name in enumerate(("compose","partition","cold-native")):
        root=a.build/"processes"/name
        request=json.loads((root/"request.json").read_bytes())
        terminal=json.loads((root/"terminal.json").read_bytes())
        M.need(top["processes"][index]==terminal and request["argv"]==terminal["argv"],"entire actual outer process record")
        M.need(terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and not terminal["timed_out"],"complete outer successful terminal")
        M.need(M.file_pin(root/"stdout")==terminal["stdout"] and M.file_pin(root/"stderr")==terminal["stderr"]
               and terminal["stderr"]["bytes"]==0,"all outer stdout/stderr bytes and EOF")
        outer.append(dict(stage=name,request=M.file_pin(root/"request.json"),terminal=M.file_pin(root/"terminal.json"),
                          stdout=terminal["stdout"],stderr=terminal["stderr"]))
    reader=M.load(a.root/"reader-repository/tools/current_runtime/linker_image16_v1/application_reader.py","capacity2822_original_full_reader")
    reader.PROFILES["capacity2822"]=dict(functions=2822,units=54,prefix="hiastridedseed2822",source=SOURCE,
        native=NATIVE,linker="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
    binding=reader.bind(a.build/"native","capacity2822")
    composer=M.load(a.composer,"capacity2822_entire_parent_source_inverse")
    rebuilt,proof=composer.compose(a.parent)
    M.need(rebuilt==(a.build/"aggregate.hepta").read_bytes() and proof==json.loads((a.build/"source-admission.json").read_bytes()),
           "complete exact2815 source inverse and every saved source-admission field")
    M.need(M.file_pin(a.root/"reference/report.json")==REFERENCE,"complete frozen40 fresh reference")
    inputs={str(Path(__file__).resolve()):M.file_pin(Path(__file__).resolve()),str(BASIS):M.file_pin(BASIS)}
    for directory in (a.root/"source",a.root/"reader-repository"):
        for name,identity in M.census(directory).items():inputs[str(directory/name)]=identity
    M.need(M.census(a.build)==cold and {path:M.file_pin(Path(path)) for path in original_inputs}==original_inputs,
           "entire cold and original input files unchanged after complete reader")
    report=dict(status="PASS_COMPLETE_2822_COLD_AND_SOURCE_ADMISSION_ONLY",source_sha256=SOURCE,native_sha256=NATIVE,
        functions=2822,objects=54,native_processes=55,original_inputs=original_inputs,outer_processes=outer,
        binding=binding,source_admission=proof,cold_census=cold,producer_inputs=inputs,fixture_inverse=fixture,
        reference=REFERENCE,phase=a.phase,elapsed_seconds=time.monotonic()-started,numerical_qualification_added=False)
    M.save(a.root/("admission-"+a.phase+".json"),report)
    print(json.dumps(dict(status=report["status"],phase=a.phase,objects=54)),flush=True)

def all_stages(a):
    start=time.monotonic()
    common=[sys.executable,"-I","-S","-B",Path(__file__).resolve(),"--root",a.root,"--build",a.build,
            "--parent",a.parent,"--composer",a.composer]
    before=M.run(a,"admission-before",common+["--stage","admit","--phase","before"]);M.success(before)
    native=M.run(a,"native-coordinator",common+["--stage","native"],timeout=3600)
    after=M.run(a,"admission-after",common+["--stage","admit","--phase","after"]);M.success(after)
    left=json.loads((a.root/"admission-before.json").read_bytes())
    right=json.loads((a.root/"admission-after.json").read_bytes())
    for key in ("binding","source_admission","cold_census","producer_inputs","fixture_inverse",
                "original_inputs","outer_processes","reference"):
        M.need(left[key]==right[key],"complete original before/after admission equality: "+key)
    actual=json.loads((a.root/"native/report.json").read_bytes())
    passed=native["exit_code"]==0 and actual["status"]=="PASS_FINITE_ZERO_AXIS40_NATIVE_BOUNDARIES"
    report=dict(status="PASS_ACTUAL2822_ORIGINAL_BOUNDARY40" if passed else "FAIL_ACTUAL2822_ORIGINAL_BOUNDARY40",
        functions=2822,source_sha256=SOURCE,native_sha256=NATIVE,objects=54,native_processes=55,
        cases=actual["cases"],planned_cases=40,failures=actual["failures"],frames=actual["frames"],
        owner_snapshots=actual["owner_snapshots"],owner_logical_bytes=actual["owner_logical_bytes"],
        complete_native_artifact_reader_before_after=True,all_three_outer_processes_read_completely=True,
        all_fourteen_original_inputs_read_completely=True,whole_exact2815_parent_reconstructed=True,
        entire_original_boundary40_native_function_byte_identical=True,
        full_fresh40_reference=REFERENCE,reference_reused_as_original_input=True,
        previous_native_qualification_transferred=False,new_Torch_executed=False,new_native_executed=True,
        source_and_native_admission_in_separate_terminated_processes=True,strict_one_cpu=True,
        processes=[before,native,after],elapsed_seconds=time.monotonic()-start,full_pytorch_rewrite_complete=False)
    M.save(a.root/"report.json",report)
    print(json.dumps(report),flush=True)
    if not passed:sys.exit(1)

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for key in ("root","build","parent","composer"):p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--stage",choices=("all","admit","native"),default="all")
    p.add_argument("--phase",choices=("before","after"))
    a=p.parse_args()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    M.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated original numeric observer")
    try:
        if a.stage=="all":all_stages(a)
        elif a.stage=="admit":admission(a)
        else:M.native(a)
    except SystemExit:raise
    except BaseException:
        M.save(a.root/("failure-"+a.stage+("-"+a.phase if a.phase else "")+".json"),
            dict(status="FAIL_STRIDEDSEED2822_GATE_STAGE",stage=a.stage,traceback=traceback.format_exc()))
        raise

if __name__=="__main__":
    main()
