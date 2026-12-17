#!/usr/bin/env python3
"""Complete10 direct layouts on the actually cold-built2763 image; all24 oracle observations remain intact."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def load(path,name):
    raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    if path.read_bytes()!=raw:raise ValueError("complete module changed during import")
    return value


def arguments():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode",choices=("native","replay"),required=True)
    for name in ("binary","build-report","parent-source","parent-build-report",
                 "ancestor-source","ancestor-build-report","donor-parent-source",
                 "base-build-report","common-build-report","reference",
                 "temporary-root","output","seed-parent-source","seed-parent-build-report","layout-build-report"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--evidence",type=Path)
    a=p.parse_args()
    if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        p.error("use Python -I -S -B")
    if (a.mode=="replay")!=(a.evidence is not None):p.error("only full replay requires native evidence")
    for name,value in vars(a).items():
        if isinstance(value,Path):setattr(a,name,value.absolute())
    return a


def main():
    a=arguments();started=time.monotonic()
    adapter=load(HERE/"adapter.py","boundary_exact_whole_f64_driver")
    driver,driver_inverse=adapter.load();b=driver.binding
    model,model_inverse=load(HERE/"model.py","boundary_complete_direct_layout_model").derive(b)
    reference=load(HERE/"reference_read.py","boundary_complete24_reference_reader")
    engine=load(HERE/"engine.py","boundary_complete_direct_layout_engine")
    source_inverse=load(HERE/"check.py","boundary_whole_source_inverse").source_check()
    lock=json.loads((HERE/"inputs-lock.json").read_bytes())
    paths=set(b.source_paths())|{HERE/name for name in ("run.py","model.py","reference_read.py","engine.py","inputs-lock.json","check.py","source-derivation.json","binding.py","admission.py","adapter.py","observe_build.py")}
    for relative,pin in lock["fixed_sources"].items():
        path=ROOT/relative;actual=b.identity(path)
        b.need({k:actual[k] for k in ("bytes","sha256")}==pin,"complete fixed boundary producer: "+relative)
        paths.add(path)
    b.need(a.temporary_root.is_dir() and not a.temporary_root.is_symlink(),"explicit ordinary temporary root")
    b.need(not a.output.exists() and a.output.parent.is_dir()
           and os.stat(a.output.parent).st_dev==os.stat(a.temporary_root).st_dev,
           "fresh output on the explicit temporary filesystem")
    os.environ["TMPDIR"]=str(a.temporary_root);a.output.mkdir()
    inputs=b.Inputs();results=[];finished=[];pure=a.mode=="replay"
    try:
        source_files={}
        for path in sorted(paths):
            raw=inputs.bind(path);relative=path.relative_to(ROOT);target=a.output/"producer"/relative
            target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
            os.chmod(target,inputs.records[str(path.absolute())]["mode"])
            source_files[str(relative)]=b.bytes_identity(raw)
        b.save(a.output/"invocation.json",dict(argv=sys.argv,mode=a.mode,temporary_root=str(a.temporary_root)))
        before=b.bind(a);b.save(a.output/"complete-build-before.json",before)
        rows,observed,refproof=reference.read_reference(a.reference,b)
        reference_files=b.census(a.reference,inputs)
        b.save(a.output/"complete-reference-before.json",refproof)
        selected=[(index,sample,actual) for index,(sample,actual) in enumerate(zip(rows,observed))
                  if sample["target"]=="direct"]
        b.need(len(selected)==10 and len(rows)==24,"all24 original observations, all10 explicitly scoped direct routes")
        native=driver.transport.original(inputs);wire=native.load_wire(ROOT,inputs.bind)
        Live,Replay=driver.transport.classes(native)
        expected=None;original_files=None
        if pure:
            original_files=b.census(a.evidence,inputs);expected=json.loads(inputs.bind(a.evidence/"report.json"))
            b.need(expected["source_sha256"]==b.SOURCE and expected["native_sha256"]==b.NATIVE
                   and expected["source_files"]==source_files
                   and expected["schema"]=="heptatorch.common2763.f64-direct-layout-boundaries.native.v1",
                   "exact original complete native image and boundary producer population")
            for relative,record in source_files.items():
                b.need(b.bytes_identity(inputs.bind(a.evidence/"producer"/relative))==record,
                       "every exact captured boundary producer")
        for index,(reference_index,sample,actual) in enumerate(selected):
            directory=(a.evidence if pure else a.output)/("case-%02d"%index)
            session=(Replay if pure else Live)(a.binary,wire,directory,inputs.bind)
            observer=native.Observer(session,wire,{})
            result=None;error=None
            try:
                result=engine.execute(observer,native,sample,actual,model,driver.engine,reference)
            except Exception as exc:
                error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
            finally:
                stream=session.finish();finished.append(stream)
            row=dict(reference_index=reference_index,id=sample["id"],result=result,error=error,transport=stream)
            if pure:
                prior=expected["results"][index]
                b.need({k:row[k] for k in ("reference_index","id","result","transport")}
                       =={k:prior[k] for k in ("reference_index","id","result","transport")},
                       "every original direct-layout predicate and complete transport replayed")
                b.need((error is None)==(prior["error"] is None)
                       and (error is None or {k:error[k] for k in ("type","message")}
                            =={k:prior["error"][k] for k in ("type","message")}),
                       "original actual failures preserved, never hidden or converted")
            results.append(row);b.save(a.output/("result-%02d.json"%index),row)
        rows2,obs2,ref2=reference.read_reference(a.reference,b)
        b.need((rows2,obs2,ref2)==(rows,observed,refproof)
               and b.census(a.reference,inputs)==reference_files,"entire24 reference full read before and after")
        after=b.bind(a);b.save(a.output/"complete-build-after.json",after)
        b.need(before==after,"entire seven-build/source admission unchanged")
        for relative,record in source_files.items():
            b.need(b.bytes_identity((ROOT/relative).read_bytes())==record
                   and (a.output/"producer"/relative).read_bytes()==(ROOT/relative).read_bytes(),
                   "every complete boundary producer remains unchanged")
        inputs.recheck()
        if pure:b.need(b.census(a.evidence,inputs)==original_files,"all original native raw evidence unchanged")
        b.save(a.output/"inputs.json",inputs.records)
        failures=sum(row["error"] is not None for row in results)
        status=("PASS_ALL10_DIRECT_LAYOUTS_AND_EVERY_RAW_OWNER_REPLAYED" if pure else
                "PASS_ALL10_ACTUAL_DIRECT_LAYOUTS_AND_COMPLETE_OWNER") if not failures else "FAIL_ACTUAL_DIRECT_LAYOUT_BOUNDARIES_RETAINED"
        report=dict(schema="heptatorch.common2763.f64-direct-layout-boundaries."+a.mode+".v1",
            status=status,source_sha256=b.SOURCE,native_sha256=b.NATIVE,cases=len(results),failures=failures,
            actual_reference_cases=24,actual_reference_events=96,explicitly_selected_direct_cases=10,
            source_files=source_files,reference_files=reference_files,reference=refproof,
            original_native_files=original_files,whole_original_four_case_driver_inverse=driver_inverse,
            whole_original_owner_model_inverse=model_inverse,whole_boundary_source_inverse=source_inverse,results=results,
            sessions=len(finished),frames=sum(x["frames"] for x in finished),
            owner_reads=sum(x["owner_reads"] for x in finished),
            actual_backward_calls=sum(row["result"]["actual_backward_calls"] for row in results if row["result"]),
            complete_seven_build_source_reference_before_after_equal=True,
            native_executed=not pure,Torch_executed=False,
            original_strict_reference_profile_PASS_claimed=False,
            explicit_current_reference_profile="actual24-complete-retention-and-warning-records.v3",
            current_reference_empty_stderr_predicate_preserved=True,
            all24_native_cases_or_nonleaf_clone_qualification_claimed=False,
            numerical_qualification_granted=not failures,full_pytorch_rewrite_complete=False,
            elapsed_seconds=time.monotonic()-started)
        b.save(a.output/"report.json",report)
        print(json.dumps({k:report[k] for k in ("status","cases","failures","sessions","frames","owner_reads")}))
        return 1 if failures else 0
    except BaseException:
        b.save(a.output/"failure.json",dict(status="FAIL",completed_cases=len(results),results=results,
            completed_transports=finished,traceback=traceback.format_exc(),inputs=inputs.records))
        raise


if __name__=="__main__":raise SystemExit(main())
