#!/usr/bin/env python3
"""Admit the whole original first session, full3104 reference and exact typed2877 receiving sources."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "87086da566a5f2af97c79d8b191a179252bddc94b50b5a5b89c09dbf049dbee1":
    raise AssertionError("whole auxiliary custody and actual CodeType helper")
_spec = importlib.util.spec_from_file_location("typed2877_auxiliary_source_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _path.read_bytes() != _raw:
    raise AssertionError("whole common changed during source-check import")
need, identity = common.need, common.identity


def definitions(raw):
    lines=raw.decode("utf-8").splitlines(keepends=True)
    tree=ast.parse(raw)
    result={}
    def walk(node,scope):
        for child in ast.iter_child_nodes(node):
            if isinstance(child,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                name=".".join((*scope,child.name))
                need(name not in result,"one complete lexical qualified definition: "+name)
                start=min([child.lineno,*[value.lineno for value in child.decorator_list]])
                result[name]="".join(lines[start-1:child.end_lineno]).encode("utf-8")
                walk(child,(*scope,child.name))
            else:
                walk(child,scope)
    walk(tree,())
    return result


def positions(source,part):
    need(bool(part),"nonempty whole inverse context")
    found=[]
    at=source.find(part)
    while at >= 0:
        found.append(at)
        at=source.find(part,at+1)
    return found


def inverse(original,current,record):
    need(identity(original) == record["original"] and identity(current) == record["current"],
         "both entire source identities before all forward/position/global inverse stages")
    derived=original
    for row in record["edits"]:
        before,after=row["before"].encode("utf-8"),row["after"].encode("utf-8")
        wanted=positions(derived,before)
        need(type(row["count"]) is int and row["count"] > 0
             and identity(derived) == row["input"] and wanted == row["positions"]
             and len(wanted) == row["count"],"all original edit positions and complete input")
        derived=derived.replace(before,after)
        expected=[p+i*(len(after)-len(before)) for i,p in enumerate(wanted)]
        need(identity(derived) == row["output"] and expected == row["inverse_positions"]
             and positions(derived,after) == expected,
             "all complete edited output and exact reverse-context positions")
    need(derived == current,"whole forward reconstruction")
    restored=current
    for row in reversed(record["edits"]):
        before,after=row["before"].encode("utf-8"),row["after"].encode("utf-8")
        need(identity(restored) == row["output"] and positions(restored,after) == row["inverse_positions"],
             "complete reverse stage identity and all occurrences")
        positional=restored
        for at in reversed(row["inverse_positions"]):
            need(positional[at:at+len(after)] == after,"exact recorded reverse context")
            positional=positional[:at]+before+positional[at+len(after):]
        global_inverse=restored.replace(after,before)
        need(positional == global_inverse and identity(positional) == row["input"],
             "whole recorded-position and global literal inverses agree")
        restored=positional
    need(restored == original,"entire exact original source restored")
    return dict(original=identity(original),current=identity(current),
                complete_edits=len(record["edits"]),whole_forward=True,
                whole_position_inverse=True,whole_global_inverse=True)


def complete_definition_inventory(raw):
    return {name:identity(body) for name,body in definitions(raw).items()}


def physical_derivations(inputs, ledger):
    need(ledger["schema"] == "heptatorch.scoped-main-typed-triangle.case12-source-edits.v1"
         and ledger["original_numerical_expected_results_changed"] is False
         and ledger["host_request_version_translation"] is False,
         "whole source derivations with unchanged actual requests and expected results")
    wanted = {"common.py", "cold_binding.py", "native_admission.py", "binding.py",
              "plan.py", "native.py", "replay.py", "reference.py", "launch.py", "qualify.py", "check.py"}
    need({row["path"] for row in ledger["whole_sources"]}
         == {(HERE/name).relative_to(ROOT).as_posix() for name in wanted},
         "all eleven complete physical source ancestor derivations")
    records = {}
    for row in ledger["whole_sources"]:
        original = inputs.read(ROOT / row["original_path"], row["original"])
        current = inputs.read(ROOT / row["path"], row["current"])
        need(original == row["original_text"].encode("utf-8"),
             "whole original inverse image equals the actual fixed physical ancestor")
        proof = inverse(original,current,row)
        before, after = definitions(original), definitions(current)
        need(complete_definition_inventory(original) == row["complete_original_definitions"]
             and complete_definition_inventory(current) == row["complete_current_definitions"],
             "complete decorator-aware ancestor and current lexical definition inventories")
        preserved = {name:identity(body) for name,body in before.items()
                     if after.get(name) == body}
        need(preserved == row["preserved_complete_definitions"],
             "every declared preserved complete function/class body remains byte-identical")
        records[row["path"]] = dict(**proof, preserved_complete_definitions=preserved,
            original_definitions=len(before),current_definitions=len(after))
    helper_path = ROOT / "tests/typed_triangle_session_groups_v1/source.py"
    helper_raw = inputs.read(helper_path)
    helpers = definitions(helper_raw)
    actual = definitions(inputs.read(Path(__file__).resolve()))
    need(set(ledger["whole_helper_transplants"]) == {"definitions","positions","inverse"},
         "all original full definition and independent inverse helpers")
    for name, expected in ledger["whole_helper_transplants"].items():
        need(helpers[name] == actual[name] and identity(helpers[name]) == expected,
             "whole original helper body retained: " + name)
    return records


def workflow_derivation(inputs, contract):
    original_path = ROOT / contract["workflow_original"]
    current_path = ROOT / contract["workflow_paths"][0]
    ledger_path = ROOT / contract["workflow_paths"][1]
    row = json.loads(inputs.read(ledger_path))
    need(row["schema"] == "heptatorch.scoped-main-typed-triangle.case12-workflow-edits.v1"
         and row["original_path"] == contract["workflow_original"]
         and row["path"] == contract["workflow_paths"][0],
         "exact complete original and current receiving workflow paths")
    before = inputs.read(original_path, contract["fixed_inputs"][contract["workflow_original"]])
    after = inputs.read(current_path)
    need(row["original_text"].encode("utf-8") == before,
         "whole original cold workflow inverse image matches its physical source")
    result = inverse(before,after,row)
    for item in row["complete_original_cold_steps"]:
        need(item["before"] in before.decode("utf-8")
             and item["after"] in after.decode("utf-8")
             and identity(item["before"].encode()) == item["original"]
             and identity(item["after"].encode()) == item["current"],
             "every whole original cold stage remains accounted")
    cold_before_positions = [before.index(item["before"].encode()) for item in row["complete_original_cold_steps"]]
    cold_after_positions = [after.index(item["after"].encode()) for item in row["complete_original_cold_steps"]]
    need(cold_before_positions == sorted(set(cold_before_positions))
         and cold_after_positions == sorted(set(cold_after_positions))
         and len(re.findall(rb"(?m)^      -(?:\n| name:)",after)) == 21
         and before.count(b"    timeout-minutes: 360\n") == after.count(b"    timeout-minutes: 360\n") == 1,
         "all eleven original complete cold stages retain order inside the exact twenty-one-stage360min job")
    reference_workflow = inputs.read(ROOT/contract["reference_workflow_original"],
                                    contract["fixed_inputs"][contract["reference_workflow_original"]])
    need(len(row["complete_original_reference_steps"]) == 7,
         "all five original full3104 reference stages and both complete post-session custody repetitions")
    reference_steps = []
    for item in row["complete_original_reference_steps"]:
        original_step,current_step = item["original_text"].encode(),item["current_text"].encode()
        need(original_step in reference_workflow and current_step in after,
             "whole actual physical original and current private reference step")
        reference_steps.append(inverse(original_step,current_step,item))
    need(len(row["complete_original_cold_steps"]) == 11
         and row["original_job_timeout_minutes"] == row["current_job_timeout_minutes"] == 360
         and row["original_native_session_timeout_seconds"] == 7200
         and row["original_pure_session_timeout_seconds"] == 7200
         and row["original_private_reference_timeout_seconds"] == 7200,
         "all original cold stages and independent actual process budgets")
    need(set(row["complete_archive_includes"]) >= set(row["original_archive_includes"])
         and row["all_original_cold_archive_selections_retained"] is True,
         "every original cold source and output selection remains archived")
    return dict(**result,complete_original_cold_steps=row["complete_original_cold_steps"],
                complete_original_reference_step_inverses=reference_steps,
                complete_archive_includes=row["complete_archive_includes"],
                full_current_workflow=identity(after),full_workflow_ledger=identity(inputs.read(ledger_path)))


def source_check(current_module=None):
    current_module = sys.modules[__name__] if current_module is None else current_module
    need(current_module.source_check is source_check and current_module.__file__ == __file__,
         "actual complete source-check module and its own global environment")
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3,12), "unoptimized isolated CPython3.12")
    inputs = common.Inputs()
    contract = inputs.json(HERE / "contract.json")
    need(contract["schema"] == "heptatorch.scoped-main-typed-triangle.case12-contract.v1"
         and contract["candidate"] == dict(bytes=9367458,
             sha256="fbf4f7c377506a0955b6d92794b6587fceffa585b756cf1fbfcb718e27d4b1ab")
         and contract["functions"] == 2877 and contract["units"] == 55
         and contract["native_sessions"] == 1 and contract["native_cases"] == 16
         and contract["target_case_index"] == 12 and contract["session_index"] == 0
         and contract["committed_backward_calls"] == 128
         and contract["typed_backward_calls"] == 96 and contract["legacy221_backward_calls"] == 32
         and contract["lifetime_phases"] == 256
         and contract["observer_corruption_controls_per_process"] == 102
         and contract["observer_corruption_phases_per_process"] == 2
         and contract["extra_format_controls_per_process"] == 15
         and contract["old_domain_refusals"] == 32 and contract["original217_format_refusals"] == 16
         and contract["native_and_pure_processes"] == 2 and contract["explicit_activation_frames"] == 1
         and contract["native_process_timeout_seconds"] == 7200
         and contract["pure_process_timeout_seconds"] == 7200
         and contract["private_reference_timeout_seconds"] == 7200
         and contract["base_collector_timeout_seconds"] == 3600
         and contract["full_reference_cases"] == 3104 and contract["full_reference_backwards"] == 24832
         and contract["full_reference_phases"] == 49664
         and contract["host_request_version_translation"] is False,
         "exact full first session, full original reference and unchanged current7200 budgets")
    need({path.name for path in HERE.iterdir() if path.is_file()} == set(common.LOCAL_NAMES)
         and set(contract["local_inputs"]) == set(common.LOCAL_NAMES) - {"contract.json"},
         "every physical receiving file and every cycle-free whole local pin")
    before = common.source_inventory()
    for relative, fact in before.items():
        raw = inputs.read(ROOT / relative, fact)
        if relative.endswith(".py"):
            compile(raw,str(ROOT/relative),"exec",dont_inherit=True,optimize=0)
    ledger = inputs.json(HERE / "source-edits.json")
    derivations = physical_derivations(inputs,ledger)
    workflow = workflow_derivation(inputs,contract)
    original_path = ROOT / "tests/typed_triangle_session_groups_v1/source.py"
    original = common.load(original_path,"typed2877_case12_complete_original_source_guard",
        contract["fixed_inputs"][original_path.relative_to(ROOT).as_posix()])
    original_proof = original.check()
    need(original_proof["status"] == "PASS_COMPLETE_EXPLICIT2492_TYPED3104_SESSION_GROUP_SOURCE_ONLY"
         and original_proof["native_executed"] is False and original_proof["Torch_executed"] is False
         and original_proof["public_qualification"] == "HOLD",
         "whole original typed3104 numerical/source gates without transferring native qualification")
    module_names = ("cold_binding","native_admission","binding","plan","native","replay",
                    "reference","launch","qualify")
    modules, codes = {},{}
    for name in module_names:
        path = HERE / (name + ".py")
        module = common.load(path,"typed2877_case12_actual_"+name,contract["local_inputs"][name+".py"])
        modules[name] = module
        codes[name] = common.actual_code(module,path,inputs.read(path))
    codes["common"] = common.actual_code(common,HERE/"common.py",inputs.read(HERE/"common.py"))
    codes["check"] = common.actual_code(current_module,Path(__file__).resolve(),inputs.read(Path(__file__).resolve()))
    producer_inputs = modules["native_admission"].reference.Inputs()
    producer_inventory = modules["native_admission"].source_inventory(producer_inputs)
    need(producer_inventory == before,
         "the entire original recursive producer inventory is admitted by the complete current source census")
    for name, fact in producer_inputs.recheck().items():
        inputs.read(Path(name), fact)
    native,replay,plan = (modules[name] for name in ("native","replay","plan"))
    program = native.program
    recipes = program.fixtures.cases()
    selection = plan.select(recipes,0)
    controls = plan.controls()
    need(plan.fixtures.cases() == recipes and len(recipes) == 3104
         and selection["selected"]["indices"] == list(range(16))
         and selection["selected"]["starts"] == [0]
         and selection["selected"]["session_names"] == ["batch-0000"]
         and selection["selected"]["ids"] == [row["id"] for row in recipes[:16]]
         and selection["target_case_index"] == 12
         and selection["entire_original_session_preserved"] is True
         and selection["complete3104_native_qualification"] is False
         and controls["whole_reference_rows_consumed"] == 3104
         and len(controls["rejected"]) == 7,
         "all original cases0..15 retain their full prehistory and the whole3104 reference EOF")
    original_native = definitions(inputs.read(ROOT/"tests/typed_triangle_session_groups_v1/native.py"))
    original_replay = definitions(inputs.read(ROOT/"tests/typed_triangle_session_groups_v1/replay.py"))
    current_native = definitions(inputs.read(HERE/"native.py"))
    current_replay = definitions(inputs.read(HERE/"replay.py"))
    for name in ("actual_process","dump","source_copies"):
        need(original_native[name] == current_native[name],
             "whole original native executable/process/source helper retained: "+name)
    for name in ("inventory","expected_entry","bind_process"):
        need(original_replay[name] == current_replay[name],
             "whole original pure process and source helper retained: "+name)
    old_plan = definitions(inputs.read(ROOT/"tests/typed_triangle_session_groups_v1/plan.py"))
    new_plan = definitions(inputs.read(HERE/"plan.py"))
    for name in ("need","digest","initialized_owner","partition","selected_rows","require_counts"):
        need(old_plan[name] == new_plan[name],
             "whole original full-reference/session/initialization/count predicate retained: "+name)
    old_final = definitions(inputs.read(ROOT/"tests/typed_triangle_session_groups_v1/qualify.py"))
    new_final = definitions(inputs.read(HERE/"qualify.py"))
    for name in ("inventory","bind_stream","bind_inventory","final_case_stream"):
        need(old_final[name] == new_final[name],
             "whole original final file/result/reference predicate retained: "+name)
    need(program.invalid() == (221,3,99,0,0,0,0,0)
         and native.activation.ACTIVATE == plan.ACTIVATION == (60028,1,1,225,0,0,0,0)
         and native.activation.ACTIVATE == replay.activation.ACTIVATE,
         "original late status7 request and separate actual225 activation remain unchanged")
    census = program.predicate_census(program)
    entry = program.predicates.assert_actual_module(native)
    need(entry == replay.expected_entry(HERE/"native.py"),
         "all nineteen fields of every actual native-entry CodeType equal the independent pure expectation")
    budget_path = ROOT/"tests/typed_triangle_reference_budget_v1/check.py"
    budget = common.load(budget_path,"typed2877_case12_original_reference_budget_source",
                         contract["fixed_inputs"][budget_path.relative_to(ROOT).as_posix()])
    budget_proof = budget.check()
    need(budget_proof["status"] == "PASS_COMPLETE_TYPED3104_HOST_BUDGET7200_SOURCE_CONTROLS"
         and budget_proof["cases"] == 3104 and budget_proof["source_only"] is True
         and budget_proof["actual_timeout_seconds"] == 7200
         and budget_proof["original_timeout_seconds"] == 3600
         and len(budget_proof["rejected_controls"]) == 5
         and budget_proof["actual_reference_or_native_executed"] is False
         and budget_proof["complete_original_collector_derivation"]["complete_original_source_inverse"] is True,
         "the complete original reference-budget source check and all five real CodeType/receipt controls")
    ordinary = Path("/ordinary-source-plan")
    stages = modules["launch"].stages(ordinary/"cold/native-pair/a/native/heptatorch",
        ordinary/"cold/native-pair/result.json",ordinary/"evidence/typed-reference/observed",
        ordinary/"session")
    need([row[0] for row in stages] == ["native","replay"]
         and [row[3] for row in stages] == [7200,7200]
         and [row[1] for row in stages] == [HERE/"native.py",HERE/"replay.py"]
         and all(row[2][-2:] == ["--session-index","0"] for row in stages),
         "the exact original session0 native/pure entry argv and two independent7200 deadlines")
    need(common.source_inventory() == before,"every fixed/current source and workflow byte remains unchanged")
    inputs.finish()
    return dict(schema="heptatorch.scoped-main-typed-triangle.case12-source-check.v1",
        status="PASS_COMPLETE_TYPED2877_ORIGINAL_SESSION0_SOURCE_ONLY",
        candidate=contract["candidate"],functions=2877,units=55,
        application_sources=before,complete_original_source_gate=original_proof,
        complete_actual_recursive_producer_inventory=producer_inventory,
        complete_physical_derivations=derivations,complete_workflow_derivation=workflow,
        complete_actual_module_code=codes,actual_original_numerical_predicates=census,
        actual_native_entry_predicates=entry,complete_original3104_coverage=program.fixtures.coverage(recipes),
        complete_original_session_selection=selection,source_selection_controls=controls,
        complete_original_reference_budget_source_gate=budget_proof,
        exact_stage_argv=[dict(name=name,path=str(path),argv=argv,timeout_seconds=timeout)
                          for name,path,argv,timeout in stages],
        native_executed=False,compiler_executed=False,Torch_executed=False,
        actual_reference_collected=False,runtime_qualified=False,
        old_native_qualification_transferred=False,complete_3104_qualified=False,
        historical2492_prestate_identity_claimed=False,
        full_pytorch_rewrite_complete=False,public_qualification="HOLD")



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    report = source_check()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(common.canonical(report)+"\n")
    print(common.canonical({key:report[key] for key in
        ("status","functions","units","native_executed","public_qualification")}))


if __name__ == "__main__":
    main()
