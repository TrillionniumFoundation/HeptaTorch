"""Verify whole helper/controller derivations for the exact source-only 8773 join.

Historical files are used solely as explicit inverse targets. The live proof
loads the current helpers and evaluates the complete current HIA source.
"""
import ast
import hashlib
import json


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


def prove(here, live, historical, bind):
    rows = {}
    restored = {}
    metadata = {"resource_audit_domain.py": 1, "resource_r4_lookup_domain.py": 2,
                "resource_record_domain.py": 2, "command_route_domain.py": 9}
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
    expected = set(metadata) | set(chains)
    need(len(expected) == 7 and set(restored) == expected, "all and only seven changed complete helpers")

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
                unchanged_original_assertion_ASTs=list(labels),
                historical_helpers_used_only_as_inverse_targets=True,
                actual_source_and_live_helpers_must_execute=True,
                native_executed=False, Torch_executed=False,
                family_unconditional_source_gate_closed=False)
