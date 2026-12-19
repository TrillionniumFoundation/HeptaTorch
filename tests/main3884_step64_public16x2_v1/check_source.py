#!/usr/bin/env python3
"""Whole-source and fixture admission for the independent3884 step-word applications."""
import argparse,ast,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
raw=(HERE/"common.py").read_bytes();assert hashlib.sha256(raw).hexdigest()=="ef45d278ef8b51f421ff40d4619df8af7d91ebabc9ef9c26e989d8272b977d23"
G=importlib.util.module_from_spec(importlib.util.spec_from_file_location("step3884_source_helpers",HERE/"common.py"))
exec(compile(raw,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),G.__dict__)
assert (HERE/"common.py").read_bytes()==raw
def apply(before,edits):
    current=before
    for row in edits:
        G.need(current.count(row["before"])==row["occurrences"],"every complete original edit context")
        current=current.replace(row["before"],row["after"])
    return current
def invert(after,edits):
    current=after
    for row in reversed(edits):
        G.need(current.count(row["after"])==row["occurrences"],"every complete derived inverse context")
        current=current.replace(row["after"],row["before"])
    return current
def observe(text):
    start=text.index("def observe(");end=text.index("\ndef main(",start)
    G.need(text.count("def observe(")==1,"one complete original observer")
    return text[start:end]
