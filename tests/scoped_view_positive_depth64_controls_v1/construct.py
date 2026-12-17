"""Materialize complete parent88 and successor16 producers with whole original source inverses."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON_SHA = "61af65226fd3bb66666c4fc8921ef86d62e8bbf7b316417d8570579b61fc86f7"
LEDGER_SHA = "4d5470c96e5fcf3dbc26a2ad02e510f7bc9041644873d001a1c6bd23cdffca83"
_raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != COMMON_SHA:
    raise AssertionError("whole constructor common source")
_spec = importlib.util.spec_from_file_location("scope_constructor_common", HERE / "common.py")
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(HERE / "common.py"), "exec", dont_inherit=True, optimize=0), common.__dict__)
need = common.need


def definition(text, qualified):
    scope = ast.parse(text)
    for part in qualified.split("."):
        found = []
        def visit(node):
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    if child.name == part:
                        found.append(child)
                else:
                    visit(child)
        visit(scope)
        need(len(found) == 1, "one complete lexical definition in its immediate scope: " + qualified)
        scope = found[0]
    need(isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef)), "complete callable definition")
    return "".join(text.splitlines(keepends=True)[scope.lineno - 1:scope.end_lineno])


def inverse(original, record):
    need(original.isascii(), "literal position journal uses complete ASCII source")
    current = original
    states = []
    for edit in record["edits"]:
        need(common.byte_identity(current.encode()) == edit["input"]
             and current.count(edit["before"]) == edit["count"] > 0,
             "whole input and exact literal edit population")
        at, positions = 0, []
        for _ in range(edit["count"]):
            at = current.index(edit["before"], at)
            current = current[:at] + edit["after"] + current[at + len(edit["before"]):]
            positions.append(at)
            at += len(edit["after"])
        need(positions == edit["positions"] and common.byte_identity(current.encode()) == edit["output"],
             "every actual replacement position and whole stage output")
        states.append(edit)
    need(common.byte_identity(current.encode()) == record["current"], "entire derived producer identity")
    positional = current
    for edit in reversed(states):
        need(common.byte_identity(positional.encode()) == edit["output"], "whole inverse stage output")
        for at in reversed(edit["positions"]):
            need(positional[at:at + len(edit["after"])] == edit["after"],
                 "exact whole replacement bytes at each recorded position")
            positional = positional[:at] + edit["before"] + positional[at + len(edit["after"]):]
        need(common.byte_identity(positional.encode()) == edit["input"], "whole positional inverse input")
    global_inverse = current
    for edit in reversed(states):
        need(global_inverse.count(edit["after"]) == edit["count"], "exact whole global inverse population")
        global_inverse = global_inverse.replace(edit["after"], edit["before"])
    need(positional == global_inverse == original, "entire original producer recovered by both full inverses")
    return current


def derive(profile):
    need(profile in ("parent88", "candidate16"), "one distinct original or successor input scope")
    ledger_raw = (HERE / "producer-edits.json").read_bytes()
    need(common.sha(ledger_raw) == LEDGER_SHA, "complete frozen producer source ledger")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.scoped-positive64.complete-original88-producer-derivations.v1"
         and ledger["old_qualification_transferred"] is False
         and ledger["old88_numerical_inputs_and_all_original_gates_preserved_in_parent_profile"] is True,
         "honest current source-only receiving ledger")
    records = ledger["profiles"][profile]
    need(len(records) == 28, "all twenty-eight original physical producer files")
    files, originals, bodies = {}, {}, {}
    for name, record in records.items():
        path = ROOT / record["original_path"]
        raw = path.read_bytes()
        need(common.byte_identity(raw) == record["original"]
             and common.ORIGINAL_PINS[record["original_path"]] == record["original"]["sha256"],
             "entire fixed original producer bytes")
        text = raw.decode()
        if "original_text" in record:
            need(text == record["original_text"], "complete original before-image retained")
        current = inverse(text, record)
        if name.endswith(".py"):
            compile(text, str(path), "exec", dont_inherit=True, optimize=0)
            compile(current, str(HERE / "projected" / profile / name), "exec", dont_inherit=True, optimize=0)
            checks = {}
            for body in record["preserved_complete_definitions"]:
                before = definition(text, body["name"])
                after = definition(current, body["name"])
                need(before == after and common.byte_identity(before.encode())
                     == {key:body[key] for key in ("bytes","sha256")},
                     "every complete protected original callable: " + name + ":" + body["name"])
                checks[body["name"]] = common.byte_identity(before.encode())
            bodies[name] = checks
        files[name] = current.encode()
        originals[name] = record["original"]
    config = dict(schema="heptatorch.scoped-positive64.controls-configuration.v1",
                  profile=profile, repository_root=str(ROOT))
    files["configuration.json"] = (common.canonical(config) + "\n").encode()
    facts = {name:common.byte_identity(raw) for name,raw in files.items()}
    proof = dict(schema="heptatorch.scoped-positive64.complete-control-producer-admission.v1",
        status="SOURCE_ONLY_ALL_ORIGINAL_PRODUCERS_AND_COMPLETE_CURRENT_INVERSES",
        profile=profile, original_files=originals, current_files=facts,
        source_ledger=common.byte_identity(ledger_raw), constructor=common.identity(__file__),
        common=common.identity(HERE / "common.py"), preserved_complete_definitions=bodies,
        whole_forward_and_recorded_position_and_global_inverses=True,
        original88_numerical_population_preserved=(profile == "parent88"),
        declared_original_input_cases=88 if profile == "parent88" else 16,
        source_only=True, runtime_qualified=False, old_qualification_transferred=False)
    return files, proof


def validate(directory):
    directory = Path(directory).resolve(strict=True)
    config = json.loads((directory / "configuration.json").read_bytes())
    need(config == dict(schema="heptatorch.scoped-positive64.controls-configuration.v1",
                        profile=config["profile"], repository_root=str(ROOT)),
         "actual generated producer belongs to this complete current source root")
    files, proof = derive(config["profile"])
    actual = {str(path.relative_to(directory)):common.identity(path)
              for path in sorted(directory.rglob("*")) if path.is_file()}
    need(actual == proof["current_files"], "complete actual generated producer population")
    for name, raw in files.items():
        need((directory / name).read_bytes() == raw, "entire generated producer byte comparison")
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("parent88", "candidate16"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "assertion-enabled isolated complete source constructor")
    output = args.output.absolute()
    need(output == output.resolve(), "canonical fresh output")
    output.mkdir(parents=True, exist_ok=False)
    files, proof = derive(args.profile)
    producer = output / "producer"
    for name, raw in files.items():
        path = producer / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
    need(validate(producer) == proof, "complete actually written source independently reread")
    common.dump(output / "source-admission.json", proof)
    print(common.canonical(proof))


if __name__ == "__main__":
    main()
