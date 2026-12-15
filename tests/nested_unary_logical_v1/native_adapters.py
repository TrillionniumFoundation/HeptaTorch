#!/usr/bin/env python3
"""Execute all original logical predicates with the full seven-dtype population on native2371."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_int32_logical_v1"
LEDGER = ORIGINAL / "native-edits.json"
LEDGER_SHA = "546753a8b670fe83c89d2afdd8dfe0160896db9b881840529f8915ed5781e890"
BINDING = ROOT / "tests/nested_options_int32_unary_v1/binding.py"
BINDING_SHA = "cf64ba2d08f7854bbfd43f69e5e171e5348e1fae62e3ccd9dc6b5105aa8e864b"
EXPECTED = {
    "tests/rankn_int32_logical_v1/observer.py",
    "tests/rankn_int32_logical230_v1/native.py",
    "tests/rankn_int32_logical230_v1/replay.py",
    "tests/rankn_int32_logical231_v1/native.py",
    "tests/rankn_int32_logical231_v1/replay.py",
}
ADAPTER_SOURCES = (
    Path(__file__).resolve(), LEDGER, BINDING, ORIGINAL / "source-edits.json",
    ORIGINAL / "check.py", ORIGINAL / "references.py", ORIGINAL / "observer.py",
    ORIGINAL / "native_adapters.py", ORIGINAL / "native_check.py",
    HERE / "receiver.py", HERE / "receiving-edits.json", HERE / "build_binding.py",
    ROOT / "tests/rankn_tensor/observer.py",
    ROOT / "tests/rankn_logical_reduce230_v1/native.py",
    ROOT / "tests/rankn_logical_reduce230_v1/replay.py",
    ROOT / "tests/rankn_logical_axes231_v1/native.py",
    ROOT / "tests/rankn_logical_axes231_v1/replay.py",
)
_CACHE = {}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def derive():
    ledger_raw = LEDGER.read_bytes()
    need(identity(ledger_raw)["sha256"] == LEDGER_SHA, "entire fixed native source ledger")
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.int32-logical.complete-native-derivations.v1"
         and ledger["functions"] == 2360 and ledger["profile"] == "nestedint32_2360"
         and set(ledger["files"]) == EXPECTED, "all four complete executors and full Owner reader")
    checker = load(ORIGINAL / "check.py", "int32_native_complete_original_recipe_check")
    recipes = checker.check()
    bound, sources, proofs = {}, {}, {}
    def read(path):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        need(bound.setdefault(str(path), identity(raw)) == identity(raw), "whole source unchanged")
        return raw
    for relative, row in ledger["files"].items():
        original_path, current_path = ROOT / row["original_path"], ROOT / relative
        original, current = read(original_path), read(current_path)
        need(identity(original) == row["original"] and identity(current) == row["derived"],
             "entire original and physically retained complete derived file")
        body, offsets = original, []
        for edit in row["edits"]:
            old, new, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
            need(old != new and count > 0 and body.count(old) == count, "every declared literal edit")
            cursor = 0
            for _ in range(count):
                at = body.index(old, cursor)
                body = body[:at] + new + body[at+len(old):]
                offsets.append((at, old, new))
                cursor = at + len(new)
        need(body == current, "entire derived source reproduced")
        for at, old, new in reversed(offsets):
            need(body[at:at+len(new)] == new, "exact inverse source position")
            body = body[:at] + old + body[at+len(new):]
        need(body == original, "every original source byte restored")
        ast.parse(current, filename=str(current_path))
        sources[relative] = current
        proofs[relative] = dict(original_path=str(original_path.resolve()),
            current_path=str(current_path.resolve()), original=row["original"], derived=row["derived"],
            edits=row["edits"], complete_original_source_inverse=True)
    need(identity(read(BINDING))["sha256"] == BINDING_SHA, "entire complete2371 artifact reader")
    receiver = load(HERE / "receiver.py", "logical2371_complete_native_admission_migration")
    receiving, receiving_proof = receiver.derive()
    key = "tests/rankn_int32_logical230_v1/native.py"
    need(identity(sources[key]) == receiving_proof["files"]["seven-native230"]["original"],
         "entire physically retained seven-dtype native producer before receiving admission")
    sources[key] = receiving["seven-native230"]
    for path, fact in receiving_proof["complete_inputs"].items():
        need(identity(read(path)) == fact, "complete receiving source inverse input")
    for path in ADAPTER_SOURCES:
        read(path)
    for path, fact in recipes["complete_inputs"].items():
        need(identity(read(path)) == fact, "entire original and extended recipe input")
    need(LEDGER.read_bytes() == ledger_raw, "complete source ledger unchanged")
    for path, fact in bound.items():
        need(identity(Path(path).read_bytes()) == fact, "every original and derived input unchanged")
    return sources, dict(schema="heptatorch.int32-logical.complete-native-derivation.v1",
        ledger=identity(ledger_raw), files=proofs, complete_recipe_proofs=recipes,
        complete_inputs=bound, complete_original_source_inverses=True,
        complete_receiving_source_derivation=receiving_proof, receiving_functions=2371,
        all_original_numeric_owner_graph_lifetime_refusal_predicates_retained=True,
        original_six_dtype_inputs_retained_in_original_order=True,
        added_Int32_scalar_inputs=79, added_Int32_axis_inputs=45,
        native_application_executed=False, numerical_qualification_transferred=False)


def execute(family, mode, body):
    path = ROOT / "tests" / ("rankn_int32_logical" + str(family) + "_v1") / (mode + ".py")
    module = types.ModuleType("int32_full_logical_" + str(family) + "_" + mode)
    module.__file__ = str(path)
    module.ADAPTER_SOURCES = ADAPTER_SOURCES
    module.NATIVE230_FACTORY = native230
    module.NATIVE231_FACTORY = native231
    sys.modules[module.__name__] = module
    exec(compile(body, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def native230():
    if 230 in _CACHE:
        return _CACHE[230]
    sources, original_proof = derive()
    value = execute(230, "native", sources["tests/rankn_int32_logical230_v1/native.py"])
    original_bind = value.bind_build
    def complete_bind(directory, binary):
        result = original_bind(directory, binary)
        binder = load(BINDING, "int32_logical_complete2371_cold_pair")
        inputs = binder.Inputs()
        current, inverse, admitted_binary, cold = binder.admit_application(directory, inputs)
        need(admitted_binary == binary and result["native"] == current["artifacts"]["heptatorch"]
             and result["native"]["sha256"] == current["native_sha256"]
             and result["source_sha256"] == current["source_sha256"] and result["functions"] == 2371,
             "all original artifact predicates and both complete cold builds bind one2371 image")
        _, proof = derive()
        need(proof == original_proof, "all original and extended source inverses unchanged")
        for path, fact in proof["complete_inputs"].items():
            inputs.read(path, fact)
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
        _CACHE[231] = execute(231, "native", sources["tests/rankn_int32_logical231_v1/native.py"])
    return _CACHE[231]


def program(family, mode):
    need(family in (230, 231) and mode in ("native", "replay"), "explicit full logical producer")
    if mode == "native":
        return native230() if family == 230 else native231()
    sources, _ = derive()
    return execute(family, mode, sources[
        "tests/rankn_int32_logical" + str(family) + "_v1/replay.py"])


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B with assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", type=int, choices=(230, 231), required=True)
    parser.add_argument("--mode", choices=("native", "replay"), required=True)
    args, remaining = parser.parse_known_args()
    _, before = derive()
    selected = program(args.family, args.mode)
    sys.argv = [selected.__file__, *remaining]
    try:
        selected.main()
    finally:
        need(derive()[1] == before, "all complete original, extended and active adapter sources unchanged")


if __name__ == "__main__":
    main()
