"""Unchanged pure whole-source bridge extracted from the actual original13 gate."""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent/"inputs"
SOURCE = {"bytes": 11133315, "sha256": "8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"}
PARENT = {"bytes": 11133259, "sha256": "4dd9f91236c10f7fc6418cc479f9ac0bf5a1aa02a02e9efad74e853892d8f8dc"}
A38 = {"bytes": 11127081, "sha256": "a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569"}
CANONICAL = {"bytes": 2664217, "sha256": "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"}


def need(value, message):
    if not value:
        raise ValueError("actual3398 original dispatch: " + message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(name):
    path = HERE / name
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "complete canonical frozen input: " + name)
    return path.read_bytes()

def functions(raw, count):
    rows = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', raw, re.M | re.S))
    out = {x[1].decode(): x[0] for x in rows}
    need(rows and len(out) == len(rows) == count
         and raw[:rows[0].start()] + b"".join(out.values()) == raw,
         "complete unique ordered function decomposition")
    return out

def source_prefix(raw):
    return raw[:re.search(rb'^fn ', raw, re.M).start()]

def whole_source_bridge(source, a38):
    actual = functions(source, 3398)
    historical = functions(a38, 3397)
    immediate_raw = read("immediate3398-inverse.json")
    immediate = json.loads(immediate_raw)
    need(immediate["schema"] == "heptatorch.sub3398.shared-outplace-immediate-whole-inverse.r153.v1"
         and immediate["effective"] == SOURCE and immediate["original"] == PARENT
         and immediate["changed_functions"] == ["f64binaryad_backward"]
         and immediate["unchanged_complete_functions"] == 3397,
         "complete fixed immediate source inverse")
    name = "f64binaryad_backward"
    current = immediate["effective_function"].encode()
    previous = immediate["original_function"].encode()
    need(actual[name] == current, "whole actual shared-parent backward body")
    before_edit, after_edit = immediate["before"].encode(), immediate["after"].encode()
    need(current.count(after_edit) == previous.count(before_edit) == 1
         and current.replace(after_edit, before_edit, 1) == previous
         and previous.replace(before_edit, after_edit, 1) == current,
         "complete bidirectional immediate body inverse")
    parent = dict(actual)
    parent[name] = previous
    parent_raw = source_prefix(source) + b"".join(parent.values())
    need(pin(parent_raw) == PARENT, "entire exact immediate parent source reconstructed")
    need(sum(actual[n] != parent[n] for n in parent) == 1
         and all(actual[n] == parent[n] for n in parent if n != name),
         "all 3397 other complete bodies unchanged")
    full_raw = read("sub3398-a38-whole-inverses.json")
    full = json.loads(full_raw)
    expected = {"binary", "f64binaryad_backward", "f64binaryad_node_valid",
                "f64binaryad_saved_check", "f64subad_negate_seed"}
    need(set(full) == expected, "all and only four changed bodies plus one new helper")
    restored = dict(parent)
    rows = {}
    for name, row in full.items():
        old_body = row["original_text"].encode()
        new_body = row["effective_text"].encode()
        need(row["complete_inverse"] is True and pin(old_body) == row["original"]
             and pin(new_body) == row["effective"] and parent[name] == new_body,
             "complete fixed body source relation: " + name)
        inverse = new_body
        for edit in reversed(row["edits"]):
            before_edit, after_edit = edit["before"].encode(), edit["after"].encode()
            need(edit["count"] > 0 and inverse.count(after_edit) == edit["count"],
                 "every complete reverse replacement: " + name)
            inverse = inverse.replace(after_edit, before_edit, edit["count"])
        need(inverse == old_body, "whole body inverse equals original bytes: " + name)
        replay = old_body
        for edit in row["edits"]:
            before_edit, after_edit = edit["before"].encode(), edit["after"].encode()
            need(replay.count(before_edit) == edit["count"], "every complete forward replacement: " + name)
            replay = replay.replace(before_edit, after_edit, edit["count"])
        need(replay == new_body, "complete forward round trip: " + name)
        if row["added"]:
            need(name == "f64subad_negate_seed" and name not in historical
                 and old_body == historical["wide_neg_tensor"], "full original added-helper template")
            del restored[name]
        else:
            need(name in historical and historical[name] == old_body, "exact full a38 predecessor body")
            restored[name] = old_body
        rows[name] = dict(original=pin(old_body), effective=pin(new_body),
                          added=row["added"], all_edits=row["edits"],
                          complete_inverse=True, complete_forward_roundtrip=True)
    restored_raw = source_prefix(parent_raw) + b"".join(restored.values())
    need(restored_raw == a38 and pin(restored_raw) == A38
         and list(restored) == list(historical), "entire original a38 bytes and order restored")
    changed = sorted(n for n in historical if historical[n] != actual[n])
    need(changed == ["binary", "f64binaryad_backward", "f64binaryad_node_valid", "f64binaryad_saved_check"],
         "only the four complete changed original functions")
    need(len([n for n in historical if historical[n] == actual[n]]) == 3393,
         "all other 3393 complete original functions unchanged")
    forward = {n: (full[n]["effective_text"].encode() if n in full else historical[n]) for n in parent}
    need(source_prefix(a38) + b"".join(forward.values()) == parent_raw,
         "complete parent forward source reconstruction")
    forward["f64binaryad_backward"] = current
    need(source_prefix(a38) + b"".join(forward.values()) == source,
         "complete actual3398 forward source reconstruction")
    return dict(schema="heptatorch.actual3398-complete-a38-source-bridge.r153.v1",
                source=SOURCE, parent=PARENT, original=A38,
                complete_immediate_inverse=pin(immediate_raw), complete_sub_inverse=pin(full_raw),
                all_3398_functions={n: pin(b) for n, b in actual.items()},
                unchanged_original_functions=3393, changed_original_functions=changed,
                added_functions=["f64subad_negate_seed"], body_relations=rows,
                complete_reverse_and_forward_source_roundtrip=True,
                numeric_behavior_inferred_from_inverse=False,
                original_source_predicates_must_be_reexecuted=True)
