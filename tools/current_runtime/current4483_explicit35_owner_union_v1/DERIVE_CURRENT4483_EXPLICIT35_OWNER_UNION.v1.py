#!/usr/bin/env python3
"""Derive an explicit 35-body semantic projection without editing the original VM."""
from __future__ import annotations
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import time
import types
import zlib

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON member")
        result[key] = value
    return result

def document(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))

def entity(st):
    return {"device": st.st_dev, "inode": st.st_ino, "mode": st.st_mode, "nlink": st.st_nlink,
            "uid": st.st_uid, "gid": st.st_gid, "bytes": st.st_size,
            "mtime_ns": st.st_mtime_ns, "ctime_ns": st.st_ctime_ns}

def whole(path, want):
    path = Path(path)
    need(path.is_absolute() and str(path) == os.path.normpath(str(path)), "absolute normalized input")
    parents = []
    fd = None
    try:
        directory = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        parents.append(directory)
        for name in path.parts[1:-1]:
            directory = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            parents.append(directory)
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size == want["bytes"],
             "complete ordinary unique input")
        with os.fdopen(fd, "rb", closefd=False) as handle:
            raw = handle.read(want["bytes"] + 1)
        after = os.fstat(fd)
        named = os.stat(path.name, dir_fd=directory, follow_symlinks=False)
        need(entity(before) == entity(after) == entity(named) and pin(raw) == {k: want[k] for k in ("bytes", "sha256")},
             "complete input EOF, bytes and nine fields")
        git = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if "git_blob_sha" in want:
            need(git == want["git_blob_sha"], "full control Git identity")
        return raw, {"path": str(path), **pin(raw), "git_blob_sha": git, "entity": entity(after), "whole_EOF": True}
    finally:
        if fd is not None:
            os.close(fd)
        for directory in reversed(parents):
            os.close(directory)

def module(raw, name, path):
    ast.parse(raw, str(path))
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result

def once(raw, before, after):
    need(raw.count(before) == 1 and before != after, "one complete nontrivial body replacement")
    return raw.replace(before, after, 1)

def body(raw):
    return {**pin(raw), "text": raw.decode("utf-8")}

PARENT = {
    "runtime": {"bytes": 15674964, "sha256": "917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"},
    "semantic33": {"bytes": 15691187, "sha256": "22b43010349208b9e71804cce5bf8fbc207c75b5b0c88eaa2d47259de780eca1"},
    "union157": {"bytes": 6053284, "sha256": "c6fab554cb2edaa97474dacd3748cca3fca126c0997e67e986d6a49c5e84a51f"},
    "baseline": {"bytes": 15614669, "sha256": "b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a"},
    "source_proof_zlib": {"bytes": 5151575, "sha256": "98ae4c47b54436b1232eca6c6d1c15a569ada3d7c3eb9a80453d6a7fbd6b4ff6"},
    "source_proof_decoded": {"bytes": 25986966, "sha256": "330512944509151cfa9f9e4868c1114d11534204b50956887ef9356b83723126"},
    "primitive_inputs": {"bytes": 6191, "sha256": "d1e7c26f52bbab8665904c1df06fc75ed634def01d0f122c2aa6e59ef9560a13"},
    "primitive_proof": {"bytes": 230857, "sha256": "36ebac466d0557d3e63e8682616101a166b3479d223e4701dc4cab3018660cfe"},
}

def decode_source_proof(packed):
    need(pin(packed) == PARENT["source_proof_zlib"], "full fixed compressed source proof")
    decoder = zlib.decompressobj()
    raw = decoder.decompress(packed, 134217729)
    need(len(raw) <= 134217728 and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
         and decoder.flush() == b"", "original 128MiB ceiling and whole single zlib EOF")
    need(pin(raw) == PARENT["source_proof_decoded"], "entire canonical original source proof")
    value = document(raw)
    need(enc(value) == raw, "complete canonical source-proof inverse")
    return value

