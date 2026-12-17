"""Recover the whole original native gate after new-image admission changes."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = HERE.parent / "rankn_strided_autograd_v1/native.py"
SPEC = HERE / "native-edits.json"
ORIGINAL_SHA = "d494b1907cd50f4967483ba84f0d7cb1edae8842df0cbf7d94c7420facb81157"


def derive():
    raw, edits = ORIGINAL.read_bytes(), SPEC.read_bytes()
    specification = json.loads(edits)
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA or specification["original"]["sha256"] != ORIGINAL_SHA:
        raise ValueError("entire frozen2394 native producer")
    source = raw
    for item in specification["edits"]:
        before, after = item["before"].encode(), item["after"].encode()
        if source.count(before) != item["count"] or after in source:
            raise ValueError("whole counted admission-only edit")
        source = source.replace(before, after)
    inverse = source
    for item in reversed(specification["edits"]):
        before, after = item["before"].encode(), item["after"].encode()
        if inverse.count(after) != item["count"]:
            raise ValueError("whole counted native-source inverse")
        inverse = inverse.replace(after, before)
    if inverse != raw or len(source) != specification["derived"]["bytes"] or hashlib.sha256(source).hexdigest() != specification["derived"]["sha256"]:
        raise ValueError("every original native producer byte recovered")
    def functions(data):
        text = data.decode()
        return {node.name: ast.get_source_segment(text,node) for node in ast.parse(text).body
                if isinstance(node,ast.FunctionDef)}
    original, derived = functions(raw), functions(source)
    if any(original[name] != derived[name] for name in specification["unchanged_complete_functions"]):
        raise ValueError("every original numerical and ownership function unchanged")
    if raw != ORIGINAL.read_bytes() or edits != SPEC.read_bytes():
        raise ValueError("all complete derivation inputs remain unchanged")
    return source, dict(original_sha256=ORIGINAL_SHA,derived_sha256=hashlib.sha256(source).hexdigest(),
        edits_sha256=hashlib.sha256(edits).hexdigest(),complete_original_inverse=True,
        unchanged_complete_functions=specification["unchanged_complete_functions"],
        numerical_or_owner_predicates_changed=False)
