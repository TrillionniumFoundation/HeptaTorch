#!/usr/bin/env python3
"""Prepare an independent source envelope for the unchanged component gates."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = HERE.parent / "integrated_activation1052"
ORIGINAL_CONTRACT = "1cabec0300948c3b5cb91b2dd8b9e1349612a7179a8ec8707511e27caa9b23ec"
COPIED = (
    "admission.py", "component-observers.json", "derive_components.py",
    "freeze_qualification.py", "make_specs.py", "observer_controls.py",
    "oracle-contract.json", "probe_negative_fixture_v2.py",
    "negative-fixture-derivation-v2.json", "run_qualification.py",
    "write_observers_v2.py",
)
EXTRA = {
    "probe_negative_fixture_v2.py": "d0eff4b778e01be06ab9114a5dd44f37fa1585af965e4cc36a651c60278160e1",
    "negative-fixture-derivation-v2.json": "6bcaa12af803f3472c900cc099250e43610e4e4e104b7fee8394b7b00d28f386",
    "write_observers_v2.py": "c216e0b1bcfd50bd0b55ed5864c8e39d12c0426cc33248720e675209c0a978e1",
}
AUTHORED = ("prepare.py", "project.py", "source_controls.py", "README.md")
SCHEMA = "heptatorch.activation-ownership.qualification-source-envelope.v1"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("ownership qualification preparation: " + message)


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path
         and stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "canonical single-link complete source")
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda row: (row.st_dev, row.st_ino, row.st_mode, row.st_size,
                       row.st_mtime_ns, row.st_ctime_ns)
    need(key(before) == key(after), "complete source remained stable during read")
    need(expected is None or sha(raw) == expected, "complete input pin: " + str(path))
    return raw


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def publish(path, raw):
    if path.exists():
        need(read(path) == raw, "existing prepared input must be byte-identical")
    else:
        with path.open("xb") as stream:
            stream.write(raw)


def original_contract():
    return json.loads(read(ORIGINAL / "source-contract.json", ORIGINAL_CONTRACT))


def predicate_inventory(raw):
    result = []
    for node in ast.walk(ast.parse(raw)):
        if isinstance(node, ast.Assert):
            result.append(("assert", ast.dump(node.test, include_attributes=False)))
        elif isinstance(node, ast.Call) and node.args:
            name = node.func.id if isinstance(node.func, ast.Name) else (
                node.func.attr if isinstance(node.func, ast.Attribute) else None)
            if name == "need":
                result.append(("need", ast.dump(node.args[0], include_attributes=False)))
    return result


def derive(name):
    need(name in COPIED, "one complete original qualification source role")
    pin = EXTRA.get(name) or original_contract()["local_inputs"][name]
    original_path = ORIGINAL / name
    original = read(original_path, pin)
    actual = original
    edits = []
    if name == "admission.py":
        before = b"this whole callback was sealed before cold compilation"
        after = b"this whole qualification callback was fixed before matrix execution"
        need(actual.count(before) == 1 and after not in actual,
             "one diagnostic describing the separate post-cold source envelope")
        actual = actual.replace(before, after, 1)
        edits.append(dict(before=before.decode(), after=after.decode(), count=1,
                          role="truthful qualification-envelope timing diagnostic only"))
    inverse = actual
    for row in reversed(edits):
        after, before = row["after"].encode(), row["before"].encode()
        need(inverse.count(after) == row["count"], "complete declared source inverse site")
        inverse = inverse.replace(after, before)
    need(inverse == original, "every original qualification-source byte restored")
    if name.endswith(".py"):
        compile(actual, str(HERE / name), "exec", dont_inherit=True, optimize=0)
        need(predicate_inventory(original) == predicate_inventory(actual),
             "every original assertion and need predicate is unchanged")
    proof = dict(original_path=original_path.relative_to(ROOT).as_posix(),
        original_sha256=sha(original), adapted_sha256=sha(actual), edits=edits,
        whole_file_inverse_verified=True, original_predicate_ASTs_unchanged=True,
        numerical_case_files_changed=False, numerical_qualification_transferred=False)
    return actual, proof


def admit_derived_bytes(name, raw):
    expected, proof = derive(name)
    need(raw == expected, "complete executed bridge equals its fixed original derivation: " + name)
    return proof


def expected_derivations():
    return dict(schema="heptatorch.activation-ownership.complete-bridge-derivations.v1",
        original_source_contract_sha256=ORIGINAL_CONTRACT,
        files={name: derive(name)[1] for name in COPIED},
        original_case_files_and_worker_predicates_preserved=True,
        native_source_qualified=False, native_executed=False, Torch_executed=False)


def materialize():
    need(not (HERE / "source-contract.json").exists(), "fresh unsealed qualification envelope")
    for name in COPIED:
        publish(HERE / name, derive(name)[0])
    publish(HERE / "derivations.json", encoded(expected_derivations()))


def verify_materialized():
    watched = {ORIGINAL / "source-contract.json":
               read(ORIGINAL / "source-contract.json", ORIGINAL_CONTRACT)}
    proofs = {}
    for name in COPIED:
        raw = read(HERE / name)
        proof = admit_derived_bytes(name, raw)
        watched[HERE / name] = raw
        watched[ROOT / proof["original_path"]] = read(ROOT / proof["original_path"], proof["original_sha256"])
        proofs[name] = proof
    raw = read(HERE / "derivations.json")
    need(raw == encoded(expected_derivations()), "all complete original bridge inverses are explicitly recorded")
    watched[HERE / "derivations.json"] = raw
    return watched, proofs


def load(path, name, expected):
    raw = read(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def seal(args):
    materialize()
    watched, _ = verify_materialized()
    native_project = args.native_project.resolve(strict=True)
    native_contract = args.native_contract.resolve(strict=True)
    need(native_project.is_relative_to(ROOT) and native_contract.is_relative_to(ROOT)
         and native_project != HERE / "project.py", "independent native implementation inside the repository")
    project_raw = read(native_project, args.expected_native_project_sha256)
    native_raw = read(native_contract, args.expected_native_contract_sha256)
    native = load(native_project, "ownership_qualification_final_native_source",
                  args.expected_native_project_sha256)
    native_inputs = native.verify_inputs()
    declaration = json.loads(native_raw)
    need(native.contract() == declaration and native.function_count() == declaration["functions"],
         "the actual native projector and its complete sealed source contract")
    parent = original_contract()
    need(native_inputs.get(ORIGINAL / "source-contract.json") == read(
             ORIGINAL / "source-contract.json", ORIGINAL_CONTRACT)
         and native_inputs.get(ORIGINAL / "project.py") == read(
             ORIGINAL / "project.py", parent["local_inputs"]["project.py"]),
         "the complete original combined source remains in the new native source closure")
    watched.update(native_inputs)
    watched[native_project] = project_raw
    watched[native_contract] = native_raw
    local = {}
    for name in (*AUTHORED, *COPIED, "derivations.json"):
        raw = read(HERE / name)
        watched[HERE / name] = raw
        local[name] = sha(raw)
    source = declaration["source_sha256"]
    need(isinstance(source, str) and len(source) == 64
         and set(source) <= set("0123456789abcdef"), "complete actual native source identity")
    envelope = dict(schema=SCHEMA, source_sha256=source, functions=declaration["functions"],
        native_project=dict(path=native_project.relative_to(ROOT).as_posix(), sha256=sha(project_raw)),
        native_source_contract=dict(path=native_contract.relative_to(ROOT).as_posix(), sha256=sha(native_raw)),
        original_combined_source_contract_sha256=ORIGINAL_CONTRACT, components=parent["components"],
        local_inputs=local, source_inputs_fixed_before_matrix_execution=True,
        retroactive_pre_cold_sealing_claimed=False, native_cold_qualification_transferred=False,
        native_matrix_executed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    need(all(read(path) == raw for path, raw in watched.items()), "all full preparation inputs remain unchanged")
    publish(HERE / "source-contract.json", encoded(envelope))
    return envelope


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bridge-only", action="store_true")
    parser.add_argument("--native-project", type=Path)
    parser.add_argument("--native-contract", type=Path)
    parser.add_argument("--expected-native-project-sha256")
    parser.add_argument("--expected-native-contract-sha256")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2] == (3, 12),
         "unoptimized isolated CPython3.12 preparation")
    need(not args.output.exists() and not args.output.absolute().is_relative_to(ROOT),
         "a fresh external preparation report")
    if args.bridge_only:
        need(all(getattr(args, name) is None for name in
                 ("native_project", "native_contract", "expected_native_project_sha256",
                  "expected_native_contract_sha256")), "bridge preparation binds no unfinalized native candidate")
        materialize()
        _, proofs = verify_materialized()
        result = dict(status="PASS_COMPLETE_ORIGINAL_BRIDGE_SOURCES_ONLY", files=proofs,
                      native_candidate_bound=False, native_executed=False, Torch_executed=False)
    else:
        need(all(getattr(args, name) is not None for name in
                 ("native_project", "native_contract", "expected_native_project_sha256",
                  "expected_native_contract_sha256")), "explicit final native projector and contract pins")
        envelope = seal(args)
        result = dict(status="FROZEN_QUALIFICATION_SOURCE_ENVELOPE_ONLY",
            source_sha256=envelope["source_sha256"], functions=envelope["functions"],
            source_envelope_sha256=sha(read(HERE / "source-contract.json")),
            retroactive_pre_cold_sealing_claimed=False, native_executed=False, Torch_executed=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    publish(args.output.absolute(), encoded(result))
    print(json.dumps({key: value for key, value in result.items() if key != "files"}), flush=True)


if __name__ == "__main__":
    main()