def check_parent(M, F, D, runtime, semantic, baseline, union, proof):
    need(M.LIMITS == D.LIMITS and proof["original14_limits"] == D.LIMITS, "all original14 source limits")
    need(proof["schema"] == "heptatorch.current4483.complete-physical-semantic-owner-source-relation.v1"
         and proof["status"] == "PASS_CURRENT4483_COMPLETE_SOURCE_CONSTRUCTION_ONLY"
         and proof["Core_grant"] is False and proof["model_executed"] is False
         and proof["full_SOURCE_admission"] is None and proof["original32_admission"] is None,
         "source-only parent and no inherited Core permission")
    for key, role in (("current_physical", "runtime"), ("current_semantic", "semantic33"),
                      ("current_union", "union157"), ("original4456_baseline", "baseline")):
        need(proof[key] == PARENT[role], "complete parent endpoint")
    physical = M.parse_source(runtime)
    current = M.parse_source(semantic)
    old = M.parse_source(baseline)
    need(old["functions"] == 4456 and physical["functions"] == current["functions"] == 4483,
         "complete original/current populations")
    need({k: physical[k] for k in D.COUNTS} == proof["complete_physical_counts"]
         == {"functions": 4483, "blocks": 44388, "instructions": 210013}, "full physical counts")
    need({k: current[k] for k in D.COUNTS} == proof["complete_semantic_counts"]
         == {"functions": 4483, "blocks": 44481, "instructions": 210341}, "full semantic33 counts")
    need(current["signatures"] == physical["signatures"] and not current["imports"] and not old["imports"],
         "whole current ABIs and effects")
    rows = proof["complete33_projections"]
    need(len(rows) == 33 and len({x["function"] for x in rows}) == 33
         and {"getw", "so_uget"}.isdisjoint(x["function"] for x in rows), "all original33 disjoint projections")
    forward = runtime
    for row in rows:
        a, b = row["physical"]["text"].encode(), row["semantic"]["text"].encode()
        need(pin(a) == {k: row["physical"][k] for k in ("bytes", "sha256")}
             and pin(b) == {k: row["semantic"][k] for k in ("bytes", "sha256")}
             and pin(forward) == row["before"], "complete prior projection stage input")
        forward = once(forward, a, b)
        need(pin(forward) == row["after"], "complete prior projection stage output")
    need(forward == semantic, "whole original33 source transformation")
    reverse = semantic
    for row in reversed(rows):
        need(pin(reverse) == row["after"], "prior inverse stage input")
        reverse = once(reverse, row["semantic"]["text"].encode(), row["physical"]["text"].encode())
        need(pin(reverse) == row["before"], "prior inverse stage output")
    need(reverse == runtime, "whole original33 inverse")
    inventory = proof["whole_current_semantic_function_rows"]
    need(len(inventory) == 4483 and len({x["function"] for x in inventory}) == 4483, "all4483 existing source rows")
    projected_names = {x["function"] for x in rows}
    for row in inventory:
        name = row["function"]
        raw = current["definitions"][name]
        need(raw == row["text"].encode() and pin(raw) == {k: row[k] for k in ("bytes", "sha256")}
             and D.plain(current["signatures"][name]) == row["signature"]
             and sorted(current["calls"][name]) == row["calls"], "all actual current definition fields")
        same = raw == physical["definitions"][name]
        need(row["same_physical_body"] is same and same == (name not in projected_names),
             "all4450 actual unprojected physical bodies")
    need(len(union["functions"]) == 157 and len(union["new_helpers"]) == 27
         and union["current_semantic"] == PARENT["semantic33"]
         and union["parent_runtime"] == PARENT["baseline"], "entire157/27 source union")
    need(F.apply_dictionary(old["definitions"], union) == current["definitions"],
         "all4483 reconstructed by original complete constructor")
    retained = proof["all147_original_function_edit_prefixes"]
    need(len(retained) == 147 and len({x["function"] for x in retained}) == 147, "all original147 prefixes")
    for row in retained:
        current_row = union["functions"][row["function"]]
        need(pin(enc(current_row)) == row["current"] and row["full_original_prefix_retained"] is True
             and len(current_row["exact_edits"]) == row["current_edits"]
             and 0 < row["original_edits"] <= row["current_edits"], "entire previously certified147 row")
    inverse = F.positioned_union_inverse(semantic, union, baseline, 157, 27)
    need(inverse == proof["complete_current_positioned_inverse"], "whole existing positioned inverse independently repeated")
    original8 = F.semantic_negative_controls(M, old["definitions"], current["definitions"], union)
    additional24 = D.additional_negatives(F, old["definitions"], current["definitions"], union)
    need(original8 == proof["original8_construction_mutations"]
         and additional24 == proof["additional24_construction_mutations"],
         "original8 plus additional24 actual construction refusals repeated exactly")
    return physical, current, old, original8, additional24


