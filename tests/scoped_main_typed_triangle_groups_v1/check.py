#!/usr/bin/env python3
"""Admit all194 original sessions, full3104 reference, resource12, unactivated8 and exact typed2877 sources."""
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
if hashlib.sha256(_raw).hexdigest() != "384f49f24c58b0fdbc2ce9bbca1063fce1fee9751779ab1d85569417ab3fe6bf":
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
    need(ledger["schema"] == "heptatorch.scoped-main-typed-triangle.groups-source-edits.v1"
         and ledger["original_numerical_expected_results_changed"] is False
         and ledger["host_request_version_translation"] is False,
         "whole source derivations with unchanged actual requests and expected results")
    wanted = {"common.py", "cold_binding.py", "native_admission.py", "binding.py",
              "plan.py", "native.py", "replay.py", "reference.py", "resources.py", "negative.py",
              "transport.py", "custody.py", "launch.py", "groups.py", "qualify.py", "check.py"}
    need({row["path"] for row in ledger["whole_sources"]}
         == {(HERE/name).relative_to(ROOT).as_posix() for name in wanted},
         "all sixteen complete physical source ancestor derivations")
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
    need(set(ledger["current_files"]) == set(common.LOCAL_NAMES) - {"contract.json","source-edits.json"},
         "all complete current source identities without circular self pins")
    for name, expected in ledger["current_files"].items():
        inputs.read(HERE/name,expected)
    need(set(ledger["complete_authored_sources"]) == {"physical.py"},
         "one complete new exact-schema physical adapter")
    authored = ledger["complete_authored_sources"]["physical.py"]
    physical_raw = inputs.read(HERE/"physical.py",authored["identity"])
    need(physical_raw == authored["source"].encode("utf-8")
         and complete_definition_inventory(physical_raw) == authored["complete_definitions"],
         "whole authored physical file and every complete actual lexical definition")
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
    need(row["schema"] == "heptatorch.scoped-main-typed-triangle.groups-workflow-edits.v1"
         and row["original_path"] == contract["workflow_original"]
         and row["path"] == contract["workflow_paths"][0],
         "whole original and current seven-job workflow paths")
    before = inputs.read(original_path, contract["fixed_inputs"][contract["workflow_original"]])
    after = inputs.read(current_path)
    need(row["original_text"].encode("utf-8") == before,
         "whole original grouped workflow inverse image equals its physical source")
    result = inverse(before,after,row)
    def jobs(raw):
        text = raw.decode("utf-8")
        section = text[text.index("\njobs:\n")+7:]
        found = list(re.finditer(r"(?m)^  ([a-z][a-z0-9-]*):\n",section))
        need(len(found) == 7,"all seven complete jobs in physical workflow")
        return {item.group(1):section[item.start():found[index+1].start() if index+1<len(found) else len(section)]
                for index,item in enumerate(found)}
    old_jobs,new_jobs = jobs(before),jobs(after)
    expected_jobs = ("cold-reference","group-0","group-1","group-2","group-3","auxiliary","join")
    need(tuple(old_jobs) == tuple(new_jobs) == expected_jobs
         and set(row["complete_jobs"]) == set(expected_jobs),
         "one common cold/reference producer, four whole-session producers, original auxiliaries and one final join")
    need(new_jobs["cold-reference"].count("    if: ${{ false }}\n") == 1,
         "the known first16 native failure keeps the new large native workflow explicitly disabled")
    complete = {}
    for name in expected_jobs:
        old,current = old_jobs[name],new_jobs[name]
        record = row["complete_jobs"][name]
        original_header = old[:old.index("      - name:")]
        current_header = current[:current.index("      - name:")]
        expected_header = (original_header.replace("    runs-on:", "    if: ${{ false }}\n    runs-on:",1)
                           if name == "cold-reference" else original_header)
        need(current_header == expected_header,
             "the complete original job environment, dependency needs and outputs remain unchanged")
        need(identity(old.encode()) == record["original"]
             and identity(current.encode()) == record["current"]
             and old.count("    timeout-minutes: 360\n") == current.count("    timeout-minutes: 360\n") == 1,
             "whole original/current job body and unchanged actual360min deadline")
        originals = re.findall(r"(?m)^      - name: (.+)$",old)
        currents = re.findall(r"(?m)^      - name: (.+)$",current)
        need(originals == record["original_step_names"]
             and currents == record["current_step_names"]
             and len(originals) == len(currents) == len(record["steps"]),
             "every complete original and current step is represented exactly once")
        old_at,current_at,step_proofs = [],[],[]
        for item in record["steps"]:
            first,last = item["original_text"],item["current_text"]
            need(old.count(first) == current.count(last) == 1,
                 "each complete old/current workflow stage occurs once in its own job")
            old_at.append(old.index(first))
            current_at.append(current.index(last))
            step_proofs.append(inverse(first.encode(),last.encode(),item))
        need(old_at == sorted(set(old_at)) and current_at == sorted(set(current_at)),
             "every complete original step keeps its order inside the same job")
        complete[name] = dict(original=record["original"],current=record["current"],
                              complete_step_inverses=step_proofs)
    need([len(row["complete_jobs"][name]["steps"]) for name in expected_jobs] == [24,7,7,7,7,7,11]
         and sum(len(value["steps"]) for value in row["complete_jobs"].values()) == 70
         and row["native_group_timeout_seconds"] == row["pure_group_timeout_seconds"] ==
             row["actual_reference_timeout_seconds"] == 7200
         and row["resource_native_and_pure_timeout_seconds"] == 1800
         and row["auxiliary_native_and_pure_timeout_seconds"] == 600
         and row["complete_original_session_count"] == 194
         and row["original_3104_numerical_population_changed"] is False
         and row["original_native_or_reference_receipts_projected"] is False,
         "all original70 steps,194 complete sessions, private reference and independent process budgets")
    need(set(row["complete_archive_includes"]) >= set(row["original_archive_includes"])
         and row["all_original_archive_selections_retained"] is True
         and row["entire_external_compiler_source_archived"] is True
         and row["complete_original_cold_replacement"] == dict(
             original_images=4,original_units_per_image=44,original_objects=176,original_children=180,
             current_images=2,current_units_per_image=55,current_objects=110,current_children=112,
             original_numerical_qualification_transferred=False),
         "whole archive selection policy and explicitly separate complete current double-cold image contract")
    return dict(**result,complete_jobs=complete,
                complete_archive_includes=row["complete_archive_includes"],
                complete_original_cold_replacement=row["complete_original_cold_replacement"],
                full_current_workflow=identity(after),full_workflow_ledger=identity(inputs.read(ledger_path)))


