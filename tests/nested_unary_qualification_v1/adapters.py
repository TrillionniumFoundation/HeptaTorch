#!/usr/bin/env python3
"""Run every original logical230/231 predicate on one fully bound nested logical2371 image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER = HERE / "source-edits.json"
LEDGER_SHA = "6466d49899b80892d075b9574c6261a84bd0c485ec3fff77c452f7a18c36120f"
ADAPTER_SOURCES = (Path(__file__).resolve(), LEDGER, HERE / "binding.py",
    ROOT / "tests/nested_unary_logical_v1/build_binding.py",
    ROOT / "tests/nested_unary_logical_v1/receiver.py",
    ROOT / "tests/nested_unary_logical_v1/receiving-edits.json")
EXPECTED = {str(family) + "-" + name for family in (230, 231)
            for name in ("native.py", "replay.py", "final_gate.py")}
_CACHE = {}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def derive():
    ledger_raw = LEDGER.read_bytes()
    need(identity(ledger_raw)["sha256"] == LEDGER_SHA, "entire explicit logical producer ledger")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.nested-unary-qualification.population-edits.v1"
         and set(ledger["files"]) == EXPECTED, "six complete original native/replay/final producers")
    sources, proofs = {}, {}
    for key, row in ledger["files"].items():
        path = ROOT / row["path"]
        original = path.read_bytes()
        need(identity(original) == row["original"], "entire unchanged original producer: " + key)
        body = original
        for edit in row["edits"]:
            before, after = edit["before"].encode(), edit["after"].encode()
            need(before != after and edit["count"] > 0 and body.count(before) == edit["count"],
                 "exact declared build/module/census source adaptation: " + key)
            body = body.replace(before, after)
        need(identity(body) == row["derived"], "entire exact derived producer: " + key)
        inverse = body
        for edit in reversed(row["edits"]):
            before, after = edit["before"].encode(), edit["after"].encode()
            need(inverse.count(after) == edit["count"], "exact complete producer inverse: " + key)
            inverse = inverse.replace(after, before)
        need(inverse == original and path.read_bytes() == original, "whole original producer recovered and unchanged")
        sources[key] = body
        proofs[key] = dict(path=str(path.resolve()), original=row["original"], derived=row["derived"],
            complete_original_source_inverse=True, edits=row["edits"],
            all_numeric_owner_graph_lifetime_refusal_and_population_predicates_preserved=True)
    support = {}
    for path, expected in ledger["unchanged_support_sources"].items():
        actual = identity((ROOT / path).read_bytes())
        need(actual == expected, "complete unchanged original population and actual reference producer")
        support[str((ROOT / path).resolve())] = actual
    receiver = load(ROOT / "tests/nested_unary_logical_v1/receiver.py",
                    "logical2371_complete_admission_migration")
    _, receiver_proof = receiver.derive()
    for path, fact in receiver_proof["complete_inputs"].items():
        need(identity(Path(path).read_bytes()) == fact, "entire receiving source input unchanged")
        support[path] = fact
    need(LEDGER.read_bytes() == ledger_raw, "entire producer ledger unchanged")
    proof = dict(schema="heptatorch.nested-unary-qualification.population-derivation.v1",
        ledger=identity(ledger_raw), files=proofs, unchanged_support_sources=support,
        complete_original_source_inverses=True, complete_receiver_source_derivation=receiver_proof,
        old_image_evidence_transferred=False)
    return sources, proof


def execute(key, body):
    family, name = key.split("-", 1)
    package = "rankn_logical_reduce230_v1" if family == "230" else "rankn_logical_axes231_v1"
    path = ROOT / "tests" / package / name
    value = types.ModuleType("nested_logical2371_" + key.replace("-", "_").replace(".", "_"))
    value.__file__ = str(path)
    value.ADAPTER_SOURCES = ADAPTER_SOURCES
    value.NATIVE230_FACTORY = native230
    value.NATIVE231_FACTORY = native231
    sys.modules[value.__name__] = value
    exec(compile(body, str(path) + ":complete2371-admission", "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def native230():
    if 230 in _CACHE:
        return _CACHE[230]
    sources, original_proof = derive()
    value = execute("230-native.py", sources["230-native.py"])
    original_bind = value.bind_build

    def complete_bind(directory, binary):
        result = original_bind(directory, binary)
        binder = load(HERE / "binding.py", "logical2371_complete_cold_pair_binding")
        inputs = binder.Inputs()
        current, inverse, admitted_binary, cold = binder.admit_application(directory, inputs)
        need(admitted_binary == binary and result["native"] == current["artifacts"]["heptatorch"]
             and result["native"]["sha256"] == current["native_sha256"]
             and result["source_sha256"] == current["source_sha256"] and result["functions"] == 2371,
             "original full artifact predicates and both entire inherited cold builds bind one image")
        _, proof = derive()
        need(proof == original_proof, "every complete producer inverse unchanged during image admission")
        result.update(complete_two_cold_builds=cold,
            complete_current_artifact_binding=current, complete_current_source_and_reader_inverse=inverse,
            complete_external_build_inputs=inputs.recheck(), original_population_derivation=proof)
        return result

    value.bind_build = complete_bind
    _CACHE[230] = value
    return value


def native231():
    if 231 not in _CACHE:
        sources, _ = derive()
        _CACHE[231] = execute("231-native.py", sources["231-native.py"])
    return _CACHE[231]


def program(family, mode):
    need(family in (230, 231) and mode in ("native", "replay", "final"), "explicit complete logical producer")
    if mode == "native":
        return native230() if family == 230 else native231()
    name = "replay.py" if mode == "replay" else "final_gate.py"
    sources, _ = derive()
    key = str(family) + "-" + name
    return execute(key, sources[key])


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B and complete assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", type=int, choices=(230, 231), required=True)
    parser.add_argument("--mode", choices=("native", "replay", "final"), required=True)
    args, remaining = parser.parse_known_args()
    _, before = derive()
    producer_inputs = {str(path): identity(path.read_bytes()) for path in ADAPTER_SOURCES}
    selected = program(args.family, args.mode)
    sys.argv = [selected.__file__, *remaining]
    try:
        selected.main()
    finally:
        need(derive()[1] == before, "complete original and derived producer populations unchanged")
        need(all(identity(Path(path).read_bytes()) == fact for path, fact in producer_inputs.items()),
             "complete active adapter, ledger and full artifact reader unchanged")


if __name__ == "__main__":
    main()
