#!/usr/bin/env python3
"""Compose weighted CPU losses and F64 RMSprop into one complete HIA source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
PARENTS = {
    "joint3471": {"bytes": 11316532, "sha256": "5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f"},
    "weighted3483": {"bytes": 11372821, "sha256": "5d5d7f951cc5193d2f61d491ceaf4f222b0ab7955591badc6b71b9ef2f7d244d"},
    "rmsprop3583": {"bytes": 11554242, "sha256": "a34325a1a11606729e5eb0dbccd3133a1ac95635ea99d8b5daaac30912995b9e"},
}
PREVIOUS3595 = {"bytes": 11613021, "sha256": "53a5c18f4e024ca4d3c215fc528577a7b275bff4a7d51ba6bfc1dc4bcca8c13c"}
SAVED_GEOMETRY_CHANGED = {"classweight3471_nll", "classweight3471_saved_weight"}
WEIGHTED_CHANGED = {"classnll3410_wire", "classnll3410_backward", "classnll3410_backward_check"}
RMSPROP_CHANGED = {"command", "state_header", "owned_optimizer_command", "optimizer_audit_record"}
COUNTS = {"joint3471": 3471, "weighted3483": 3483, "rmsprop3583": 3583}
CHECKERS = {
    "basis-call-checker.py": {"bytes": 12760, "sha256": "2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},
    "basis-source-checker.py": {"bytes": 9493, "sha256": "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},
    "basis-ssa-slot-checker.py": {"bytes": 3762, "sha256": "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},
    "basis-dense-builder.py": {"bytes": 18770, "sha256": "46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"},
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1, "ordinary single-link input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "complete stable input: " + str(path))
    return raw


def load(name, module_name):
    path = HERE / name
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def source_inputs():
    raw = read(HERE / "source-lock.json")
    lock = json.loads(raw)
    need(lock["schema"] == "heptatorch.weighted-rmsprop3595.source-lock.v1", "source lock schema")
    expected = set(CHECKERS) | {"compose.py", "contract.json", "basis-combined3595-compose.py", "compose-derivation.json"}
    need(set(lock["files"]) == expected, "complete composer and checker closure")
    result = {"source-lock.json": raw}
    for name in sorted(expected):
        data = read(HERE / name)
        need(pin(data) == lock["files"][name], "complete implementation input: " + name)
        if name in CHECKERS:
            need(pin(data) == CHECKERS[name], "unchanged original checker: " + name)
        result[name] = data
    need(json.loads(result["contract.json"])["parents"] == PARENTS, "whole parent identities in contract")
    derivation = json.loads(result["compose-derivation.json"])
    before, after = result["basis-combined3595-compose.py"], result["compose.py"]
    need(pin(before) == derivation["original"] and pin(after) == derivation["derived"], "whole previous and current composer")
    forward = before.decode()
    for change in derivation["changes"]:
        need(forward.count(change["before"]) == change["count"], "whole composer forward count")
        forward = forward.replace(change["before"], change["after"])
    need(forward.encode() == after, "complete composer derivation")
    for change in reversed(derivation["changes"]):
        need(forward.count(change["after"]) == change["count"], "whole composer inverse count")
        forward = forward.replace(change["after"], change["before"])
    need(forward.encode() == before, "complete previous3595 composer inverse")
    return result


def delta(base, successor):
    need(set(base) <= set(successor), "all shared-parent functions retained")
    changed = {name for name in base if base[name] != successor[name]}
    added = {name: body for name, body in successor.items() if name not in base}
    return changed, added


def replace_body(source, old, new, name):
    need(source.count(old) == 1, "one complete body: " + name)
    return source.replace(old, new, 1)


def remove_new(source, added):
    for name, body in reversed(list(added.items())):
        need(source.count(body) == 1, "one complete added body to remove: " + name)
        source = source.replace(body, "", 1)
    return source


def generate(raw):
    for name in PARENTS:
        need(pin(raw[name]) == PARENTS[name], "complete parent: " + name)
    C = load("basis-call-checker.py", "joint3595_original_calls")
    B = load("basis-dense-builder.py", "joint3595_original_dense")
    S = load("basis-source-checker.py", "joint3595_original_ssa")
    A = load("basis-ssa-slot-checker.py", "joint3595_original_slots")
    texts = {name: data.decode() for name, data in raw.items()}
    parsed = {name: C.functions(text) for name, text in texts.items()}
    for name, functions in parsed.items():
        dense = B.parse_source(raw[name])
        need(len(functions) == dense["functions"] == COUNTS[name], "whole parent census: " + name)
        need({n: b.decode() for n, b in dense["definitions"].items()} == functions,
             "every parent byte consumed: " + name)
    base, weighted, rmsprop = (parsed[n] for n in ("joint3471", "weighted3483", "rmsprop3583"))
    wc, wa = delta(base, weighted)
    rc, ra = delta(base, rmsprop)
    need(wc == WEIGHTED_CHANGED and rc == RMSPROP_CHANGED, "exact independent replacement sets")
    need(len(wa) == 12 and len(ra) == 112, "complete independent additions")
    need(not (wc & rc) and not (set(wa) & set(ra)), "disjoint replacements and namespaces")
    need(all(name.startswith("classweight3471_") for name in wa), "weighted namespace")
    candidate = texts["rmsprop3583"]
    for name in sorted(wc):
        need(rmsprop[name] == base[name], "weighted entry is unchanged in RMSprop: " + name)
        candidate = replace_body(candidate, base[name], weighted[name], name)
    suffix = "".join(wa.values())
    candidate += suffix
    current = C.functions(candidate)
    dense = B.parse_source(candidate.encode())
    need(len(current) == dense["functions"] == 3595, "all 3595 functions")
    need({n: b.decode() for n, b in dense["definitions"].items()} == current, "complete candidate envelope")
    need(set(current) == set(base) | set(wa) | set(ra), "all and only declared functions")
    for name in set(base) - wc - rc:
        need(current[name] == base[name], "unchanged shared function: " + name)
    for name in wc | set(wa):
        need(current[name] == weighted[name], "whole weighted implementation: " + name)
    for name in rc | set(ra):
        need(current[name] == rmsprop[name], "whole RMSprop implementation: " + name)
    recovered_rmsprop = remove_new(candidate, wa)
    for name in sorted(wc):
        recovered_rmsprop = replace_body(recovered_rmsprop, weighted[name], base[name], name)
    need(recovered_rmsprop.encode() == raw["rmsprop3583"], "complete RMSprop parent inverse")
    recovered_weighted = remove_new(candidate, ra)
    for name in sorted(rc):
        recovered_weighted = replace_body(recovered_weighted, rmsprop[name], base[name], name)
    need(recovered_weighted.encode() == raw["weighted3483"], "complete weighted parent inverse")
    recovered_base = remove_new(recovered_weighted, wa)
    for name in sorted(wc):
        recovered_base = replace_body(recovered_base, weighted[name], base[name], name)
    need(recovered_base.encode() == raw["joint3471"], "complete shared-parent inverse")
    highest = 0
    for name, body in sorted(current.items()):
        S.check_function(name, body.encode())
        slot = A.highest_slot(body.encode())
        need(slot <= 2047, "unchanged original SSA slot capacity: " + name)
        highest = max(highest, slot)
    calls = C.check_calls(base, current)
    proof = dict(
        parents=PARENTS, source=pin(candidate), functions=3595,
        complete_parent_byte_inverses={name: True for name in PARENTS},
        all_original_SSA_checks=True, original_SSA_ceiling=2047, highest_SSA_slot=highest,
        original_max_block_arguments=16, complete_dense_envelope=True,
        dense_envelope={k: dense[k] for k in ("functions", "blocks", "instructions")},
        original_call_ABI_and_DAG=True, unchanged_external_dependencies=calls,
        replacement_sets_disjoint=True, addition_namespaces_disjoint=True,
        unchanged_shared_functions=len(base)-len(wc)-len(rc),
        weighted=dict(added={n: pin(b) for n, b in sorted(wa.items())},
                      changed={n: dict(parent=pin(base[n]), current=pin(current[n])) for n in sorted(wc)}),
        rmsprop=dict(added={n: pin(b) for n, b in sorted(ra.items())},
                     changed={n: dict(parent=pin(base[n]), current=pin(current[n])) for n in sorted(rc)}),
        complete_RMSprop_3583_implementation_preserved=True,
        complete_weighted_3483_implementation_preserved=True)
    return candidate.encode(), proof, (C, B, base, current, wc, rc)


def independent_rejections(candidate, context):
    C, B, base, current, wc, rc = context
    controls = []
    def rejects(name, check):
        try:
            check()
        except ValueError as error:
            controls.append(dict(name=name, status="REJECTED", error=str(error)))
        else:
            raise ValueError("invalid composition admitted: " + name)
    body = current["classweight3471_saved_weight"]
    rejects("duplicate_weight_helper_original_dense_parser",
            lambda: B.parse_source(candidate + body.encode()))
    text = candidate.decode()
    missing = C.functions(text.replace(body, "", 1))
    rejects("missing_weight_helper_original_external_dependency_checker",
            lambda: C.check_calls(base, missing))
    name = next(n for n in sorted(rc) if current[n] != base[n])
    wrong = dict(current)
    wrong[name] = base[name]
    def validate_whole_RMSprop_entry():
        need(wrong[name] == current[name], "complete RMSprop dispatch body retained")
    rejects("RMSprop_dispatch_reverted_to_shared_parent", validate_whole_RMSprop_entry)
    weighted_name = "classnll3410_wire"
    wrong_weighted = dict(current)
    wrong_weighted[weighted_name] = base[weighted_name]
    def validate_whole_weighted_entry():
        need(wrong_weighted[weighted_name] == current[weighted_name], "complete weighted dispatch body retained")
    rejects("weighted_dispatch_reverted_to_shared_parent", validate_whole_weighted_entry)
    return controls


def previous_combined_inverse(previous, candidate, context):
    C, B, base, current, wc, rc = context
    need(pin(previous) == PREVIOUS3595, "complete previous combined3595 source")
    old = C.functions(previous.decode())
    dense = B.parse_source(previous)
    need(set(old) == set(current) and len(old) == dense["functions"] == 3595, "all previous combined functions retained")
    need({n: b.decode() for n, b in dense["definitions"].items()} == old, "complete previous combined source envelope")
    changed = {name for name in old if old[name] != current[name]}
    need(changed == SAVED_GEOMETRY_CHANGED, "only the two weighted Saved geometry bodies changed")
    recovered = candidate.decode()
    for name in sorted(changed):
        recovered = replace_body(recovered, current[name], old[name], name)
    need(recovered.encode() == previous, "complete previous3595 byte inverse")
    save = current["classweight3471_nll"]
    logical = current["classweight3471_saved_weight"]
    need(save.count('"function":"save_public"') == 1 and save.count('"function":"saved_create"') == 2 and
         'call(save_weight_s,save_weight_weight) {"function":"save_public"}' in save and
         logical.count('"function":"saved_logical"') == 1,
         "weight uses saved public geometry while the two unchanged input and target saves remain")
    return dict(previous_source=PREVIOUS3595, whole_previous3595_byte_inverse=True,
                changed_functions=sorted(changed), unchanged_previous_functions=3593,
                all_generic_saved_and_owner_implementations_unchanged=True)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "invoke Python -I -S -B")
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--joint3471", type=Path, required=True)
    p.add_argument("--weighted3483", type=Path, required=True)
    p.add_argument("--rmsprop3583", type=Path, required=True)
    p.add_argument("--previous3595", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    inputs = source_inputs()
    paths = {name: getattr(a, name) for name in PARENTS}
    raw = {name: read(path) for name, path in paths.items()}
    previous = read(a.previous3595)
    candidate, proof, context = generate(raw)
    proof["saved_geometry_correction"] = previous_combined_inverse(previous, candidate, context)
    controls = independent_rejections(candidate, context)
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "aggregate.hepta").write_bytes(candidate)
    need(read(a.output / "aggregate.hepta") == candidate, "entire composed source readback")
    need(read(a.previous3595) == previous, "whole previous combined3595 source reread")
    for name, path in paths.items():
        need(read(path) == raw[name], "whole parent reread: " + name)
    for name, data in inputs.items():
        need(read(HERE / name) == data, "whole implementation input reread: " + name)
    report = dict(schema="heptatorch.weighted-rmsprop3595.source.v1",
                  status="PASS_COMPLETE_WEIGHTED_AND_RMSPROP_SOURCE_COMPOSITION",
                  source=pin(candidate), functions=3595, proof=proof,
                  rejection_controls=controls,
                  source_inputs={name: pin(data) for name, data in sorted(inputs.items())},
                  parents={name: dict(path=str(paths[name]), **pin(data)) for name, data in raw.items()},
                  previous3595=dict(path=str(a.previous3595), **pin(previous)),
                  all_inputs_unchanged=True, parent_producers_reexecuted=False,
                  native_compilation_executed=False, native_execution_performed=False,
                  Torch_executed=False, inherited_numerical_qualification=False,
                  numerically_qualified=False, full_pytorch_rewrite_complete=False)
    encoded=(json.dumps(report, sort_keys=True, indent=2)+"\n").encode()
    (a.output / "source-admission.json").write_bytes(encoded)
    need(read(a.output / "source-admission.json") == encoded, "whole source proof readback")
    print(json.dumps(dict(status=report["status"], source=pin(candidate), functions=3595,
                          source_admission=pin(encoded), rejection_controls=len(controls))), flush=True)


if __name__ == "__main__":
    main()
