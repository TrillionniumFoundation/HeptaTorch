#!/usr/bin/env python3
"""Re-run the byte-identical boundary40 native observer against the actual2831 ELF."""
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
SOURCE="b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
NATIVE="adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
PARENT="c084af1fc758538d153687f74d5b7c83cf3a5e6dd673e1d4f5b95a740f03c202"
REFERENCE={"bytes":76021686,"sha256":"88020b70777a6f2c4a9948ad1077491eeac655b5217f47be6ede1c2d3c26430c"}
COMPOSER="1f64462095e7171bafb36422df27e87db75a83634dedf7ed689d1aab0937ce7e"
BUILDER="33fe574d98b42bc81f68bbacb0978323cb315f7a67940209e9ab10316e9c675f"

def admission(a):
    started=time.monotonic()
    cold=M.census(a.build)
    fixture=M.whole_fixture_inverse(a)
    top=json.loads((a.build/"build.json").read_bytes())
    M.need(top["status"]=="PASS_COMPLETE_NATIVE_BUILD_ONLY" and top["functions"]==2831
        and top["units"]==54 and top["native_processes"]==55,"entire actual2831 cold receipt")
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
    reader=M.load(a.root/"reader-repository/tools/current_runtime/linker_image16_v1/application_reader.py","inherited2831_original_full_reader")
    reader.PROFILES["inherited2831"]=dict(functions=2831,units=54,prefix="hiatypedseed2831",source=SOURCE,
        native=NATIVE,linker="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
    binding=reader.bind(a.build/"native","inherited2831")
    composer=M.load(a.composer,"inherited2831_entire_parent_source_inverse")
    rebuilt,proof=composer.compose(a.parent)
    M.need(rebuilt==(a.build/"aggregate.hepta").read_bytes() and proof==json.loads((a.build/"source-admission.json").read_bytes()),
           "complete exact2830 source inverse and every saved source-admission field")
    M.need(proof["complete_parent_source_inverse"] is True
        and proof["complete_second_parent_source_inverse"] is True
        and proof["complete_common_ancestor_source_inverse"] is True
        and proof["disjoint_function_edits"] is True
        and proof["second_parent"]==dict(bytes=9228911,sha256="c8be72a4914a6d5a95db6fffcaac82d4caf5cce03c1a58e24623f8c742c7c3fb"),
        "complete exact2830 and exact2825 and common2824 source inverses")
    M.need(M.file_pin(a.root/"reference/report.json")==REFERENCE,"complete frozen40 fresh reference")
    inputs={str(Path(__file__).resolve()):M.file_pin(Path(__file__).resolve()),str(BASIS):M.file_pin(BASIS)}
    for directory in (a.root/"source",a.root/"reader-repository"):
        for name,identity in M.census(directory).items():inputs[str(directory/name)]=identity
    M.need(M.census(a.build)==cold and {path:M.file_pin(Path(path)) for path in original_inputs}==original_inputs,
           "entire cold and original input files unchanged after complete reader")
    report=dict(status="PASS_COMPLETE_2831_COLD_AND_SOURCE_ADMISSION_ONLY",source_sha256=SOURCE,native_sha256=NATIVE,
        functions=2831,objects=54,native_processes=55,original_inputs=original_inputs,outer_processes=outer,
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
    report=dict(status="PASS_ACTUAL2831_ORIGINAL_BOUNDARY40" if passed else "FAIL_ACTUAL2831_ORIGINAL_BOUNDARY40",
        functions=2831,source_sha256=SOURCE,native_sha256=NATIVE,objects=54,native_processes=55,
        cases=actual["cases"],planned_cases=40,failures=actual["failures"],frames=actual["frames"],
        owner_snapshots=actual["owner_snapshots"],owner_logical_bytes=actual["owner_logical_bytes"],
        complete_native_artifact_reader_before_after=True,all_three_outer_processes_read_completely=True,
        all_fourteen_original_inputs_read_completely=True,whole_exact2830_parent_reconstructed=True,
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
            dict(status="FAIL_RANKNSTRIDEDSUM2831_GATE_STAGE",stage=a.stage,traceback=traceback.format_exc()))
        raise

if __name__=="__main__":
    main()