def projected_union(parent, rows, semantic_pin, certificate_pin):
    candidate = copy.deepcopy(parent)
    candidate["schema"] = "heptatorch.current4483.original4456.owner-union-model35.v1"
    candidate["current_semantic"] = semantic_pin
    candidate["parent_owner_union157"] = PARENT["union157"]
    candidate["semantic_projection"] = {
        "schema": "heptatorch.explicit-current4483-two-word-primitive-projection.v1",
        "previous_projected_bodies": 33, "current_projected_bodies": 35,
        "all_physical_function_bodies": 4483, "unprojected_physical_bodies": 4448,
        "functions": ["getw", "so_uget"], "complete_symbolic_certificate": certificate_pin,
        "original_VM_changed": False, "original_fixture_pins_changed": False,
        "internal_instruction_count_equivalence_claimed": False,
        "model_execution": False, "Core_grant": False, "full_SOURCE_admission": None,
    }
    for row in rows:
        name = row["function"]
        need(name in candidate["functions"] and name not in candidate["new_helpers"],
             "both primitive endpoints have complete original-baseline function rows")
        target = candidate["functions"][name]
        need(target["after"] == row["physical"], "actual current157 primitive endpoint")
        target["exact_edits"].append({"before": row["physical"]["text"], "after": row["semantic"]["text"]})
        target["after"] = copy.deepcopy(row["semantic"])
    candidate["model_executed"] = False
    candidate["full_SOURCE_admission"] = None
    return candidate

def validate_projection_union(F, baseline_defs, semantic_defs, parent, candidate, rows, semantic_pin, certificate_pin):
    expected = projected_union(parent, rows, semantic_pin, certificate_pin)
    need(candidate == expected, "exact complete157 prefix,27 helpers and two explicit certified projections")
    need(len(candidate["functions"]) == 157 and len(candidate["new_helpers"]) == 27,
         "retain complete157/27 union population including net-identity function rows")
    for name, row in parent["functions"].items():
        after = candidate["functions"][name]
        need(after["before"] == row["before"]
             and after["exact_edits"][:len(row["exact_edits"])] == row["exact_edits"],
             "whole existing157 edit chains retained verbatim as prefixes")
        if name not in ("getw", "so_uget"):
            need(after == row, "all other155 function rows bytewise unchanged")
    need(candidate["new_helpers"] == parent["new_helpers"], "all27 helpers remain whole and unchanged")
    need(F.apply_dictionary(baseline_defs, candidate) == semantic_defs,
         "original complete constructor still rebuilds every model35 definition")
    return True

