#!/usr/bin/env python3
"""Actual CPython source/loader checks; no backend, process, Torch or HIA execution."""
import argparse
import copy
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C

def check(diagnostic_sha,output):
    C.environment(torch=False)
    out=Path(output).absolute()
    C.need(out.resolve()==out and not out.exists(),"fresh complete SOURCE report directory")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.f64-sub.actual-source-check.v1",status="FAIL",
        actual_native_executed=False,actual_Torch_executed=False,
        complete_loader_contexts=[],complete_controls=[],complete_compilation=[],
        source_only_not_reference_environment_admission=True)
    env=None;primary=None
    try:
        env=C.sources(diagnostic_sha);d=env["diagnostic"];inputs=env["inputs"]
        report["diagnostic"]=env["diagnostic_identity"]
        for path,pin in d["production_files"].items():
            raw=inputs.read(C.relative(C.ROOT,path),pin)
            if path.endswith(".py"):
                compile(raw,str(C.relative(C.ROOT,path)),"exec",dont_inherit=True,optimize=0)
                report["complete_compilation"].append(dict(path=path,identity=C.identity(raw)))
        C.need(len(report["complete_compilation"])==6,"all six actual diagnostic Python sources compile")
        pin=d["module_roles"]["worker"]
        worker=C.module(env,C.ROOT/pin["path"],"sub12_actual_worker_source")
        contexts=[]
        for backend in ("native","reference"):
            loaded,M,plan=worker.source_inputs(diagnostic_sha,backend)
            C.need(loaded["diagnostic_identity"]==env["diagnostic_identity"]
                and loaded["diagnostic"]==d and len(M["sub"].specifications(plan))==12,
                "actual worker's complete pure source branch "+backend)
            report["complete_loader_contexts"].append(dict(backend=backend,
                diagnostic=loaded["diagnostic_identity"],population=12,
                complete_inputs=loaded["inputs"].recheck(),
                actual_reference_environment_or_backend_executed=False))
            contexts.append((loaded,M,plan))
        def refused(label,function):
            try:
                function()
            except (ValueError,AssertionError) as error:
                report["complete_controls"].append(dict(name=label,passed=True,
                    classification="NON_NATIVE_REAL_PREDICATE",complete_exception=C.error(error)))
            else:
                raise ValueError("required real SOURCE refusal did not occur: "+label)
        for key,value in (("pending_image",True),("comparisons",23),("processes",3)):
            bad=copy.deepcopy(d);bad[key]=value
            refused("reject-"+key,lambda b=bad:C.declaration(b))
        bad=copy.deepcopy(d);bad["timeouts"]["native"]=601
        refused("reject-increased-native-timeout",lambda:C.declaration(bad))
        bad=copy.deepcopy(d);bad["native_template"]["path"]=bad["native_contract"]["path"]
        refused("reject-active-native-as-immutable-template",lambda:C.declaration(bad))
        badplan=copy.deepcopy(contexts[0][2]);badplan["cases"][9]["right_words"]=["0000000000000000"]*3
        refused("reject-alias-with-second-constructor",
                lambda:contexts[0][1]["sub"].specifications(badplan))
        C.need(len(report["complete_controls"])==6,"all six exact negative controls")
        report.update(status="PASS_F64_SUB12_CPYTHON_SOURCE_ONLY",population=12,controls=6,
                      complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary=error;report["failure"]=C.error(error)
        raise
    finally:
        report["complete_inputs"]={} if env is None else env["inputs"].rows
        try:
            C.write(out/"report.json",report)
        except BaseException as error:
            if primary is not None:
                primary.add_note("whole SOURCE failure report persistence also failed: "+repr(error))
            else:
                raise
    return report

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--diagnostic-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    print(check(a.diagnostic_sha256,a.output)["status"],flush=True)

if __name__=="__main__":
    main()
