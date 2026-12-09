#!/usr/bin/env python3
"""Fresh native diagnostic of saved failed-run observations; no live Torch qualification."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
MAIN_SHA="9575403eca19d13f0459731ffb9200da9ec8ec6c5291b9a33f80746f648ac26a"
FAILURE_SHA="7e6e6c1c90fdf13a5dd8457370c4f6a68b6a6266052a5d43200411cf2f5870b8"
CASE1473_SHA="0a8ae2f7d355fbe4ff1b48ec491f6b7afaa5015024b6089729c477597ddcdb78"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("build","second-build","output","oracle-lock","saved-output"):
        parser.add_argument("--"+name,type=lambda value:Path(value).resolve(),required=True)
    for name in ("expected-first-build-sha256","expected-second-build-sha256",
                 "expected-qualifier-sha256","expected-diagnostic-sha256"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    import hashlib
    assert hashlib.sha256(Path(__file__).read_bytes()).hexdigest()==args.expected_diagnostic_sha256
    raw=(HERE/"qualify_main.py").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==MAIN_SHA==args.expected_qualifier_sha256
    spec=importlib.util.spec_from_file_location("softplus_cpu_frozen_native_diagnostic",HERE/"qualify_main.py")
    gate=importlib.util.module_from_spec(spec);sys.modules[spec.name]=gate
    exec(compile(raw,str(HERE/"qualify_main.py"),"exec",dont_inherit=True,optimize=0),gate.__dict__)
    state=None;native=None;completed=[];processes=[]
    try:
        state=gate.admit(args)
        p,q,strict,ctx=state["project"],state["q"],state["strict"],state["ctx"]
        p.need("torch" not in sys.modules,"no live reference interpreter import")
        expected_dir=args.output/"saved-observations";expected_dir.mkdir()
        input_records={}
        def saved(path,digest=None):
            content=p.read(path,digest)
            hashed=p.sha(content)
            target=expected_dir/(hashed+".bin")
            if target.exists():p.need(target.read_bytes()==content,"one exact saved snapshot")
            else:
                with target.open("xb") as f:f.write(content)
                target.chmod(0o400)
            input_records[str(path)]=dict(bytes=len(content),sha256=hashed,snapshot=str(target.relative_to(args.output)))
            return content
        failure=json.loads(saved(args.saved_output/"failure.json",FAILURE_SHA))
        p.need(failure["status"]=="FAIL" and failure["completed_cases"]==1473
               and failure["partial_run_qualified"] is False,"retained actual failing predecessor run")
        old_cases=json.loads(saved(args.saved_output/"cases-input.json"))
        p.need(old_cases==state["cases"],"every saved original case remains unchanged")
        indices=list(range(1440,1474))
        expected={}
        for index in indices:
            expected[index]=json.loads(saved(args.saved_output/"expected"/("case-%04d.json"%index),
                CASE1473_SHA if index==1473 else None))
        strict.dump(args.output/"saved-input-manifest.json",input_records)
        owners=q.Owners(args.output)
        Capture=q.capture_session_class(ctx["wire"])
        counters=dict(words=0,finite=0,NaN_classification=0,infinity=0,zero_sign=0,
            max_absolute_error=0.0,max_relative_error=0.0)
        with (args.output/"actual-cases.jsonl").open("x") as actual_file:
            for position,index in enumerate(indices):
                if position%16==0:
                    native=Capture(args.build/"heptatorch",args.output/("native-%03d"%(position//16)),owners)
                    ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
                actual=gate.execute(state,native,state["cases"][index],expected[index],counters)
                actual_file.write(json.dumps(actual,sort_keys=True,allow_nan=False)+"\n");actual_file.flush()
                completed.append(index)
                if (position+1)%16==0 or position+1==len(indices):
                    first=position-position%16
                    strict.finish_session(native,ctx,args.output,processes,"softplus-saved-reference-diagnostic",
                        indices[first],position-first+1)
                    native=None
        p.need(completed==indices,"all34 declared fresh-native saved-reference diagnostics")
        for path,row in input_records.items():
            p.need(p.read(Path(path),row["sha256"])==(args.output/row["snapshot"]).read_bytes(),
                "all complete saved observation bytes reread unchanged")
        for path,row in state["sources"].items():
            p.need(p.read(Path(path),row["sha256"])==(args.output/row["snapshot"]).read_bytes(),
                "all complete source/build input snapshots reread unchanged")
        p.need("torch" not in sys.modules,"no Torch import through the complete diagnostic")
        report=dict(schema="heptatorch.softplus-cpu-f32.saved-reference-diagnostic.v1",
            status="PASS_FRESH_NATIVE_SAVED_REFERENCE_DIAGNOSTIC_ONLY",indices=indices,cases=len(indices),
            source_sha256=gate.SOURCE,native_sha256=gate.IMAGE,numerical_checks=counters,
            actual_predecessor_failure_sha256=FAILURE_SHA,exact_original_case1473_sha256=CASE1473_SHA,
            all_original_execute_compare_and_metadata_predicates_used=True,
            all_saved_inputs_and_complete_sources_reread=True,native_processes=processes,
            owner_files=owners.records,evidence_files=strict.evidence_manifest(args.output),
            native_executed=True,Torch_executed=False,shared_oracle_lock_held=False,
            live_reference_custody_replayed=False,full2984_matrix_qualification=False,
            numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
        strict.dump(args.output/"report.json",report)
        print(json.dumps({key:report[key] for key in ("status","cases","source_sha256","native_sha256",
            "numerical_checks")},sort_keys=True),flush=True)
    except BaseException:
        error=traceback.format_exc();cleanup={}
        if native is not None:
            try:native.finish();cleanup["native_finish"]="NORMAL_EXIT_AND_BOTH_EOF"
            except BaseException:cleanup["native_finish_error"]=traceback.format_exc()
        if args.output.is_dir():
            (args.output/"failure.json").write_text(json.dumps(dict(status="FAIL_DIAGNOSTIC",
                traceback=error,completed=completed,cleanup=cleanup,numerical_qualification_transferred=False),
                sort_keys=True,indent=2)+"\n")
        raise


if __name__=="__main__":main()