def projection_refusals(F, baseline_defs, semantic_defs, parent, candidate, rows, semantic_pin, certificate_pin):
    variants = []
    def add(name, edit):
        test = copy.deepcopy(candidate)
        edit(test)
        variants.append((name, test))
    add("remove-net-identity-getw-row", lambda x: x["functions"].pop("getw"))
    add("remove-net-identity-so-uget-row", lambda x: x["functions"].pop("so_uget"))
    add("remove-getw-projection-edit", lambda x: x["functions"]["getw"]["exact_edits"].pop())
    add("remove-so-uget-projection-edit", lambda x: x["functions"]["so_uget"]["exact_edits"].pop())
    add("alter-retained-getw-prefix", lambda x: x["functions"]["getw"]["exact_edits"][0].__setitem__(
        "before", x["functions"]["getw"]["exact_edits"][0]["before"] + "\n"))
    helper = sorted(candidate["new_helpers"])[0]
    add("alter-one-complete-helper", lambda x: x["new_helpers"][helper].__setitem__(
        "text", x["new_helpers"][helper]["text"] + "\n"))
    need(len(candidate["functions"]["getw"]["exact_edits"]) >= 2, "two or more complete getw stages")
    add("reverse-retained-getw-chain", lambda x: x["functions"]["getw"]["exact_edits"].reverse())
    add("substitute-parent-semantic-identity", lambda x: x.__setitem__("current_semantic", PARENT["semantic33"]))
    add("change-parent-union-identity", lambda x: x["parent_owner_union157"].__setitem__("sha256", "0" * 64))
    add("change-symbolic-certificate", lambda x: x["semantic_projection"]["complete_symbolic_certificate"].__setitem__("sha256", "0" * 64))
    add("reduce-physical-function-count", lambda x: x["semantic_projection"].__setitem__("all_physical_function_bodies", 4482))
    add("reduce-original-helper-count", lambda x: x.__setitem__("owner_helper_rows", 26))
    result = []
    for name, test in variants:
        error = None
        try:
            validate_projection_union(F, baseline_defs, semantic_defs, parent, test, rows, semantic_pin, certificate_pin)
        except Exception as exc:
            error = {"type": type(exc).__name__, "message": str(exc)}
        need(error is not None, "each actual projection consumer mutant must reject")
        result.append({"name": name, "mutated_complete_union": pin(enc(test)),
                       "rejected": True, "actual_error": error})
    need(len(result) == 12, "all projection binding refusals")
    return result


