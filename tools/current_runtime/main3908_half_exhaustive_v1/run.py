#!/usr/bin/env python3
"""Run full original Half families and separate current F64 positives on admitted A/B images."""
import argparse
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import f64_io
import legacy_preparation
import reference_preparation

def inventory(env,directory):
    rows=[]
    for path in sorted(Path(directory).rglob("*")):
        C.need(not path.is_symlink(),"ordinary complete evidence entity")
        if path.is_dir():continue
        raw,fact=env["G"].read(path)
        rows.append(dict(path=path.relative_to(directory).as_posix(),identity=C.identity(raw),physical=fact["physical"]))
    return dict(files=rows,complete_files=len(rows),complete_bytes=sum(r["identity"]["bytes"] for r in rows),
                nested_archives_are_original_evidence=True)

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("producer-root","gate-root","base","upstream","prepared-runtime","reference-preparation","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--contract-sha256",required=True);a=p.parse_args()
    C.environment()
    producer,gate,base,upstream,prepared,private,out=[getattr(a,k).absolute() for k in
        ("producer_root","gate_root","base","upstream","prepared_runtime","reference_preparation","output")]
    C.need(not out.exists() and all(p.resolve(strict=True)==p for p in (producer,gate,base,upstream,prepared,private)),
           "fresh output and all real complete prerequisites")
    C.need(all(not out.is_relative_to(p) and not p.is_relative_to(out) for p in (producer,gate,base,upstream,prepared)),
           "independent complete output directory")
    out.mkdir(parents=True)
    attempt=dict(schema="heptatorch.main3908.complete-half-and-current51.attempt.v1",status="FAIL",
        source=C.SOURCE,paths=dict(producer=str(producer),gate=str(gate),base=str(base),upstream=str(upstream),
        prepared_runtime=str(prepared),reference_preparation=str(private)),
        contract_sha256=a.contract_sha256,halves=[],current_f64={},failures=[],
        native_executed=False,Torch_executed=False,historical_compilation_executed=False,
        current_image_rebuilt=False,original_AD597_qualified=False,old72_qualify_current=False,
        current_F64_qualifies_old_refusal=False,host_expected_values_computed=False)
    env=None;processes=[]
    try:
        env=C.load(producer,a.contract_sha256,active=True)
        P=C.module(env,producer/"tests/current_runtime_process.py","complete_half_original_process_supervisor")
        context=env["G"].context()
        C.save(out/"outer-context.json",dict(schema="heptatorch.half-current.outer-context.v1",context=context))
        attempt["context"]=context
        bound=C.binding(env,gate,base,upstream,context)
        C.save(out/"complete-current-build-before.json",bound)
        prior_reference=reference_preparation.read(env,private)
        C.save(out/"complete-private-preparation.json",prior_reference)
        python=prior_reference["python"]
        def invoke(name,argv,timeout):
            argv=list(map(str,argv));directory=out/"processes"/name;directory.mkdir(parents=True,exist_ok=False)
            intent=dict(argv=argv,cwd=str(producer),timeout_seconds=timeout,
                        environment={"PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"})
            C.save(directory/"intent.json",intent)
            row=P.execute(argv,directory,timeout,cwd=producer)
            processes.append(dict(name=name,intent=intent,receipt=row))
            C.check_process(env,directory,row,argv,timeout,producer)
            return dict(name=name,intent=intent,receipt=row)
        attempt["historical_compilation_executed"]=True
        legacy=legacy_preparation.prepare(env,prepared,out/"historical-predecessor",invoke)
        attempt["historical_predecessor"]=legacy
        C.save(out/"historical-preparation.json",legacy)
        for family in ("tanh","sigmoid","exp"):
            for side in ("a","b"):
                name="half-"+family+"-"+side
                argv=[python,"-I","-B",str(HERE/"half_run.py"),
                    "--producer-root",str(producer),"--gate-root",str(gate),"--base",str(base),"--upstream",str(upstream),
                    "--context",str(out/"outer-context.json"),"--parent-source",legacy["parent_source"],
                    "--predecessor-build",legacy["build"],"--output",str(out/name),
                    "--family",family,"--side",side,"--contract-sha256",a.contract_sha256]
                record=dict(name=name,family=family,side=side,argv=argv,timeout_seconds=env["config"]["half_child_timeout_seconds"],
                            output=name,status="FAIL")
                try:
                    attempt["native_executed"]=attempt["Torch_executed"]=True
                    record["process"]=invoke(name,argv,record["timeout_seconds"])
                    child=C.decode(env["inputs"].bind(out/name/"report.json"))
                    C.need(child["status"]=="OBSERVED_COMPLETE_ORIGINAL_HALF_FAMILY"
                           and child["family"]==family and child["side"]==side,"complete original family child")
                    record.update(status="OBSERVED",report=C.identity(env["inputs"].bind(out/name/"report.json")))
                except BaseException as error:
                    record["error"]=C.error(error);attempt["failures"].append(name)
                attempt["halves"].append(record)
                C.save(out/("saved-"+name+".json"),record)
        name="current-f64-reference"
        argv=[python,"-I","-B",str(HERE/"f64_reference.py"),"--producer-root",str(producer),
              "--output",str(out/name),"--contract-sha256",a.contract_sha256]
        record=dict(name=name,argv=argv,timeout_seconds=env["config"]["f64_reference_timeout_seconds"],output=name,status="FAIL")
        try:
            attempt["Torch_executed"]=True
            record["process"]=invoke(name,argv,record["timeout_seconds"])
            fixed=f64_io.reference(env,out/name,out/"processes"/name,record["process"]["receipt"],argv,record["timeout_seconds"])
            C.save(out/"complete-current-f64-reference-custody.json",fixed["custody"])
            record.update(status="OBSERVED",report=fixed["identity"])
            loaded=f64_io.modules(env)
            for side in ("a","b"):
                attempt["native_executed"]=True
                observed=f64_io.run_side(env,bound,side,out/("f64-"+side),fixed,loaded)
                attempt["current_f64"][side]=dict(report=C.identity((out/("f64-"+side)/"report.json").read_bytes()),
                    status=observed["status"])
                if observed["status"]!="PASS_CURRENT_F64_POSITIVE51_ONLY":attempt["failures"].append("f64-"+side)
        except BaseException as error:
            record["error"]=C.error(error);attempt["failures"].append(name)
        attempt["current_f64_reference"]=record;C.save(out/"saved-current-f64-reference.json",record)
        after=C.binding(env,gate,base,upstream,context)
        C.need(C.canonical(after)==C.canonical(bound),"complete original same-image/source/ABI/stack binding unchanged")
        C.save(out/"complete-current-build-after.json",after)
        legacy_after=legacy_preparation.admit(env,Path(legacy["parent_source"]),Path(legacy["build"]))
        C.need(C.canonical(legacy_after)==C.canonical(legacy["proof"]),"all complete historical build inputs unchanged")
        env["inputs"].finish()
        C.need(len(attempt["halves"])==6 and set(attempt["current_f64"])=={"a","b"}
               and not attempt["failures"],"every original full Half family and each current F64 image required")
        attempt["status"]="OBSERVED_ALL_ORIGINAL_HALF_AND_CURRENT51_ATTEMPTS"
    except BaseException as error:attempt["error"]=C.error(error)
    attempt["processes"]=processes
    if env is not None:attempt["complete_inputs"]=env["inputs"].rows
    C.save(out/"attempt.json",attempt)
    final=dict(schema="heptatorch.main3908.complete-half-and-current51.final.v1",status="FAIL",
        original_attempt=C.identity((out/"attempt.json").read_bytes()),original_AD597_qualified=False,
        full_PyTorch_complete=False,current_F64_qualifies_old72=False)
    if env is not None:
        try:
            # An independent process enforces the no-native/no-Torch pure-reader boundary.
            core=[str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B"]
            argv=core+[str(HERE/"read.py"),"--producer-root",str(producer),"--records",str(out),
                       "--output",str(out/"complete-readback"),"--contract-sha256",a.contract_sha256]
            final["readback_process"]=invoke("complete-pure-readback",argv,env["config"]["pure_readback_timeout_seconds"])
            readback=C.decode(env["inputs"].bind(out/"complete-readback/report.json"))
            C.need(readback["status"]=="PASS_COMPLETE_CURRENT_HALF_AND_F64_POSITIVE_READBACK",
                   "all independent saved numerical, Owner and process predicates")
            final.update(status="PASS_COMPLETE_CURRENT_HALF_AND_SEPARATE_F64_POSITIVE51",
                complete_readback=C.identity((out/"complete-readback/report.json").read_bytes()),
                original_Half_cases_both_images=5814,original_Half_encoding_censuses=36,
                original_historical_refusals_both_images=432,current_F64_cases_both_images=102)
        except BaseException as error:final["readback_error"]=C.error(error)
    C.save(out/"report.json",final)
    if env is not None:C.save(out/"evidence-inventory.json",inventory(env,out))
    print(json.dumps({k:final.get(k) for k in ("status","original_attempt","complete_readback","readback_error")}),flush=True)
    return int(final["status"]!="PASS_COMPLETE_CURRENT_HALF_AND_SEPARATE_F64_POSITIVE51")

if __name__=="__main__":raise SystemExit(main())
