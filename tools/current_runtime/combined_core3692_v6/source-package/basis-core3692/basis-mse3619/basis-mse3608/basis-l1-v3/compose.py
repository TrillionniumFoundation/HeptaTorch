#!/usr/bin/env python3
"""Build the F32 L1 route with local NaN-preserving math and a complete 3595 inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
PARENT = {"bytes": 11610531, "sha256": "44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"}
CHECKERS = {
    "basis-call-checker.py": {"bytes": 12760, "sha256": "2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},
    "basis-source-checker.py": {"bytes": 9493, "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},
    "basis-ssa-slot-checker.py": {"bytes": 3762, "sha256": "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},
    "basis-dense-builder.py": {"bytes": 18770, "sha256": "46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"},
}
NEW = {"l1loss3595_tensor", "l1loss3595_emit", "l1loss3595_command", "l1loss3595_previous_command",
       "l1loss3595_binary", "l1loss3595_scalar_binary", "l1loss3595_reduce"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path):
    path = Path(path); before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         "complete ordinary single-link source: " + str(path))
    raw = path.read_bytes(); after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable complete source: " + str(path))
    return raw


def module(name):
    spec = importlib.util.spec_from_file_location("l1loss_" + name.replace("-", "_"), HERE / name)
    value = importlib.util.module_from_spec(spec); spec.loader.exec_module(value)
    return value


def source_inputs():
    lock_raw = read(HERE / "source-lock.json"); lock = json.loads(lock_raw)
    expected = set(CHECKERS) | {"compose.py", "command.hepta", "tensor.hepta", "wire.hepta",
        "emit.hepta", "interface.json", "official/Loss.cpp", "official/LICENSE", "official/source-index.json",
        "binary.hepta", "scalar-binary.hepta", "reduce.hepta", "derivations.json",
        "basis-l1-v2-compose.py", "basis-l1-v2-tensor.hepta", "composition-inverse.json"}
    need(set(lock["files"]) == expected, "complete declared implementation input population")
    inputs = {"source-lock.json": lock_raw}
    for name in sorted(expected):
        raw = read(HERE / name)
        need(pin(raw) == lock["files"][name], "complete frozen input: " + name)
        if name in CHECKERS:
            need(pin(raw) == CHECKERS[name], "unchanged complete original checker: " + name)
        inputs[name] = raw
    recipe = json.loads(inputs["composition-inverse.json"])
    original = inputs["basis-l1-v2-compose.py"]
    need(pin(original) == recipe["basis"], "entire prior composer")
    derived = original.decode()
    for row in recipe["steps"]:
        need(derived.count(row["before"]) == row["count"], "whole composer transformation")
        derived = derived.replace(row["before"], row["after"], row["count"])
    need(derived.encode() == inputs["compose.py"] and pin(derived.encode()) == recipe["candidate"],
         "whole current composer derived from previous original")
    return inputs


def generate(parent, inputs):
    need(pin(parent) == PARENT, "exact full corrected3595 source")
    C = module("basis-call-checker.py"); S = module("basis-source-checker.py")
    A = module("basis-ssa-slot-checker.py"); B = module("basis-dense-builder.py")
    base = C.functions(parent.decode())
    need(len(base) == 3595 and not NEW.intersection(base), "complete parent and fresh L1 namespace")
    need('const() {"value":60120}' not in parent.decode(), "new unused public opcode")
    derivations = json.loads(inputs["derivations.json"])
    helper_inverses = {}
    for filename, original_name, new_name in (
            ("binary.hepta", "f64_previous_binary", "l1loss3595_binary"),
            ("scalar-binary.hepta", "scalar_binary", "l1loss3595_scalar_binary"),
            ("reduce.hepta", "reduce", "l1loss3595_reduce")):
        row = derivations["derived_helpers"][filename]
        need(row["original_function"] == original_name and row["new_function"] == new_name,
             "declared isolated helper derivation")
        original = base[original_name]; body = original
        need(pin(original.encode()) == row["original"], "whole original helper")
        for step in row["steps"]:
            need(body.count(step["before"]) == step["count"], "complete helper transformation")
            body = body.replace(step["before"], step["after"], step["count"])
        need(pin(body.encode()) == row["derived_body"] and
             (row["header"] + body).encode() == inputs[filename] and
             pin(inputs[filename]) == row["file"], "entire derived helper")
        restored = body
        for step in reversed(row["steps"]):
            need(restored.count(step["after"]) == step["count"], "unique helper inverse")
            restored = restored.replace(step["after"], step["before"], step["count"])
        need(restored == original, "entire parent helper byte inverse")
        helper_inverses[new_name] = dict(original=row["original"], derived=row["derived_body"],
                                         complete_original_inverse=True)
    tensor_row = derivations["tensor"]
    tensor_original = inputs["basis-l1-v2-tensor.hepta"]
    need(pin(tensor_original) == tensor_row["original"], "whole previous L1 tensor source")
    tensor = tensor_original.decode()
    for step in tensor_row["steps"]:
        need(tensor.count(step["before"]) == step["count"], "complete L1 route change")
        tensor = tensor.replace(step["before"], step["after"], step["count"])
    need(tensor.encode() == inputs["tensor.hepta"] and pin(tensor.encode()) == tensor_row["candidate"],
         "only the two intended L1 internal routes changed")
    for name, expected in derivations["unchanged_exact_word_helpers"].items():
        need(pin(base[name].encode()) == expected, "complete unchanged exact word helper")
    replacement = C.functions(inputs["command.hepta"].decode())
    need(set(replacement) == {"command"}, "one explicit dispatcher replacement")
    additions = {}
    for filename in ("tensor.hepta", "emit.hepta", "wire.hepta", "binary.hepta", "scalar-binary.hepta", "reduce.hepta"):
        bodies = C.functions(inputs[filename].decode())
        need(len(bodies) == 1 and not set(bodies).intersection(additions), "complete distinct helper " + filename)
        additions.update(bodies)
    previous = base["command"].replace("fn command(", "fn l1loss3595_previous_command(", 1)
    additions["l1loss3595_previous_command"] = previous
    need(set(additions) == NEW, "all seven declared new functions")
    candidate = parent.decode().replace(base["command"], replacement["command"], 1) + "".join(additions.values())
    current = C.functions(candidate)
    need(len(current) == 3602 and set(current) == set(base) | NEW, "complete successor population")
    restored_text = candidate
    for body in additions.values():
        need(restored_text.count(body) == 1, "whole unique added function in inverse")
        restored_text = restored_text.replace(body, "", 1)
    need(restored_text.count(replacement["command"]) == 1, "whole dispatcher in inverse")
    restored = restored_text.replace(replacement["command"], base["command"], 1).encode()
    need(restored == parent, "whole parent byte inverse")
    need(current["l1loss3595_previous_command"].replace("fn l1loss3595_previous_command(", "fn command(", 1)
         == base["command"], "whole prior dispatcher preserved")
    need(all(current[name] == body for name, body in base.items() if name != "command"),
         "all 3594 previous mathematical, autograd, Saved and optimizer bodies unchanged")
    math = [name for name in base if name.startswith("rmsprop_math_")]
    need(len(math) == 16 and all(current[name] == base[name] for name in math),
         "all sixteen original RMSprop math helpers unchanged")
    calls = C.check_calls(base, current)
    dense = B.parse_source(candidate.encode())
    need(dense["functions"] == 3602 and {n: b.decode() for n, b in dense["definitions"].items()} == current,
         "whole original dense parser consumes every byte")
    highest = 0
    for name, body in current.items():
        S.check_function(name, body.encode())
        slot = A.highest_slot(body.encode())
        need(slot <= 2047, "unchanged native SSA capacity: " + name)
        highest = max(highest, slot)
    proof = dict(parent=PARENT, source=pin(candidate.encode()), functions=3602,
        added_functions=sorted(NEW), routed_functions=["command"], whole_parent_byte_inverse=True,
        whole_previous_command_inverse=True, unchanged_parent_functions=3594,
        complete_call_ABI_and_DAG=calls, highest_SSA_slot=highest,
        original_SSA_ceiling=2047, original_max_block_arguments=16,
        dense_envelope={k: dense[k] for k in ("functions", "blocks", "instructions")},
        original_numeric_saved_and_autograd_bodies_unchanged=True,
        complete_local_math_helper_inverses=helper_inverses,
        original_finite_math_and_graph_recording_retained=True)
    return candidate.encode(), proof, (C, B, base, current)


def negative_controls(candidate, context):
    C, B, base, current = context
    controls = []
    def rejects(name, check):
        try:
            check()
        except ValueError as error:
            controls.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise ValueError("corrupted source admitted: " + name)
    rejects("duplicate_L1_function", lambda: B.parse_source(candidate + current["l1loss3595_tensor"].encode()))
    missing = dict(current); del missing["l1loss3595_tensor"]
    rejects("missing_L1_helper", lambda: C.check_calls(base, missing))
    wrong = dict(current)
    wrong["l1loss3595_tensor"] = wrong["l1loss3595_tensor"].replace("call(ds,sub_operation,dx,dy)", "call(ds,sub_operation,dx)", 1)
    need(wrong != current, "actual ABI corruption")
    rejects("wrong_subtraction_call_ABI", lambda: C.check_calls(base, wrong))
    return controls


def compose(parent):
    inputs = source_inputs(); raw = read(parent)
    candidate, proof, context = generate(raw, inputs)
    controls = negative_controls(candidate, context)
    for name, before in inputs.items():
        need(read(HERE / name) == before, "whole implementation input unchanged: " + name)
    need(read(parent) == raw, "whole exact parent unchanged")
    report = dict(schema="heptatorch.l1-loss3602.source.v1", status="PASS_COMPLETE_L1_SOURCE_ONLY",
        source=pin(candidate), parent=PARENT, functions=3602, whole_parent_byte_inverse=True,
        unchanged_math_helpers=16, unchanged_parent_functions=3594,
        complete_old_routes_retained=True, added_functions=sorted(NEW),
        proof=proof, negative_controls=controls,
        inputs={name: pin(data) for name, data in sorted(inputs.items())}, all_inputs_unchanged=True,
        public_opcode=60120, reductions={"none": 0, "mean": 1, "sum": 2},
        native_compilation_executed=False, numerical_tests_executed=False,
        numerical_qualification_transferred=False, public_L1_API_qualified=False,
        full_PyTorch_rewrite_complete=False)
    return candidate, report


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "invoke Python -I -S -B")
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--parent", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args(); candidate, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(candidate)
    raw = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    (args.output / "source-admission.json").write_bytes(raw)
    need(read(args.output / "aggregate.hepta") == candidate and read(args.output / "source-admission.json") == raw,
         "complete source and admission readback")
    print(json.dumps({k: report[k] for k in ("status", "source", "functions", "whole_parent_byte_inverse")}), flush=True)


if __name__ == "__main__":
    main()
