#!/usr/bin/env python3
"""Call the unchanged six-process Caller13 private installer, without its numeric runners."""
import argparse
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import gates

ORIGINAL="tests/main3908_exp_callers13_v1"

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository","output","private-environment"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--contract-sha256",required=True);a=p.parse_args()
    C.environment();out=a.output.absolute();private=a.private_environment.absolute()
    C.need(not out.exists() and out.resolve()==out,"fresh reference preparation output")
    out.mkdir(parents=True);env=original_env=None
    result=dict(schema="heptatorch.cumsum-ad-f32.original-private-preparation-invocation.v1",
        status="FAIL",processes=[],native_executed=False,reference_values_computed=False,
        original_installer_changed=False,original_native_numeric_qualification_transferred=False)
    try:
        env=C.load(a.repository,a.contract_sha256);repo=env["producer"];inputs=env["inputs"]
        old=C.module(env,repo/ORIGINAL/"common.py","cumsum_original_private_common")
        original_config=env["config"]["original_inputs"][ORIGINAL+"/contract.json"]
        original_env=old.load(repo,original_config["sha256"],active=True)
        installer=C.module(env,repo/ORIGINAL/"reference_install.py","cumsum_original_private_installer")
        runner=C.module(env,repo/ORIGINAL/"run.py","cumsum_original_private_process_reader")
        P=C.module(env,repo/"tests/current_runtime_process.py","cumsum_original_private_process_supervisor")
        result.update(source=C.SOURCE,contract=env["contract"],context=env["G"].context(),
            original_contract=original_config,private_environment=str(private),
            original_installer=env["config"]["original_inputs"][ORIGINAL+"/reference_install.py"])
        def invoke(name,argv,cwd,where,timeout):
            timeout=1800 if timeout is None else timeout
            directory=where/"processes"/name;directory.mkdir(parents=True,exist_ok=False)
            request=dict(argv=list(map(str,argv)),cwd=str(cwd),timeout_seconds=timeout,
                         environment=gates.CHILD_ENVIRONMENT)
            old.save(original_env["G"],directory/"intent.json",request)
            row=dict(name=name,complete_original_request=request,
                     status="ENTERED_OUTCOME_PENDING",complete_original_return=None)
            result["processes"].append(row)
            try:
                original=P.execute(argv,directory,timeout,cwd=cwd)
                row["complete_original_return"]=original
                row["status"]="RETURNED_ORIGINAL_PROCESS_RECEIPT"
                runner.check_process(old,original_env["G"],directory,original,argv,timeout)
            except BaseException as error:
                row["failure"]=C.error(error)
                if (directory/"runner.json").is_file():
                    row["complete_saved_runner"]=C.decode(inputs.bind(directory/"runner.json"))
                C.bounded_save(env,directory/"complete-failure.json",row)
                raise
            return dict(original,stdout=dict(bytes=original["stdout_bytes"],sha256=original["stdout_sha256"]),
                        stderr=dict(bytes=original["stderr_bytes"],sha256=original["stderr_sha256"]))
        prepared=installer.install(old,repo,out/"preparation",original_env["config"],
                                   original_env["inputs"],invoke,private)
        old.save(original_env["G"],out/"reference-preparation.json",prepared)
        C.need([row["name"] for row in result["processes"]]==[
            "private-venv","fixed-Torch-wheel","original-import-preflight","fixed-reference-support",
            "independent-original-wheel","complete-private-installed-custody"],
            "exact original six private preparation children and order")
        import reference_preparation
        verified=reference_preparation.read(env,out/"reference-preparation.json")
        result.update(complete_original_preparation=prepared,complete_original_readback=verified,
            original_report=C.identity(inputs.bind(out/"reference-preparation.json")),
            complete_original_inputs=original_env["inputs"].finish(),complete_current_inputs=inputs.finish(),
            status="PASS_ORIGINAL_PRIVATE_REFERENCE_PREPARATION_ONLY")
    except BaseException as error:
        result["failure"]=C.error(error)
        if original_env is not None:result["complete_original_inputs"]=dict(original_env["inputs"].rows)
        if env is not None:result["complete_current_inputs"]=dict(env["inputs"].rows)
    if env is None:C.save(out/"current-preparation-invocation.json",result)
    else:C.bounded_save(env,out/"current-preparation-invocation.json",result)
    print(result["status"],flush=True)
    return int(result["status"]!="PASS_ORIGINAL_PRIVATE_REFERENCE_PREPARATION_ONLY")

if __name__=="__main__":raise SystemExit(main())
