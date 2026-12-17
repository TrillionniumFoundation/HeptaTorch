#!/usr/bin/env python3
"""Admit the complete main2817 application sources and both actual cold builds."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "6ee44df1f504c408b2993cf02a5826aacbf8bcc6dff4ed7a0324687ebe5a6e01":
    raise AssertionError("complete main2817 application common source")
_spec = importlib.util.spec_from_file_location("main2817_application_check_common",_path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(_path),"exec",dont_inherit=True,optimize=0),common.__dict__)
need = common.need


def qualified(raw):
    lines = raw.splitlines(keepends=True)
    result = {}
    def visit(nodes, parents):
        for node in nodes:
            if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                name = ".".join([*parents,node.name])
                first = min([node.lineno]+[item.lineno for item in node.decorator_list])
                body = b"".join(lines[first-1:node.end_lineno])
                need(name not in result, "unique complete qualified source definition")
                result[name] = body
                visit(node.body,[*parents,node.name])
    visit(ast.parse(raw).body,[])
    return result


def positions(raw, part):
    need(part, "nonempty full source edit")
    result, at = [], 0
    while True:
        at = raw.find(part,at)
        if at < 0:
            return result
        result.append(at)
        at += len(part)


def inverse(row, inputs):
    original = inputs.read(common.ROOT/row["original_path"],row["original"])
    current = inputs.read(common.ROOT/row["current_path"],row["current"])
    need(original == row["original_text"].encode("utf-8"),
         "whole immutable physical parent equals complete retained inverse origin")
    state = original
    for edit in row["edits"]:
        before, after = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(common.identity(state) == edit["input"]
             and positions(state,before) == edit["positions_before"]
             and len(edit["positions_before"]) == edit["count"] == 1,
             "every entire source edit input and exact original position")
        state = state.replace(before,after)
        need(common.identity(state) == edit["output"]
             and positions(state,after) == edit["positions_after"]
             and len(edit["positions_after"]) == 1,
             "every complete source edit output and exact current position")
    need(state == current, "complete source forward replay")
    positioned = global_inverse = current
    for edit in reversed(row["edits"]):
        before, after = edit["before"].encode("utf-8"),edit["after"].encode("utf-8")
        need(common.identity(positioned) == common.identity(global_inverse) == edit["output"]
             and positions(positioned,after) == edit["positions_after"]
             and positions(global_inverse,after) == edit["positions_after"],
             "complete independent reverse stage and all current occurrences")
        at, = edit["positions_after"]
        need(positioned[at:at+len(after)] == after, "whole positioned inverse replacement")
        positioned = positioned[:at]+before+positioned[at+len(after):]
        global_inverse = global_inverse.replace(after,before)
        need(common.identity(positioned) == common.identity(global_inverse) == edit["input"],
             "complete positioned and global inverse identities")
    need(positioned == global_inverse == original, "entire immutable physical parent recovered twice")
    old, new = qualified(original), qualified(current)
    protected = {}
    for item in row["preserved_complete_definitions"]:
        old_body, new_body = old[item["original_name"]],new[item["current_name"]]
        need(old_body == new_body == item["body"].encode("utf-8")
             and common.identity(old_body) == item["identity"],
             "whole decorated original definition preserved without a missing line")
        protected[item["current_name"]] = item["identity"]
    need({name:common.identity(body) for name,body in old.items()} == row["original_definitions"]
         and {name:common.identity(body) for name,body in new.items()} == row["current_definitions"],
         "all original and current qualified definitions including classes and decorators")
    return dict(original_path=row["original_path"],original=row["original"],
        current_path=row["current_path"],current=row["current"],
        whole_edits=len(row["edits"]),whole_forward=True,whole_position_inverse=True,
        whole_global_inverse=True,complete_protected_definitions=protected,
        complete_original_definitions=row["original_definitions"],
        complete_current_definitions=row["current_definitions"])


def source_controls(models, inputs, contract):
    controls = models["controls"]
    need(controls["schema"] == "heptatorch.main2817.coexist225.application-control-source-proof.v1"
         and controls["candidate"] == contract["candidate"]
         and controls["native_executed"] is controls["Python_executed"]
             is controls["Torch_executed"] is False,
         "source-only controls remain distinct from actual production application")
    expected = {value["path"]:{key:value[key] for key in ("bytes","sha256")}
                for value in common.MODEL_INPUTS.values()}
    need(len(controls["source_model_inputs"]) == 4
         and {row["path"]:{key:row[key] for key in ("bytes","sha256")}
              for row in controls["source_model_inputs"]} == expected,
         "every complete original frozen source-model input")
    need(common.identity(controls["complete_model"].encode()) == controls["complete_model_identity"],
         "whole retained source interpreter driver, not an outcome-only summary")
    source = inputs.json(common.ROOT/"tools/current_runtime/scoped_common2778_coexist225_v1/source-edits.json")
    need(source["current"] == contract["candidate"] and source["functions"] == 2817,
         "same complete immutable 2817 source derivation")
    names = {"clone_state","entry","native_targeted_grad_commit_error",
        "native_targeted_grad_error_single_request","native_targeted_grad_error_clear_reply",
        "reply_error","frame_valid","state_header","init_state","object_size"}
    need(set(controls["complete_HIA_bodies"]) == names, "all ten exact actual HIA control and Owner helper bodies")
    facts = {}
    for name,item in controls["complete_HIA_bodies"].items():
        raw = item["body"].encode()
        fact = common.identity(raw)
        need(fact == {key:item[key] for key in ("bytes","sha256")},
             "entire source-control function body identity")
        if name in source["complete_changed_functions"]:
            expected_body = source["complete_changed_functions"][name]["after"].encode()
            need(raw == expected_body, "whole changed control body equals actual constructor replacement")
        elif name in source["complete_added_functions"]:
            need(raw == source["complete_added_functions"][name]["body"].encode(),
                 "whole added control body equals actual constructor addition")
        else:
            need(fact == source["unchanged_original_functions"][name],
                 "whole control body equals one exact preserved current function")
        facts[name] = fact
    owner = controls["whole_original_Owner_wrapper"]
    owner_fact = {key:owner[key] for key in ("bytes","sha256")}
    need(inputs.read(common.ROOT/owner["path"],owner_fact) == owner["body"].encode(),
         "entire original production Owner transaction wrapper retained")
    need(controls["contracts"] == contract["source_control_contract"],
         "all original initialization, capacity retry, rollback and no-slicing predicates")
    return dict(complete_HIA_bodies=facts,whole_original_Owner_wrapper=owner_fact,
        complete_initialization=controls["complete_initialization"],
        complete_late_frame_source_report=controls["complete_report"],
        source_interpretation_is_not_native_execution=True)


def source_check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.version_info[:2] == (3,12), "whole isolated fixed CPython3.12 source gate")
    inputs = common.Inputs()
    contract = inputs.json(HERE/"contract.json")
    need(contract["schema"] == "heptatorch.main2817.coexist225.application-contract.v1"
         and contract["functions"] == 2817 and contract["mode"] == 225
         and contract["qualification_scope"] == "explicit_main2817_five_object_lifetime_and_scoped_protocol_only"
         and contract["original_frame_timeout_seconds"] == 120
         and contract["original_exit_timeout_seconds"] == 5
         and contract["source_timeout_seconds"] == 1800
         and contract["worker_timeout_seconds"] == contract["pure_timeout_seconds"]
             == contract["outer_application_timeout_seconds"] == 7200
         and contract["native_qualification_transferred"] is False
         and contract["complete_3104_qualified"] is False
         and contract["triangle_and_backward_qualified"] is False
         and contract["public_qualification"] == "HOLD",
         "whole bounded application contract and every declared original deadline")
    need(set(contract["local_sources"]) == set(common.LOCAL_NAMES)-{"contract.json"},
         "every complete local production source except the externally pinned contract itself")
    for name, fact in contract["local_sources"].items():
        inputs.read(HERE/name,fact)
    ledger = inputs.json(HERE/"source-edits.json")
    need(ledger["schema"] == "heptatorch.main2817.coexist225.application-source-edits.v1"
         and set(ledger["derived"]) == {"common.py","native.py","replay.py"}
         and ledger["scope"] == contract["qualification_scope"],
         "complete original transport adaptation ledger")
    binding = common.load(HERE/"binding.py","main2817_source_binding",contract["local_sources"]["binding.py"])
    expected = binding.source_inputs()
    for mapping in (common.FIXED,
        {value["path"]:{key:value[key] for key in ("bytes","sha256")}
         for value in common.MODEL_INPUTS.values()},
        {row["original_path"]:row["original"] for row in ledger["derived"].values()}):
        for path,fact in mapping.items():
            need(path not in expected or expected[path] == fact,
                 "one immutable identity across complete source dependency closure")
            expected[path] = fact
    need(expected == contract["fixed_inputs"],
         "complete cold source ancestry, original framework, three whole parents and all four models")
    for path,fact in expected.items():
        inputs.read(common.ROOT/path,fact)
    inverses = {name:inverse(row,inputs) for name,row in ledger["derived"].items()}
    cross = []
    for row in ledger["cross_source_preserved_definitions"]:
        old_raw = inputs.read(common.ROOT/row["original_path"],expected[row["original_path"]])
        new_raw = inputs.read(common.ROOT/row["current_path"])
        old_body = qualified(old_raw)[row["original_name"]]
        new_body = qualified(new_raw)[row["current_name"]]
        need(old_body == new_body == row["body"].encode()
             and common.identity(new_body) == row["identity"],
             "complete decorated parser definition retained across the native/pure source boundary")
        cross.append({key:row[key] for key in ("original_path","current_path","original_name","current_name","identity")})
    need(set(ledger["authored_files"]) == set(common.LOCAL_NAMES)-{
        "common.py","native.py","replay.py","source-edits.json","contract.json"},
        "all independently authored application source files are fully accounted")
    for name,row in ledger["authored_files"].items():
        raw = inputs.read(HERE/name,row["identity"])
        if name.endswith(".py"):
            need({key:common.identity(body) for key,body in qualified(raw).items()} == row["definitions"],
                 "all complete authored qualified definitions")
    sources = common.source_inventory()
    preflight = dict(application_sources=sources)
    loaded = {name[:-3]:common.application_module(name[:-3],preflight,"main2817_checked_"+name[:-3])
              for name in common.LOCAL_NAMES if name.endswith(".py") and name != "check.py"}
    loaded["check"] = types.SimpleNamespace(**globals())
    code = common.actual_modules(loaded,preflight)
    original,wire,cas,supervisor = common.framework()
    original_modules = dict(original_runner=original,wire=wire,owner_transport=wire.transport,
                            owner_cas=cas,supervisor=supervisor)
    original_code = common.actual_modules(original_modules,preflight)
    for path in common.FIXED:
        compile(inputs.read(common.ROOT/path),str(common.ROOT/path),"exec",dont_inherit=True,optimize=0)
    cases = loaded["cases"]
    models = common.models()
    controls = source_controls(models,inputs,contract)
    population = cases.population(models)
    counts = cases.counts(models)
    need(counts == contract["population"] and len(population) == 136,
         "entire recipe-only population including all 15 protocol and one late-frame control")
    need(loaded["native"].TrackedRunner.call is loaded["native"].ORIGINAL.Runner.call
         and loaded["native"].TrackedRunner.finish is loaded["native"].ORIGINAL.Runner.finish,
         "whole original public call and finish methods are the actual inherited methods")
    need(common.source_inventory() == sources
         and common.actual_modules(loaded,preflight) == code
         and common.actual_modules(original_modules,preflight) == original_code,
         "all source bytes and every actual compiled CodeType are unchanged")
    inputs.finish()
    return dict(schema="heptatorch.main2817.coexist225.application-source-check.v1",
        status="PASS_COMPLETE_MAIN2817_APPLICATION_SOURCES_ONLY",
        complete_fixed_inputs=expected,complete_local_sources=contract["local_sources"],
        complete_source_contract=common.identity(inputs.read(HERE/"contract.json")),
        complete_source_ledger=common.identity(inputs.read(HERE/"source-edits.json")),
        complete_receiving_inverses=inverses,complete_cross_source_definitions=cross,
        complete_actual_application_code=code,complete_actual_original_framework_code=original_code,
        complete_source_controls=controls,complete_population=counts,complete_specifications=population,
        Python_syntax_compiled=True,native_executed=False,Torch_executed=False,
        complete_3104_qualified=False,triangle_and_backward_qualified=False,public_qualification="HOLD")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("cold-root","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    cold_root = args.cold_root.resolve(strict=True)
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists()
         and output == cold_root/"native-pair/application-source-preflight.json",
         "fresh independent full application preflight under the complete cold archive root")
    before = source_check()
    sources = common.source_inventory()
    binding = common.load(HERE/"binding.py","main2817_preflight_binding",
        sources[(HERE/"binding.py").relative_to(common.ROOT).as_posix()])
    proof = binding.admit(cold_root)
    need(source_check() == before and common.source_inventory() == sources,
         "entire source gate repeated after complete actual cold admission")
    report = dict(schema="heptatorch.main2817.coexist225.application-source-preflight.v1",
        status="PASS_COMPLETE_MAIN2817_APPLICATION_SOURCE_AND_COLD_ADMISSION",
        cold_root=str(cold_root),runtime=proof["runtime"],runtime_identity=proof["native"],
        runtime_stat=proof["runtime_stat"],application_sources=sources,
        complete_application_source_check=before,complete_cold_admission=proof,
        native_application_executed=False,Torch_executed=False,
        complete_3104_qualified=False,triangle_and_backward_qualified=False,public_qualification="HOLD")
    output.parent.mkdir(parents=True,exist_ok=True)
    common.write_json(output,report)
    print(common.canonical(dict(status=report["status"],
        source=proof["source"],native=proof["native"],functions=2817,
        complete_population=before["complete_population"],native_application_executed=False,
        public_qualification="HOLD")))


if __name__ == "__main__":
    main()
