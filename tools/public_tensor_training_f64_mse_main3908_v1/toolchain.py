#!/usr/bin/env python3
"""Build the original fixed compiler and both exact image16 tools in this new job."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

HERE=Path(__file__).resolve().parent
NATIVE=HERE.parents[1]/"tools/current_runtime/main3908_unified_f64_mse_mean_native_v1"
_raw=(NATIVE/"common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest()!="6b16ce07dca0e4554349711757dccbf6c513def468882a3f6079ea1b11066089":
    raise ValueError("complete unified3991 common source")
C=types.ModuleType("optimizer3924_toolchain_common");C.__file__=str(NATIVE/"common.py")
exec(compile(_raw,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)
PHASES=("bootstrap","session","runtime")
BOOTSTRAP_LABELS=("seed","capacity-source","capacity-packer","capacity-native","capacity-controls",
    "module-compiler-source","module-linker-source","modules-native","owned-native",
    "sessions-native","stack-native","entropy-native")
SESSION_LABELS=("compile-bootstrap","link-bootstrap","compile-entropy","link-entropy")
RUNTIME_LABELS=("01-compile-original-runtime","02-link-original-runtime","03-compile-bootstrap",
    "04-link-bootstrap","05-compile-runtime-image16","06-link-runtime-image16")


def expected(value):
    return {key:value[key] for key in ("bytes","sha256")}


def successful(receipt, directory, inputs):
    C.need(receipt["started"] is True and receipt["exit_code"]==0
        and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
        and not receipt["forced_cleanup"] and not receipt.get("timed_out")
        and not receipt.get("execution_error") and not receipt["cleanup_errors"]
        and not receipt["running_descendants_after_cleanup"]
        and not receipt["terminated_process_groups"],"complete original process supervisor success")
    C.need(C.decode(inputs.bind(directory/"runner.json"))==receipt,"entire original supervisor receipt")
    for name in ("stdout","stderr"):
        raw=inputs.bind(directory/("runner."+name),receipt[name+"_sha256"])
        C.need(len(raw)==receipt[name+"_bytes"] and (name!="stderr" or raw==b""),
               "entire process streams and strict empty stderr")


def input_rows(inputs, rows):
    for name,row in rows.items():
        raw=inputs.bind(Path(name),expected(row))
        C.need(stat.S_IMODE(Path(name).stat().st_mode)==row["mode"],"whole original tool input mode")
    return inputs.recheck()


def inspect_bootstrap(root, config, inputs):
    raw=inputs.bind(root/"bootstrap/build.json");report=C.decode(raw)
    C.need(report["schema"]=="heptatorch.rankn-toolchain-bootstrap.v1"
        and report["status"]=="PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"
        and report["upstream_commit"]==config["upstream_commit"]
        and report["all_inputs_unchanged"] is True
        and report["native_application_built"] is False
        and report["native_application_executed"] is False
        and report["runtime_qualified"] is False and report["original_capacity_controls"]==16
        and [row["label"] for row in report["processes"]]==list(BOOTSTRAP_LABELS),
        "whole original fresh compiler/stack bootstrap, no application qualification")
    for row in report["processes"]:
        directory=root/"bootstrap/processes"
        C.need(C.decode(inputs.bind(directory/(row["label"]+".json")))==row
            and row["returncode"]==0 and row["both_stream_eof"] is True
            and row["timed_out"] is False and row["timeout_seconds"]==600,
            "complete original bootstrap phase terminal")
        for name in ("stdout","stderr"):
            body=inputs.bind(directory/(row["label"]+"."+name+".bin"),row[name+"_sha256"])
            C.need(len(body)==row[name+"_bytes"] and (name!="stderr" or body==b""),
                   "whole original bootstrap phase streams")
    compiler=root/"bootstrap/hepta-stack-budget/native/stack-module-compiler"
    inputs.bind(compiler,config["native_tools"]["compiler"])
    C.need(Path(report["tools"]["compiler"]["path"])==compiler
        and expected(report["tools"]["compiler"])==config["native_tools"]["compiler"],
        "actual fresh stack module compiler and fixed output path")
    input_rows(inputs,report["inputs"])
    return report


def inspect_session(root, config, inputs):
    directory=root/"session"
    raw=inputs.bind(directory/"build.json");report=C.decode(raw)
    C.need(report["schema"]=="heptatorch.linker-image16.build.v1"
        and report["status"]=="PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY"
        and report["native_identity_locked"] is True
        and report["all_inputs_unchanged"] is True
        and report["upstream_commit"]==config["upstream_commit"]
        and report["candidate_executed"] is False
        and report["input_bytes"]==33554432 and report["application_image_limit"]==16777216
        and report["workspace_bytes"]==33554432 and report["stack_bytes"]==8388608
        and [row["name"] for row in report["processes"]]==list(SESSION_LABELS),
        "complete original four-process locked image16 session tool")
    for row in report["processes"]:
        part=directory/row["name"]
        C.need(row["started"] is True and row["exit_code"]==0 and row["stdout_EOF"] is True
            and row["stderr_EOF"] is True and row["timed_out"] is False,
            "all original session tool processes complete")
        inputs.bind(part/"input.bin",dict(bytes=row["stdin_bytes"],sha256=row["stdin_sha256"]))
        for name in ("stdout","stderr"):
            body=inputs.bind(part/(name+".bin"),dict(bytes=row[name+"_bytes"],sha256=row[name+"_sha256"]))
            C.need(name!="stderr" or body==b"","strict original session tool stderr")
        inputs.bind(Path(row["argv"][0]),row["tool_sha256"])
    product=inputs.bind(directory/"generator-session-linker-image16",config["native_tools"]["session_linker"])
    C.need(C.identity(product)==dict(bytes=report["native_bytes"],sha256=report["native_sha256"]),
           "whole fixed session tool product")
    input_rows(inputs,report["inputs"])
    return report


def runtime_inputs(root, upstream, config, inputs):
    target=root/"runtime-inputs"
    C.need(not target.exists(),"fresh complete runtime tool input view")
    target.mkdir()
    contract_raw=inputs.bind(upstream/"docs/HIA_SELFHOST_CORE_SUPPORT.json",
                             config["upstream_support_contract_sha256"])
    contract=C.decode(contract_raw)
    official={path:digest for path,digest in contract["source_identity"]["files"].items()
              if path.startswith(("hepta/","tools/"))}
    C.need(len(official)==413,"all original fixed upstream support sources")
    copies=[]
    def copy_file(source,relative,pin=None):
        body=inputs.bind(source,pin);mode=stat.S_IMODE(source.stat().st_mode)
        destination=C.relative(target,relative)
        C.write_bytes(destination,body,mode)
        copied=inputs.bind(destination,C.identity(body))
        C.need(copied==body,"entire fresh runtime tool input copy")
        copies.append(dict(source=str(source),destination=relative,identity=C.identity(body),
                           original_mode=mode))
    for relative,digest in official.items():
        copy_file(C.relative(upstream,relative),"upstream/"+relative,digest)
    copy_file(upstream/"docs/HIA_SELFHOST_CORE_SUPPORT.json",
              "upstream/docs/HIA_SELFHOST_CORE_SUPPORT.json",config["upstream_support_contract_sha256"])
    copy_file(C.relative(C.ROOT,"tools/stack_budget/startup.py"),"startup.py",
              config["repository_sources"]["tools/stack_budget/startup.py"])
    stack=root/"bootstrap/hepta-stack-budget"
    for relative in config["runtime_stack_inputs"]:
        copy_file(C.relative(stack,relative),"stack-build/"+relative)
    C.need(len(copies)==427 and len({row["destination"] for row in copies})==427,
           "413 support sources plus14 exact original runtime inputs")
    C.write(root/"runtime-input-copies.json",dict(complete_copies=copies,files=427,
        all_inputs_from_current_fresh_bootstrap_or_fixed_SOURCE=True,
        archived_native_image_used=False,qualification_inherited=False))
    return target


def inspect_runtime(root, config, inputs):
    directory=root/"runtime"
    raw=inputs.bind(directory/"build.json");report=C.decode(raw)
    C.need(report["schema"]=="heptatorch.runtime-linker-image16.cold-build.v1"
        and report["status"]=="PASS_LOCKED_NATIVE_RUNTIME_IMAGE16_BUILD"
        and report["original_runtime_reproduced"] is True and report["native_identity_locked"] is True
        and report["complete_inputs_unchanged"] is True and report["official_upstream_file_count"]==413
        and report["native"]==config["native_tools"]["runtime_linker"]
        and [row["label"] for row in report["processes"]]==list(RUNTIME_LABELS),
        "whole actual six-process original runtime linker reproduction")
    for row in report["processes"]:
        part=directory/"processes"/row["label"]
        C.need(C.decode(inputs.bind(part/"terminal.json"))==row
            and row["started"] is True and row["exit_code"]==0
            and row["stdout_EOF"] is True and row["stderr_EOF"] is True
            and not row.get("forced_cleanup") and not row.get("error")
            and row["deadline_seconds"]==120,"complete original runtime native process")
        for name,key in (("input.bin","input"),("stdout.bin","stdout"),("stderr.bin","stderr"),
                         ("actual-exe.bin","actual_proc_exe"),("birth.proc-stat.bin","birth")):
            body=inputs.bind(part/name,row[key])
            C.need(name!="stderr.bin" or body==b"","whole runtime process bytes and clean stderr")
        executable=inputs.bind(Path(row["argv"][0]),row["tool"])
        C.need(C.identity(executable)==row["actual_proc_exe"],"whole actual executed tool identity")
        birth=inputs.bind(part/"birth.proc-stat.bin");fields=birth[birth.rfind(b")")+2:].split()
        C.need(int(birth.split(b" ",1)[0])==row["pid"] and int(fields[1])==row["parent_pid"]
            and int(fields[19])==row["start_ticks"],"original complete native process birth")
    product=inputs.bind(directory/"stack-linker-runtime-image16",config["native_tools"]["runtime_linker"])
    C.need(product==inputs.bind(directory/"processes"/RUNTIME_LABELS[-1]/"stdout.bin"),
           "entire actual runtime image16 product")
    input_rows(inputs,report["inputs"])
    return report


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase",choices=PHASES,required=True)
    parser.add_argument("--contract-sha256",required=True)
    parser.add_argument("--toolchain-contract-sha256",required=True)
    parser.add_argument("--upstream",type=Path,required=True)
    parser.add_argument("--root",type=Path,required=True)
    args=parser.parse_args()
    inputs=C.Inputs()
    native=C.contract(args.contract_sha256,inputs)
    C.need(native["native_execution_enabled"] is True
        and type(native["actual_source_qualification"]) is dict
        and native["actual_source_qualification"]["status"]=="PASS_COMPLETE_ACTUAL_SOURCE_REPORTS_ONLY"
        and native["actual_source_qualification"]["candidate_source"]==native["candidate_source"]
        and native["actual_source_qualification"]["native_qualification_granted"] is False,
        "new3991 actual source activation required before any compiler process")
    raw=inputs.bind(HERE/"toolchain-contract.json",args.toolchain_contract_sha256)
    config=C.decode(raw)
    C.need(config["schema"]=="heptatorch.training-unified.fresh-toolchain.v1"
        and config["candidate_source"]==native["candidate_source"]
        and config["native_tools"]==native["tools"]
        and config["native_image_qualification_transferred"] is False,
        "exact source-owned toolchain and application boundary")
    for path,pin in config["repository_sources"].items():
        inputs.bind(C.relative(C.ROOT,path),pin)
    for name,pin in config["runtime_builder_sources"].items():
        inputs.bind(C.relative(HERE,name),pin)
    upstream=args.upstream.resolve(strict=True)
    root=args.root.absolute()
    C.need(root.resolve()==root,"canonical new toolchain root")
    if args.phase=="bootstrap":
        C.need(not root.exists(),"no attempted toolchain scope reused")
        root.mkdir(parents=True)
    else:
        C.need(root.is_dir(),"original current toolchain scope exists")
    ordinal=PHASES.index(args.phase)
    prior=[]
    for name in PHASES[:ordinal]:
        terminal=C.decode(inputs.bind(root/("phase-"+name+".json")))
        C.need(terminal["status"]=="PASS_FRESH_TOOLCHAIN_PHASE" and terminal["phase"]==name
            and terminal["root"]==str(root) and terminal["upstream"]==str(upstream)
            and terminal["toolchain_contract"]==C.identity(raw)
            and terminal["native_source_qualification"]==native["actual_source_qualification"],
            "every earlier phase completely passed in this one new scope")
        prior.append(terminal)
    process_dir=root/"outer"/args.phase
    C.need(not process_dir.exists() and not (root/("phase-"+args.phase+".json")).exists(),
           "never reuse an attempted phase")
    process_dir.mkdir(parents=True)
    row=dict(schema="heptatorch.training-unified.fresh-toolchain-phase.v1",status="FAIL",
        phase=args.phase,root=str(root),upstream=str(upstream),toolchain_contract=C.identity(raw),
        native_source_qualification=native["actual_source_qualification"],
        whole_prior_terminals=prior,receipt=None,complete_inputs={},native_image_qualified=False)
    primary=None
    try:
        supervisor_pin=config["repository_sources"]["tests/current_runtime_process.py"]
        S=inputs.module(C.relative(C.ROOT,supervisor_pin["path"]),supervisor_pin,
                        "optimizer3924_original_toolchain_supervisor")
        python=[sys.executable,"-I","-S","-B"]
        if args.phase=="bootstrap":
            argv=python+[str(C.ROOT/"tools/current_runtime/rankn_toolchain/bootstrap.py"),
                "--upstream",str(upstream),"--output",str(root/"bootstrap"),"--phase-timeout","600"]
        elif args.phase=="session":
            inspect_bootstrap(root,config,inputs)
            argv=python+[str(C.ROOT/"tools/current_runtime/linker_image16_v1/build.py"),
                "--upstream",str(upstream),"--stack-build",str(root/"bootstrap/hepta-stack-budget"),
                "--output",str(root/"session"),"--lock",str(C.ROOT/"tools/current_runtime/linker_image16_v1/native-lock.json")]
        else:
            inspect_bootstrap(root,config,inputs);inspect_session(root,config,inputs)
            fixed=runtime_inputs(root,upstream,config,inputs)
            builder=HERE/"basis/runtime_linker_image16_v1/build.py"
            argv=python+[str(builder),"--inputs",str(fixed),"--output",str(root/"runtime"),
                          "--lock",str(builder.with_name("native-lock.json"))]
        row["argv"]=argv
        C.write(process_dir/"invocation.json",dict(argv=argv,cwd=str(C.ROOT),timeout_seconds=1800,
            no_prior_runtime_image_reused=True))
        receipt=S.execute(argv,process_dir,1800,cwd=C.ROOT)
        row["receipt"]=receipt
        successful(receipt,process_dir,inputs)
        produced={"bootstrap":inspect_bootstrap,"session":inspect_session,"runtime":inspect_runtime}[
            args.phase](root,config,inputs)
        row.update(status="PASS_FRESH_TOOLCHAIN_PHASE",complete_producer_report=produced,
            complete_inputs_after=inputs.recheck())
        if args.phase=="runtime":
            tools=dict(compiler=str(root/"bootstrap/hepta-stack-budget/native/stack-module-compiler"),
                session_linker=str(root/"session/generator-session-linker-image16"),
                runtime_linker=str(root/"runtime/stack-linker-runtime-image16"),
                runtime_tool_report=str(root/"runtime/build.json"))
            C.write(root/"tools.json",dict(schema="heptatorch.training-unified.fresh-tools.v1",
                status="PASS_FRESH_COMPILER_AND_BOTH_IMAGE16_TOOLS_ONLY",tools=tools,
                native_tools=config["native_tools"],candidate_source=native["candidate_source"],
                original_bootstrap_phases=12,session_tool_processes=4,runtime_tool_processes=6,
                actual_Optimizer_qualified=False,actual_Module_qualified=False,
                application_image=None,old_image_qualification_transferred=False))
    except BaseException as error:
        primary=error;row["error"]=traceback.format_exc()
        raise
    finally:
        row["complete_inputs"]=inputs.rows
        try:
            C.write(root/("phase-"+args.phase+".json"),row)
        except BaseException as error:
            if primary is not None:
                primary.add_note("toolchain terminal persistence also failed: "+repr(error))
            else:
                raise
    print(json.dumps(dict(status=row["status"],phase=args.phase),sort_keys=True))


if __name__=="__main__":
    main()
