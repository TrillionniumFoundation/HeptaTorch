#!/usr/bin/env python3
"""Compose four complete HIA implementations against the frozen Saved3595 core."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
PARENT = {"bytes": 11610531, "sha256": "44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"}
SPECS = [
    ("nan", 11610551, "8f5728cdb9b1028a0e728cc9820d56316a74d99fe8a1e29e9fff99db900fe247", 3595, {"native_softmax_backward_add_f32", "classweight3471_backward"}, 0),
    ("l1", 11618827, "97f3d3a22f0947e49c19eafb7de2c32f7e32fd2831d3635f12d404e27d0df575", 3599, {"command"}, 4),
    ("adagrad", 11718419, "de0f20d8118312b241c916ee3c9a6a91502ec57916398749217b8bdd6c413577", 3633, {"owned_optimizer_command", "optimizer_audit_record"}, 38),
    ("cumsum", 11631346, "6008bd176cd43fba37325c0307fe43ec8e7fbe2a07879d2a6c7b351c7658e940", 3604, {"u1524_rankn_i64_cumsum_tensor"}, 9),
]
CHECKERS = {
    "basis-call-checker.py": {"bytes": 12760, "sha256": "2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},
    "basis-source-checker.py": {"bytes": 9493, "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},
    "basis-ssa-slot-checker.py": {"bytes": 3762, "sha256": "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},
    "basis-dense-builder.py": {"bytes": 18770, "sha256": "46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"},
}

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def read(path):
    path = Path(path); before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(), "ordinary complete source: " + str(path))
    raw = path.read_bytes(); after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in
         ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")), "stable whole source: " + str(path))
    return raw

def module(name):
    spec = importlib.util.spec_from_file_location("core3646_" + name.replace("-", "_"), HERE / name)
    value = importlib.util.module_from_spec(spec); spec.loader.exec_module(value)
    return value

def source_inputs():
    lock_raw = read(HERE / "source-lock.json"); lock = json.loads(lock_raw)
    expected = set(CHECKERS) | {"compose.py", "component-derivations.json"}
    expected |= {"components/" + name + "/" + f for name, *_ in SPECS for f in ("replace.hepta", "add.hepta")}
    need(set(lock["files"]) == expected, "complete four-component source population")
    inputs = {"source-lock.json": lock_raw}
    for name in sorted(expected):
        raw = read(HERE / name)
        need(pin(raw) == lock["files"][name], "whole frozen source: " + name)
        if name in CHECKERS:
            need(pin(raw) == CHECKERS[name], "original checker unchanged: " + name)
        inputs[name] = raw
    return inputs

def compose(parent):
    inputs = source_inputs(); raw = read(parent)
    need(pin(raw) == PARENT, "complete exact Saved3595 parent")
    C = module("basis-call-checker.py"); S = module("basis-source-checker.py")
    A = module("basis-ssa-slot-checker.py"); B = module("basis-dense-builder.py")
    base = C.functions(raw.decode()); need(len(base) == 3595, "complete parent population")
    record = json.loads(inputs["component-derivations.json"])
    need(record["parent"] == PARENT and [x["name"] for x in record["components"]] == [x[0] for x in SPECS], "ordered complete component derivations")
    replacements = {}; additions = {}; proofs = []
    for specification, row in zip(SPECS, record["components"]):
        name, size, digest, count, changed, added_count = specification
        before = inputs["components/" + name + "/replace.hepta"]
        extra = inputs["components/" + name + "/add.hepta"]
        r = C.functions(before.decode()); a = C.functions(extra.decode()) if extra else {}
        need(set(r) == changed and len(a) == added_count and list(r) == row["changed"] and list(a) == row["added"], "complete component function population: " + name)
        need(not set(a).intersection(base) and not set(a).intersection(additions) and not set(r).intersection(replacements), "noncolliding component definitions: " + name)
        need(pin(before) == row["replacements"] and pin(extra) == row["additions"], "complete patch identity: " + name)
        reconstructed = raw.decode()
        for n, body in r.items():
            need(reconstructed.count(base[n]) == 1 and body != base[n], "unique whole function replacement: " + n)
            reconstructed = reconstructed.replace(base[n], body, 1)
        reconstructed += "".join(a.values())
        identity = {"bytes": size, "sha256": digest}
        need(pin(reconstructed.encode()) == identity == row["source"] and len(C.functions(reconstructed)) == count, "whole original component byte reproduction: " + name)
        restored = reconstructed
        for body in a.values():
            need(restored.count(body) == 1, "unique complete added function")
            restored = restored.replace(body, "", 1)
        for n, body in r.items():
            need(restored.count(body) == 1, "unique component replacement inverse")
            restored = restored.replace(body, base[n], 1)
        need(restored.encode() == raw, "entire component parent byte inverse: " + name)
        replacements.update(r); additions.update(a)
        proofs.append(dict(name=name, source=identity, functions=count, whole_source_reproduced=True, whole_parent_inverse=True, replaced=list(r), added=list(a)))
    need(len(replacements) == 6 and len(additions) == 51, "complete joined population")
    candidate = raw.decode()
    for n, body in replacements.items():
        need(candidate.count(base[n]) == 1, "one whole combined replacement")
        candidate = candidate.replace(base[n], body, 1)
    candidate += "".join(additions.values())
    current = C.functions(candidate)
    need(len(current) == 3646 and set(current) == set(base) | set(additions), "all combined definitions")
    need(all(current[n] == b for n, b in base.items() if n not in replacements), "all 3589 unrelated original bodies unchanged")
    restored = candidate
    for body in additions.values():
        need(restored.count(body) == 1, "unique joined addition inverse")
        restored = restored.replace(body, "", 1)
    for n, body in replacements.items():
        need(restored.count(body) == 1, "unique joined replacement inverse")
        restored = restored.replace(body, base[n], 1)
    need(restored.encode() == raw, "whole combined parent byte inverse")
    calls = C.check_calls(base, current); dense = B.parse_source(candidate.encode())
    need(dense["functions"] == 3646 and {n: b.decode() for n, b in dense["definitions"].items()} == current, "original dense parser consumes the whole combined source")
    highest = 0
    for name, body in current.items():
        S.check_function(name, body.encode()); slot = A.highest_slot(body.encode())
        need(slot <= 2047, "original SSA capacity: " + name); highest = max(highest, slot)
    controls = []
    def rejects(name, check):
        try:
            check()
        except ValueError as error:
            controls.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise ValueError("corruption admitted: " + name)
    rejects("duplicate_combined_function", lambda: B.parse_source(candidate.encode() + current["owned_adagrad_apply"].encode()))
    absent = dict(current); del absent["l1loss3595_tensor"]
    rejects("missing_combined_L1_helper", lambda: C.check_calls(base, absent))
    wrong = dict(current)
    old = "call(ds,sub_operation,dx,dy)"
    need(current["l1loss3595_tensor"].count(old) == 1, "actual ABI corruption target")
    wrong["l1loss3595_tensor"] = current["l1loss3595_tensor"].replace(old, "call(ds,sub_operation,dx)", 1)
    rejects("wrong_combined_call_ABI", lambda: C.check_calls(base, wrong))
    for name, before in inputs.items():
        need(read(HERE / name) == before, "whole source input unchanged: " + name)
    need(read(parent) == raw, "parent unchanged")
    report = dict(schema="heptatorch.combined-core3646.source.v1", status="PASS_COMPLETE_CORE3646_SOURCE_ONLY", parent=PARENT,
        source=pin(candidate.encode()), functions=3646, replaced_functions=sorted(replacements), added_functions=sorted(additions),
        unchanged_parent_functions=3589, component_proofs=proofs, whole_parent_byte_inverse=True,
        complete_call_ABI_and_DAG=calls, highest_SSA_slot=highest, original_SSA_ceiling=2047, original_max_block_arguments=16,
        dense_envelope={k: dense[k] for k in ("functions", "blocks", "instructions")}, negative_controls=controls,
        inputs={name: pin(data) for name, data in sorted(inputs.items())}, all_inputs_unchanged=True,
        native_compilation_executed=False, numerical_tests_executed=False, numerical_qualification_transferred=False, full_PyTorch_rewrite_complete=False)
    return candidate.encode(), report

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "invoke Python -I -S -B")
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--parent", type=Path, required=True); p.add_argument("--output", type=Path, required=True)
    args = p.parse_args(); candidate, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(candidate)
    raw = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    (args.output / "source-admission.json").write_bytes(raw)
    need(read(args.output / "aggregate.hepta") == candidate and read(args.output / "source-admission.json") == raw, "complete output readback")
    print(json.dumps({k: report[k] for k in ("status", "source", "functions", "whole_parent_byte_inverse")}), flush=True)

if __name__ == "__main__":
    main()
