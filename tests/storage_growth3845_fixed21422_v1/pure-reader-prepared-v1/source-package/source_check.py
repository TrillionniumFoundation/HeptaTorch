#!/usr/bin/env python3
"""Complete unchanged source and actual fixed-reference capture gate; no native or Torch."""
import argparse,ast,copy,importlib.util,json,os,sys,traceback
from pathlib import Path
spec=importlib.util.spec_from_file_location("pure_support",Path(__file__).resolve().parent/"pure_support.py")
P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
def main(a):
    P.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated source gate")
    os.umask(0o022);out=Path(a.output);out.mkdir(parents=True,exist_ok=False);ledger=P.Ledger()
    try:
        S,source=P.source_check(ledger,a.source_index_sha256)
        parsed={}
        for p in sorted(P.HERE.rglob("*.py")):
            raw=ledger.read(p);tree=ast.parse(raw,filename=str(p))
            compile(tree,str(p),"exec",dont_inherit=True,optimize=0)
            parsed[p.relative_to(P.HERE).as_posix()]=P.pin(raw)
        good=dict(index=0,reference_status="SUCCESS",actual_word=17)
        reference=dict(spec=dict(index=0),status="SUCCESS")
        old=dict(good,oracle_kind=P.OLD_ORACLE,historical_fixed_Torch_observation_used=False)
        first=P.verify_recorded_result(good,old,reference)
        rejected=dict(index=1,reference_status="REJECTED",reference_message="fixed observed error",reference_error_type="IndexError",native_status=7)
        ref2=dict(spec=dict(index=1),status="REJECTED",message="fixed observed error",error_type="IndexError")
        old2=dict(rejected,oracle_kind=P.OLD_ORACLE,historical_fixed_Torch_observation_used=False)
        old2["reference_message"]=P.OLD_MESSAGE
        second=P.verify_recorded_result(rejected,old2,ref2)
        controls=[]
        def reject(name,actual,recorded,ref):
            try:P.verify_recorded_result(actual,recorded,ref)
            except AssertionError as e:controls.append(dict(name=name,rejected=True,error=str(e)));return
            raise AssertionError("negative control accepted: "+name)
        reject("one numerical word differs",good,dict(old,actual_word=18),reference)
        reject("wrong original oracle kind",good,dict(old,oracle_kind="unbound"),reference)
        reject("false old Torch claim",good,dict(old,historical_fixed_Torch_observation_used=True),reference)
        reject("additional unbound native field",good,dict(old,extra=1),reference)
        reject("case index altered",good,dict(old,index=2),reference)
        reject("actual fixed exception message altered",dict(rejected,reference_message="other"),old2,ref2)
        reject("old independent message altered",rejected,dict(old2,reference_message="other"),ref2)
        reject("exception class altered",dict(rejected,reference_error_type="RuntimeError"),old2,ref2)
        P.need(len(controls)==8,"all8 explicit whole-row inverse controls")
        recipes=S.load(P.HERE/"basis3845/basis1437/cases.py","fixed21422_source_original_recipes")
        fixed=recipes.rows()
        R=P.load(P.HERE/"reference_binding.py","fixed21422_source_reference_binding")
        reference=R.bind(a,ledger,recipes,fixed)
        P.save(out/"reference-binding.json",reference)
        P.save(out/"original-source-proof.json",source)
        P.save(out/"whole-row-controls.json",dict(successful_roundtrips=[first,second],negative_controls=controls))
        ledger.recheck();P.need(P.AUDIT==dict(process_attempts=0,Torch_import_attempts=0),"pure source audit")
        P.save(out/"inputs.json",ledger.rows)
        report=dict(status="PASS_COMPLETE_SOURCE_AND80_REFERENCE_CAPTURE_WITH8_ROW_CONTROLS",
          source=source,parsed_python=parsed,reference=reference,controls=controls,
          audit=P.AUDIT,native_executed=False,Torch_executed=False,all21422_native_replay_pending=True)
        P.save(out/"report.json",report)
        print(json.dumps(dict(status=report["status"],source_files=source["source_files"],
          python_files=len(parsed),reference_files=reference["all_transported_originals"],negative_controls=len(controls),
          audit=P.AUDIT,report=P.pin((out/"report.json").read_bytes())),sort_keys=True),flush=True)
    except BaseException:
        P.save(out/"failure.json",dict(status="FAIL_FIXED21422_SOURCE_REFERENCE_GATE",audit=P.AUDIT,traceback=traceback.format_exc()))
        raise
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in("source-index-sha256","official-anchor","reference-root","reference-transfer","reference-transfer-sha256","output"):
        p.add_argument("--"+name,required=True)
    main(p.parse_args())
