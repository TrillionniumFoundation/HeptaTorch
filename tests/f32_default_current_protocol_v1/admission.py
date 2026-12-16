#!/usr/bin/env python3
"""Admit the whole2454 cold pair for an independent unchanged legacy720 default route."""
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
RECEIVER_PATH = "tests/f32_explicit_wire_modes_v1/admission.py"
RECEIVER_IDENTITY = {"bytes":33689,"sha256":"3176f919304228dc978b225bfa02547a633161a14963901ece84fc59b6aac7c2"}
DERIVATION_PARENT = "tests/f32_explicit_factory_modes_v1"
DERIVATION_PARENTS = {
    "native.py": {
        "bytes": 8596,
        "sha256": "f7c3be83e039ebf079ddfbbc8ad51b80ab5545b9270cf292ba36d5856cccf615"
    },
    "replay.py": {
        "bytes": 9863,
        "sha256": "aa3fc8ea30428a6bc3742c8caeb04a4187c0d5e8f4ee6806594b89940b2d1045"
    },
    "negative.py": {
        "bytes": 4521,
        "sha256": "a466978d1690d58ac24624a2b3cca3520e4fdff743519ad511123f35ff33dc07"
    },
    "launch.py": {
        "bytes": 5407,
        "sha256": "c7bba94a4855bfe4cff3c673c0fae858e4fc3d2677b30e557ba11b08ee42d7b3"
    },
    "qualify.py": {
        "bytes": 27236,
        "sha256": "a92996b839f7bdcdab93600be83c29c0da9c73d1d73fb007b9aafb8bf297f904"
    }
}
CURRENT_FILES = ("admission.py", "native.py", "replay.py", "negative.py",
                 "launch.py", "qualify.py", "qualification-edits.json", "README.md")
CODE_FILES = ("admission.py", "native.py", "replay.py", "negative.py", "launch.py", "qualify.py")
WORKFLOW_PATH = ".github/workflows/hia-f32-default-current-protocol720.yml"
WORKFLOW_PARENT = ".github/workflows/hia-f32-explicit-wire-modes720.yml"
WORKFLOW_PARENT_IDENTITY = {"bytes":43048,"sha256":"028a8dab3553d29665b3bc97038cd7fb86a37a642e2482660ffeda2e8f083ca1"}
WORKFLOW_LEDGER = "reports/f32_default_current_protocol_v1/workflow-edits.json"