def physical_source_controls(physical):
    original = dict(bytes=7,sha256="0"*64,mode=0o400,stat=dict(
        st_dev=1,st_ino=2,st_mode=0o100400,st_size=7,st_mtime_ns=3,st_ctime_ns=4))
    restored = physical.clone(original)
    restored["stat"].update(st_dev=5,st_ino=6,st_mtime_ns=7,st_ctime_ns=8)
    before = physical.clone(original)
    expected = dict(bytes=7,sha256="0"*64,mode=0o400)
    need(physical.same_file_map({"file":original},{"file":restored},physical.COLD_STAT,False,"source-control") ==
         {"file":expected} and original == before,
         "declared restored physical differences preserve all whole content/mode fields and the original receipt")
    first,last = physical.clone(original),physical.clone(restored)
    first["stat"]["st_nlink"] = last["stat"]["st_nlink"] = 1
    need(physical.same_file_map({"/root/file":first},{"/root/file":last},physical.INPUT_STAT,True,"input-control") ==
         {"/root/file":expected}, "all seven current stat fields are retained separately from exact content")
    mutations = []
    value = physical.clone(restored); value["bytes"] = True
    mutations.append(("bool-bytes",value))
    value = physical.clone(restored); value["sha256"] = "0"*63
    mutations.append(("short-sha",value))
    value = physical.clone(restored); value["sha256"] = "1"*64
    mutations.append(("different-sha",value))
    value = physical.clone(restored); value["mode"] = 0o500; value["stat"]["st_mode"] = 0o100500
    mutations.append(("different-mode",value))
    value = physical.clone(restored); value["stat"].pop("st_ctime_ns")
    mutations.append(("missing-stat",value))
    value = physical.clone(restored); value["stat"]["unexpected"] = 0
    mutations.append(("extra-stat",value))
    value = physical.clone(restored); value["unexpected"] = 0
    mutations.append(("extra-fact",value))
    value = physical.clone(restored); value["stat"]["st_mode"] = 0o040400
    mutations.append(("directory",value))
    value = physical.clone(restored); value["stat"]["st_size"] = 8
    mutations.append(("size-mismatch",value))
    value = physical.clone(restored); value["stat"]["st_ino"] = 6.0
    mutations.append(("float-inode",value))
    refused = []
    for label,value in mutations:
        try:
            physical.same_file_map({"file":original},{"file":value},physical.COLD_STAT,False,label)
        except ValueError:
            refused.append(label)
        else:
            raise AssertionError("invalid physical source control accepted: "+label)
    for label,rows in (("missing-file",{}),("extra-file",{"file":restored,"other":restored}),
                       ("different-path",{"other":restored}),("traversal",{"../file":restored})):
        try:
            physical.same_file_map({"file":original},rows,physical.COLD_STAT,False,label)
        except ValueError:
            refused.append(label)
        else:
            raise AssertionError("invalid whole file map accepted: "+label)
    linked = physical.clone(last); linked["stat"]["st_nlink"] = 2
    try:
        physical.file_fact(linked,physical.INPUT_STAT,"linked-current")
    except ValueError:
        refused.append("linked-current")
    else:
        raise AssertionError("linked current input accepted")
    reports = {name:dict(report=dict(stat=dict(st_ino=9),Owner=dict(pointer=10),status=7),
                        physical_report=physical.clone(original))
               for name in ("toolchain","linker32","linker16")}
    content = physical.tool_reports(reports,"whole-reports")
    changed = physical.clone(reports)
    changed["toolchain"]["report"]["Owner"]["pointer"] = 11
    changed["linker32"]["report"]["status"] = 1
    changed["linker16"]["report"]["stat"]["st_ino"] = 12
    need(physical.tool_reports(changed,"different-original-report") != content
         and content["toolchain"]["report"] == reports["toolchain"]["report"]
         and content["linker32"]["report"] == reports["linker32"]["report"]
         and content["linker16"]["report"] == reports["linker16"]["report"]
         and original == before and len(refused) == 15,
         "no recursive stat stripping or Owner/error/report projection is accepted")
    return dict(schema="heptatorch.scoped-main-typed-triangle.groups-physical-source-controls.v1",
        accepted_exact_schema_controls=2,rejected_controls=refused,
        all_historical_receipts_unchanged=True,original_report_fields_never_projected=True,
        Owner_pointer_values_never_projected=True,numerical_expectations_never_projected=True,
        source_only=True,native_executed=False,Torch_executed=False)


