#!/usr/bin/env python3
"""Add native Int32 triangular factories with exact storage/type hooks and a complete parent inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
CURRENT = HERE.parent
PARENT = "42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450"
PARENT_FUNCTIONS = 2313
FUNCTIONS = 2323
OPCODE = 60015
LEDGER_SHA = "3dc5fd1bba55ce991e30e72f444168914738a0af2fddd18e9d8515aeb0112048"
KERNEL_SHA = "d4fc2d931ba14ec1c6e9ed33a6479ff06ce48822c24468a6878e1543260681bc"
SCOPED_SHA = "d740a907524b6e501834d21850ff335bb20b73fb1a8c91b56d2ec3103efa65c2"
NAMES = ("rankn_triidx32_fill", "rankn_triidx32_tensor", "rankn_triidx32_command",
         "rankn_triidx32_emit_response")
SCOPED = ("rankn_triidx32_typed_descriptor", "rankn_triidx32_make_descriptor",
          "rankn_triidx32_valid", "rankn_triidx32_retained_publish", "rankn_triidx32_publish")
FALLBACK = "rankn_triidx32_previous_command"


def need(ok, message):
    if not ok:
        raise ValueError("Int32 complete source: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete source input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in fields) and len(raw) == before.st_size,
         "input unchanged during full read")
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compose(parent):
    captured = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or fact["sha256"] == expected, "exact whole input " + str(path))
        need(str(path) not in captured or captured[str(path)] == fact, "unchanged repeated source")
        captured[str(path)] = fact
        return raw

    previous_path = CURRENT / "rankn_triangle_indices_v1/compose.py"
    previous_raw = capture(previous_path, "9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7")
    previous = load(previous_path, "triidx32_complete_parent_primitives")
    parent_raw = capture(parent, PARENT)
    before = previous.functions(parent_raw)
    need(len(before) == PARENT_FUNCTIONS and parent_raw == b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n" + b"".join(before.values()),
         "entire fixed parent source extent")
    ledger = json.loads(capture(HERE / "source-edits.json", LEDGER_SHA))
    need(ledger["schema"] == "heptatorch.triidx32.exact-type-hooks.v1"
         and ledger["parent_source_sha256"] == PARENT and len(ledger["files"]) == 9,
         "exact nine explicit type/storage hooks")
    kernels = capture(HERE / "kernels.hepta", KERNEL_SHA)
    scoped = capture(HERE / "scoped.hepta", SCOPED_SHA)
    router = capture(HERE / "command.hepta")
    added, private = previous.functions(kernels), previous.functions(scoped)
    need(tuple(added) == NAMES and b"".join(added.values()) == kernels
         and tuple(private) == SCOPED and b"".join(private.values()) == scoped,
         "entire four authored kernels and five scoped original constructor/publication functions")
    need(tuple(previous.functions(router)) == ("command",), "one whole new dispatcher")
    need(not (set(NAMES) | set(SCOPED) | {FALLBACK}) & set(before), "all new names vacant")
    collisions = [name for name, body in before.items() if ("command" in name or "dispatch" in name)
                  and re.search(rb'"value"\s*:\s*60015\b', body)]
    need(not collisions, "new opcode vacant throughout the entire parent dispatch")
    scoped_typed = before["typed_descriptor"].replace(
        b"fn typed_descriptor(", b"fn rankn_triidx32_typed_descriptor(", 1)
    scoped_make = before["rankn_make_descriptor"].replace(
        b"fn rankn_make_descriptor(", b"fn rankn_triidx32_make_descriptor(", 1).replace(
        b'{"function":"typed_descriptor"}', b'{"function":"rankn_triidx32_typed_descriptor"}', 1)
    scoped_make = scoped_make.replace(
        b'{"function":"publish_tensor"}', b'{"function":"rankn_triidx32_publish"}', 1)
    scoped_valid = before["valid"].replace(
        b"fn valid(", b"fn rankn_triidx32_valid(", 1)
    scoped_retained = before["retained_publish_original"].replace(
        b"fn retained_publish_original(", b"fn rankn_triidx32_retained_publish(", 1).replace(
        b'{"function":"valid"}', b'{"function":"rankn_triidx32_valid"}', 1)
    scoped_publish = before["publish_tensor"].replace(
        b"fn publish_tensor(", b"fn rankn_triidx32_publish(", 1).replace(
        b'{"function":"valid"}', b'{"function":"rankn_triidx32_valid"}', 1).replace(
        b'{"function":"retained_publish_original"}',
        b'{"function":"rankn_triidx32_retained_publish"}', 1)
    need(scoped == scoped_typed + scoped_make + scoped_valid + scoped_retained + scoped_publish,
         "all complete original constructors and both publication layers preserved except private names and calls")
    publication_originals = {
        "valid": (692, "c000e0c516eb395221d6421ce5acac12d1357c46bfa3822ec2fbaefbb9598f94"),
        "retained_publish_original": (5203, "c3b5236da6ac77640c81cc6f6a4a1778a7bb1f5bee3bec15215ac5d0690198b0"),
        "publish_tensor": (1732, "70d58608335c6ef51adb51cc3258dd35034ff9aafa036756c4b10297fd1dc227"),
    }
    for name, (size, expected) in publication_originals.items():
        need(identity(before[name]) == dict(bytes=size, sha256=expected),
             "complete actual2313 publication function: " + name)
    scoped_inverses = {}
    for old_name, new_name, edits in (
        ("typed_descriptor", "rankn_triidx32_typed_descriptor", ()),
        ("rankn_make_descriptor", "rankn_triidx32_make_descriptor", (
            (b'{"function":"typed_descriptor"}', b'{"function":"rankn_triidx32_typed_descriptor"}'),
            (b'{"function":"publish_tensor"}', b'{"function":"rankn_triidx32_publish"}'))),
        ("valid", "rankn_triidx32_valid", ()),
        ("retained_publish_original", "rankn_triidx32_retained_publish", (
            (b'{"function":"valid"}', b'{"function":"rankn_triidx32_valid"}'),)),
        ("publish_tensor", "rankn_triidx32_publish", (
            (b'{"function":"valid"}', b'{"function":"rankn_triidx32_valid"}'),
            (b'{"function":"retained_publish_original"}', b'{"function":"rankn_triidx32_retained_publish"}'))),
    ):
        all_edits = ((("fn " + old_name + "(").encode(), ("fn " + new_name + "(").encode()),) + edits
        restored = private[new_name]
        for original_part, current_part in reversed(all_edits):
            need(restored.count(current_part) == 1, "one complete private inverse: " + new_name)
            restored = restored.replace(current_part, original_part, 1)
        need(restored == before[old_name], "every original private function byte recovered: " + old_name)
        scoped_inverses[new_name] = dict(original_name=old_name,
            original=identity(before[old_name]), derived=identity(private[new_name]),
            edits=[dict(before=a.decode(), after=b.decode(), count=1) for a,b in all_edits],
            complete_original_function_inverse=True)
    changed, proofs = parent_raw, {}
    for name, row in ledger["files"].items():
        body = before[name]
        need(identity(body) == row["original"], "exact entire original type hook: " + name)
        derived = body
        for edit in row["edits"]:
            a, b = edit["before"].encode(), edit["after"].encode()
            need(edit["count"] == 1 and derived.count(a) == 1 and b not in derived,
                 "one exact literal source context: " + name)
            derived = derived.replace(a, b, 1)
        inverse = derived
        for edit in reversed(row["edits"]):
            a, b = edit["before"].encode(), edit["after"].encode()
            need(inverse.count(b) == 1, "one exact hook inverse: " + name)
            inverse = inverse.replace(b, a, 1)
        need(inverse == body and identity(derived) == row["derived"], "whole hook inverse: " + name)
        need(changed.count(body) == 1, "one whole original function")
        changed = changed.replace(body, derived, 1)
        proofs[name] = dict(original=row["original"], derived=row["derived"],
                           edits=row["edits"], whole_original_function_inverse=True)
    fallback = before["command"].replace(b"fn command(", ("fn " + FALLBACK + "(").encode(), 1)
    need(changed.count(before["command"]) == 1, "one inherited outer dispatch")
    tail = kernels + scoped + fallback
    candidate = changed.replace(before["command"], router, 1) + tail
    after = previous.functions(candidate)
    need(len(after) == FUNCTIONS and set(after) == set(before) | set(NAMES) | set(SCOPED) | {FALLBACK},
         "exact complete2323 function inventory")
    changed_names = {n for n in before if before[n] != after[n]}
    need(changed_names == set(ledger["files"]) | {"command"},
         "all other inherited functions byte-identical")
    inverse = candidate[:-len(tail)].replace(router, before["command"], 1)
    for name, row in reversed(list(ledger["files"].items())):
        need(inverse.count(after[name]) == 1, "one final-image hook")
        inverse = inverse.replace(after[name], before[name], 1)
    need(candidate.endswith(tail) and inverse == parent_raw, "entire final source inverts exactly to2313")
    need(previous.external(after) == previous.external(before), "no new external runtime dependency")
    for name, body in after.items():
        previous.check_function(name, body)
    for name in set(NAMES) | set(SCOPED) | changed_names | {FALLBACK}:
        need(all(m[1].decode() in after for m in previous.CALL.finditer(after[name])),
             "every new/modified direct call resolves: " + name)
    response = before["rankn_triidx60012_emit_response"].replace(
        b"fn rankn_triidx60012_emit_response(", b"fn rankn_triidx32_emit_response(", 1).replace(
        b'{"value":60012}', b'{"value":60015}', 1)
    need(added["rankn_triidx32_emit_response"] == response, "entire original response convention")
    for name in ("rankn_triidx60012_lower_count", "rankn_triidx60012_count",
                 "rankn_triidx60012_span", "rankn_triidx60012_fill", "rankn_triidx60012_tensor",
                 "rankn_triidx60012_command", "rankn_triidx60012_emit_response",
                 "rankn_created_result", "rankn_flip_rawbool_store", "rankn_make_descriptor",
                 "scalar_previous_typed_descriptor", "typed_load", "typed_store", "rankn_read_values",
                 "publish_tensor", "retained_publish_original", "retained_row", "rankn_previous_valid"):
        need(after[name] == before[name], "unchanged complete existing constructor/storage helper: " + name)
    capture(Path(__file__).resolve())
    for path, fact in captured.items():
        need(identity(read(path)) == fact, "all complete source inputs unchanged")
    report = dict(schema="heptatorch.triidx32.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        source=identity(candidate), source_sha256=identity(candidate)["sha256"],
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS, functions=FUNCTIONS,
        complete_parent_inverse=True, changed_parent_functions=sorted(changed_names),
        unchanged_parent_functions=PARENT_FUNCTIONS-len(changed_names),
        added_functions=[*NAMES,*SCOPED,FALLBACK], type_hook_inverses=proofs,
        complete_original_scoped_constructors_preserved=True, scoped_function_inverses=scoped_inverses,
        complete_original_publication_predicates_preserved=True,
        complete_original_publication_layers=2, global_legacy_valid_dtype7_refusal_preserved=True,
        opcode=OPCODE, version=1,
        dtype_id=7, dtype_width=4, output_rank=2, output_pair_limit=8388608,
        coordinate_counters="explicit 32-bit wrap; signed64 comparisons match pinned CPU index_t",
        original_I64_opcode60012_source_unchanged=True, legacy_dtype7_factories_refused=True,
        legacy_rank4_arithmetic_on_Int32_refused=True,
        signed32_raw_word_fill_and_full_metadata_read_release=True,
        native_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False,
        inputs=captured)
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k:report[k] for k in ("status","functions","source_sha256","complete_parent_inverse")}))


if __name__ == "__main__":
    main()
