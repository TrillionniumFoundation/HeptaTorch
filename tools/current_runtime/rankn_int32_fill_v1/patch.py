#!/usr/bin/env python3
"""Extend native Int32 fill through three complete private copies of existing admission policies."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
LEDGER_SHA = "59ab198617f407a6dddd16c0c5514de62ccf76f7eb794951683b9a79b06dcf5b"
PRIMITIVES_SHA = "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3"
PARSER_SHA = "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4"
ADDED = ("rankn_int32_fill_index_admit", "rankn_int32_fill_legacy_views_admit",
         "rankn_int32_fill_views_admit")
CHANGED = ("rankn_fill_tensor",)


def need(ok, reason):
    if not ok:
        raise ValueError("complete Int32 fill policy: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, name) == getattr(after, name)
                                         for name in fields), "entire stable source read")
    return raw


def edit(original, edits):
    body, offsets = original, []
    for row in edits:
        old, new, count = row["before"].encode(), row["after"].encode(), row["count"]
        need(old != new and count > 0 and body.count(old) == count, "exact full source edit contexts")
        cursor = 0
        for _ in range(count):
            at = body.index(old, cursor)
            body = body[:at] + new + body[at+len(old):]
            offsets.append((at, old, new))
            cursor = at + len(new)
    inverse = body
    for at, old, new in reversed(offsets):
        need(inverse[at:at+len(new)] == new, "exact whole source inverse position")
        inverse = inverse[:at] + old + inverse[at+len(new):]
    need(inverse == original, "entire original function recovered")
    return body


def static_sources():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete fixed source " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated sources unchanged")
        return raw
    ledger = json.loads(capture(HERE / "source-edits.json", dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.int32-fill.complete-scoped-policy.v1"
         and ledger["parent_functions"] == [2323, 2357]
         and ledger["added_functions"] == list(ADDED)
         and ledger["changed_functions"] == list(CHANGED)
         and ledger["new_opcodes"] == [] and ledger["mutation_opcode"] == 163,
         "exact scoped three-addition one-change fill extension")
    origin = ledger["original_index"]
    index = capture(ROOT / origin["path"], {k: origin[k] for k in ("bytes", "sha256")})
    origin = ledger["original_views_ancestor"]
    original_views = capture(ROOT / origin["path"], {k: origin[k] for k in ("bytes", "sha256")})
    legacy = edit(original_views, [dict(before="fn rankn_views_admit(",
        after="fn tmv_previous_views_admit(", count=1)])
    need(identity(legacy) == ledger["original_current_legacy"],
         "whole current legacy policy derived by exact original declaration rename")
    derived_index = edit(index, ledger["scoped_index"]["edits"])
    derived_legacy = edit(legacy, ledger["scoped_legacy"]["edits"])
    need(identity(derived_index) == {k: ledger["scoped_index"][k] for k in ("bytes", "sha256")}
         and identity(derived_legacy) == {k: ledger["scoped_legacy"][k] for k in ("bytes", "sha256")},
         "both complete private policies and all original predicate inverses")
    need(capture(HERE / "index-admit.hepta") == derived_index
         and capture(HERE / "legacy-views-admit.hepta") == derived_legacy,
         "complete physical new HIA function sources")
    tensor = capture(ROOT / ledger["fill_tensor"]["path"], ledger["fill_tensor"]["original"])
    derived_tensor = edit(tensor, ledger["fill_tensor"]["edits"])
    need(identity(derived_tensor) == ledger["fill_tensor"]["derived"],
         "only the complete fill tensor admission call changes")
    old_word = capture(CURRENT / "rankn_fill_v1/added/rankn_fill_word_valid.hepta",
                       ledger["existing_int32_word_admission"]["original"])
    word = edit(old_word, ledger["existing_int32_word_admission"]["edits"])
    need(identity(word) == ledger["existing_int32_word_admission"]["derived"],
         "existing complete32-bit scalar admission is preserved")
    original_hooks = json.loads(capture(CURRENT / "rankn_triidx32_v1/source-edits.json",
        dict(sha256="3dc5fd1bba55ce991e30e72f444168914738a0af2fddd18e9d8515aeb0112048")))
    need(original_hooks["files"]["rankn_fill_word_valid"] == ledger["existing_int32_word_admission"]
         and original_hooks["files"]["dtype_width"]["derived"] == ledger["unchanged_Int32_width"],
         "both source profiles already admit the same bounded32-bit words and physical width")
    capture(CURRENT / "dual_autograd_v1/compose.py", dict(sha256=PRIMITIVES_SHA))
    capture(CURRENT / "typed_owned_sgd_v1/compose.py", dict(sha256=PARSER_SHA))
    capture(Path(__file__).resolve())
    return ledger, dict(index=index, legacy=legacy, tensor=tensor, word=word,
        derived_index=derived_index, derived_legacy=derived_legacy, derived_tensor=derived_tensor), inputs


def check_sources():
    ledger, bodies, inputs = static_sources()
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_fill_complete_primitives")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_fill_complete_ssa")
    for name, body in ((ADDED[0], bodies["derived_index"]), (ADDED[1], bodies["derived_legacy"]),
                       ("rankn_fill_tensor", bodies["derived_tensor"])):
        need(tuple(primitives.functions(body)) == (name,), "one complete HIA function")
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "unchanged callable argument bound")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete static source inputs unchanged")
    return dict(schema="heptatorch.int32-fill.static-inverses.v1",
        status="PASS_COMPLETE_INT32_FILL_STATIC_POLICY_INVERSES",
        full_private_fixed_policy_inverses=2, whole_existing_fill_function_inverse=True,
        existing_Int32_scalar_word_policy_unchanged=True,
        current_receiving_policy_must_be_copied_from_full_parent=True,
        parent_reconstructed_by_this_patch=False, inputs=inputs,
        native_executed=False, runtime_qualified=False)


def apply(parent, parent_functions):
    need(parent_functions in (2323, 2357), "explicit complete receiving source profile")
    ledger, bodies, inputs = static_sources()
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_fill_full_source_functions")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_fill_full_source_ssa")
    before = primitives.functions(parent)
    need(len(before) == parent_functions and HEADER + b"".join(before.values()) == parent,
         "entire parent function inventory and ordered source bytes")
    need(not set(ADDED) & set(before), "three private function names vacant")
    need(before["rankn_index_select_admit"] == bodies["index"]
         and before["tmv_previous_views_admit"] == bodies["legacy"]
         and before["rankn_fill_tensor"] == bodies["tensor"]
         and before["rankn_fill_word_valid"] == bodies["word"],
         "exact complete existing admission, fill and already extended scalar policy")
    helper_proofs = {}
    for name, fact in ledger["original_helpers"].items():
        need(identity(before[name]) == fact, "whole original native fill dependency " + name)
        helper_proofs[name] = fact
    need(identity(before["dtype_width"]) == ledger["unchanged_Int32_width"],
         "complete native Int32 width implementation")
    original_views = before["rankn_views_admit"]
    derived_views = edit(original_views, ledger["dynamic_current_views"]["edits"])
    need(tuple(primitives.functions(derived_views)) == (ADDED[2],),
         "entire actual receiving view policy copied under one private name")
    private = {
        ADDED[0]: bodies["derived_index"],
        ADDED[1]: bodies["derived_legacy"],
        ADDED[2]: derived_views,
    }
    candidate = primitives.once(parent, before["rankn_fill_tensor"], bodies["derived_tensor"])
    tail = b"".join(private.values())
    candidate += tail
    after = primitives.functions(candidate)
    need(len(after) == parent_functions + 3 and set(after) == set(before) | set(ADDED)
         and tuple(after) == (*before, *ADDED)
         and {name for name in before if after[name] != before[name]} == set(CHANGED),
         "only three private complete policies and one existing admission call change")
    need(HEADER + b"".join(after.values()) == candidate and candidate.endswith(tail),
         "entire ordered new source extent")
    inverse = candidate[:-len(tail)]
    inverse = primitives.once(inverse, bodies["derived_tensor"], before["rankn_fill_tensor"])
    need(inverse == parent, "whole new image source inverts byte for byte to complete parent")
    for name in ("rankn_index_select_admit", "tmv_previous_views_admit",
                 "rankn_views_admit", "rankn_fill_word_valid", *ledger["original_helpers"], "dtype_width"):
        need(after[name] == before[name], "whole original global admission and fill dependency retained")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all complete native signatures bounded")
    need(primitives.external(after) == primitives.external(before),
         "no additional external runtime dependency")
    closures = {name: primitives.closure(after, name) for name in (*ADDED, *CHANGED)}
    for name, body in private.items():
        need(after[name] == body, "complete private policy final body")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source inputs unchanged")
    report = dict(schema="heptatorch.int32-fill.complete-source-inverse.v1",
        status="PASS_COMPLETE_INT32_FILL_SOURCE_AND_POLICY_INVERSES",
        parent=identity(parent), source=identity(candidate),
        parent_functions=parent_functions, functions=len(after),
        changed_functions=list(CHANGED), added_functions=list(ADDED), new_opcodes=[],
        complete_parent_inverse=True,
        complete_current_view_policy_inverse=dict(
            original=identity(original_views), derived=identity(derived_views),
            edits=ledger["dynamic_current_views"]["edits"], complete_original_function_inverse=True),
        complete_index_policy_inverse=ledger["scoped_index"],
        complete_legacy_view_policy_inverse=ledger["scoped_legacy"],
        complete_fill_tensor_inverse=ledger["fill_tensor"],
        all_other_parent_functions_unchanged=parent_functions-1,
        unchanged_original_fill_helper_bodies=helper_proofs,
        complete_receiving_call_closures=closures,
        global_index_and_view_admission_unchanged=True,
        existing_Int32_scalar_word_policy_unchanged=True,
        original_allocation_and_write_preflight_and_version_predicates_preserved=True,
        private_Int32_fill_admission=True, dtype_id=7, dtype_width=4,
        admitted_word_maximum=4294967295, mutation_opcode=163,
        native_executed=False, runtime_qualified=False,
        parent_reconstructed_by_this_patch=False, inputs=inputs,
        full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    need(__debug__, "all complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--parent-functions", type=int, choices=(2323, 2357))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.parent is None:
        need(args.parent_functions is None, "static preflight has no partial parent identity")
        report = check_sources()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x") as stream:
            stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    else:
        need(args.parent_functions is not None, "explicit whole parent count")
        source, report = apply(read(args.parent), args.parent_functions)
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(source)
        (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        need(read(args.output / "aggregate.hepta") == source, "entire derived HIA readback")
    print(json.dumps({key: report[key] for key in ("status", "native_executed", "runtime_qualified")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