def source_check(current_module=None):
    current_module = sys.modules[__name__] if current_module is None else current_module
    need(current_module.source_check is source_check and current_module.__file__ == __file__,
         "actual complete source-check module and its own global environment")
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3,12), "unoptimized isolated CPython3.12")
    inputs = common.Inputs()
    contract = inputs.json(HERE / "contract.json")
    need(contract["schema"] == "heptatorch.scoped-main-typed-triangle.groups-contract.v1"
         and contract["candidate"] == dict(bytes=9367458,
             sha256="fbf4f7c377506a0955b6d92794b6587fceffa585b756cf1fbfcb718e27d4b1ab")
         and contract["functions"] == 2877 and contract["units"] == 55
         and contract["native_sessions"] == 194 and contract["native_cases"] == 3104
         and contract["session_chunk"] == 16 and contract["group_count"] == 4
         and contract["group_sessions"] == [49,49,48,48] and contract["group_cases"] == [784,784,768,768]
         and contract["committed_backward_calls"] == 24832
         and contract["typed_backward_calls"] == 18624 and contract["legacy221_backward_calls"] == 6208
         and contract["lifetime_phases"] == 49664
         and contract["observer_corruption_controls_per_native_or_pure"] == 102
         and contract["observer_corruption_phases_per_native_or_pure"] == 2
         and contract["format_controls_per_session"] == 15 and contract["total_format_controls"] == 2910
         and contract["old_domain_refusals"] == 6208 and contract["original217_format_refusals"] == 3104
         and contract["main_native_and_pure_processes"] == 8
         and contract["auxiliary_native_and_pure_processes"] == 4
         and contract["main_activation_frames"] == 194 and contract["resource_activation_frames"] == 12
         and contract["total_activation_frames"] == 206 and contract["unactivated_auxiliary_frames"] == 0
         and contract["resource_sessions"] == 12 and contract["resource_limits"] == [20<<20,128<<20]
         and contract["resource_allocation_failures"] == contract["resource_backward_recoveries"] == 96
         and contract["resource_lifetime_phases"] == 192
         and contract["auxiliary_sessions"] == 8 and contract["auxiliary_typed_backwards"] == 48
         and contract["auxiliary_lifetime_phases"] == 128 and contract["auxiliary_refused_frames"] == 208
         and contract["total_native_children"] == 214
         and contract["native_process_timeout_seconds"] == contract["pure_process_timeout_seconds"] == 7200
         and contract["private_reference_timeout_seconds"] == 7200
         and contract["resource_process_timeout_seconds"] == 1800
         and contract["auxiliary_process_timeout_seconds"] == 600
         and contract["base_collector_timeout_seconds"] == 3600
         and contract["full_reference_cases"] == 3104 and contract["full_reference_backwards"] == 24832
         and contract["full_reference_phases"] == 49664
         and contract["host_request_version_translation"] is False,
         "all original194 indivisible sessions, full3104 reference, resource12 and unactivated8 obligations")
    activation = contract["native_execution_activation"]
    need(activation["enabled"] is False
         and activation["status"] == "HOLD_UNTIL_REPAIRED_EXACT_IMAGE_NATIVE16_SUCCESS"
         and activation["known_failed_run"] == 50107916794
         and activation["known_failed_job"] == 154496840254
         and activation["known_failed_head"] == "cec9cf407c128da3c10651d56e9b0acbaa96cddb"
         and activation["required_candidate"] == contract["candidate"]
         and activation["known_failure_reclassified"] is False
         and activation["source_models_substitute_for_native_success"] is False,
         "full3104 native activation remains explicitly held after the actual same-image first16 failure")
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
    module_names = ("physical","cold_binding","native_admission","binding","plan","native","replay",
                    "reference","resources","negative","transport","custody","launch","groups","qualify")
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
    selections = [plan.select(recipes,group) for group in range(4)]
    controls = plan.controls()
    need(plan.fixtures.cases() == recipes and len(recipes) == 3104
         and [row["selected"]["selected_sessions"] for row in selections] == [49,49,48,48]
         and [row["selected"]["selected_cases"] for row in selections] == [784,784,768,768]
         and sorted(index for row in selections for index in row["selected"]["indices"]) == list(range(3104))
         and sorted(start for row in selections for start in row["selected"]["starts"]) == list(range(0,3104,16))
         and all(row["historical_original2492_partition_retained"] is True
                 and row["actual_production_functions"] == 2877
                 and row["actual_production_source"] == contract["candidate"]
                 and row["entire_original16_case_sessions_preserved"] is True
                 and row["old_native_qualification_transferred"] is False for row in selections)
         and controls["whole_reference_rows_consumed_per_group"] == 3104
         and len(controls["rejected"]) == 7,
         "all194 complete original16-case sessions and four whole3104 reference EOFs")
    physical_controls = physical_source_controls(modules["physical"])
    resources,negative = modules["resources"],modules["negative"]
    resource_rows = resources.resource_population()
    auxiliary_rows = negative.domain_fixtures.cases()
    need(len(resource_rows) == 12 and len(auxiliary_rows) == 8
         and {row["address_limit"] for row in resource_rows} == {20<<20,128<<20}
         and resources.NATIVE_SUCCESS == "PASS_NATIVE_TYPED2877_RESOURCE12_COMPLETE_LIFETIMES"
         and resources.REPLAY_SUCCESS == "PASS_COMPLETE_TYPED2877_RESOURCE12_PHYSICAL_READBACK"
         and negative.NATIVE_SUCCESS == "PASS_NATIVE_TYPED2877_NONCONTIGUOUS8_VALUES_AND_REFUSALS"
         and negative.REPLAY_SUCCESS == "PASS_COMPLETE_TYPED2877_NONCONTIGUOUS8_PHYSICAL_READBACK",
         "whole actual resource12 and unactivated8 source populations retain their distinct native/pure gates")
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
    stages = []
    for group in range(4):
        planned = modules["launch"].stages(ordinary/"cold/native-pair/a/native/heptatorch",
            ordinary/"cold/native-pair/result.json",ordinary/"evidence/typed-reference/observed",
            ordinary/("group-"+str(group)),ordinary/"evidence/domain-reference/observed","group",group)
        need([row[0] for row in planned] == ["native","replay"]
             and [row[3] for row in planned] == [7200,7200]
             and [row[1] for row in planned] == [HERE/"native.py",HERE/"replay.py"]
             and all(row[2][-2:] == ["--group-index",str(group)] for row in planned),
             "whole two original7200 processes for this complete selected group")
        stages.extend(planned)
    auxiliary_stages = modules["launch"].stages(ordinary/"cold/native-pair/a/native/heptatorch",
        ordinary/"cold/native-pair/result.json",ordinary/"evidence/typed-reference/observed",
        ordinary/"auxiliary",ordinary/"evidence/domain-reference/observed","auxiliary")
    need([row[0] for row in auxiliary_stages] ==
             ["negative-native","negative-replay","resources-native","resources-replay"]
         and [row[3] for row in auxiliary_stages] == [600,600,1800,1800]
         and [row[1] for row in auxiliary_stages] ==
             [HERE/"negative.py",HERE/"negative.py",HERE/"resources.py",HERE/"resources.py"],
         "all four original auxiliary numerical/physical stages retain their own strict deadlines")
    stages.extend(auxiliary_stages)
    need(common.source_inventory() == before,"every fixed/current source and workflow byte remains unchanged")
    inputs.finish()
    return dict(schema="heptatorch.scoped-main-typed-triangle.groups-source-check.v1",
        status="PASS_COMPLETE_TYPED2877_FULL3104_GROUPS_SOURCE_ONLY",
        candidate=contract["candidate"],functions=2877,units=55,
        application_sources=before,complete_original_source_gate=original_proof,
        complete_actual_recursive_producer_inventory=producer_inventory,
        complete_physical_derivations=derivations,complete_workflow_derivation=workflow,
        complete_actual_module_code=codes,actual_original_numerical_predicates=census,
        actual_native_entry_predicates=entry,complete_original3104_coverage=program.fixtures.coverage(recipes),
        complete_original_session_selections=selections,source_selection_controls=controls,
        complete_physical_source_controls=physical_controls,
        native_execution_activation=activation,
        complete_resource_population=resource_rows,complete_unactivated_auxiliary_population=auxiliary_rows,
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
