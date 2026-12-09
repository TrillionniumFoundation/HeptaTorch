#!/usr/bin/env python3
"""Fresh native diagnostic against97 saved reference snapshots; never a strict PASS."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
MAIN="d1e89e95744c2eeab61539e2684b27aaa0885049310936926792640aac4dbd3b"
OLD_FAILURE="3d89b0228af37a20534128781e9db7ee572297e09dfbd607c033e540c044600b"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("build","second-build","output","recorded"):
        parser.add_argument("--"+name,type=lambda x:Path(x).resolve(),required=True)
    for name in ("expected-first-build-sha256","expected-second-build-sha256","expected-diagnostic-sha256"):
        parser.add_argument("--"+name,required=True)
    args=parser.parse_args()
    own=Path(__file__).read_bytes()
    if hashlib.sha256(own).hexdigest()!=args.expected_diagnostic_sha256:
        raise ValueError("complete diagnostic source identity")
    source=(HERE/"qualify_main.py").read_bytes()
    if hashlib.sha256(source).hexdigest()!=MAIN:raise ValueError("entire frozen820 qualifier")
    args.expected_qualifier_sha256=MAIN
    spec=importlib.util.spec_from_file_location("silu_saved_reference_actual_native",HERE/"qualify_main.py")
    gate=importlib.util.module_from_spec(spec);sys.modules[spec.name]=gate
    exec(compile(source,str(HERE/"qualify_main.py"),"exec",dont_inherit=True,optimize=0),gate.__dict__)
    state=native=None;completed=[];processes=[];reference_inputs={}
    try:
        state=gate.admit(args)
        p,strict,q,ctx=(state[key] for key in ("project","strict","q","ctx"))
        need=p.need
        need("torch" not in sys.modules and sys.flags.no_site,"diagnostic never imports or reruns Torch")
        captured=args.output/"saved-reference-inputs";captured.mkdir()
        def bind(path,expected=None):
            raw=p.read(path,expected);digest=p.sha(raw)
            if str(path) in reference_inputs:need(reference_inputs[str(path)]["sha256"]==digest,"stable old reference bytes")
            snapshot=captured/(digest+".bin")
            if not snapshot.exists():snapshot.write_bytes(raw);snapshot.chmod(0o400)
            else:need(snapshot.read_bytes()==raw,"identical complete saved reference snapshot")
            reference_inputs[str(path)]=dict(bytes=len(raw),sha256=digest,
                snapshot=str(snapshot.relative_to(args.output)))
            return raw
        failure=json.loads(bind(args.recorded/"failure.json",OLD_FAILURE))
        need(failure["status"]=="FAIL" and failure["completed_cases"]==816
             and failure["partial_run_qualified"] is False,"original failed matrix remains failed")
        prior=json.loads(bind(args.recorded/"cases-input.json"))
        need(prior==state["cases"],"unchanged entire original820 input matrix")
        provenance=json.loads(bind(args.recorded/"oracle-provenance.json"))
        need(provenance["status"]=="PASS" and len(provenance["checks"])==11
             and all(x is True for x in provenance["checks"].values()),
             "recorded provenance labels only; no new reference custody")
        indices=list(range(720,817))
        expected={i:json.loads(bind(args.recorded/"expected"/("case-%04d.json"%i))) for i in indices}
        strict.dump(args.output/"saved-reference-inputs.json",reference_inputs)
        counters=dict(words=0,finite=0,NaN_classification=0,infinity=0,zero_sign=0,
                      max_absolute_error=0.0,max_relative_error=0.0)
        owners=q.Owners(args.output);Capture=q.capture_session_class(ctx["wire"])
        for position,index in enumerate(indices):
            if position%16==0:
                native=Capture(args.build/"heptatorch",args.output/("native-%03d"%(position//16)),owners)
                ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
            strict.dump(args.output/"current-case.json",state["cases"][index])
            observed=gate.execute(state,native,state["cases"][index],expected[index],counters)
            completed.append(observed)
            if (position+1)%16==0 or position+1==len(indices):
                first=position-position%16
                strict.finish_session(native,ctx,args.output,processes,"saved-reference-diagnostic",
                                      indices[first],position-first+1)
                native=None
        need(len(completed)==97 and completed[-1]["index"]==816,"all96 boundary snapshots plus actual old failure")
        for path,row in reference_inputs.items():
            need(p.sha(p.read(Path(path)))==row["sha256"],"all complete saved reference inputs unchanged")
        for path,row in state["sources"].items():
            need(p.sha(p.read(Path(path)))==row["sha256"],"all complete native/source inputs unchanged")
        need("torch" not in sys.modules and not state["cache"].exists(),"no Torch or cached bytecode")
        result=dict(schema="heptatorch.silu-layout-f32.saved-reference-diagnostic.v1",
            status="MATCH_SAVED_REFERENCE_DIAGNOSTIC_ONLY",source_sha256=gate.SOURCE,native_sha256=gate.IMAGE,
            cases=97,indices=indices,old_failure_case_816_root_gradient=completed[-1]["root_gradient_hex"],
            numerical_checks=counters,native_processes=processes,owner_files=owners.records,
            saved_reference_inputs=reference_inputs,native_executed=True,Torch_executed=False,
            current_reference_custody_performed=False,original_reference_sealing_claimed=False,
            original_failure_reclassified=False,full820_strict_matrix_qualified=False,
            full_bounded_silu_qualification_complete=False,full_pytorch_rewrite_complete=False,rows=completed)
        strict.dump(args.output/"report.json",result)
        print(json.dumps({key:result[key] for key in ("status","source_sha256","native_sha256","cases",
             "old_failure_case_816_root_gradient","full820_strict_matrix_qualified")}),flush=True)
    except BaseException:
        original=traceback.format_exc();cleanup={}
        if native is not None:
            try:native.finish();cleanup["native_finish"]="COMPLETE_NORMAL_EXIT_AND_EOF"
            except BaseException:cleanup["native_finish_error"]=traceback.format_exc()
        if args.output.is_dir():
            (args.output/"failure.json").write_text(json.dumps(dict(status="FAIL_DIAGNOSTIC",
                traceback=original,completed_cases=len(completed),cleanup=cleanup,
                saved_reference_inputs=reference_inputs,Torch_executed=False,
                full820_strict_matrix_qualified=False),sort_keys=True,indent=2)+"\n")
        raise


if __name__=="__main__":main()
