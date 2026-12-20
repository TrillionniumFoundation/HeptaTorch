"""Exact current3908 source guards for unchanged inherited Owner predicates.

The canonical800 source is a separately bound fixture lineage. Current wrappers
are never replaced by those historical bodies. Recorded alias and forwarding
comparisons describe source relationships only; every original numeric, Owner,
allocation, rollback and lifecycle predicate must still execute on the actual
candidate image.
"""
import hashlib
import json
from pathlib import Path
import re

from main3908_original35_candidate_v1 import context

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = Path(__file__).with_name("current-source-guard.json")
MODEL = {"bytes":260762,"sha256":"ccacc41e85c99fca575b9422b01087cf7edccb6ddf414a2608dcedd0ecfef71f"}
CANONICAL_SOURCE = {"bytes":2664217,"sha256":"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"}
FUNCTION = re.compile(rb"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)", re.M | re.S)


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def _model(inputs):
    inputs.bind(Path(__file__).resolve())
    raw = inputs.bind(MODEL_PATH, MODEL["sha256"])
    need(identity(raw) == MODEL, "complete reviewed current source guard model")
    model = json.loads(raw)
    need(model["schema"] == "heptatorch.main3908.original35.complete-source-guard-model.v1"
         and model["source"] == {"bytes":12839315, "sha256":context.SOURCE}
         and model["canonical_source"] == CANONICAL_SOURCE
         and model["canonical_parent"] == "5d19332f36bbc7b6a8193c1098c64d0bc96ec287"
         and len(model["complete_current_bodies"]) == 48
         and len(model["complete_canonical_comparisons"]) == 31,
         "exact current source and historical lineage scope")
    return model


def _canonical(inputs):
    path = ROOT / "tools/current_runtime/source/runtime.hepta"
    raw = inputs.bind(path, CANONICAL_SOURCE["sha256"])
    need(identity(raw) == CANONICAL_SOURCE, "entire unchanged canonical800 fixture source")
    matches = FUNCTION.findall(raw)
    bodies = {name.decode("ascii"): body for body, name in matches}
    need(len(matches) == len(bodies) == 800, "complete historical fixture function inventory")
    return bodies


def _current(bodies, model):
    need(type(bodies) is dict and len(bodies) == context.FUNCTIONS == 3908,
         "complete current core body map")
    for name, item in model["complete_current_bodies"].items():
        need(name in bodies and type(bodies[name]) is bytes
             and identity(bodies[name]) == {key: item[key] for key in ("bytes", "sha256")}
             and bodies[name] == item["body"].encode("ascii", "strict"),
             "complete actual current body: " + name)
    for suffix in (24, 26, 41):
        name = "main3884calls_getw_" + str(suffix)
        expected = (
            "fn " + name + "(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\n"
            "block b0(v0:mutbuf,v1:u64)\n"
            '  v2:u64 = call(v0,v1) {"function":"getw"}\n'
            "  ret(v2)\nend\n").encode("ascii")
        need(bodies[name] == expected, "complete one-call getw forwarder: " + name)


def _comparisons(bodies, canonical, model):
    result = {}
    for row in model["complete_canonical_comparisons"]:
        name, witness = row["name"], row["witness_name"]
        need(name not in result and identity(bodies[name]) == row["actual_body"]
             and identity(bodies[witness]) == row["witness_body"]
             and identity(canonical[name]) == row["canonical_body"],
             "whole current/canonical comparison identities: " + name)
        value = bodies[witness]
        for edit in row["edits"]:
            before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
            need(value.count(before) == edit["count"], "exact comparison edit occurrence: " + name)
            next_value = value.replace(before, after)
            need(next_value.count(after) == edit["count"]
                 and next_value.replace(after, before) == value,
                 "whole comparison inverse: " + name)
            value = next_value
        need(value == canonical[name], "complete recorded canonical beforeimage: " + name)
        result[name] = {
            "actual_body": row["actual_body"], "witness_name": witness,
            "witness_body": row["witness_body"], "canonical_body": row["canonical_body"],
            "complete_edits": row["edits"], "complete_witness_inverse_exact": True,
            "actual_body_equal_canonical": bodies[name] == canonical[name],
            "scope": row["comparison_scope"],
            "current_semantics_equivalent_in_all_domains": False,
        }
    return result


