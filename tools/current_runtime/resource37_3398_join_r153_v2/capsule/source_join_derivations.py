"""Verify whole helper/controller derivations for the exact source-only 8773 join.

Historical files are used solely as explicit inverse targets. The live proof
loads the current helpers and evaluates the complete current HIA source.
"""
import ast
import gzip
import hashlib
import json
import re


def need(value, message):
    if not value:
        raise ValueError("original37 whole derivations: " + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def inverse_pair(current, previous, journal):
    need(pin(current) == journal["derived"] and
         pin(previous) == journal.get("original", journal.get("previous")),
         "complete current and predecessor identities")
    edits = journal["edits"]
    need(type(edits) is list and edits, "complete explicit edit population")
    restored = current.decode()
    for edit in reversed(edits):
        need(edit.get("count", 1) == 1, "one complete unique helper edit")
        if "offset" in edit:
            at = edit["offset"]
            need(restored[at:at+len(edit["after"])] == edit["after"], "whole reverse offset region")
            restored = restored[:at] + edit["before"] + restored[at+len(edit["after"]):]
        else:
            need(restored.count(edit["after"]) == 1, "whole unique reverse region")
            restored = restored.replace(edit["after"], edit["before"], 1)
    need(restored.encode() == previous, "entire predecessor source restored")
    replay = previous.decode()
    for edit in edits:
        if "offset" in edit:
            at = edit["offset"]
            need(replay[at:at+len(edit["before"])] == edit["before"], "whole forward offset region")
            replay = replay[:at] + edit["after"] + replay[at+len(edit["before"]):]
        else:
            need(replay.count(edit["before"]) == 1, "whole unique forward region")
            replay = replay.replace(edit["before"], edit["after"], 1)
    need(replay.encode() == current, "entire current source reconstructed")
    return dict(current=pin(current), previous=pin(previous), edits=edits,
                whole_inverse_exact=True, whole_forward_roundtrip_exact=True)


def archive_census(here, live, historical, bind):
    original_archive = bind(historical / "resource-audit-pins.json.gz")
    current_archive = bind(live / "resource-audit-pins.json.gz")
    journal = json.loads(bind(here / "resource-audit-census-r153-inverse.json"))
    need(pin(original_archive) == journal["original_archive"]
         and pin(current_archive) == journal["derived_archive"],
         "both entire immutable source-census archives")
    original_raw, current_raw = gzip.decompress(original_archive), gzip.decompress(current_archive)
    need(pin(original_raw) == journal["original_raw"] and pin(current_raw) == journal["derived_raw"],
         "both complete uncompressed source-census manifests")
    original, current = json.loads(original_raw), json.loads(current_raw)
    need(set(original) == set(current) == {"actual_functions", "canonical_functions"},
         "the original complete manifest fields")
    def census(raw, count):
        matches = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', raw, re.M | re.S))
        bodies = {m[1].decode(): m[0] for m in matches}
        need(matches and len(matches) == len(bodies) == count
             and raw[:matches[0].start()] + b"".join(bodies.values()) == raw,
             "complete ordered source decomposition without skipped bytes")
        return {name: pin(body) for name, body in sorted(bodies.items())}
    old_source = bind(here / "actual3397.hepta")
    new_source = bind(here / "actual3398.hepta")
    canonical = bind(here / "canonical800.hepta")
    need(pin(old_source)["sha256"] == "a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569"
         and pin(new_source)["sha256"] == "8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"
         and pin(canonical)["sha256"] == "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c",
         "all three complete independently admitted source subjects")
    need(original["actual_functions"] == census(old_source, 3397)
         and current["actual_functions"] == census(new_source, 3398),
         "every old and current complete actual function body identity")
    need(original["canonical_functions"] == current["canonical_functions"] == census(canonical, 800),
         "all800 original canonical body identities unchanged")
    before, after = original["actual_functions"], current["actual_functions"]
    changed = sorted(n for n in before if before[n] != after.get(n))
    added = sorted(set(after) - set(before))
    need(changed == ["binary", "f64binaryad_backward", "f64binaryad_node_valid", "f64binaryad_saved_check"]
         and added == ["f64subad_negate_seed"] and set(before) <= set(after)
         and sum(before[n] == after[n] for n in before) == 3393,
         "all and only four changed bodies plus one added helper")
    need(set(journal["changes"]) == set(changed + added), "every complete census edit recorded once")
    recovered = json.loads(current_raw)
    for name, edit in journal["changes"].items():
        need(recovered["actual_functions"][name] == edit["after"]
             and before.get(name) == edit["before"], "entire exact current census row")
        if edit["before"] is None:
            del recovered["actual_functions"][name]
        else:
            recovered["actual_functions"][name] = edit["before"]
    need(encoded(recovered) == original_raw, "all original manifest bytes recovered")
    forward = json.loads(original_raw)
    for name, edit in journal["changes"].items():
        need(forward["actual_functions"].get(name) == edit["before"], "entire exact predecessor census row")
        forward["actual_functions"][name] = edit["after"]
    need(encoded(forward) == current_raw, "all current manifest bytes reconstructed")
    return original_archive, dict(original_archive=pin(original_archive), current_archive=pin(current_archive),
        original_raw=pin(original_raw), current_raw=pin(current_raw), complete_row_edits=journal["changes"],
        original_actual_functions=3397, current_actual_functions=3398, unchanged_actual_functions=3393,
        changed_actual_functions=changed, added_actual_functions=added, unchanged_canonical_functions=800,
        both_full_archives_frozen_as_explicit_inverse_inputs=True, complete_raw_inverse_exact=True,
        complete_raw_forward_roundtrip_exact=True, source_function_bytes_changed_by_this_step=False)


def prove(here, live, historical, bind):
    rows = {}
    restored = {}
    metadata = {"resource_audit_domain.py": 4, "resource_r4_lookup_domain.py": 2,
                "resource_record_domain.py": 2, "command_route_domain.py": 10}
    for name, count in metadata.items():
        current = bind(live / name)
        previous = bind(live / ("basis-a38-" + name))
        journal = json.loads(bind(live / (name + ".metadata-inverse.json")))
        need(len(journal["edits"]) == count and
             journal["only_subject_metadata_and_dependency_pins_changed"] is True and
             journal["original_semantic_predicates_modified"] is False,
             "explicit source metadata and dependency derivation: " + name)
        rows[name] = [inverse_pair(current, previous, journal)]
        need(previous == bind(historical / name), "exact complete historical metadata target")
        restored[name] = previous
    chains = {
        "command_dispatch.py": [
            ("command_dispatch.py", "basis-command-dispatch-v1.py", "command-dispatch-r153-v2-inverse.json"),
            ("basis-command-dispatch-v1.py", "basis-command-dispatch-a38.py", "command-dispatch-r153-inverse.json")],
        "binary_prefix.py": [
            ("binary_prefix.py", "basis-binary-prefix-a38.py", "binary-prefix-r153-inverse.json")],
        "publisher_domain.py": [
            ("publisher_domain.py", "basis-publisher-domain-a38.py", "publisher-domain-r153-inverse.json")]}
    for name, chain in chains.items():
        rows[name] = []
        for current_name, previous_name, journal_name in chain:
            current = bind(live / current_name)
            previous = bind(live / previous_name)
            journal = json.loads(bind(live / journal_name))
            rows[name].append(inverse_pair(current, previous, journal))
        need(previous == bind(historical / name), "exact complete historical semantic-helper target")
        restored[name] = previous
    old_archive, archive_proof = archive_census(here, live, historical, bind)
    restored["resource-audit-pins.json.gz"] = old_archive
    rows["resource-audit-pins.json.gz"] = [archive_proof]
    expected = set(metadata) | set(chains) | {"resource-audit-pins.json.gz"}
    need(len(expected) == 8 and set(restored) == expected, "all and only eight changed complete inputs")

    prior_raw = bind(historical / "runtime-inputs.json")
    prior = json.loads(prior_raw)
    current_raw = bind(live / "runtime-inputs.json")
    current = json.loads(current_raw)
    journal = json.loads(bind(here / "runtime-inputs-r153-inverse.json"))
    need(pin(prior_raw) == journal["original"] and pin(current_raw) == journal["derived"],
         "entire predecessor and live inventory identities")
    need(len(prior["files"]) == 60 and set(prior["files"]) <= set(current["files"]),
         "every original inventory input retained")
    changed = []
    for name, expected_pin in prior["files"].items():
        old = bind(historical / name)
        new = bind(live / name)
        need(pin(old) == expected_pin, "whole historical inventory source")
        if new != old:
            changed.append(name)
            need(name in restored and restored[name] == old, "every changed body has a whole inverse")
        else:
            need(name not in restored, "only explicitly changed helper bodies use inverse targets")
    need(set(changed) == expected, "no other original helper changed")
    for name, expected_pin in current["files"].items():
        need(pin(bind(live / name)) == expected_pin, "every complete live inventory source")
    recovered = json.loads(current_raw)
    for name, edit in journal["changes"].items():
        need(recovered["files"][name] == edit["after"], "exact live inventory entry")
        if edit["before"] is None:
            del recovered["files"][name]
        else:
            recovered["files"][name] = edit["before"]
    for name, edit in journal["top_fields"].items():
        need(recovered[name] == edit["after"], "exact live inventory subject metadata")
        recovered[name] = edit["before"]
    need(encoded(recovered) == prior_raw, "entire original inventory bytes restored")
    forward = json.loads(prior_raw)
    for name, edit in journal["changes"].items():
        need(forward["files"].get(name) == edit["before"], "exact predecessor inventory entry")
        forward["files"][name] = edit["after"]
    for name, edit in journal["top_fields"].items():
        need(forward[name] == edit["before"], "exact predecessor inventory subject metadata")
        forward[name] = edit["after"]
    need(encoded(forward) == current_raw, "entire current inventory bytes reconstructed")

    self_inverse = inverse_pair(bind(here / "source_join_derivations.py"),
                                bind(here / "basis-v1-source-join-derivations.py"),
                                json.loads(bind(here / "source-join-derivations-v2-inverse.json")))
    original = bind(here / "basis-a38-run.py")
    actual = bind(here / "run.py")
    controller_journal = json.loads(bind(here / "controller-r153-inverse.json"))
    controller_inverse = inverse_pair(actual, original, controller_journal)
    labels = (
        "one exact caller dependency-pin derivation",
        "all original resource route predicates retained byte for byte",
        "complete original record proof prefix and exact successor append",
        "whole original helper inventory restored",
        "all original conditional input and observed Owner premises remain open requirements",
        "no numerical or native qualification transfer")
    def assertions(raw):
        out = {}
        for node in ast.walk(ast.parse(raw)):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "need":
                if len(node.args) == 2 and isinstance(node.args[1], ast.Constant):
                    label = node.args[1].value
                    if label in labels:
                        need(label not in out, "each complete original predicate occurs exactly once")
                        out[label] = ast.dump(node, include_attributes=False)
        return out
    need(assertions(actual) == assertions(original) and set(assertions(actual)) == set(labels),
         "all six original complete admission/premise predicate ASTs unchanged")
    return dict(schema="heptatorch.original37-whole-helper-join.r153.v1",
                changed_helpers=sorted(expected), unchanged_original_helpers=60-len(expected),
                complete_helper_chains=rows, complete_inventory_inverse=journal,
                complete_controller_inverse=controller_inverse,
                whole_census_admission_helper_inverse=self_inverse,
                unchanged_original_assertion_ASTs=list(labels),
                historical_helpers_used_only_as_inverse_targets=True,
                actual_source_and_live_helpers_must_execute=True,
                native_executed=False, Torch_executed=False,
                family_unconditional_source_gate_closed=False)