def derive(M, F, D, E, payload):
    for role in ("runtime", "semantic33", "union157", "baseline", "primitive_inputs", "primitive_proof"):
        need(pin(payload[role]) == PARENT[role], "whole fixed projection input: " + role)
    runtime, semantic33, baseline = (payload[k] for k in ("runtime", "semantic33", "baseline"))
    parent = document(payload["union157"])
    need(enc(parent) == payload["union157"], "canonical current157 union")
    proof = decode_source_proof(payload["source_proof_zlib"])
    physical, current33, old, original8, additional24 = check_parent(
        M, F, D, runtime, semantic33, baseline, parent, proof)
    sources = E.verify_pins(document(payload["primitive_inputs"]))
    certificate = E.build_proof(sources)
    need(E.canonical(certificate) == payload["primitive_proof"],
         "whole actual two-reader theorem independently reexecuted including14 real source refusals")
    semantic35 = semantic33
    added_rows = []
    for name in ("getw", "so_uget"):
        before = sources["new_" + name].encode()
        after = sources["old_" + name].encode()
        need(current33["definitions"][name] == physical["definitions"][name] == before,
             "actual physical primitive projected only at this explicit stage")
        before_pin = pin(semantic35)
        semantic35 = once(semantic35, before, after)
        added_rows.append({"function": name, "before": before_pin, "after": pin(semantic35),
                           "physical": body(before), "semantic": body(after),
                           "equivalence": name, "complete_symbolic_certificate": PARENT["primitive_proof"]})
    need(len(semantic35) == 15690136, "complete two-body byte-length relation")
    model = M.parse_source(semantic35)
    need({k: model[k] for k in D.COUNTS} == {"functions": 4483, "blocks": 44487, "instructions": 210318},
         "actual complete model35 source counts")
    need(model["signatures"] == current33["signatures"] == physical["signatures"], "all4483 ABIs and effects unchanged")
    rows35 = copy.deepcopy(proof["complete33_projections"]) + added_rows
    projected_names = {row["function"] for row in rows35}
    need(len(rows35) == len(projected_names) == 35, "entire explicit35 projected population")
    forward = runtime
    for row in rows35:
        need(pin(forward) == row["before"], "whole35 forward stage input")
        forward = once(forward, row["physical"]["text"].encode(), row["semantic"]["text"].encode())
        need(pin(forward) == row["after"], "whole35 forward stage output")
    need(forward == semantic35, "all35 exact complete bodies reconstruct semantic bytes")
    inverse = semantic35
    for row in reversed(rows35):
        need(pin(inverse) == row["after"], "whole35 inverse stage input")
        inverse = once(inverse, row["semantic"]["text"].encode(), row["physical"]["text"].encode())
        need(pin(inverse) == row["before"], "whole35 inverse stage output")
    need(inverse == runtime, "all35 complete reverse edits reconstruct actual physical source")
    inventory = []
    for name, raw in sorted(model["definitions"].items()):
        unchanged = raw == physical["definitions"][name]
        need(unchanged == (name not in projected_names), "exact4448 unprojected physical bodies")
        if name not in ("getw", "so_uget"):
            need(raw == current33["definitions"][name]
                 and model["calls"][name] == current33["calls"][name], "all4481 other semantic bodies and calls unchanged")
        inventory.append({"function": name, "physical": pin(physical["definitions"][name]),
                          "semantic33": pin(current33["definitions"][name]), "semantic35": pin(raw),
                          "signature": D.plain(model["signatures"][name]), "calls": sorted(model["calls"][name]),
                          "same_physical_body": unchanged, "explicit_projection": name in projected_names})
    need(len(inventory) == 4483 and sum(row["same_physical_body"] for row in inventory) == 4448,
         "complete current function inventory")
    candidate = projected_union(parent, added_rows, pin(semantic35), PARENT["primitive_proof"])
    validate_projection_union(F, old["definitions"], model["definitions"], parent, candidate,
                              added_rows, pin(semantic35), PARENT["primitive_proof"])
    candidate_raw = enc(candidate)
    positioned = F.positioned_union_inverse(semantic35, candidate, baseline, 157, 27)
    model8 = F.semantic_negative_controls(M, old["definitions"], model["definitions"], candidate)
    need(model8["count"] == 8 and len(model8["controls"]) == 8
         and all(row["rejected"] for row in model8["controls"]), "all original8 algorithms also run on model35")
    refusals = projection_refusals(F, old["definitions"], model["definitions"], parent, candidate,
                                  added_rows, pin(semantic35), PARENT["primitive_proof"])
    prefix_rows = []
    for name, row in sorted(parent["functions"].items()):
        after = candidate["functions"][name]
        prefix_rows.append({"function": name, "whole_parent_row": pin(enc(row)),
                            "whole_current_row": pin(enc(after)), "original_edit_count": len(row["exact_edits"]),
                            "current_edit_count": len(after["exact_edits"]), "complete_original_prefix_preserved": True,
                            "net_identity_row_retained": after["before"] == after["after"]})
    result = {
        "schema": "heptatorch.current4483.complete35-source-projection-and-owner157-union.v1",
        "status": "PASS_COMPLETE_EXPLICIT35_SOURCE_CONSTRUCTION_ONLY",
        "actual_physical": pin(runtime), "parent_semantic33": pin(semantic33), "current_semantic35": pin(semantic35),
        "parent_union157": pin(payload["union157"]), "current_union157": pin(candidate_raw),
        "original4456_baseline": pin(baseline), "parent_source_relation": PARENT["source_proof_decoded"],
        "original14_limits": D.LIMITS,
        "physical_counts": {k: physical[k] for k in D.COUNTS},
        "semantic33_counts": {k: current33[k] for k in D.COUNTS},
        "semantic35_counts": {k: model[k] for k in D.COUNTS},
        "all35_complete_projection_bodies_and_stages": rows35,
        "all4483_body_ABI_call_rows": inventory,
        "all157_complete_edit_prefixes": prefix_rows,
        "all147_original_prefix_records_preserved": proof["all147_original_function_edit_prefixes"],
        "complete_model35_positioned_union_inverse": positioned,
        "complete_current_model_union_utf8": candidate_raw.decode(),
        "entire_original27_helpers_unchanged": True,
        "complete_source_owned_primitive_certificate": certificate,
        "original8_and_additional24_constructor_refusals": {"original8": original8, "additional24": additional24},
        "original8_algorithms_on_model35": model8, "additional12_projection_consumer_refusals": refusals,
        "all4448_unprojected_bodies_are_actual_physical": True,
        "all4481_other_semantic_bodies_unchanged": True,
        "original_VM_changed": False, "original_fixture_primitive_pins_changed": False,
        "original_Owner_model_executed": False, "Core_models_started": False,
        "compiler_executed": False, "native_executed": False, "Torch_executed": False,
        "Core_grant": False, "full_SOURCE_admission": None, "original32_SOURCE_admission": None,
    }
    return {"semantic35": semantic35, "union157": candidate_raw, "proof": result,
            "refusals": {"original8": original8, "additional24": additional24,
                         "model35_original8": model8, "projection_consumer12": refusals}}

