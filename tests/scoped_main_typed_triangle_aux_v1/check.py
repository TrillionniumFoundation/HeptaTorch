#!/usr/bin/env python3
"""Complete original auxiliary source and current typed2877 receiving proof; execute no HIA or Torch."""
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
if hashlib.sha256(_raw).hexdigest() != "462a42e9626f9c15dab8b1be43efbc3aaa4c211dd5e7f2882885354407504a8f":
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
    need(ledger["schema"] == "heptatorch.scoped-main-typed-triangle.auxiliary-source-edits.v1"
         and ledger["original_numerical_expected_results_changed"] is False
         and ledger["host_request_version_translation"] is False,
         "whole source derivations with unchanged actual requests and expected results")
    wanted = {"common.py", "cold_binding.py", "native.py", "negative.py"}
    need({row["path"] for row in ledger["whole_sources"]}
         == {(HERE/name).relative_to(ROOT).as_posix() for name in wanted},
         "all four complete physical ancestor derivations")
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
    need(row["schema"] == "heptatorch.scoped-main-typed-triangle.auxiliary-workflow-edits.v1"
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
         and len(re.findall(rb"(?m)^      -(?:\n| name:)",after)) == 20
         and before.count(b"    timeout-minutes: 360\n") == after.count(b"    timeout-minutes: 360\n") == 1,
         "all eleven original complete cold stages retain order inside the exact twenty-stage360min job")
    reference_workflow = inputs.read(ROOT/contract["reference_workflow_original"],
                                    contract["fixed_inputs"][contract["reference_workflow_original"]])
    need(len(row["complete_original_reference_steps"]) == 6,
         "all four original private reference stages and both complete post-auxiliary custody repetitions")
    reference_steps = []
    for item in row["complete_original_reference_steps"]:
        original_step,current_step = item["original_text"].encode(),item["current_text"].encode()
        need(original_step in reference_workflow and current_step in after,
             "whole actual physical original and current private reference step")
        reference_steps.append(inverse(original_step,current_step,item))
    need(len(row["complete_original_cold_steps"]) == 11
         and row["original_job_timeout_minutes"] == row["current_job_timeout_minutes"] == 360
         and row["original_native_auxiliary_timeout_seconds"] == 600
         and row["original_pure_auxiliary_timeout_seconds"] == 600
         and row["original_private_reference_timeout_seconds"] == 3600,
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
         "the actual complete source-check module and its own global environment")
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3,12), "unoptimized isolated CPython3.12")
    inputs = common.Inputs()
    contract = inputs.json(HERE / "contract.json")
    need(contract["schema"] == "heptatorch.scoped-main-typed-triangle.auxiliary-contract.v1"
         and contract["candidate"] == dict(bytes=9367458,
             sha256="fbf4f7c377506a0955b6d92794b6587fceffa585b756cf1fbfcb718e27d4b1ab")
         and contract["functions"] == 2877 and contract["units"] == 55
         and contract["native_sessions"] == 8
         and contract["original_inputs"] == contract["nonuniform_companion_inputs"] == 4
         and contract["committed_backward_calls"] == 48
         and contract["lifetime_phases"] == 128 and contract["refused_frames"] == 208
         and contract["observer_corruption_controls_per_process"] == 102
         and contract["observer_corruption_phases_per_process"] == 2
         and contract["native_and_pure_processes"] == 2
         and contract["explicit_activation_frames"] == 0
         and contract["late_invalid_status"] == 7
         and contract["native_process_timeout_seconds"] == 600
         and contract["pure_process_timeout_seconds"] == 600
         and contract["private_reference_timeout_seconds"] == 3600
         and contract["host_request_version_translation"] is False,
         "all exact original auxiliary inputs, counters, statuses and process limits")
    need({path.name for path in HERE.iterdir() if path.is_file()} == set(common.LOCAL_NAMES)
         and set(contract["local_inputs"]) == set(common.LOCAL_NAMES) - {"contract.json"},
         "every physical receiving file and every cycle-free complete local pin")
    before = common.source_inventory()
    for relative, fact in before.items():
        raw = inputs.read(ROOT / relative, fact)
        if relative.endswith(".py"):
            compile(raw,str(ROOT/relative),"exec",dont_inherit=True,optimize=0)
    ledger = inputs.json(HERE / "source-edits.json")
    derivations = physical_derivations(inputs,ledger)
    repair = ledger["authored_source_repair"]
    need(repair["path"] == (HERE/"check.py").relative_to(ROOT).as_posix()
         and repair["original_ref"] == "307cdedf3d8b4d02f7d1432a6c341af83e3dfe59"
         and repair["original_git_blob"] == "f548c58fb6f926958fa24ea4a53190a42694933c"
         and repair["original"] == dict(bytes=17991,
             sha256="97d9d52639b3d6fdbd74f9bc3448286461feb6c5bc508abb4ae08d05cb33af61"),
         "the complete fixed historical auxiliary source checker before this repair")
    authored_original = repair["original_text"].encode("utf-8")
    authored_current = inputs.read(Path(__file__).resolve())
    authored_proof = inverse(authored_original,authored_current,repair)
    authored_before,authored_after = definitions(authored_original),definitions(authored_current)
    need(set(authored_before) == set(authored_after)
         and all(authored_after[name] == value for name,value in authored_before.items()
                 if name != "source_check")
         and complete_definition_inventory(authored_original) == repair["complete_original_definitions"]
         and complete_definition_inventory(authored_current) == repair["complete_current_definitions"],
         "the whole source-checker inverse and every other complete original definition")
    workflow = workflow_derivation(inputs,contract)
    original_path = ROOT / "tests/typed_triangle_session_groups_v1/source.py"
    original = common.load(original_path,"typed2877_complete_original_auxiliary_source_guard",
        contract["fixed_inputs"][original_path.relative_to(ROOT).as_posix()])
    original_proof = original.check()
    need(original_proof["status"] == "PASS_COMPLETE_EXPLICIT2492_TYPED3104_SESSION_GROUP_SOURCE_ONLY"
         and original_proof["native_executed"] is False and original_proof["Torch_executed"] is False
         and original_proof["public_qualification"] == "HOLD",
         "entire original typed3104 and auxiliary source gate, without native qualification transfer")
    module_names = ("cold_binding", "native_admission", "binding", "native", "negative", "launch", "qualify")
    modules = {}
    codes = {}
    for name in module_names:
        path = HERE / (name + ".py")
        module = common.load(path,"typed2877_auxiliary_actual_"+name,contract["local_inputs"][name+".py"])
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
    negative = modules["negative"]
    recipes = negative.domain_fixtures.cases()
    coverage = negative.domain_fixtures.coverage(recipes)
    need(len(recipes) == 8 and negative.domain_fixtures.population() == negative.population()
         and coverage["original_inputs"] == coverage["companion_inputs"] == 4
         and coverage["backward_calls"] == 48 and coverage["actual_lifetime_phases"] == 128,
         "the unchanged complete original four recipes plus four nonuniform companions")
    original_negative = definitions(inputs.read(ROOT /
        "tests/typed_triangle_session_groups_v1/negative.py"))
    current_negative = definitions(inputs.read(HERE / "negative.py"))
    preserved = ("population","refusal_memory","capture","refuse","domain_memory","execute",
                 "execute.observe","inventory","process_proof")
    need(all(original_negative[name] == current_negative[name] for name in preserved),
         "all complete actual numerical, physical, original late-error and process predicates remain unchanged")
    need(negative.domain_program.invalid() == (221,3,99,0,0,0,0,0),
         "exact original late invalid request, with no host-version or error-code translation")
    actual_census = negative.entry_census(negative)
    memory_type, observer = negative.domain_memory()
    need(negative.program.predicates.code_identity(memory_type.validate_descriptor.__code__)
             == observer["actual_CodeType"],
         "actual complete unchanged foreign descriptor reader")
    ordinary = Path("/ordinary-source-plan")
    stages = modules["launch"].stages(ordinary/"cold/native-pair/a/native/heptatorch",
        ordinary/"cold/native-pair/result.json",ordinary/"evidence/domain-reference/observed",
        ordinary/"auxiliary")
    need([row[0] for row in stages] == ["negative-native","negative-replay"]
         and [row[3] for row in stages] == [600,600]
         and all(row[1] == HERE/"negative.py" for row in stages),
         "exact actual original auxiliary/native and pure entries with unchanged separate600s supervision")
    need(common.source_inventory() == before,
         "every complete fixed/current source and workflow byte remains unchanged")
    inputs.finish()
    return dict(schema="heptatorch.scoped-main-typed-triangle.auxiliary-source-check.v1",
        status="PASS_COMPLETE_TYPED2877_AUXILIARY_SOURCE_ONLY",
        candidate=contract["candidate"],functions=2877,units=55,
        application_sources=before,complete_original_source_gate=original_proof,
        complete_actual_recursive_producer_inventory=producer_inventory,
        complete_authored_source_repair=authored_proof,
        complete_physical_derivations=derivations,complete_workflow_derivation=workflow,
        complete_actual_module_code=codes,actual_auxiliary_predicates=actual_census,
        complete_current_domain_observer=observer,complete_population=recipes,coverage=coverage,
        preserved_complete_original_auxiliary_definitions=list(preserved),
        exact_stage_argv=[dict(name=name,path=str(path),argv=argv,timeout_seconds=timeout)
                          for name,path,argv,timeout in stages],
        old_actual2492_failure_reclassified=False,original_late_invalid_status=7,
        native_executed=False,compiler_executed=False,Torch_executed=False,
        runtime_qualified=False,old_native_qualification_transferred=False,
        complete_3104_qualified=False,full_pytorch_rewrite_complete=False,public_qualification="HOLD")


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
