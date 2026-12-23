"""Verify the complete composed public package against both immutable predecessors."""
import hashlib
import json


def need(ok, label):
    if not ok:
        raise ValueError("public mean complete package: " + label)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def verify(I, read):
    def fixed(pin):
        raw = read(pin)
        need(type(raw) is bytes and identity(raw) == wanted(pin), "whole source " + pin["path"])
        return raw

    binding = I["public_binding"]
    component = json.loads(fixed(I["runtime_loading_component"]))
    direct = json.loads(fixed(binding["direct_component"]))
    donor = json.loads(fixed(binding["public_component"]))
    original = fixed(I["runtime_base"])
    direct_raw = fixed(binding["direct_runtime"])
    candidate = fixed(I["programs"]["runtime_candidate"])
    original_init = fixed(binding["initializer_before"])
    candidate_init = fixed(I["programs"]["initializer"])
    need(component["schema"] == "heptatorch.f64.mean-ad.complete-public-loading-component.v1"
         and component["qualifier"] == I["programs"]["qualifier"]
         and component["direct_runtime"] == binding["direct_runtime"]
         and component["direct_component"] == binding["direct_component"]
         and component["public_component"] == binding["public_component"]
         and len(component["outputs"]) == 2,
         "closed actual 4012 composition endpoints")
    need(direct["schema"] == "heptatorch.f64.mean-ad.complete-runtime-loading-component.v1"
         and direct["before"]["source"].encode("utf-8") == original
         and direct["after"]["source"].encode("utf-8") == direct_raw
         and direct["changed_methods"] == ["Runtime._load"],
         "whole unchanged direct 4012 loading predecessor")
    load = direct["edit"]
    at, old, new = load["offset"], load["before"].encode("utf-8"), load["after"].encode("utf-8")
    need(type(at) is int and original[at:at+len(old)] == old
         and direct_raw[at:at+len(new)] == new
         and original[:at] + new + original[at+len(old):] == direct_raw
         and direct_raw[:at] + old + direct_raw[at+len(new):] == original,
         "one complete direct loader forward and inverse")
    need(donor["schema"] == "heptatorch.f64.mean-ad.complete-public-api-component.v1"
         and [row["installed_relative"] for row in donor["outputs"]] ==
             ["heptatorch/tensors.py", "heptatorch/__init__.py"],
         "complete reviewed public Tensor and initializer donor")
    donor_before = fixed(donor["outputs"][0]["before"])
    donor_after = fixed(donor["outputs"][0]["after"])
    current = donor_before
    for edit in donor["outputs"][0]["edits"]:
        offset = edit["offset_bytes"]
        left, right = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(current[offset:offset+len(left)] == left, "whole original public donor before segment")
        current = current[:offset] + right + current[offset+len(left):]
    need(current == donor_after, "whole reviewed original public donor forward")
    for edit in reversed(donor["outputs"][0]["edits"]):
        offset = edit["offset_bytes"]
        left, right = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(current[offset:offset+len(right)] == right, "whole original public donor inverse segment")
        current = current[:offset] + left + current[offset+len(right):]
    need(current == donor_before, "whole original public donor inverse")
    rows = component["outputs"]
    need([row["installed_relative"] for row in rows] ==
         ["heptatorch/tensors.py", "heptatorch/__init__.py"]
         and rows[0]["before"] == I["runtime_base"]
         and rows[0]["after"] == I["programs"]["runtime_candidate"]
         and rows[1]["before"] == binding["initializer_before"]
         and rows[1]["after"] == I["programs"]["initializer"],
         "both complete installed public files are admitted")
    for index, (row, before, after) in enumerate(zip(
            rows, (original, original_init), (candidate, candidate_init))):
        need(row["before_source"].encode("utf-8") == before
             and row["after_source"].encode("utf-8") == after,
             "complete literal public source boundaries")
        current = before
        for edit in row["edits"]:
            offset = edit["offset_bytes"]
            left, right = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
            need(type(offset) is int and offset >= 0 and current[offset:offset+len(left)] == left,
                 "complete sequential public before segment")
            current = current[:offset] + right + current[offset+len(left):]
        need(current == after, "whole public forward")
        for edit in reversed(row["edits"]):
            offset = edit["offset_bytes"]
            left, right = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
            need(current[offset:offset+len(right)] == right, "complete public inverse segment")
            current = current[:offset] + left + current[offset+len(right):]
        need(current == before, "whole public inverse")
        expected = donor["outputs"][index]["edits"]
        surface = row["edits"][1:-1] if index == 0 else row["edits"]
        fields = ("role", "kind", "before", "after", "anchor")
        need([{key: e[key] for key in fields if key in e} for e in surface] ==
             [{key: e[key] for key in fields if key in e} for e in expected],
             "all complete public donor edits retained in exact order")
    first, last = rows[0]["edits"][0], rows[0]["edits"][-1]
    need(first["offset_bytes"] == load["offset"] and first["before"] == load["before"]
         and first["after"] == load["after"] and last["before"] == load["after"],
         "actual public methods compose onto the complete direct 4012 loader")
    old_pin = direct["qualifier"]
    new_pin = I["programs"]["qualifier"]
    before_literal = json.dumps({key: old_pin[key] for key in ("bytes", "sha256")}, separators=(",", ":"))
    after_literal = json.dumps({key: new_pin[key] for key in ("bytes", "sha256")}, separators=(",", ":"))
    expected_load = load["after"].replace(before_literal, after_literal)
    expected_load = expected_load.replace(
        'and self._proof["Tensor_operations_unchanged"] is True',
        'and self._proof["Tensor_operations_unchanged"] is False\n'
        '              and self._proof["public_surface_exactly_composed"] is True')
    need(load["after"].count(before_literal) == 1
         and load["after"].count('and self._proof["Tensor_operations_unchanged"] is True') == 1
         and last["after"] == expected_load
         and candidate.count(expected_load.encode("utf-8")) == 1,
         "only qualifier binding and explicit public surface scope change inside the direct loader")
    need(len(rows[0]["edits"]) == 14 and len(rows[1]["edits"]) == 2
         and identity(candidate_init) == wanted(donor["outputs"][1]["after"])
         and identity(original_init) == wanted(donor["outputs"][1]["before"]),
         "exact fourteen runtime edits and two unchanged initializer edits")
    return component, original, candidate
