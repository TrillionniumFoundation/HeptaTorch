#!/usr/bin/env python3
"""Fetch four real fixed Git checkouts and execute the complete original59 desktop successor."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time
import traceback
import types
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import source as V
assert sys.path.pop(0)==str(HERE)
CHECKOUT=[
  {
    "label": "project",
    "repo": "TrillionniumFoundation/HeptaTorch",
    "ref": "03c0158c1743c698549fdac0672a92b097f84859",
    "patterns": "/*\n!/*/\n/tests/generator_workspace32_abi59_ci_v1/\n/tools/current_runtime/generator_abi_workspace32_v2/\n/.github/workflows/hia-workspace32-original59.yml\n"
  },
  {
    "label": "support",
    "repo": "TrillionniumFoundation/HeptaTorch",
    "ref": "85e80dee5a72ec6d7dfd897b77e09555f8ca73d1",
    "patterns": "/*\n!/*/\n/tools/\n!*.tar\n!*.tar.gz\n!*.tar.xz\n!*.tgz\n!*.zip\n!*.whl\n!*.bin\n!*.o\n!*.so\n/tests/current_runtime_process.py\n/tests/current_runtime_fixtures.py\n/tests/current_runtime_generator_fixtures.py\n/tests/current_runtime_generator131.py\n/validation/native-modules.json\n/validation/native-owned-modules.json\n/validation/native-owned-sessions.json\n/validation/native-stack-budget.json\n/validation/owned-module-package.sha256\n/validation/owned-session-package.sha256\n/validation/stack-budget-package.sha256\n/validation/current-generator131-source/\n/validation/current-generator131-source/complete.tar.xz\n"
  },
  {
    "label": "hepta",
    "repo": "TrillionniumFoundation/Hepta",
    "ref": "f33d8da316de8fdf27b504371f1a5310997ff548",
    "patterns": "/*\n!/*/\n/hepta/\n/tools/\n/docs/\n/examples/hia_bootstrap/\n"
  },
  {
    "label": "capsule",
    "repo": "TrillionniumFoundation/HeptaTorch",
    "ref": "3e347145592f62692f8beb24a6d097445218a43f",
    "patterns": "/*\n!/*/\n/artifacts/current_runtime/unified_sqrt_l9_2662_v1/\n"
  }
]
SUPERVISOR="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"

def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2)+"\n")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--source-manifest-sha256",required=True)
    args=parser.parse_args()
    V.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "real assertion-enabled -I -S -B desktop runner")
    root=args.output.absolute();root.mkdir(parents=True,exist_ok=False)
    producer,source_inverse=V.verify(args.source_manifest_sha256)
    raw=(HERE/"basis-process.py").read_bytes();V.need(V.sha(raw)==SUPERVISOR,"whole original process supervisor")
    process=types.ModuleType("original_exact_process");process.__file__=str(HERE/"basis-process.py")
    exec(compile(raw,process.__file__,"exec",dont_inherit=True,optimize=0),process.__dict__)
    actual_python=Path(sys.executable).resolve(strict=True)
    actual_git=Path(shutil.which("git")).resolve(strict=True)
    python_pin,_=V.identity(actual_python);git_pin,_=V.identity(actual_git)
    actual_id="desktop-pid-%d-time-%d"%(os.getpid(),time.time_ns())
    report=dict(schema="heptatorch.workspace32.desktop59.fixed-checkout-suite.v1",status="FAIL",
      actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv),execution_id=actual_id),
      actual_python=dict(path=str(actual_python),**python_pin),actual_git=dict(path=str(actual_git),**git_pin),
      source_inverse=source_inverse,producer_inputs=producer,stages=[],checkouts={},
      GitHub_CI_execution=False,original131_qualified=False,original35_qualified=False,
      full_pytorch_rewrite_complete=False,error=None)
    code=1
    os.umask(0o022)

    def execute(label,argv,timeout,*,clean_stderr=False):
        directory=root/"processes"/label;directory.mkdir(parents=True,exist_ok=False)
        argv=list(map(str,argv));request=dict(argv=argv,cwd=str(root),timeout_seconds=timeout,
                                             original_process_supervisor_sha256=SUPERVISOR)
        save(directory/"request.json",request)
        receipt=process.execute(argv,directory,timeout,cwd=root,mirror_stderr=False)
        V.need(receipt["argv"]==argv and json.loads((directory/"runner.json").read_bytes())==receipt,
               "whole actual process request and receipt")
        for name in ("stdout","stderr"):
            raw=(directory/("runner."+name)).read_bytes()
            V.need(len(raw)==receipt[name+"_bytes"] and V.sha(raw)==receipt[name+"_sha256"]
                   and receipt[name+"_EOF"],"complete actual process streams")
        stage=dict(label=label,directory=str(directory),request=request,receipt=receipt)
        report["stages"].append(stage)
        V.need(receipt["started"] and receipt["exit_code"]==0 and not receipt["forced_cleanup"]
            and not receipt.get("execution_error") and not receipt.get("timed_out")
            and not receipt["cleanup_errors"] and not receipt["terminated_process_groups"]
            and not receipt["running_descendants_after_cleanup"]
            and (not clean_stderr or receipt["stderr_bytes"]==0),"clean actual completion: "+label)
        return directory

    try:
        for config in CHECKOUT:
            label=config["label"];directory=root/"checkouts"/label
            directory.parent.mkdir(parents=True,exist_ok=True)
            execute(label+"-git-init",[actual_git,"init","--quiet","--initial-branch=temporary",directory],60)
            execute(label+"-git-remote",[actual_git,"-C",directory,"remote","add","origin",
                  "https://github.com/"+config["repo"]+".git"],60)
            execute(label+"-git-fetch",[actual_git,"-C",directory,"-c","protocol.version=2","fetch",
                  "--depth=1","--filter=blob:none","--no-tags","origin",config["ref"]],1800)
            execute(label+"-sparse-enabled",[actual_git,"-C",directory,"config","core.sparseCheckout","true"],60)
            execute(label+"-sparse-noncone",[actual_git,"-C",directory,"config","core.sparseCheckoutCone","false"],60)
            sparse=directory/".git/info/sparse-checkout";sparse.parent.mkdir(parents=True,exist_ok=True)
            with sparse.open("x") as stream:stream.write(config["patterns"])
            execute(label+"-git-checkout",[actual_git,"-C",directory,"checkout","--detach","--quiet","FETCH_HEAD"],1800)
            terminal=execute(label+"-actual-head",[actual_git,"-C",directory,"rev-parse","HEAD"],60,clean_stderr=True)
            body=(terminal/"runner.stdout").read_bytes()
            V.need(body==config["ref"].encode()+b"\n","real fixed Git HEAD: "+label)
            report["checkouts"][label]=dict(path=str(directory),repository=config["repo"],
                ref=config["ref"],actual_HEAD_stdout_sha256=V.sha(body),
                actual_sparse_patterns_sha256=V.sha(sparse.read_bytes()))
        old_ci=root/"checkouts/project/tests/generator_workspace32_abi59_ci_v1/ci.py"
        V.need(old_ci.read_bytes()==(HERE/"basis-ci.py").read_bytes(),"actual fixed project original CI equals complete basis")
        command=[actual_python,"-I","-S","-B",HERE/"derived-desktop-ci.py",
          "--repository",root/"checkouts/project","--support",root/"checkouts/support",
          "--upstream",root/"checkouts/hepta","--capsule-repository",root/"checkouts/capsule",
          "--output",root/"actual-original59","--execution-id",actual_id,
          "--execution-attempt","1","--head-sha",CHECKOUT[0]["ref"]]
        execute("original-bootstrap-double-cold-pair59-and-pure",command,14400,clean_stderr=True)
        path=root/"actual-original59/ci-report.json";raw=path.read_bytes();actual=json.loads(raw)
        V.need(actual["schema"]=="heptatorch.workspace32.original59.independent-desktop.v1"
             and actual["status"]=="PASS_FRESH_ORIGINAL_BOOTSTRAP_TWO_WORKSPACE32_COLDS_STRICT_PAIR_AND_ORIGINAL59"
             and actual["desktop_execution_id"]==actual_id and actual["fixed_project_head_sha"]==CHECKOUT[0]["ref"]
             and actual["GitHub_CI_execution"] is False and actual["original59_cases"]==59
             and actual["independent_zero_process_original59_replay"] is True
             and actual["original131_qualified"] is False and actual["original35_qualified"] is False,
             "actual complete original59 desktop qualification")
        for key,value in [("original_bootstrap_phases",12),("original_capacity_controls",16),
          ("ABI_tool_native_processes",20),("complete_ABI_inputs",425),("complete_ABI_artifacts",108),
          ("identical_nonreport_artifact_pairs",53),("actual_tool_and_probe_processes",71),
          ("original_empty_exit2_refusals",10),("persistent_services",2),("persistent_frames",5),
          ("complete_Owner_endpoints",10)]:
            V.need(actual[key]==value,"original complete denominator: "+key)
        for config in CHECKOUT:
            terminal=execute(config["label"]+"-final-HEAD",
                [actual_git,"-C",root/"checkouts"/config["label"],"rev-parse","HEAD"],60,clean_stderr=True)
            V.need((terminal/"runner.stdout").read_bytes()==config["ref"].encode()+b"\n",
                   "all actual checkout heads unchanged")
        V.need(V.verify(args.source_manifest_sha256)==(producer,source_inverse),
               "all complete desktop producer inputs and original inverse unchanged")
        report.update(status="PASS_ACTUAL_DESKTOP_ORIGINAL_BOOTSTRAP_DOUBLE_COLD_STRICT_PAIR59_AND_PURE",
          original59_cases=59,original_pipeline_report=dict(path=str(path),bytes=len(raw),sha256=V.sha(raw)),
          actual_pipeline=actual,native_executed=True,Torch_executed=False)
        code=0
    except BaseException:report["error"]=traceback.format_exc()
    finally:save(root/"report.json",report)
    print(json.dumps({k:report.get(k) for k in ("status","original59_cases","GitHub_CI_execution","original131_qualified")},sort_keys=True))
    if report["error"]:print(report["error"],file=sys.stderr)
    return code
if __name__=="__main__":raise SystemExit(main())
