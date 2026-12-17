"""Strict inline geometry extension of the unchanged complete typed Owner reader."""
import hashlib
import json
from pathlib import Path
import types

DERIVED_SHA = "cc90699260f46981a46dc18bd674b936d23d66aa4f8b1faf50feaf8943bc353e"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(original, source, output):
    original.owner_module(source, output)
    typed_path = output / "source/tests/typed_clone_retained_lifecycle_v1/derived-owner.py"
    raw = typed_path.read_bytes()
    need(pin(raw)["sha256"] == DERIVED_SHA, "entire unchanged high-rank typed Owner source")
    text = raw.decode()
    edits = []

    def change(before, after):
        nonlocal text
        need(text.count(before) == 1 and after not in text, "one exact inline geometry source site")
        text = text.replace(before, after)
        edits.append(dict(before=before, after=after, count=1))

    change('need(5 <= rank <= 64 and dtype in (5, 6), "explicit Half/BFloat16 high-rank decoder contract")',
           'need(0 <= rank <= 64 and dtype in (5, 6), "explicit Half/BFloat16 inline and extended geometry contract")')
    begin = text.index('        need(node[12] == base.UNION_TAG')
    end = text.index('        need(math.prod(shape)', begin)
    previous_geometry = text[begin:end]
    inline_geometry = (
        "        geometry_hold = geometry_bytes = geometry_storage = 0\n"
        "        words = ()\n"
        "        if rank <= 4:\n"
        "            shape = list(node[12:12 + rank])\n"
        "            strides = list(node[16:16 + rank])\n"
        "        else:\n"
        + "".join("    " + line + "\n" for line in previous_geometry.splitlines())
    )
    change(previous_geometry, inline_geometry)
    change("        expected[12:20] = (base.UNION_TAG, geometry_hold, geometry_bytes, index, node[40], rank, 0, 0)",
           "        if rank <= 4:\n"
           "            expected[12:12 + rank] = shape\n"
           "            expected[16:16 + rank] = strides\n"
           "        else:\n"
           "            expected[12:20] = (base.UNION_TAG, geometry_hold, geometry_bytes, index, node[40], rank, 0, 0)")
    change('holds = {value["geometry_hold"]: value["node"] for value in tensors.values()}',
           'holds = {value["geometry_hold"]: value["node"] for value in tensors.values() if value["geometry_hold"]}')
    change('geometry_storages = [value["geometry_storage"] for value in tensors.values()]',
           'geometry_storages = [value["geometry_storage"] for value in tensors.values() if value["geometry_storage"]]')
    inverse = text
    for edit in reversed(edits):
        need(inverse.count(edit["after"]) == 1, "complete inline geometry inverse site")
        inverse = inverse.replace(edit["after"], edit["before"])
    need(inverse.encode() == raw, "every original complete 84-word/Owner/graph predicate recovered")
    target = output / "source/tests/typed_clone_inline_v1/derived-owner.py"
    target.parent.mkdir(parents=True, exist_ok=False)
    target.write_text(text)
    proof = dict(schema="heptatorch.typed-inline-clone.owner-derivation.v1",
        original=pin(raw), derived=pin(text.encode()), edits=edits,
        complete_original_source_inverse=True,
        every_extended_geometry_predicate_preserved=True,
        inline_unused_descriptor_words_checked_zero=True,
        all_84_descriptor_words_compared=True,
        all_data_storage_version_hold_and_graph_censuses_preserved=True,
        expected_tensor_arithmetic_computed=False)
    (target.parent/"derivation.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    module = types.ModuleType("inline60_complete_owner")
    module.__file__ = str(target)
    exec(compile(text, str(target), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, proof