def main():
    G.environment();p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("historical-root","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args();out=a.output.absolute();historical=a.historical_root.absolute()
    G.need(historical.resolve(strict=True)==historical and historical.is_dir(),"canonical fixed historical root")
    G.need(not out.exists(),"fresh source admission output");out.mkdir(parents=True,exist_ok=False)
    inputs=G.Inputs();checks=[];code=1
    report=dict(schema="heptatorch.step3884.complete-application-source-admission.v1",
        status="FAIL_COMPLETE_STEP32_APPLICATION_SOURCE",source=G.SOURCE,checks=checks,
        compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,
        current_image=None,qualification="SOURCE_ONLY")
    def check(value,label):
        G.need(value,label);checks.append(dict(label=label,ok=True))
    try:
        c,cp=G.contract();inputs.read(HERE/"contract.json",cp)
        check(c["execution_enabled"] is True and c["source"]==G.SOURCE,"exact activated independent3884 source")
        for name,pin in c["local_inputs"].items():
            raw=inputs.read(G.relative(HERE,name),pin)
            if name.endswith(".py"):compile(raw,str(HERE/name),"exec",dont_inherit=True,optimize=0)
        for name,pin in c["historical_inputs"].items():inputs.read(G.relative(historical,name),pin)
        provenance=G.decode(inputs.read(HERE/"source-provenance.json"))
        check(provenance["schema"]=="heptatorch.main3884.float-step32.complete-source-derivation.v1"
            and provenance["source"]==G.SOURCE,"entire exact source provenance")
        extension=G.decode(inputs.read(HERE/"original16-source-provenance.json"))
        check(extension["schema"]=="heptatorch.step3884.original-adam16.complete-source-extension.v1"
              and extension["source"]==G.SOURCE,"complete additive original16 derivation")
        for row in provenance["complete_derived_files"]:
            actual=inputs.read(HERE/row["name"]).decode("utf-8","strict")
            if row["name"] in extension["changed_existing_sources"]:
                extra=extension["changed_existing_sources"][row["name"]]
                check(actual==extra["complete_after"]
                      and apply(extra["complete_before"],extra["edits"])==actual
                      and invert(actual,extra["edits"])==extra["complete_before"],
                      "complete additive source inverse "+row["name"])
                actual=invert(actual,extra["edits"])
            check(actual==row["complete_after"] and apply(row["complete_before"],row["edits"])==actual
                and invert(actual,row["edits"])==row["complete_before"],"whole forward and inverse "+row["name"])
            check(G.identity(row["complete_before"].encode())==row["before_identity"]
                and G.identity(actual.encode())==row["after_identity"],"whole source identities "+row["name"])
        for profile in ("f32step16","f64step16"):
            wanted=c["profiles"][profile];root=G.relative(historical,wanted["historical_package"])
            original_lock_raw=inputs.read(root/"source-lock.json",wanted["historical_source_lock"])
            old=G.decode(original_lock_raw);declared={r["path"] for r in old["files"]}|{"source-lock.json"}
            check(len(declared)==len(old["files"])+1,"unique complete original package "+profile)
            check(sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())==sorted(declared),
                "complete original package census "+profile)
            for row in old["files"]:inputs.read(G.relative(root,row["path"]),{k:row[k] for k in ("bytes","sha256")})
            plan_raw=inputs.read(HERE/profile/"cases.json",wanted["cases"])
            check(plan_raw==inputs.read(root/"cases.json"),"entire original case file unchanged "+profile)
            plan=G.decode(plan_raw)
            check(len(plan["cases"])==plan["expected_case_count"]==16 and plan["expected_cycle_count"]==128
                and plan["expected_snapshot_count"]==3168 and plan["comparison"]==c["comparison"],
                "complete original16/128/3168 and zero tolerances "+profile)
            check(all(p["dtype"]==4 for case in plan["cases"] for p in case["parameters"]),
                "both profiles retain F64 parameter data independently of scalar step dtype "+profile)
            for name in ("public_wire.py","reader.py","compare_component.py"):
                check(inputs.read(HERE/profile/name)==inputs.read(root/name),"whole original implementation unchanged "+profile+"/"+name)
            before=inputs.read(root/"native.py").decode();after=inputs.read(HERE/profile/"native.py").decode()
            check(observe(before)==observe(after),"entire original native observe body unchanged "+profile)
            check("\nNATIVE=None\n" in after,"historical main image guard remains closed "+profile)
            check(inputs.read(HERE/profile/"historical-source-lock.json")==original_lock_raw,"original complete source lock retained "+profile)
            local=G.decode(inputs.read(HERE/profile/"source-lock.json"))
            check(len(local["files"])==6 and {r["path"] for r in local["files"]}==
                {"cases.json","native.py","public_wire.py","reader.py","compare_component.py","historical-source-lock.json"},
                "complete current profile source lock "+profile)
            for row in local["files"]:inputs.read(G.relative(HERE/profile,row["path"]),{k:row[k] for k in ("bytes","sha256")})
            check(b"HTOPT067" in inputs.read(HERE/profile/"public_wire.py")
                and b"HTOPT067" in inputs.read(HERE/profile/"reader.py"),"matching original067 public encoder and independent decoder "+profile)
            check(tuple(plan["native_tensor_fields"])==tuple(c["public_fields"])
                and set(plan["original_tensor_fields"])==set(c["archived_reference_fields"])
                and len(c["public_fields"])==12 and len(c["archived_reference_fields"])==14,
                "all twelve public fields and fourteen archived reference fields "+profile)
        check(c["original_comparator_negative_controls"]==[
            "changed_request_magic_rejected","changed_reported_tensor_bytes_rejected",
            "changed_response_ledger_rejected","changed_public_fill_scalar_word_rejected",
            "changed_reported_public_fill_value_rejected"],"all five original pure-reader refusal controls")
        check(c["expected_populations"]["both_images"]==dict(cases=64,cycles=512,snapshots=12672,fields=152064,frames=50944),
            "two complete original16 suites on each independent current image")
        check(c["original_resource_limits"]==provenance["original_resource_limits"]
            and c["effective_resource_child_timeout_seconds"]==1200 and c["outer_phase_timeout_seconds"]==1800
            and c["original_wire_request_response_timeout_seconds"]==120
            and c["original_wire_finish_timeout_seconds"]==15,"all original resource and EOF deadlines")
        check(c["current_runtime_image"] is None and c["current_runtime_ELF"] is None
            and c["current_runtime_stack"] is None and c["Torch_executed"] is False
            and c["old_image_qualification_inherited"] is False,"no historical runtime or fresh Torch qualification transferred")
        E=G.module(HERE/"original16_source.py","step3884_original16_source_admission",c["local_inputs"]["original16_source.py"])
        original16_source=E.admit(HERE,G,c,inputs,check,extension)
        report["complete_original16_source_admission"]=original16_source
        report.update(status="PASS_COMPLETE_STEP32_AND_ORIGINAL_ADAM16_APPLICATION_SOURCE_ONLY",checks=checks,check_count=len(checks),
            complete_inputs=inputs.finish(),contract=cp,profiles=["f32step16","f64step16"],
            original_case_objects_unchanged=True,original_native_observe_bodies_unchanged=True,
            original_complete_pure_readers_and_comparators_unchanged=True,
            old14_and35_qualification_inherited=False,new_runtime_qualification=False)
        code=0
    except BaseException:report["complete_failure"]=traceback.format_exc()
    finally:
        G.save(out/"report.json",report)
        print(json.dumps({k:report.get(k) for k in ("schema","status","check_count","complete_failure","qualification")},sort_keys=True),flush=True)
    return code
if __name__=="__main__":raise SystemExit(main())
