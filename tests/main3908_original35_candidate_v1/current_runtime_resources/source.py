"""Exact main3908 source bindings for the original seven resource recipes.

The old canonical800 source proof remains historical evidence. This module
binds the current bodies without deriving all-domain resource equivalence from
those old bodies. Every original numerical, Owner, budget, rollback, live-node
domain and limit-restoration assertion must execute on the actual candidate.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODEL_PATH = HERE / "source-model.json"
MODEL = {"bytes":852629,"sha256":"3309dbf5355db74fa04fec72e0de91d627c4fac6593f3a3518890dd960eb1a79"}
SOURCE = {"bytes":12839315,"sha256":"b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"}
IMAGE = "29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166"
CANONICAL = {"bytes":2664217,"sha256":"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"}
FUSION = "4df494ba1d70cfb9c15899ab5818abc0f1bed9b2f1b3d471a77da7c10b60ca41"
FUNCTION = re.compile(rb"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)", re.M | re.S)


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def functions(raw, expected):
    rows = FUNCTION.findall(raw)
    result = {name.decode("ascii", "strict"): body for body, name in rows}
    require(len(rows) == len(result) == expected, "complete exact core definition inventory")
    return result


def model(bind):
    bind(Path(__file__).resolve())
    raw = bind(MODEL_PATH, MODEL["sha256"])
    require(identity(raw) == MODEL, "whole independent resource source model")
    value = json.loads(raw)
    require(value["schema"] == "heptatorch.main3908.resource7.complete-source-binding-model.v1"
            and value["canonical_parent"] == "5d19332f36bbc7b6a8193c1098c64d0bc96ec287"
            and value["source"] == SOURCE and value["canonical_source"] == CANONICAL
            and len(value["complete_current_bodies"]) == 59
            and len(value["canonical_complete_bodies"]) == 59
            and len(value["complete_comparisons"]) == 59
            and value["current_all_domain_equivalence_claimed"] is False
            and value["complete_dependency_closure_claimed"] is False,
            "exact resource model scope")
    return value


def canonical(bind):
    raw = bind(ROOT / "tools/current_runtime/source/runtime.hepta", CANONICAL["sha256"])
    require(identity(raw) == CANONICAL, "complete canonical800 historical source")
    return raw, functions(raw, 800)


def checked_body(parsed, name, row):
    require(name in parsed and type(parsed[name]) is bytes
            and identity(parsed[name]) == {key: row[key] for key in ("bytes", "sha256")}
            and parsed[name] == row["body"].encode("ascii", "strict"),
            "complete current resource body: " + name)
    return parsed[name]


def current_relations(parsed, old, value):
    require(len(parsed) == 3908 and len(old) == 800, "separate current and historical maps")
    for name, row in value["complete_current_bodies"].items():
        checked_body(parsed, name, row)
        checked_body(old, name, value["canonical_complete_bodies"][name])
    rows, counts = [], {"identical": 0, "getw_forwarding_only": 0, "extended": 0}
    for row in value["complete_comparisons"]:
        name = row["name"]
        actual, previous = parsed[name], old[name]
        require(identity(actual) == row["actual"] and identity(previous) == row["canonical"],
                "complete comparison sources: " + name)
        forwarders = sorted(set(re.findall(rb'\{"function":"(main3884calls_getw_[0-9]+)"\}', actual)))
        require([word.decode("ascii") for word in forwarders] == sorted(row["forwarders"]),
                "actual getw forwarding names: " + name)
        normalized = actual
        edits = []
        for forwarded in forwarders:
            target = forwarded.decode("ascii")
            expected = (
                "fn " + target + "(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\n"
                "block b0(v0:mutbuf,v1:u64)\n"
                '  v2:u64 = call(v0,v1) {"function":"getw"}\n'
                "  ret(v2)\nend\n").encode("ascii")
            require(parsed.get(target) == expected, "entire one-call getw forwarder: " + target)
            before = b'{"function":"' + forwarded + b'"}'
            after = b'{"function":"getw"}'
            edits.append({"from": target, "to": "getw", "count": normalized.count(before),
                          "whole_forwarder": identity(expected)})
            normalized = normalized.replace(before, after)
        require((actual == previous) is row["byte_equal"]
                and (normalized == previous) is row["forward_equal"],
                "precise whole-body relationship: " + name)
        kind = "identical" if actual == previous else (
            "getw_forwarding_only" if normalized == previous else "extended")
        counts[kind] += 1
        rows.append({"name": name, "actual": identity(actual), "historical": identity(previous),
                     "relationship": kind, "complete_getw_edits": edits,
                     "current_all_domain_resource_equivalence_claimed": False})
    require(counts == {"identical": 34, "getw_forwarding_only": 6, "extended": 19},
            "complete source relationship denominators")
    return rows, counts


def historical_r3_source_guards(old, budget):
    """Keep the complete original ten source predicates on their true source."""
    require(set(budget["source_sha256"]) == {
        "gradient_workspace_size","history_prepare_leaf","gradient_new","descriptor",
        "typed_descriptor","descriptor_page","alloc","storage_capacity",
        "dview_previous_mark_preserve_targets","incoming_mark_preserve_targets"},
        "original allocation source denominator changed")
    wrappers = {
        "typed_descriptor": ("scalar_previous_typed_descriptor",
            "04cfe7f40cf76c7370c5cbab816341b354bf955195affcd56bbebd517c1a25c5",
            "41358513e833d2299683cdfe003221a15671f3562c65989a88059f74151710e8"),
        "incoming_mark_preserve_targets": ("scalar_previous_incoming_mark_preserve_targets",
            "8c4c0237279b24a1ce676535fe8f81884b7951d15dc1df7760731f904ae55fa7",
            "c45e68298da075eb7d81533230b54e7f0b0340a007d5a35cbc57d0f05476d619"),
    }
    rows = []
    for name, pin in budget["source_sha256"].items():
        body = old[name]
        if name not in wrappers:
            require(identity(body)["sha256"] == pin, "original R3 allocation function changed: " + name)
            rows.append({"name": name, "canonical_body": identity(body),
                         "original_sha256": pin, "relation": "byte-identical"})
            continue
        alias, wrapper_pin, alias_pin = wrappers[name]
        require(identity(body)["sha256"] == wrapper_pin and identity(old[alias])["sha256"] == alias_pin,
                "reviewed historical wrapper or retained alias changed: " + name)
        original = old[alias].replace(("fn "+alias+"(").encode(), ("fn "+name+"(").encode(), 1)
        require(identity(original)["sha256"] == pin, "complete historical allocation body inverse failed: " + name)
        if name == "typed_descriptor":
            require(re.findall(rb'\{"function":"([^"]+)"\}', body) ==
                    [b"terror", b"scalar_previous_typed_descriptor"], "typed wrapper call set changed")
        else:
            require(b'{"function":"alloc"}' not in body, "historical marker scan must not allocate")
        rows.append({"name": name, "canonical_body": identity(body), "original_sha256": pin,
                     "alias": alias, "canonical_alias": identity(old[alias]),
                     "exact_function_name_inverse": True})
    return {"scope": "Historical canonical800 source predicates only; no current state or native identity substituted.",
            "canonical_source": CANONICAL, "function_count": 10, "functions": rows,
            "current_allocation_formula_equivalence_claimed": False,
            "actual_F32_op0_op44_domain_must_still_be_checked": True}


def prove(source, bind):
    value = model(bind)
    require(identity(source) == SOURCE, "complete current main3908 resource subject")
    parsed = functions(source, 3908)
    old_raw, old = canonical(bind)
    relations, counts = current_relations(parsed, old, value)
    helper_path = ROOT / "tools/current_runtime/fusion_resource_transition.py"
    helper_raw = bind(helper_path, FUSION)
    historical = types.ModuleType("_resource7_complete_historical_source")
    historical.__file__ = str(helper_path)
    exec(compile(helper_raw, str(helper_path), "exec", dont_inherit=True, optimize=0), historical.__dict__)
    previous_proof = historical.prove(old_raw, bind)
    require(previous_proof["source_sha256"] == CANONICAL["sha256"]
            and previous_proof["functions"] == 800 and previous_proof["units"] == 15
            and previous_proof["original_dtype_domain"] == [0, 1, 2, 3]
            and previous_proof["domain_must_still_be_checked_by_original_runtime_owner"] is True
            and previous_proof["runtime_qualification_transferred"] is False,
            "complete original source proof retains historical scope")
    original_rows = {}
    for key, relative in (
        ("original_R4_obligations", "tests/wrapped_scalar_resource_review/portable07b/source-obligations.json"),
        ("original_R3_budget", "tests/differentiable_view_preserve_resource_review/oom-budget.json")):
        row = value[key]
        raw = bind(ROOT / relative, row["pin"]["sha256"])
        require(raw.decode("utf-8", "strict") == row["raw"]
                and identity(raw) == {k: row["pin"][k] for k in ("bytes", "sha256")},
                "complete unchanged original resource obligations: " + key)
        original_rows[key] = json.loads(raw)
    r3 = historical_r3_source_guards(old, original_rows["original_R3_budget"])
    return {
        "schema": "heptatorch.main3908.resource7.actual-source-bindings.v1",
        "source_sha256": SOURCE["sha256"], "native_sha256": IMAGE, "functions": 3908, "units": 64,
        "complete_model": MODEL, "complete_body_relationships": relations, "relationship_counts": counts,
        "complete_historical_canonical800_source_proof": previous_proof,
        "historical_R3_source_guards": r3,
        "original_runtime_owner_dtype_domain": [0, 1, 2, 3],
        "actual_R3_live_descriptor_domain": {"dtype": [0], "operations": [0, 44]},
        "complete_dependency_closure_claimed": False,
        "current_all_domain_resource_equivalence_claimed": False,
        "historical_bodies_substituted_for_actual_execution": False,
        "original_numeric_budget_owner_and_recovery_predicates_still_required": True,
        "native_executed": False, "Torch_executed": False, "runtime_qualification_transferred": False,
    }


def actual_obligation(parsed, name, original_pin, proof):
    require(len(parsed) == 3908 and proof["source_sha256"] == SOURCE["sha256"],
            "actual resource map and current source proof")
    rows = [row for row in proof["complete_body_relationships"] if row["name"] == name]
    require(len(rows) == 1 and identity(parsed[name]) == rows[0]["actual"],
            "full current obligation body: " + name)
    return {"name": name, "actual_body": rows[0]["actual"], "original_obligation_sha256": original_pin,
            "complete_source_relationship": rows[0], "conditional_owner_dtype_domain": [0, 1, 2, 3],
            "actual_resource_recipe_still_required": True,
            "all_domain_equivalence_inferred": False}
