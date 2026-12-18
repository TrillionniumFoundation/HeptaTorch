#!/usr/bin/env python3
"""Reproduce the fixed3394-to3424 whole source; execute no HIA or native code."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types

FIXED = json.loads(r'''{"graft":{"bytes":210020,"sha256":"cf8774c0b3061497ba2977526c92fecc3b6d19bfe0e5eb5dad5a63d9808276c7"},"builder":{"bytes":18770,"sha256":"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},"parent":{"bytes":11128797,"sha256":"01890199ff35fad722a10f2a169d237a528557966e244493c21b39d7d9d2c103"},"candidate":{"bytes":11231760,"sha256":"fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"}}''')
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    need(type(raw) is bytes, "whole byte input")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(st):
    return {name: getattr(st, name) for name in FIELDS}


def whole(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link whole file: " + str(path))
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(physical(opened) == physical(before), "opened input identity")
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    after = path.lstat()
    need(physical(before) == physical(opened) == physical(closed) == physical(after)
         and len(raw) == before.st_size, "whole input stable during read")
    if expected is not None:
        need(pin(raw) == expected, "whole fixed input pin: " + str(path))
    return raw, physical(after)


def unique(pairs):
    out = {}
    for key, value in pairs:
        need(key not in out, "duplicate JSON key: " + key)
        out[key] = value
    return out


def document(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON: " + value)))


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def write(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    need(whole(path)[0] == raw, "whole newly written file readback")
    return pin(raw)



def inverse(current, edit):
    before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
    at = edit["offset"]
    need(type(at) is int and at >= 0 and pin(current) == edit["derived"],
         "whole inverse input and exact byte offset")
    need(current.count(after) == 1 and current[at:at + len(after)] == after,
         "unique complete inverse body at recorded position")
    previous = current[:at] + before + current[at + len(after):]
    need(current.replace(after, before, 1) == previous and pin(previous) == edit["original"],
         "whole global and coordinate inverse equality")
    return previous


def compose(parent, graft, builder):
    need(pin(parent) == FIXED["parent"] == graft["parent"] and graft["candidate"] == FIXED["candidate"],
         "fixed complete parent and candidate identities")
    need(graft["schema"] == "heptatorch.f32-dag3424.complete-fixed-source-graft.v1"
         and graft["original_functions"] == 3394 and graft["functions"] == 3424
         and graft["unchanged_original_functions"] == 3389, "fixed full-source boundary")
    header = graft["complete_aggregate_header"].encode("ascii")
    need(header == b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n" and parent.startswith(header),
         "unchanged complete aggregate header")
    edits = graft["complete_edits"]
    need(len(edits) == 6 and all(e["kind"] == "replace" for e in edits[:5])
         and edits[5]["kind"] == "append", "five replacements then one entire suffix")
    need([e["name"] for e in edits[:5]] == graft["changed"]
         and len(set(graft["changed"])) == 5 and len(set(graft["added"])) == 30,
         "all distinct changed and added functions")
    old_parse = builder.parse_source(parent)
    old = old_parse["definitions"]
    need(len(old) == 3394 and all(name in old for name in graft["changed"])
         and not (set(old) & set(graft["added"])), "exact complete original function population")
    current, proofs = parent, []
    for ordinal, edit in enumerate(edits):
        before, after = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        at = edit["offset"]
        need(type(at) is int and at >= 0 and pin(current) == edit["original"],
             "whole stage input identity and exact position")
        if edit["kind"] == "replace":
            need(before == old[edit["name"]] and current.count(before) == 1
                 and current[at:at + len(before)] == before, "entire original replaced function")
            derived = current[:at] + after + current[at + len(before):]
            need(current.replace(before, after, 1) == derived, "whole global and positional forward")
        else:
            need(before == b"" and at == len(current) and after,
                 "complete nonempty suffix appended at exact EOF")
            derived = current + after
        need(pin(derived) == edit["derived"] and inverse(derived, edit) == current,
             "entire derived stage and both inverses")
        proofs.append(dict(ordinal=ordinal, kind=edit["kind"], name=edit.get("name"),
            offset=at, complete_before=pin(before), complete_after=pin(after),
            original=pin(current), derived=pin(derived),
            whole_global_forward=True, whole_coordinate_forward=True,
            whole_global_inverse=True, whole_coordinate_inverse=True))
        current = derived
    need(pin(current) == graft["candidate"] and current.startswith(header), "entire final candidate identity")
    new_parse = builder.parse_source(current)
    new = new_parse["definitions"]
    need(len(new) == 3424 and list(new) == list(old) + graft["added"]
         and set(new) - set(old) == set(graft["added"]), "all original order and exact new suffix order")
    need({name for name in old if old[name] != new[name]} == set(graft["changed"]),
         "all3389 unchanged original bodies and exactly five replacements")
    need(all(old_parse["signatures"][name] == new_parse["signatures"][name] for name in old),
         "all3394 original argument/result/effect ABIs")
    for edit in edits[:5]:
        need(new[edit["name"]] == edit["after"].encode("ascii"), "whole final replacement equals fixed body")
    need(b"".join(new[name] for name in graft["added"]) == edits[-1]["after"].encode("ascii"),
         "entire appended suffix contains exactly thirty ordered complete functions")
    restored = current
    for edit in reversed(edits):
        restored = inverse(restored, edit)
    need(restored == parent, "both full-source inverse chain restores every parent byte")
    report = dict(schema="heptatorch.f32-dag3424.actual-python-source-composition.v1",
        status="PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY",
        parent=pin(parent), candidate=pin(current), original_functions=3394, functions=3424,
        changed=graft["changed"], added=graft["added"], unchanged_original_functions=3389,
        complete_whole_body_transactions=proofs,
        complete_unchanged_original_function_roster=[
            dict(name=name, **pin(raw)) for name, raw in old.items() if name not in graft["changed"]],
        all_original_function_order_preserved=True, all_original_function_ABIs_preserved=True,
        complete_added_function_order=graft["added"], complete_appended_suffix=pin(edits[-1]["after"].encode("ascii")),
        whole_global_and_coordinate_inverses=True, compiler_executed=False, linker_executed=False,
        HIA_executed=False, native_executed=False, Torch_executed=False,
        numerical_qualification=False, full_pytorch_rewrite_complete=False, public_qualification="HOLD")
    return current, report


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--parent", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and __debug__ and not sys.flags.optimize
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "CPython3.12 -I -S -B with assertions required")
    own = Path(__file__).resolve(strict=True)
    specifications = [(args.parent, FIXED["parent"]),
        (own.with_name("source-graft.json"), FIXED["graft"]),
        (own.with_name("build_portable.py"), FIXED["builder"]), (own, None)]
    inputs = {}
    for path, expected in specifications:
        path = path.absolute()
        need(path.resolve(strict=True) == path, "canonical whole input without symlink components")
        raw, facts = whole(path, expected)
        need(str(path) not in inputs, "distinct complete composer inputs")
        inputs[str(path)] = (raw, facts)
    parent = inputs[str(args.parent.absolute())][0]
    graft = document(inputs[str(own.with_name("source-graft.json"))][0])
    builder_raw = inputs[str(own.with_name("build_portable.py"))][0]
    builder = types.ModuleType("fixed_original_complete_source_builder")
    builder.__file__ = str(own.with_name("build_portable.py"))
    exec(compile(builder_raw, builder.__file__, "exec", dont_inherit=True, optimize=0), builder.__dict__)
    current, report = compose(parent, graft, builder)
    report["complete_fixed_input_identities"] = {path: pin(raw) for path, (raw, _) in inputs.items()}
    for path, (raw, facts) in inputs.items():
        again, after = whole(path, pin(raw))
        need(again == raw and after == facts, "complete physical composer input unchanged")
    report["all_inputs_unchanged"] = True
    for output in (args.output, args.report):
        absolute = output.absolute()
        need(absolute.parent.resolve(strict=True) == absolute.parent
             and str(absolute) not in inputs and not absolute.exists(), "fresh canonical output")
    need(args.output.absolute() != args.report.absolute(), "separate source and proof outputs")
    write(args.output, current)
    write(args.report, encode(report))
    print(json.dumps(dict(status=report["status"], source=report["candidate"], functions=3424,
        HIA_executed=False, native_executed=False), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
