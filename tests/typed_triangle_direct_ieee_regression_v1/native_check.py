#!/usr/bin/env python3
"""Complete frozen3104 controls, exact2462 mapped/CFG receiving inverses and16 unmigrated refusals."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FROZEN = HERE.parent / "typed_triangle60011_native_v1"
PARENT_PINS = {
    "native_admission.py": {
        "bytes": 18240,
        "sha256": "abc83bf3eb4c31de5432dc8ac73ab6c7dafa1049139f668caf6857e3b6ee9672"
    },
    "observer.py": {
        "bytes": 24117,
        "sha256": "25c5f88ace762a5ca4611cfea6efc31c7ff7415d494fa86b1f47aa75556043fd"
    },
    "predicates.py": {
        "bytes": 10041,
        "sha256": "61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"
    },
    "program.py": {
        "bytes": 35912,
        "sha256": "cf3601601e2438ee79cf6887e94b1ffa02545ff5829d2cf7c16f98148caf23a3"
    },
    "native.py": {
        "bytes": 11399,
        "sha256": "6b55cc40109fa5f0c2247f48a1826cd9a14484791e09d9113bb7f05a8c0c8eb4"
    },
    "replay.py": {
        "bytes": 11360,
        "sha256": "54cf8e6e669a3930e11df02976f52962c68f909c0bb77cba5cfe923a1e336113"
    },
    "negative.py": {
        "bytes": 19182,
        "sha256": "4cd96b30192861bc7f2e9a5c93abdc9a32db83cc2462d3d2091a69c78ea056ad"
    },
    "resources.py": {
        "bytes": 21917,
        "sha256": "cb24e8ee8217440b2fc705233ee071ff36fb54f9d08a03194028d5be8e04df4d"
    },
    "launch.py": {
        "bytes": 5632,
        "sha256": "968da4f46c6cf3ff5dd4f6900fc92f04796850e6ecbca071192e0ac3e9e859b0"
    },
    "qualify.py": {
        "bytes": 19536,
        "sha256": "2a0237b51a27c42ea1c9c42a34288c13c39c2bbff4dad2e78b06cdfbdf88fe68"
    }
}
FILES = tuple(PARENT_PINS)


def need(ok, reason):
    if not ok:
        raise ValueError("directieee2462 complete regression source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(path, label, expected=None):
    raw = path.read_bytes()
    need(expected is None or identity(raw) == expected, "entire fixed actual source")
    spec = importlib.util.spec_from_file_location(label, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "complete actual imported source unchanged")
    return value


def definition(raw, name):
    tree = ast.parse(raw)
    found = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))
             and node.name == name]
    need(len(found) == 1, "one complete original top-level definition")
    return b"".join(raw.splitlines(keepends=True)[found[0].lineno-1:found[0].end_lineno])


def whole_inverses(ledger):
    need(ledger["schema"] == "heptatorch.typed-triangle-direct-ieee.regression-source.v1"
         and ledger["profile"] == "nestedint32publicaddirectieee_2462"
         and ledger["functions"] == 2462 and ledger["units_read_from_actual_planner"] is True
         and ledger["original_numerical_cases"] == 3104 and ledger["original_numerical_sessions"] == 194
         and ledger["original_resource_sessions"] == 12 and ledger["original_resource_limits"] == [20<<20,128<<20]
         and ledger["unmigrated_original_refusal_sessions"] == 4
         and ledger["unmigrated_original_refusals"] == 16 and ledger["migrated_valid_forwards"] == 8
         and set(ledger["whole_files"]) == set(FILES),
         "complete fixed receiving scope, original denominators and explicit eight-forward migration")
    proofs = {}
    for name in FILES:
        row = ledger["whole_files"][name]
        old, current = (FROZEN/name).read_bytes(), (HERE/name).read_bytes()
        need(row["original"]["path"] == (FROZEN/name).relative_to(ROOT).as_posix()
             and row["current"]["path"] == (HERE/name).relative_to(ROOT).as_posix()
             and identity(old) == PARENT_PINS[name] == {key:row["original"][key] for key in ("bytes","sha256")}
             and identity(current) == {key:row["current"][key] for key in ("bytes","sha256")},
             "whole actual frozen and current source identities")
        value = old.decode()
        for edit in row["edits"]:
            need(set(edit) == {"before","after","count"}
                 and edit["before"] and edit["after"] and edit["before"] != edit["after"]
                 and type(edit["count"]) is int and edit["count"] > 0
                 and value.count(edit["before"]) == edit["count"], "entire source forward edit census")
            value = value.replace(edit["before"],edit["after"])
        need(value.encode() == current, "entire receiving source reproduced from fixed original")
        for edit in reversed(row["edits"]):
            need(value.count(edit["after"]) == edit["count"], "entire source inverse edit census")
            value = value.replace(edit["after"],edit["before"])
        need(value.encode() == old, "every original source byte recovered")
        compile(current,str(HERE/name),"exec",dont_inherit=True,optimize=0)
        proofs[name] = dict(original=PARENT_PINS[name],current=identity(current),
                           edits=len(row["edits"]),whole_forward=True,whole_inverse=True)
    need((HERE/"observer.py").read_bytes() == (FROZEN/"observer.py").read_bytes()
         and (HERE/"predicates.py").read_bytes() == (FROZEN/"predicates.py").read_bytes(),
         "every old raw Owner and19-field CodeType predicate is unchanged")
    old, current = (FROZEN/"program.py").read_bytes(), (HERE/"program.py").read_bytes()
    need(old[old.index(b"def canonical("):] == current[current.index(b"def canonical("):],
         "every old numerical, actual command, Owner, late rollback and lifetime function remains byte-identical")
    for name in ("verify_limit","LimitedRunner","resource_population","resource_backward","execution_derivation"):
        need(definition((FROZEN/"resources.py").read_bytes(),name) ==
             definition((HERE/"resources.py").read_bytes(),name),
             "complete old20/128MiB resource and rollback function unchanged: " + name)
    for name in ("population","refusal_memory","capture","refuse","process_proof"):
        need(definition((FROZEN/"negative.py").read_bytes(),name) ==
             definition((HERE/"negative.py").read_bytes(),name),
             "complete original input and actual refusal atomicity/custody predicate unchanged: " + name)
    return proofs


def unsupported_commands(path):
    tree = ast.parse(path.read_bytes())
    execute = next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name == "execute")
    rows = [node.value for node in ast.walk(execute) if isinstance(node,ast.Assign)
            and len(node.targets) == 1 and isinstance(node.targets[0],ast.Name)
            and node.targets[0].id == "unsupported"]
    need(len(rows) == 1, "one complete actual original refusal request roster")
    expression = ast.Expression(rows[0])
    need(all(isinstance(node,(ast.Expression,ast.List,ast.Tuple,ast.Load,ast.Constant,ast.Name))
             and (not isinstance(node,ast.Name) or node.id in ("root","seed"))
             for node in ast.walk(expression)), "literal actual requests and only the real root/seed handles")
    return eval(compile(expression,str(path)+":whole-request-roster","eval"),{"__builtins__":{}},{"root":101,"seed":202})


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "unoptimized isolated host Python -I -S -B")
    ledger_path = HERE/"native-source-edits.json"
    ledger_raw = ledger_path.read_bytes()
    ledger = json.loads(ledger_raw)
    inverses = whole_inverses(ledger)
    corruptions = []
    for name in FILES:
        bad = copy.deepcopy(ledger)
        bad["whole_files"][name]["current"]["sha256"] = "0"*64
        try:
            whole_inverses(bad)
        except ValueError:
            corruptions.append(name)
        else:
            raise ValueError("corrupt complete current source identity was accepted")
    need(len(corruptions) == 10, "all10 whole-file source corruptions rejected")
    frozen = module(FROZEN/"native_check.py","directieee2462_complete_frozen3104_preflight",
                    dict(bytes=20561,sha256="082ff6d1c9292a85b9c4ff9c1d5f1770edad537959ea960091664d4660a93e0a"))
    original_controls = frozen.check()
    need(original_controls["status"] == "PASS_COMPLETE_ACQUIRE2440_TYPED3104_NATIVE_SOURCE_CONTROLS"
         and original_controls["native_executed"] is False,
         "entire frozen source control population executes unchanged without transferring runtime qualification")
    native = module(HERE/"native.py","directieee2462_complete_regression_native")
    program, admission = native.program, native.program.admission
    before = program.predicate_census(program)
    inputs = admission.reference.Inputs()
    sources = admission.source_inventory(inputs)
    for path in admission.producer_paths():
        if path.suffix == ".py":
            compile(inputs.read(path),str(path),"exec",dont_inherit=True,optimize=0)
    source_wire = admission.leaf_wire_abi(inputs)
    wire = frozen.wire_abi(program,source_wire)
    code_controls = frozen.changed_code_controls(program)
    constants = program.predicates.code_constant_controls()
    stability = program.predicates.code_reference_stability()
    modules = {name:module(HERE/(name+".py"),"directieee2462_actual_regression_"+name)
               for name in ("replay","negative","resources","launch","qualify")}
    negative, resources = modules["negative"], modules["resources"]
    old_requests = unsupported_commands(FROZEN/"negative.py")
    current_requests = unsupported_commands(HERE/"negative.py")
    need(len(old_requests) == 6 and current_requests == old_requests[2:]
         and old_requests[:2] == [(60011,2,1,101,0,0,0,0),(60011,2,2,101,0,0,0,0)],
         "only two newly legal forwards per frozen input leave the old refusal gate; all four remaining requests are identical")
    old_negative = module(FROZEN/"negative.py","directieee2462_frozen_four_input_provenance",PARENT_PINS["negative.py"])
    need(negative.population() == old_negative.population() and len(negative.population()) == 4,
         "every byte of all four original inputs and seed recipes is retained")
    memory, memory_proof = negative.refusal_memory()
    execute_resource, resource_proof = resources.execution_derivation()
    need(len(resources.resource_population()) == 12 and resources.LOW == 20<<20 and resources.HIGH == 128<<20
         and resource_proof["explicit_call_replacements"] == 4
         and resource_proof["all_original_math_Owner_lifecycle_refusal_predicates_unchanged"] is True
         and memory_proof["explicit_domain_replacements"] == 1
         and program.predicates.code_identity(execute_resource.__code__) == resource_proof["entire_actual_CodeType"]
         and program.predicates.code_identity(memory.validate_descriptor.__code__) == memory_proof["actual_CodeType"],
         "entire original limited-resource execution and full84-word refusal decoder remain actual source-bound CodeTypes")
    entries = {name:program.predicates.assert_actual_module(value)
               for name,value in dict(native=native,**modules).items()}
    need(program.predicate_census(program) == before
         and inputs.recheck() == {str((ROOT/path).resolve(strict=True)):fact for path,fact in sources.items()}
         and ledger_path.read_bytes() == ledger_raw,
         "every complete receiving source and actual predicate remains unchanged")
    return dict(status="PASS_COMPLETE_DIRECT_IEEE2462_OLD3104_RESOURCE12_AND_LEGACY16_SOURCE_CONTROLS",
        original_numerical_cases=3104,original_numerical_sessions=194,original_backwards=24832,
        original_lifetime_phases=49664,resource_sessions=12,original_limits=[20<<20,128<<20],
        resource_allocation_failures=96,resource_same_child_recoveries=96,
        unmigrated_original_refusal_sessions=4,unmigrated_original_refusals=16,migrated_valid_forwards=8,
        complete_frozen_source_controls=original_controls,whole_receiving_source_inverses=inverses,
        actual_source_corruptions_rejected=corruptions,actual_predicates=before,
        actual_entry_predicates=entries,actual_leaf_wire_source=source_wire,actual_wire=wire,
        actual_CodeType_replacement_controls=code_controls,complete_CodeType_constant_controls=constants,
        complete_CodeType_reference_stability=stability,
        entire_resource_execution=resource_proof,entire_refusal_decoder=memory_proof,
        remaining_requests=current_requests,complete_producers=sources,
        original_numerical_and_resource_predicates_unchanged=True,
        all104_new_successes_required_on_same_image=True,native_executed=False,Torch_executed=False,
        numeric_qualification_transferred=False,full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    report = check()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({key:report[key] for key in ("status","original_numerical_cases",
        "original_numerical_sessions","resource_sessions","unmigrated_original_refusals",
        "migrated_valid_forwards","native_executed")},sort_keys=True))


if __name__ == "__main__":
    main()
