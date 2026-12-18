#!/usr/bin/env python3
"""Extend public193 with ordinary F32/F64 cumsum and retain the complete I64 fallback."""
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
NEW = {"publiccumsum3595_add","publiccumsum3595_available","publiccumsum3595_float_admit","publiccumsum3595_float_fill","publiccumsum3595_float_lane","publiccumsum3595_float_tensor","publiccumsum3595_narrow","publiccumsum3595_previous_tensor","publiccumsum3595_widen"}
TARGET = "u1524_rankn_i64_cumsum_tensor"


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
    spec = importlib.util.spec_from_file_location("public_cumsum_" + name.replace("-", "_"), HERE / name)
    value = importlib.util.module_from_spec(spec); spec.loader.exec_module(value)
    return value


def source_inputs():
    lock_raw = read(HERE / "source-lock.json"); lock = json.loads(lock_raw)
    expected = set(CHECKERS) | {"compose.py", "kernels.hepta", "derivations.json", "interface.json",
        "basis-l1-compose.py", "composer-inverse.json", "official/ReduceOpsKernel.cpp",
        "official/AccumulateType.h", "official/LICENSE", "official/source-index.json"}
    need(set(lock["files"]) == expected, "complete declared implementation input population")
    inputs = {"source-lock.json": lock_raw}
    for name in sorted(expected):
        raw = read(HERE / name)
        need(pin(raw) == lock["files"][name], "complete frozen input: " + name)
        if name in CHECKERS:
            need(pin(raw) == CHECKERS[name], "unchanged complete original checker: " + name)
        inputs[name] = raw
    inverse = json.loads(inputs['composer-inverse.json'])
    need(pin(inputs['compose.py']) == inverse['derived'] and pin(inputs['basis-l1-compose.py']) == inverse['original'],
         'whole source checker derivation inputs')
    restored = inputs['compose.py'].decode()
    for e in reversed(inverse['edits']):
        need(restored.count(e['after']) == e['count'], 'complete source-checker inverse cardinality')
        restored = restored.replace(e['after'], e['before'])
    need(restored.encode() == inputs['basis-l1-compose.py'], 'entire original source-checker inverse')
    return inputs


