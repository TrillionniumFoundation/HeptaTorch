#!/usr/bin/env python3
"""One real public cumsum worker or one independent fixed-Torch worker; complete failure capture."""
import argparse
from pathlib import Path
import sys
import traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C

def host_controls(api,runtime,other,report):
    rows=[];report["host_controls"]=rows;report["host_control_cleanup_errors"]=[]
    report["host_control_frames"]=dict(main_first=runtime._eventlog.snapshot()["started"],
        foreign_first=other._eventlog.snapshot()["started"])
    x=y=foreign=closed=None;primary=None
    def reject(name,expected,fn):
        before=runtime._eventlog.snapshot()["started"]
        row=dict(name=name,status="ENTERED_OUTCOME_PENDING",first_frame=before)
        rows.append(row)
        try:fn()
        except BaseException as e:
            row.update(exception=C.error(e),last_frame=runtime._eventlog.snapshot()["started"])
            C.need(type(e) is expected,"exact public host refusal type "+name)
            C.need(row["last_frame"]==before,"host rejection performs no native request")
            row.update(status="OBSERVED_EXACT_HOST_REFUSAL",native_requests=0)
            return
        row.update(status="FAIL_MISSING_REFUSAL",last_frame=runtime._eventlog.snapshot()["started"])
        raise ValueError("missing public host rejection "+name)
    try:
        x=runtime.tensor([1.0],shape=[1],dtype=runtime.dtypes.float32,requires_grad=True)
        reject("bool-axis",TypeError,lambda:x.cumsum(True))
        reject("string-axis",TypeError,lambda:x.cumsum("0"))
        reject("axis-overflow-positive",OverflowError,lambda:x.cumsum(1<<63))
        reject("axis-overflow-negative",OverflowError,lambda:x.cumsum(-(1<<63)-1))
        closed=runtime.tensor([0.0],shape=[1],dtype=runtime.dtypes.float32)
        closed.close()
        reject("closed-source",RuntimeError,lambda:closed.cumsum(0))
        y=x.cumsum(0)
        foreign=other.tensor([1.0],shape=[1],dtype=other.dtypes.float32)
        reject("foreign-Owner-seed",ValueError,lambda:y.backward(foreign))
        return rows
    except BaseException as e:
        primary=e;report["host_control_failure"]=C.error(e);raise
    finally:
        for label,obj in (("foreign",foreign),("result",y),("closed",closed),("source",x)):
            if obj is not None:
                try:obj.close()
                except BaseException as e:
                    report["host_control_cleanup_errors"].append(dict(object=label,error=C.error(e)))
        report["host_control_frames"].update(main_last=runtime._eventlog.snapshot()["started"],
            foreign_last=other._eventlog.snapshot()["started"])
        if report["host_control_cleanup_errors"] and primary is None:
            raise RuntimeError("complete host-control cleanup failure retained")

