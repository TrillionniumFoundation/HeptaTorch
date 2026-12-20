"""Explicit current cat source relations and unchanged historical source proofs.

These checks bind full bodies and preserve the original canonical800 inverse.
They do not establish all-domain equivalence or replace the four native packets.
"""
import hashlib
import importlib.util
from pathlib import Path
import re

from main3908_original35_candidate_v1 import context

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = Path(__file__).with_name("coordinator-cat-model.json")
MODEL = {"bytes":38447,"sha256":"69119fc6bc9c53bdd58a0c57cbd505d1c30c4aa66e2af956096677601f931691"}
FUNCTION = re.compile(rb"^(fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([A-Za-z_][A-Za-z0-9_]*\)\n.*?^end\n)", re.M | re.S)


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def bodies(raw, count):
    matches = FUNCTION.findall(raw)
    value = {name.decode("ascii", "strict"): body for body, name in matches}
    need(len(matches) == len(value) == count, "complete source body inventory")
    return value


def module(path, name, expected, inputs):
    raw = inputs.bind(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    need(spec is not None and spec.loader is not None, "complete historical source module")
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def cat_source_binding(repository, directory, inputs):
    need(Path(repository).resolve(strict=True) == ROOT, "explicit source repository")
    inputs.bind(Path(__file__).resolve())
    raw = inputs.bind(MODEL_PATH, MODEL["sha256"])
    need(identity(raw) == MODEL, "whole reviewed cat relation model")
    model = context.decode(raw)
    need(model["schema"] == "heptatorch.main3908.original35.cat-source-relations.v1"
         and model["source"] == {"bytes":12839315, "sha256":context.SOURCE}
         and model["canonical_source"] == {"bytes":2664217, "sha256":context.FIXTURE_SOURCE}
         and [row["name"] for row in model["complete_comparisons"]] ==
             ["concat_copy", "incoming_describe_cat", "tensor_join"]
         and model["complete_dependency_closure_claimed"] is False
         and model["numerical_qualification_transferred"] is False,
         "current and historical sources have separate complete identities")
    actual_raw = inputs.bind(Path(directory) / "runtime.hepta", context.SOURCE)
    need(identity(actual_raw) == model["source"], "complete actual main3908 source")
    actual = bodies(actual_raw, 3908)
    old_raw = inputs.bind(ROOT / "tools/current_runtime/source/runtime.hepta", context.FIXTURE_SOURCE)
    need(identity(old_raw) == model["canonical_source"], "entire original canonical800 source unchanged")
    old = bodies(old_raw, 800)
    outer = module(ROOT / "tools/current_runtime/fusion_source_transition.py",
                   "main3908_cat_historical800_inverse",
                   "f6367a2fba18703e9d807f250e18d503c717969454369754166ee510640c7a40", inputs)
    historical700, outer_proof = outer.restore_source(old_raw, inputs.bind)
    transition = module(ROOT / "tools/current_runtime/cat_source_transition.py",
                        "main3908_cat_historical700_inverse",
                        "dd52101c7369946c2534871653d97703329f4f35fca48574e7b3545810aa00a3", inputs)
    restored, proof = transition.restore_source(historical700, inputs.bind)
    need(transition.SOURCE == outer.PARENT_SOURCE == identity(historical700)["sha256"]
         and identity(restored)["sha256"] == transition.PARENT_SOURCE,
         "entire original800 to700 and pre-cat inverses remain mandatory")
    old700 = transition.functions(historical700)
    forwarder = model["complete_forwarder"]
    expected = (
        "fn main3884calls_getw_23(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\n"
        "block b0(v0:mutbuf,v1:u64)\n"
        '  v2:u64 = call(v0,v1) {"function":"getw"}\n'
        "  ret(v2)\nend\n").encode("ascii")
    need(actual[forwarder["name"]] == expected == forwarder["body"].encode("ascii")
         and identity(expected) == forwarder["identity"],
         "whole current one-call forwarding body")
    relations = []
    for row in model["complete_comparisons"]:
        name = row["name"]
        current, canonical = actual[name], old[name]
        need(identity(current) == row["actual_body"]
             and current == row["complete_actual_body"].encode("ascii")
             and identity(canonical) == row["canonical_body"]
             and canonical == row["complete_canonical_body"].encode("ascii")
             and old700[name] == canonical,
             "complete current and original cat bodies: " + name)
        normalized = current
        for edit in row["edits"]:
            before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
            need(normalized.count(before) == edit["count"], "exact forwarding call count")
            changed = normalized.replace(before, after)
            need(changed.count(after) == edit["count"]
                 and changed.replace(after, before) == normalized, "whole forwarding inverse")
            normalized = changed
        need(normalized == canonical, "all remaining complete body bytes equal")
        relations.append({"name":name, "actual_body":identity(current),
                          "canonical_body":identity(canonical), "complete_edits":row["edits"],
                          "complete_body_inverse_exact":True,
                          "transitive_dependency_equivalence_claimed":False})
    return {
        "schema":"heptatorch.main3908.original35.cat-source-bindings.v1",
        "source_sha256":context.SOURCE, "native_sha256":context.IMAGE,
        "functions":3908, "units":64, "complete_model":MODEL,
        "complete_actual_body_relationships":relations,
        "complete_current_forwarder":identity(expected),
        "historical_canonical800_source":model["canonical_source"],
        "historical_outer_source_inverse":outer_proof,
        "historical_cat_transition":proof,
        "current_source_replaced_by_historical_source":False,
        "complete_dependency_closure_claimed":False,
        "original_four_native_packets_and_capacity_case_still_required":True,
        "runtime_qualification_transferred":False,
    }