def need(ok, reason):
    if not ok:
        raise ValueError("default720 current protocol admission: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


_receiver_path = ROOT / RECEIVER_PATH
_receiver_raw = _receiver_path.read_bytes()
need(identity(_receiver_raw) == RECEIVER_IDENTITY, "whole current2454 source/build receiver")
_receiver_spec = importlib.util.spec_from_file_location("default720_whole2454_build_receiver", _receiver_path)
receiver = importlib.util.module_from_spec(_receiver_spec)
exec(compile(_receiver_raw, str(_receiver_path), "exec", dont_inherit=True, optimize=0), receiver.__dict__)
need(_receiver_path.read_bytes() == _receiver_raw, "whole receiver remains unchanged")
lifecycle, derivation = receiver.lifecycle, receiver.derivation
load, load_fixed = receiver.load, receiver.load_fixed
complete_read, sha = receiver.complete_read, receiver.sha
completed, current_binding = receiver.completed, receiver.current_binding
ORIGINAL_PINS, DEFAULT_MODE = receiver.ORIGINAL_PINS, receiver.DEFAULT_MODE
FUNCTIONS, CURRENT, PARENT = receiver.FUNCTIONS, receiver.CURRENT, receiver.PARENT
admit = receiver.admit
bind = admit
current_controls = load_fixed("tests/f32_current_protocol_controls_v1/controls.py",
                              "default720_current60011_protocol_controls")


def complete_inverse(original, current, edits):
    forward, journal = original, []
    for edit in edits:
        need(set(edit) == {"before", "after", "count"}, "complete explicit source edit fields")
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(before and after and before != after and type(count) is int and count > 0
             and forward.count(before) == count, "exact positive complete-source edit multiplicity")
        positions, cursor = [], 0
        for index in range(count):
            at = forward.index(before, cursor)
            positions.append(at + index * (len(after) - len(before)))
            cursor = at + len(before)
        journal.append((before, after, count, positions))
        forward = forward.replace(before, after)
    need(forward == current, "every current source byte reconstructed")
    positional, global_reverse = current, current
    for before, after, count, positions in reversed(journal):
        for at in reversed(positions):
            need(positional[at:at + len(after)] == after, "exact complete inverse span")
            positional = positional[:at] + before + positional[at + len(after):]
        need(global_reverse.count(after) == count, "whole-source global inverse multiplicity")
        global_reverse = global_reverse.replace(after, before)
    need(positional == global_reverse == original, "every original byte restored twice")
    return dict(complete_forward=True, complete_position_inverse=True,
                complete_global_inverse=True, edits=len(edits))


def qualification_source_inverses():
    ledger_path = HERE / "qualification-edits.json"
    ledger_raw, ledger_mode = complete_read(ledger_path)
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.f32-default-current-protocol.complete-source-inverse.v1"
         and ledger["original_namespace"] == DERIVATION_PARENT
         and ledger["current_namespace"] == HERE.relative_to(ROOT).as_posix()
         and set(ledger["derived"]) == set(DERIVATION_PARENTS)
         and set(ledger["authored"]) == {"admission.py", "README.md"}
         and ledger["native_HIA_changed"] is False
         and ledger["original_failure_reclassified"] is False,
         "whole new namespace source census and unchanged native semantics")
    derived = {}
    for name, expected in DERIVATION_PARENTS.items():
        old_path, new_path = ROOT / DERIVATION_PARENT / name, HERE / name
        original, old_mode = complete_read(old_path)
        current, new_mode = complete_read(new_path)
        row = ledger["derived"][name]
        need(identity(original) == row["original"] == expected
             and identity(current) == row["derived"], "whole frozen and current source identities")
        inverse = complete_inverse(original, current, row["edits"])
        old_defs, new_defs = derivation.definitions(original), derivation.definitions(current)
        changed = {key for key in old_defs if old_defs[key] != new_defs.get(key)}
        added = set(new_defs) - set(old_defs)
        need(set(old_defs) <= set(new_defs) and changed == set(row["changed_definitions"])
             and added == set(row["added_definitions"])
             and set(row["protected_definitions"]) == set(old_defs) - changed,
             "complete declared original and new definition populations")
        for key, fact in row["protected_definitions"].items():
            need(old_defs[key] == new_defs[key] and identity(new_defs[key].encode()) == fact,
                 "entire protected original definition: " + name + ":" + key)
        if name == "negative.py":
            need(current == original and not row["edits"], "whole original gradient-corruption program")
        if name == "qualify.py":
            need({"complete_inventory", "workspace_phase_census"} <= set(row["protected_definitions"]),
                 "both complete original inventory and workspace ownership readers retained")
        need(complete_read(old_path) == (original, old_mode)
             and complete_read(new_path) == (current, new_mode), "both whole sources remain unchanged")
        derived[name] = dict(original=expected, current=identity(current),
            changed_definitions=row["changed_definitions"], added_definitions=row["added_definitions"],
            protected_definitions=row["protected_definitions"], **inverse)
    for name, fact in ledger["authored"].items():
        raw, mode = complete_read(HERE / name)
        need(identity(raw) == fact, "whole separately authored source: " + name)
        if name.endswith(".py"):
            ast.parse(raw, filename=str(HERE / name))
        need(complete_read(HERE / name) == (raw, mode), "whole authored source remains unchanged")
    need(complete_read(ledger_path) == (ledger_raw, ledger_mode), "entire source ledger remains unchanged")
    return dict(complete_ledger=identity(ledger_raw), derived=derived, authored=ledger["authored"],
        immutable_original_namespace_preserved=True, native_HIA_changed=False,
        original_failure_reclassified=False, native_executed=False)


def workflow_source_inverse():
    old_path, new_path, ledger_path = ROOT / WORKFLOW_PARENT, ROOT / WORKFLOW_PATH, ROOT / WORKFLOW_LEDGER
    original, old_mode = complete_read(old_path)
    current, new_mode = complete_read(new_path)
    ledger_raw, ledger_mode = complete_read(ledger_path)
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.f32-default-current-protocol.workflow-source-inverse.v1"
         and ledger["original_path"] == WORKFLOW_PARENT and ledger["current_path"] == WORKFLOW_PATH
         and ledger["original"] == identity(original) == WORKFLOW_PARENT_IDENTITY
         and ledger["derived"] == identity(current) and ledger["original_text"].encode() == original,
         "entire original/current workflow and complete inverse source")
    inverse = complete_inverse(original, current, ledger["edits"])
    ledger_source = json.loads((HERE / "qualification-edits.json").read_bytes())
    expected = {str(HERE.relative_to(ROOT) / name): row["derived"]
                for name, row in ledger_source["derived"].items()}
    expected.update({str(HERE.relative_to(ROOT) / name): fact
                     for name, fact in ledger_source["authored"].items()})
    expected[str((HERE / "qualification-edits.json").relative_to(ROOT))] = identity(
        (HERE / "qualification-edits.json").read_bytes())
    matches = re.findall(rb"^          new_default_pins = (\{[^\n]+\})$", current, re.M)
    need(len(matches) == 1 and json.loads(matches[0]) == expected
         and ledger["new_complete_source_pins"] == expected,
         "all eight complete current sources, including the source ledger, pinned once")
    need(ledger["native_HIA_changed"] is ledger["original_failure_reclassified"] is False
         and ledger["independent_default01_reference_required"] is True
         and ledger["legacy57_217_221_requests_preserved"] is True
         and ledger["old_native_replay_negative_deadlines"] == [10800, 10800, 2400]
         and ledger["original_negative_reader_deadline"] == 1800
         and ledger["reference_collector_deadline"] == 3600
         and ledger["job_timeout_minutes"] == 360,
         "unchanged original native, replay, gradient and fresh-reference budgets")
    need(complete_read(old_path) == (original, old_mode)
         and complete_read(new_path) == (current, new_mode)
         and complete_read(ledger_path) == (ledger_raw, ledger_mode), "all complete workflow sources stable")
    return dict(original=identity(original), current=identity(current), ledger=identity(ledger_raw),
        complete_current_source_pins=expected, preserved_steps=ledger["complete_preserved_steps"],
        **inverse)


