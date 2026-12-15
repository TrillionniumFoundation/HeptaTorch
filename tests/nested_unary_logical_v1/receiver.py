"""Reproduce and reverse every complete logical receiving-admission source change."""
import ast
import copy
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEDGER = HERE / "receiving-edits.json"
LEDGER_SHA = "ec758c539a474795921376d2a15e2ccc1a4974fa3e433179d05add9eb9aa75b1"
EXPECTED = {"six-ledger", "six-adapters", "six-execute", "seven-adapters",
            "seven-execute", "seven-check", "seven-native230"}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def literal(original, edits):
    body, offsets = original, []
    for edit in edits:
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(before != after and count > 0 and body.count(before) == count,
             "every complete receiving literal has its exact declared multiplicity")
        cursor = 0
        for _ in range(count):
            at = body.index(before, cursor)
            body = body[:at] + after + body[at + len(before):]
            offsets.append((at, before, after))
            cursor = at + len(after)
    inverse = body
    for at, before, after in reversed(offsets):
        need(inverse[at:at + len(after)] == after, "entire receiving source inverse offset")
        inverse = inverse[:at] + before + inverse[at + len(after):]
    need(inverse == original, "every byte of the complete original producer recovered")
    return body


def serialized(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def json_source(original, changes):
    value = json.loads(original)
    need(serialized(value) == original, "complete original ledger serialization reproduced")
    def parent(path):
        current = value
        for key in path[:-1]:
            current = current[key]
        return current, path[-1]
    for edit in changes:
        current, key = parent(edit["path"])
        if edit["op"] == "append":
            need(isinstance(current[key], list) and len(current[key]) == edit["original_length"],
                 "entire inherited source-edit list before its explicit receiving suffix")
            current[key].extend(copy.deepcopy(edit["tail"]))
        else:
            need(edit["op"] == "set" and (key in current) == edit["existed"]
                 and current.get(key) == edit["before"], "exact old ledger field")
            current[key] = copy.deepcopy(edit["after"])
    body = serialized(value)
    for edit in reversed(changes):
        current, key = parent(edit["path"])
        if edit["op"] == "append":
            count = edit["original_length"]
            need(len(current[key]) == count + len(edit["tail"])
                 and current[key][count:] == edit["tail"], "entire explicit receiving source suffix")
            del current[key][count:]
        else:
            need(current[key] == edit["after"], "complete receiving ledger field inverse")
            if edit["existed"]:
                current[key] = copy.deepcopy(edit["before"])
            else:
                del current[key]
    need(serialized(value) == original, "whole original ledger recovered including its formatting")
    return body


def derive():
    need(__debug__, "all complete receiving source assertions enabled")
    inputs = {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or fact == expected, "exact whole receiving source input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "complete input unchanged during derivation")
        return raw
    read(Path(__file__).resolve())
    raw = read(LEDGER)
    need(identity(raw)["sha256"] == LEDGER_SHA, "entire fixed receiving source ledger")
    ledger = json.loads(raw)
    need(ledger["schema"] == "heptatorch.unary2371.logical-receiving-source.v1"
         and ledger["functions"] == 2371 and ledger["profile"] == "nestedint32unary_2371"
         and set(ledger["files"]) == EXPECTED and ledger["original_complete_stages"] == 14,
         "exact receiving profile and all fourteen inherited logical stages")
    sources, proofs = {}, {}
    for key, row in ledger["files"].items():
        path = ROOT / row["original_path"]
        original = read(path, row["original"])
        if row["kind"] == "literal":
            derived = literal(original, row["edits"])
        else:
            need(row["kind"] == "json", "explicit complete source transformation kind")
            derived = json_source(original, row["changes"])
        need(identity(derived) == row["derived"], "entire receiving producer derived exactly: " + key)
        current_path = ROOT / row["current_path"] if row["current_path"] else None
        if current_path is not None:
            need(read(current_path, row["derived"]) == derived, "entire physical receiving producer")
        if row["original_path"].endswith(".py"):
            ast.parse(original, filename=str(path))
            ast.parse(derived, filename=str(current_path or path) + ":receiving2371")
        sources[key] = derived
        proofs[key] = dict(original_path=str(path.resolve()),
            current_path=str(current_path.resolve()) if current_path else None,
            original=row["original"], derived=row["derived"],
            complete_original_source_inverse=True, edits=row.get("edits"),
            json_changes=row.get("changes"), virtual_receiving_body=current_path is None)
    for relative, fact in ledger["complete_support_sources"].items():
        support = read(ROOT / relative, fact)
        ast.parse(support, filename=relative)
    for path, fact in inputs.items():
        need(identity(Path(path).read_bytes()) == fact, "all original and receiving source files unchanged")
    return sources, dict(schema="heptatorch.unary2371.logical-receiving-source-proof.v1",
        functions=2371, profile="nestedint32unary_2371", ledger=identity(raw),
        files=proofs, complete_inputs=inputs, complete_original_source_inverses=True,
        original_complete_stages=14, original_six_dtype_and_extended_seven_dtype_populations_unchanged=True,
        original_options320_final_gate_predicates_unchanged=True,
        original_complete_bind_function=ledger["original_native_bind_function"],
        receiving_complete_bind_function=ledger["receiving_native_bind_function"],
        native_application_executed=False, actual_Torch_executed=False,
        numerical_qualification_transferred=False)