def generate(parent, inputs):
    need(pin(parent) == PARENT, "exact complete3595 source")
    C = module("basis-call-checker.py"); S = module("basis-source-checker.py")
    A = module("basis-ssa-slot-checker.py"); B = module("basis-dense-builder.py")
    base = C.functions(parent.decode())
    need(len(base) == 3595 and not NEW.intersection(base), "complete parent and fresh cumsum namespace")
    kernels = C.functions(inputs["kernels.hepta"].decode())
    need(set(kernels) == NEW | {TARGET}, "all ten complete declared cumsum functions")
    derivation = json.loads(inputs["derivations.json"])
    need(derivation["parent"] == dict(PARENT, functions=3595)
         and derivation["target"] == TARGET and derivation["whole_source_functions"] == 3604
         and derivation["kernels"] == pin(inputs["kernels.hepta"])
         and set(derivation["new_functions"]) == NEW, "complete fixed parent and function derivation")
    inverses = []
    for row in derivation["whole_body_inverses"]:
        original = base[row["original_name"]]
        current_body = kernels[row["name"]]
        need(pin(original.encode()) == row["original"] and pin(current_body.encode()) == row["derived"],
             "entire original and derived function identity")
        restored = current_body
        for edit in reversed(row["edits"]):
            need(restored.count(edit["after"]) == edit["count"], "whole function inverse cardinality")
            restored = restored.replace(edit["after"], edit["before"])
        need(restored == original, "entire original tensor/geometry/lane/admission body inverse")
        inverses.append(dict(name=row["name"], original_name=row["original_name"], whole_body_inverse=True))
    need(len(inverses) == 6, "all six complete original body inverses")
    additions = {n: body for n, body in kernels.items() if n != TARGET}
    candidate = parent.decode().replace(base[TARGET], kernels[TARGET], 1) + "".join(additions.values())
    current = C.functions(candidate)
    need(len(current) == 3604 and set(current) == set(base) | NEW, "whole successor function population")
    restored_text = candidate
    for body in additions.values():
        need(restored_text.count(body) == 1, "whole unique added body")
        restored_text = restored_text.replace(body, "", 1)
    need(restored_text.count(kernels[TARGET]) == 1, "whole original extended tensor entry")
    restored = restored_text.replace(kernels[TARGET], base[TARGET], 1).encode()
    need(restored == parent, "whole parent byte inverse")
    need(current["publiccumsum3595_previous_tensor"].replace("fn publiccumsum3595_previous_tensor(",
         "fn " + TARGET + "(", 1) == base[TARGET], "whole previous I64 fallback body preserved")
    need(all(current[name] == body for name, body in base.items() if name != TARGET),
         "all3594 other parent functions unchanged")
    math = [name for name in base if name.startswith("rmsprop_math_")]
    need(len(math) == 16 and all(current[name] == base[name] for name in math), "all16 RMSprop helpers preserved")
    need(current["command"] == base["command"] and
         current["u1524_rankn_i64_cumsum_command"] == base["u1524_rankn_i64_cumsum_command"],
         "whole existing public dispatch and command193 packet contracts unchanged")
    calls = C.check_calls(base, current)
    dense = B.parse_source(candidate.encode())
    need(dense["functions"] == 3604 and {n: b.decode() for n, b in dense["definitions"].items()} == current,
         "whole unchanged original dense parser consumes every byte")
    highest = 0
    for name, body in current.items():
        S.check_function(name, body.encode())
        slot = A.highest_slot(body.encode())
        need(slot <= 2047, "unchanged native SSA ceiling")
        highest = max(highest, slot)
    proof = dict(parent=PARENT, source=pin(candidate.encode()), functions=3604, added_functions=sorted(NEW),
        extended_functions=[TARGET], whole_parent_byte_inverse=True, whole_previous_I64_tensor_inverse=True,
        unchanged_parent_functions=3594, six_whole_body_inverses=inverses, complete_call_ABI_and_DAG=calls,
        highest_SSA_slot=highest, original_SSA_ceiling=2047, original_max_block_arguments=16,
        dense_envelope={k: dense[k] for k in ("functions", "blocks", "instructions")},
        entire_public_command_and_packet_contracts_unchanged=True)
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
    rejects("duplicate_cumsum_function", lambda: B.parse_source(candidate + current["publiccumsum3595_float_tensor"].encode()))
    missing = dict(current); del missing["publiccumsum3595_float_lane"]
    rejects("missing_cumsum_helper", lambda: C.check_calls(base, missing))
    wrong = dict(current)
    wrong["publiccumsum3595_float_lane"] = wrong["publiccumsum3595_float_lane"].replace(
        "call(ac_acc,wide_word)", "call(ac_acc)", 1)
    need(wrong != current, "actual ABI corruption")
    rejects("wrong_float_add_call_ABI", lambda: C.check_calls(base, wrong))
    return controls


def compose(parent):
    inputs = source_inputs(); raw = read(parent)
    candidate, proof, context = generate(raw, inputs)
    controls = negative_controls(candidate, context)
    for name, before in inputs.items():
        need(read(HERE / name) == before, "whole implementation input unchanged: " + name)
    need(read(parent) == raw, "whole exact parent unchanged")
    report = dict(schema="heptatorch.public-float-cumsum3604.source.v1", status="PASS_COMPLETE_CUMSUM_SOURCE_ONLY",
        source=pin(candidate), parent=PARENT, functions=3604, whole_parent_byte_inverse=True,
        unchanged_math_helpers=16, unchanged_parent_functions=3594, complete_old_routes_retained=True,
        added_functions=sorted(NEW), proof=proof, negative_controls=controls,
        inputs={name: pin(data) for name, data in sorted(inputs.items())}, all_inputs_unchanged=True,
        public_opcode=193, supported_new_dtypes=[0,4], default_dtype_only=True, noAD=True,
        I64_complete_fallback_preserved=True, scalar_raw_copy=True, F32_accumulator_dtype=4,
        native_compilation_executed=False, numerical_tests_executed=False, numerical_qualification_transferred=False,
        public_cumsum_API_qualified=False, full_PyTorch_rewrite_complete=False)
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