def source_relations(bodies, inputs):
    model = _model(inputs)
    _current(bodies, model)
    canonical = _canonical(inputs)
    comparisons = _comparisons(bodies, canonical, model)
    return canonical, {
        "schema": "heptatorch.main3908.original35.explicit-source-relations.v1",
        "source": model["source"], "canonical_fixture_source": CANONICAL_SOURCE,
        "model": MODEL, "complete_actual_body_pins": {
            name: identity(bodies[name]) for name in model["complete_current_bodies"]},
        "complete_comparisons": comparisons, "complete_dependency_closure_claimed": False,
        "all_current_entry_wrapper_bodies_retained": True,
        "original_numeric_owner_allocation_and_lifecycle_predicates_changed": False,
        "runtime_qualification_inferred": False,
    }


def checked_constructor_transition(build, bodies, published_pins, constructor_names,
                                   edits, helpers, inputs):
    need(build["source_sha256"] == context.SOURCE and build["native_sha256"] == context.IMAGE
         and build["functions"] == context.FUNCTIONS and build["units_planned"] == context.UNITS,
         "actual admitted main3908 build; no canonical800 build envelope")
    canonical, relations = source_relations(bodies, inputs)
    pins, inherited = {}, {}
    for name in constructor_names:
        need(name in relations["complete_comparisons"], "reviewed complete current constructor")
        pins[name] = identity(bodies[name])["sha256"]
        old = canonical[name]
        expected = published_pins[name]
        if identity(old)["sha256"] == expected:
            continue
        need(name in edits, "historical constructor transition remains explicitly bounded")
        inverse = old
        for before, after in reversed(edits[name]):
            need(inverse.count(after) == 1, "unique original constructor inverse: " + name)
            inverse = inverse.replace(after, before, 1)
        need(identity(inverse)["sha256"] == expected, "entire original constructor inverse: " + name)
        inherited[name] = {"canonical_body": identity(old), "published_before_sha256": expected,
                           "entire_historical_body_inverse_exact": True}
    need(set(inherited) == set(edits), "all three original canonical800 constructor changes remain checked")
    for name, expected in helpers.items():
        need(identity(canonical[name])["sha256"] == expected
             and name in relations["complete_comparisons"],
             "whole original constructor helper and exact current relation: " + name)
    return pins, {
        "schema": "heptatorch.main3908.original35.constructor-source-transition.v1",
        "complete_current_source_relations": relations,
        "canonical800_constructor_inverses": inherited,
        "original_helper_pins": dict(helpers),
        "current_constructor_pins": pins,
        "canonical800_build_envelope_created": False,
        "original_cost_equations_still_required_on_actual_journals": True,
        "new_constructor_semantics_qualified_by_source_checks": False,
        "previously_qualified_runtime_result_transferred": False,
    }


def checked_viewinfo(build, bodies, published_pins, names, inputs):
    need(build["source_sha256"] == context.SOURCE and build["native_sha256"] == context.IMAGE,
         "actual current ViewInfo source identity")
    canonical, relations = source_relations(bodies, inputs)
    pins = {}
    for name in names:
        need(identity(canonical[name])["sha256"] == published_pins[name]
             and name in relations["complete_comparisons"],
             "complete original ViewInfo body and reviewed actual relation: " + name)
        pins[name] = identity(bodies[name])["sha256"]
    return pins, {
        "complete_current_source_relations": relations,
        "original_published_ViewInfo_body_pins": {name: published_pins[name] for name in names},
        "actual_current_ViewInfo_body_pins": pins,
        "private_base_extension_is_not_claimed_identical_to_old_callee": True,
        "original_84_word_and_reference_count_predicates_still_required": True,
        "runtime_qualification_inferred": False,
    }


def source_tag(bodies, producer, checker, inputs):
    model = _model(inputs)
    _current(bodies, model)
    routes = {
        ("init_state", "state_header"): ("state_header", "default_scalar_previous_state_header", "ua2019_state_header"),
        ("so_state_init", "so_state_header"): ("so_state_header",),
    }
    need((producer, checker) in routes, "one exact known current owner tag route")
    route = routes[producer, checker]
    for first, second in zip(route, route[1:]):
        token = ('{"function":"' + second + '"}').encode("ascii")
        need(bodies[first].count(token) == 1, "actual tag checker wrapper calls exact inherited checker")
    candidates = []
    for value in re.findall(rb'const\(\) \{"value":([0-9]+)\}', bodies[producer]):
        number = int(value)
        if not 0 <= number < 1 << 64:
            continue
        tag = number.to_bytes(8, "little")
        if tag.startswith(b"HT") and all(32 <= byte < 127 for byte in tag):
            candidates.append(tag)
    need(len(candidates) == 1, "unique current native owner tag in actual producer")
    literal = b'{"value":' + str(int.from_bytes(candidates[0], "little")).encode("ascii") + b"}"
    need(literal in bodies[route[-1]], "actual producer and complete inherited checker agree")
    return candidates[0]