def frozen_source_inverses():
    return dict(complete_default_current_source_derivations=qualification_source_inverses(),
        complete2454_receiver_and_all_original_source_derivations=receiver.frozen_source_inverses(),
        complete_current_protocol_control_source=current_controls.source_proof(lifecycle),
        complete_current_workflow=workflow_source_inverse())


def frozen_predicates():
    values = receiver.frozen_predicates()
    values["whole2454_source_and_cold_build_receiver"] = derivation.assert_actual_module(receiver)
    values["whole_immutable_default_source_parent"] = derivation.assert_actual_module(receiver.parent_admission)
    values["current60011_protocol_controls"] = derivation.assert_actual_module(current_controls)
    return values


def producer_paths():
    return sorted({*receiver.producer_paths(), ROOT / RECEIVER_PATH,
                   *(HERE / name for name in CURRENT_FILES),
                   ROOT / WORKFLOW_PARENT, ROOT / WORKFLOW_PATH, ROOT / WORKFLOW_LEDGER})


def query_abi(build):
    result = receiver.query_abi(build)
    need(result["old_backward_ABI_preserved"] is True
         and result["no_new_Owner_storage"] is True
         and result["default_factory_mode"] == DEFAULT_MODE
         and result["historical_numerical_qualification_transferred"] is False,
         "whole receiver preserves legacy commands, original Owner layout and explicit default flags")
    return dict(whole_current_image_receiver=result, numerical_route="legacy57-217-221",
        factory_mode=DEFAULT_MODE, original_lifecycle_execute_unchanged=True,
        original_Runner_and_Replay_used_without_mode_adapter=True,
        complete_current_protocol_controls=current_controls.source_proof(lifecycle),
        explicit60012_numerical_qualification_transferred=False)


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated source-only Python -I -S -B")
    proof = frozen_source_inverses()
    ledger = json.loads((HERE / "qualification-edits.json").read_bytes())
    current_facts = {name: row["derived"] for name, row in ledger["derived"].items()}
    current_facts.update(ledger["authored"])
    modules = {}
    for name in CODE_FILES:
        module = load(HERE / name, "default720_complete_source_" + name.replace(".", "_"),
                      current_facts[name]["sha256"])
        modules[name] = derivation.assert_actual_module(module)
        if name == "native.py":
            need(module.execute is module.lifecycle.execute
                 and module.lifecycle is module.admission.lifecycle
                 and module.current_controls is module.admission.current_controls,
                 "the exact unchanged lifecycle executes through its own original Runner")
    inputs = receiver.Inputs()
    for path in producer_paths():
        inputs.read(path)
    complete = inputs.recheck()
    need(frozen_source_inverses() == proof and len(modules) == 6
         and len(derivation.CODE_FIELDS) == 19
         and not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "all complete source inverses, six actual entry modules and nineteen CodeType fields stable")
    return dict(schema="heptatorch.f32-default-current-protocol.source-preflight.v1",
        status="PASS_COMPLETE_DEFAULT720_CURRENT_PROTOCOL_SOURCE_ONLY",
        complete_source_inverses=proof, complete_actual_CodeTypes=modules,
        complete_original_predicates=frozen_predicates(), complete_source_inputs=complete,
        factory_mode=DEFAULT_MODE, cases=720, successful_backwards=4320,
        rolled_back_backward_requests=2160, total_backward_requests=6480,
        phases=12960, sessions=24, rollback_frames=5801,
        actual_backward_interface="legacy57-217-221",
        immutable_original_namespace_preserved=True, native_HIA_changed=False,
        original_failure_reclassified=False, numerical_qualification_transferred=False,
        native_executed=False, Torch_executed=False, public_qualification="HOLD",
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh complete source-preflight output")
    report = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    snapshots = args.output.parent / "default720-complete-source"
    snapshots.mkdir(exist_ok=False)
    for name, fact in report["complete_source_inputs"].items():
        path = Path(name)
        raw, mode = complete_read(path)
        need(identity(raw) == {key: fact[key] for key in ("bytes", "sha256")} and mode == fact["mode"],
             "each complete source and physical mode still matches")
        target = snapshots / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        need(target.read_bytes() == path.read_bytes() == raw, "every original/current source snapshot is whole")
    need(check() == report, "whole source report repeats exactly after all snapshots")
    with args.output.open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: report[key] for key in ("status", "cases", "successful_backwards",
        "rollback_frames", "actual_backward_interface", "native_executed", "Torch_executed",
        "public_qualification")}, sort_keys=True))


if __name__ == "__main__":
    main()
