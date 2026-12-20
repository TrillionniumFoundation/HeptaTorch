"""Bind the independent Exp native SOURCE package without executing compiler, linker or image."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
HERE = Path(__file__).resolve().parent
COMMON = {"bytes":6283,"sha256":"255623cf937d030066452c5df1d074cbaa2cbe26d6ef4ec54418b7577863d9d3"}
EXPECTED_SOURCE = {"bytes":12837451,"sha256":"71a61e77af2afcd6bfc3f229b9636fbd73a6ef876e4a92e5f0b6c861d01cc26b"}
EXPECTED_LIMITS = {"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,
                  "instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,
                  "parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,
                  "stack_path_bytes":8384512,"stack_reserve_bytes":4096}
raw = (HERE / "common.py").read_bytes()
if {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()} != COMMON:
    raise ValueError("whole Exp native common identity")
C = importlib.util.module_from_spec(importlib.util.spec_from_file_location("exp_native_source_common",HERE/"common.py"))
exec(compile(raw,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),C.__dict__)
if (HERE/"common.py").read_bytes() != raw:
    raise ValueError("whole common changed during import")


def main():
    C.environment()
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True,exist_ok=False)
    checks = []
    report = dict(schema="heptatorch.main3908.exp.native-source-check.v1",
                  status="FAIL_EXP_NATIVE_SOURCE_BINDINGS",checks=checks,
                  SOURCE_only=True,compiler_executed=False,linker_executed=False,
                  native_executed=False,Torch_executed=False,
                  current_runtime_image=None,qualification="HOLD")
    inputs = C.Inputs()
    def check(value,label):
        C.need(value,label)
        checks.append(dict(label=label,ok=True))
    try:
        contract_raw = inputs.read(HERE/"contract.json")
        c = C.decode(contract_raw)
        check(c["namespace"]=="tools/current_runtime/main3908_exp_native_v1"
              and c["schema"]=="heptatorch.main3908.exp.complete-native-build-contract.v1"
              and c["candidate"]==C.SOURCE==EXPECTED_SOURCE,"exact independent Exp native profile")
        check(c["limits"]==EXPECTED_LIMITS and c["functions"]==3908 and c["units"]==64
              and c["cold_builds"]==2 and c["expected_application_compiler_linker_children"]==130
              and c["current_fresh_linker_native_children"]==8
              and c["Owner_imports"]==21 and c["total_native_defined_functions"]==3936,
              "all original native limits and process populations")
        check(c["import_declarations"]==6085
              and c["source_call_prediction"]==dict(actual_ELF_relocation_rows_received=False,
                  all_calls=43561,external_calls=32729,original_global_prediction_accepted=True,
                  original_strict_threshold=32768)
              and c["capacity_boundary"]["maximum_additional_external_calls_before_rejection"]==38,
              "complete new strict source prediction and no enlarged capacity")
        check(c["source_metrics"]==dict(all_calls=43561,blocks=42390,complete_core_bodies_matched=3908,
                  external_calls=32729,functions=3908,global_exports=3919,instructions=178691,
                  scoped_definitions=3936,units_planned=64)
              and c["current_runtime_image"] is None and c["current_runtime_ELF"] is None
              and c["current_runtime_stack"] is None and c["actual_native_identity"] is None,
              "new exact source facts and no inherited native identity")
        local={}
        for name,wanted in c["local_inputs"].items():
            local[name]=inputs.read(C.relative(HERE,name),wanted)
            if name.endswith(".py"):
                ast.parse(local[name],filename=name)
                compile(local[name],name,"exec",dont_inherit=True,optimize=0)
            check(C.identity(local[name])==wanted,"entire current local input "+name)
        check(C.identity(local["common.py"])==COMMON,"complete new common is in local closure")
        original=inputs.read(C.relative(C.ROOT,c["source_preflight_original_verifier_path"]),
                             c["repository_inputs"][c["source_preflight_original_verifier_path"]])
        context=C.decode(local["source-preflight-context-edits.json"])
        check(len(context["edits"])==2 and C.apply_edits(original,context)==local["source_preflight.py"],
              "both complete Exp preflight context edits and whole inverses")
        composer_path=c["source_composer_path"]
        composer=inputs.read(C.relative(C.ROOT,composer_path),c["repository_inputs"][composer_path])
        module_ast=ast.parse(composer,filename=composer_path)
        functions={n.name:n for n in module_ast.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
        check(set(("compose","write_report_parts","package")).issubset(functions)
              and all(not isinstance(n,ast.AsyncFunctionDef) for n in
                      (functions["compose"],functions["write_report_parts"])),
              "exact synchronous original SOURCE composer callback API")
        binding_ast=ast.parse(local["source.py"])
        binding=next(n for n in binding_ast.body if isinstance(n,ast.FunctionDef) and n.name=="composition_binding")
        bridges=[n for n in ast.walk(binding) if isinstance(n,ast.Call)
                 and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name)
                 and n.func.value.id=="types" and n.func.attr=="FunctionType"]
        check(len(bridges)==2 and all(len(n.args)==5 and not n.keywords for n in bridges),
              "two complete code/globals/name/defaults/closure read-only bridges")
        callback=next(n for n in binding.body if isinstance(n,ast.FunctionDef) and n.name=="readonly_write")
        forbidden={"write","write_text","write_bytes","open","mkdir","unlink","rename","replace","execute","run"}
        check(not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)
                      and n.func.attr in forbidden for n in ast.walk(callback)),
              "read-only exact-output callback has no filesystem mutation or process API")
        receipt=C.decode(local["source-qualification.json"])
        check(receipt==c["source_preflight_actual_receipt"] and receipt["source"]==EXPECTED_SOURCE
              and receipt["old_image_qualification_transferred"] is False
              and receipt["current_native_image"] is None,"entire source qualification and independent image scope")
        disabled=dict(c);disabled["native_execution_enabled"]=False
        try:
            C.bind_inputs(Path("/explicit-non-native-unused-base"),disabled)
        except ValueError as error:
            check(str(error)=="fixed complete candidate and both native builds after actual source qualification",
                  "NON_NATIVE disabled-contract refusal before any base/repository reads")
        else:
            raise ValueError("disabled contract accepted")
        reader=inputs.module(HERE/"source_receipt.py","exp_actual_source_receipt_reader",
                             c["local_inputs"]["source_receipt.py"])
        relocation_path = c["source_namespace"] + "/model.json"
        relocation_raw = inputs.read(C.relative(C.ROOT, relocation_path), c["repository_inputs"][relocation_path])
        relocation_model = C.decode(relocation_raw)["complete_body_relocations"]
        facts_path = c["source_namespace"] + "/facts.json"
        relocation_facts_raw = inputs.read(C.relative(C.ROOT, facts_path), c["repository_inputs"][facts_path])
        relocation_facts = C.decode(relocation_facts_raw)
        named = {row["name"]:row for row in relocation_model}
        facts_rows = [named[row["name"]] for row in relocation_facts["core"] if row["name"] in named]
        check(len(named) == len(facts_rows) == 19 and facts_rows != relocation_model,
              "NON_NATIVE original19 complete rows have distinct facts and model enumeration orders")
        controls = []
        def relocation_control(label, actual_rows, model_rows, admission_rows, accepted):
            before = json.dumps([actual_rows, model_rows, admission_rows], separators=(",", ":"), allow_nan=False)
            failure = None
            try:
                reader.verify_relocations(actual_rows, model_rows, admission_rows)
                passed = True
            except ValueError as error:
                passed = False
                failure = str(error)
            check(passed is accepted and before == json.dumps(
                      [actual_rows, model_rows, admission_rows], separators=(",", ":"), allow_nan=False),
                  "NON_NATIVE strict complete relocation control: " + label)
            controls.append(dict(label=label, expected_accepted=accepted, accepted=passed,
                                 complete_failure=failure, facts_definition_rows=actual_rows,
                                 model_plan_rows=model_rows, admission_plan_rows=admission_rows,
                                 all_original_control_input_values_unchanged=True))
        def copy_rows(rows):
            return json.loads(json.dumps(rows, allow_nan=False))
        relocation_control("original facts order differs from original model/admission order",
                           copy_rows(facts_rows), copy_rows(relocation_model), copy_rows(relocation_model), True)
        relocation_control("same complete rows in model order",
                           copy_rows(relocation_model), copy_rows(relocation_model), copy_rows(relocation_model), True)
        relocation_control("missing one complete facts row", copy_rows(facts_rows[:-1]),
                           copy_rows(relocation_model), copy_rows(relocation_model), False)
        duplicate = copy_rows(facts_rows)
        duplicate[-1] = copy_rows(facts_rows)[0]
        relocation_control("duplicate name with19 rows", duplicate,
                           copy_rows(relocation_model), copy_rows(relocation_model), False)
        for field in ("name", "before_module", "after_module", "complete_body_identity", "body_changed", "ABI"):
            changed = copy_rows(facts_rows)
            if field == "complete_body_identity":
                changed[0][field]["sha256"] = "0" * 64
            elif field == "body_changed":
                changed[0][field] = True
            elif field == "ABI":
                changed[0][field][0].append("u64")
            else:
                changed[0][field] += "_changed"
            relocation_control("changed complete " + field, changed,
                               copy_rows(relocation_model), copy_rows(relocation_model), False)
        changed_size = copy_rows(facts_rows)
        changed_size[0]["complete_body_identity"]["bytes"] += 1
        relocation_control("changed complete body bytes", changed_size,
                           copy_rows(relocation_model), copy_rows(relocation_model), False)
        extra = copy_rows(facts_rows)
        extra[0]["unbound_field"] = False
        relocation_control("extra unbound row field", extra,
                           copy_rows(relocation_model), copy_rows(relocation_model), False)
        relocation_control("admission changes the original model plan order", copy_rows(facts_rows),
                           copy_rows(relocation_model), list(reversed(copy_rows(relocation_model))), False)
        report["complete_non_native_relocation_controls"] = dict(
            schema="heptatorch.main3908.exp.complete-relocation-order-controls.v1",
            model_input=C.identity(relocation_raw), facts_input=C.identity(relocation_facts_raw),
            cases=controls, positive_cases=2, negative_cases=11,
            actual_source_reports_modified=False, native_executed=False, Torch_executed=False)
        pending=dict(receipt)
        pending["status"]="HOLD_MISSING_COMPLETE_ACTUAL_EXP_SOURCE_REPORTS"
        pending["actual_CPython_source_report_qualification"]=False
        pending["complete_reports_independently_received"]=False
        fake_contract=dict(c)
        fake_contract["source_preflight_actual_receipt"]=pending
        pending_raw=(json.dumps(pending,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        fake_contract["local_inputs"]=dict(c["local_inputs"])
        fake_contract["local_inputs"]["source-qualification.json"]=C.identity(pending_raw)
        class OnlyQualification:
            def __init__(self):self.reads=[]
            def read(self,path,expected=None):
                C.need(path==HERE/"source-qualification.json" and expected==C.identity(pending_raw),
                       "NON_NATIVE no evidence/native reads after missing qualification")
                self.reads.append(str(path));return pending_raw
        fake=OnlyQualification()
        try:
            reader.verify(fake,fake_contract)
        except ValueError as error:
            check(str(error)=="only complete independently received actual source qualification enables the new native build"
                  and fake.reads==[str(HERE/"source-qualification.json")],
                  "NON_NATIVE missing actual SOURCE receipt refuses before any official/report/image reads")
        else:
            raise ValueError("missing actual SOURCE receipt accepted")
        if receipt["actual_CPython_source_report_qualification"] is True:
            qualified=reader.verify(inputs,c)
            check(qualified["source_only"] is True and qualified["native_image"] is None,
                  "qualified SOURCE receipt binds all complete reports independently of native activation")
            report["complete_actual_source_receipt"]=qualified
        else:
            check(receipt["status"]=="HOLD_MISSING_COMPLETE_ACTUAL_EXP_SOURCE_REPORTS"
                  and receipt["actual_CPython_source_report_qualification"] is False
                  and receipt["complete_reports_independently_received"] is False
                  and receipt["run_id"] is receipt["job_id"] is receipt["head_sha"] is None
                  and receipt["complete_original_reports"]==receipt["complete_evidence"]==[],
                  "unactivated source package records missing actual qualification without fabricated reports")
        report.update(status="PASS_COMPLETE_MAIN3908_EXP_NATIVE_SOURCE_BINDINGS_ONLY",
                      complete_contract=C.identity(contract_raw),complete_fixed_inputs=inputs.finish(),
                      checks_count=len(checks),
                      source_qualification_available=receipt["actual_CPython_source_report_qualification"],
                      native_execution_enabled=c["native_execution_enabled"],
                      actual_original_composer_invoked=False,actual_native_gate_invoked=False)
        code=0
    except BaseException:
        report["complete_failure"]=traceback.format_exc()
        code=1
    C.save(output/"report.json",report)
    print(C.canonical({key:report.get(key) for key in
         ("status","checks_count","source_qualification_available","native_executed","qualification","complete_failure")}),
          flush=True)
    return code


if __name__=="__main__":
    raise SystemExit(main())