def run():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--repository",type=Path,required=True)
    p.add_argument("--attempt-root",type=Path,required=True)
    p.add_argument("--contract-sha256",required=True)
    p.add_argument("--side",choices=("reference","a","b"),required=True)
    a=p.parse_args();reference=a.side=="reference";env=C.load(a.repository,a.contract_sha256,torch=reference)
    import actions,population,gates,private_reference,reference_preparation
    records=a.attempt_root.absolute();out=records/a.side
    C.need(not out.exists(),"fresh independent worker output");out.mkdir()
    report=dict(schema="heptatorch.cumsum-ad-f32.public-worker.v1",status="FAIL",side=a.side,
        source=C.SOURCE,contract=env["contract"],cases=[],cleanup_errors=[],
        native_execution="NOT_ENTERED",Torch_execution="NOT_ENTERED",
        historical_AD_qualification_transferred=False)
    runtimes=[];private=None;backend=None;primary=None
    try:
        invocation,invocation_pin,prerequisites=gates.prerequisites(env,records)
        paths=invocation["paths"];specs=population.cases()
        report.update(invocation=invocation_pin,context=invocation["context"],
            census=population.validate(specs),prerequisites=gates.identities(prerequisites))
        preparation_raw=env["inputs"].bind(records/"complete-private-preparation.json")
        saved_preparation=C.decode(preparation_raw)
        if reference:
            original_raw=env["inputs"].bind(Path(paths["reference_preparation"]))
            original_preparation=C.decode(original_raw)
            C.need(saved_preparation["status"]=="PASS_COMPLETE_PREPARATION_REUSE_ONLY"
                   and saved_preparation["prior_report"]==C.identity(original_raw)
                   and C.canonical(saved_preparation["complete_original_report"])==C.canonical(original_preparation)
                   and saved_preparation["python"]==original_preparation["python"]
                   and saved_preparation["new_collector_flags"]==["-I","-B"]
                   and saved_preparation["new_installation_executed"] is False,
                   "consume the complete supervisor preparation; do not relabel private Python as its venv creator")
            prep=saved_preparation
        else:
            prep=reference_preparation.read(env,Path(paths["reference_preparation"]))
            C.need(C.canonical(prep)==C.canonical(saved_preparation),"whole original preparation rederived by native interpreter")
        report["complete_original_private_preparation"]=C.identity(preparation_raw)
        if reference:
            C.need(Path(sys.executable)==Path(prep["python"]),"the exact original independent private interpreter")
            report["Torch_execution"]="ENTERED_OUTCOME_PENDING"
            private=private_reference.begin(env,out,Path(__file__).resolve())
            backend=actions.Torch(private["torch"])
        else:
            C.need("torch" not in sys.modules,"native worker never imports Torch")
            api=C.import_public(env,prerequisites["complete_installation"])
            dtype_roots=prerequisites["complete_installation"]["dtype_runtime_directories"]
            C.need(len(dtype_roots)==2,"both original independently qualified dtype builds")
            report["native_execution"]="ENTERED_OUTCOME_PENDING"
            runtime=api.Runtime(Path(paths["build"]),repository=env["producer"],side=a.side,
                dtype_runtime=Path(dtype_roots[0 if a.side=="a" else 1]),journal=out/"runtime")
            runtimes.append(runtime);backend=actions.Native(runtime)
        for spec in specs:
            snapshots_before=0 if reference else len(backend.snapshots)
            first_frame=None if reference else runtime._eventlog.snapshot()["started"]
            try:
                observed=actions.observe(backend,spec)
                case=dict(schema="heptatorch.cumsum-ad-f32.public-case.v1",status="OBSERVED",
                    source=C.SOURCE,side=a.side,spec=spec,complete_observed=observed,
                    first_frame=first_frame,last_frame=None if reference else runtime._eventlog.snapshot()["started"],
                    complete_snapshots=[] if reference else backend.snapshots[snapshots_before:])
            except BaseException as e:
                case=dict(schema="heptatorch.cumsum-ad-f32.public-case.v1",status="FAIL",side=a.side,
                    source=C.SOURCE,spec=spec,complete_observed=getattr(backend,"last_case",None),
                    complete_snapshots=[] if reference else backend.snapshots[snapshots_before:],
                    first_frame=first_frame,last_frame=None if reference else runtime._eventlog.snapshot()["started"],
                    failure=C.error(e))
                pin=C.bounded_save(env,out/("case-%03d.json"%spec["index"]),case)
                report["cases"].append(dict(index=spec["index"],name=spec["name"],identity=pin,status="FAIL"))
                raise
            pin=C.bounded_save(env,out/("case-%03d.json"%spec["index"]),case)
            report["cases"].append(dict(index=spec["index"],name=spec["name"],identity=pin,status="OBSERVED"))
        if reference:
            report["Torch_execution"]="COMPLETE_ORIGINAL_REFERENCE_RETURNED"
        else:
            other=api.Runtime(Path(paths["build"]),repository=env["producer"],side=a.side,
                dtype_runtime=Path(dtype_roots[0 if a.side=="a" else 1]),journal=out/"foreign-Owner-control")
            runtimes.append(other)
            host_controls(api,runtime,other,report)
            C.need([r["name"] for r in report["host_controls"]]==env["config"]["host_control_names"],
                   "every declared actual public boundary exercised")
            report["native_execution"]="COMPLETE_PUBLIC_CASES_RETURNED"
        report["status"]="OBSERVED_COMPLETE_PUBLIC_CUMSUM_AD_WORKER"
    except BaseException as e:
        primary=e;report["failure"]=C.error(e)
    finally:
        if private is not None:
            try:private_reference.finish(private)
            except BaseException as e:report["cleanup_errors"].append(dict(stage="private-reference",error=C.error(e)))
        for runtime in reversed(runtimes):
            try:runtime.close()
            except BaseException as e:report["cleanup_errors"].append(dict(stage="Owner-close",error=C.error(e)))
            try:
                if runtime._dtypes is not None and not runtime._dtypes._native._closed:
                    runtime._dtypes._native.close()
            except BaseException as e:report["cleanup_errors"].append(dict(stage="original-dtype-close",error=C.error(e)))
        try:
            env["inputs"].finish();report["complete_inputs"]=dict(env["inputs"].rows)
        except BaseException as e:
            report["cleanup_errors"].append(dict(stage="whole-input-recheck",error=C.error(e)))
        if report["cleanup_errors"]:report["status"]="FAIL"
        if primary is not None:report["status"]="FAIL"
        C.bounded_save(env,out/"report.json",report)
    print(report["status"],flush=True)
    return 0 if report["status"]=="OBSERVED_COMPLETE_PUBLIC_CUMSUM_AD_WORKER" else 1

if __name__=="__main__":raise SystemExit(run())