CONTROLS = json.loads("{\"D\":{\"bytes\":43311,\"sha256\":\"081a33f60e15d8538822848264c9c8eb1ffbc524671911aa597f6ea7a1648911\",\"git_blob_sha\":\"3ceaf1b069de035b068e5a41e70013c2381f9c50\"},\"F\":{\"bytes\":69653,\"sha256\":\"b0435ea43d237913bb40d362b8d52d95b8428607455788c3f077dcb365bfc1e8\",\"git_blob_sha\":\"b6bbdbc75486b406bfb1f74b8566b075a2aa6138\"},\"M\":{\"bytes\":18797,\"sha256\":\"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c\",\"git_blob_sha\":\"bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376\"},\"E\":{\"bytes\":31054,\"sha256\":\"01e7e7d46b1f463b06d86ab942d476f417e18e8ee837bace6e5d407d80c61614\",\"git_blob_sha\":\"d4e3adc2e6e361c1413ac4fba0e70a4e27a36f09\"}}")

CONTROL_FILES = {
    "D": ("current", "inputs/DERIVE_CURRENT4483_SEMANTIC_OWNER_UNION.v1.py"),
    "F": ("current", "inputs/ORIGINAL147_SEMANTIC_FACTORY.py"),
    "M": ("current", "inputs/ACTIVE_SOURCE_BUILDER.py"),
    "E": ("primitive", "CHECK_CURRENT4483_WORD_PRIMITIVE_EQUIVALENCE.v1.py"),
}
INPUT_FILES = {
    "runtime": ("current", "inputs/runtime.hepta"),
    "semantic33": ("current", "source-construction-diagnostic-v2/CURRENT4483_SEMANTIC_VIEW.hepta"),
    "union157": ("current", "source-construction-diagnostic-v2/CURRENT4483_OWNER_UNION_SPEC.json"),
    "baseline": ("current", "source-construction-diagnostic-v2/ORIGINAL4456_BASELINE.hepta"),
    "source_proof_zlib": ("current", "source-construction-diagnostic-v2/COMPLETE_SOURCE_RELATION.json.zlib"),
    "primitive_inputs": ("primitive", "FIXED_PRIMITIVE_SOURCE_INPUTS.json"),
    "primitive_proof": ("primitive", "actual/COMPLETE_SYMBOLIC_PROOF.json"),
}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--current-root", required=True)
    parser.add_argument("--primitive-root", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    roots = {"current": Path(args.current_root), "primitive": Path(args.primitive_root)}
    start, cpu = time.monotonic(), time.process_time()
    modules, identities, paths = {}, {}, {}
    for key, (root, name) in CONTROL_FILES.items():
        path = roots[root] / name
        raw, row = whole(path, CONTROLS[key])
        modules[key] = module(raw, "_current4483_model35_" + key, path)
        identities["control/" + key] = row
        paths["control/" + key] = (path, CONTROLS[key])
    payload = {}
    for key, (root, name) in INPUT_FILES.items():
        path = roots[root] / name
        payload[key], row = whole(path, PARENT[key])
        identities["input/" + key] = row
        paths["input/" + key] = (path, PARENT[key])
    result = derive(modules["M"], modules["F"], modules["D"], modules["E"], payload)
    for role, (path, want) in paths.items():
        raw, observed = whole(path, want)
        need(observed == identities[role], "complete unchanged input entity after construction")
        del raw
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=False)
    class Emitter:
        def emit(self, path, data):
            path = Path(path)
            need(path.parent == out and type(data) is bytes, "only complete output bytes at new root")
            with path.open("xb") as handle:
                handle.write(data)
            back, record = whole(path, pin(data))
            need(back == data, "complete new output readback")
            return record
    emitter = Emitter()
    outputs = {}
    outputs["semantic35"] = emitter.emit(out / "CURRENT4483_SEMANTIC_VIEW35.hepta", result["semantic35"])
    outputs["union157"] = emitter.emit(out / "CURRENT4483_OWNER_UNION_MODEL35.json", result["union157"])
    outputs["proof"] = modules["D"].packed(emitter, out / "COMPLETE_TWO_PRIMITIVE_SOURCE_PROJECTION.json.zlib",
                                           result["proof"])
    need(set(outputs["proof"]) == {"compressed", "decoded"}, "original packed two-field contract")
    outputs["refusals"] = emitter.emit(out / "ORIGINAL_CONSTRUCTION_AND_PROJECTION_REFUSALS.json", enc(result["refusals"]))
    report = {
        "schema": "heptatorch.current4483.explicit35-source-construction-actual.v1",
        "status": result["proof"]["status"],
        "all_input_entities": identities, "outputs": outputs,
        "complete_physical_counts": result["proof"]["physical_counts"],
        "complete_semantic35_counts": result["proof"]["semantic35_counts"],
        "original_projected_bodies": 33, "new_certified_primitive_projections": 2,
        "total_projected_bodies": 35, "unchanged_physical_function_bodies": 4448,
        "owner_function_rows": 157, "unchanged_owner_helpers": 27,
        "retained_original147_prefixes": 147, "retained_current157_prefixes": 157,
        "original8_constructor_refusals": 8, "original_additional24_constructor_refusals": 24,
        "original8_algorithms_on_model35": 8, "new_projection_consumer_refusals": 12,
        "source_owned_primitive_semantic_refusals": 14,
        "elapsed_seconds": time.monotonic() - start, "CPU_seconds": time.process_time() - cpu,
        "original14_limits": modules["D"].LIMITS,
        "original_VM_changed": False, "original_fixture_primitive_pins_changed": False,
        "original_Owner_model_executed": False, "Core_models_started": False,
        "compiler_executed": False, "native_executed": False, "Torch_executed": False,
        "Core_grant": False, "full_SOURCE_admission": None, "original32_SOURCE_admission": None,
        "resource_enforcement_authority": "separate actual supervising process record; this pure constructor grants no aggregate qualification",
        "original_SOURCE_budget": {"inner_seconds": 180, "outer_seconds": 420, "memory_bytes": 2147483648},
    }
    report_record = emitter.emit(out / "REPORT.json", enc(report))
    print(json.dumps({"status": report["status"], "report": report_record, "outputs": outputs},
                     sort_keys=True, separators=(",", ":")))

if __name__ == "__main__":
    main()
