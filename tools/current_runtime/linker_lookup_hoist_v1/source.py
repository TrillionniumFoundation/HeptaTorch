"""Complete-source derivation of the fixed four-argument image16 linker.

This changes only f8 (global_find). Native execution and timing remain separate
qualification requirements. No deadline, capacity, layout, ABI, validation,
weak/strong selection, instruction decoder, or relocation function is changed.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PARENT_SHA = "cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"
PARENT_BYTES = 307129
SOURCE_SHA = "10af6af6cfa4bba55c4223273a94f48855a14f60ef88b2a88a6a2a8f681ebf5c"
SOURCE_BYTES = 307808
BASIS_SHA = "5268798976b9b968b4424126ed1acc56fd094f15f995bf8bcfa10d404ed1aa8f"
BASIS_BYTES = 2424
HOISTED_SHA = "8f38e278cd3f37d7d29ee706c19dfdfd6ecebbdf7d2b6d8f5cd12eac1a8cad5c"
HOISTED_BYTES = 3103
GET_SHA = "4110fa88fd8451068b55834df1a7bcb8fca4364f4bad41e457c631f20eca8689"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def inventory(raw):
    matches = list(FUNCTION.finditer(raw))
    names = [m[1].decode("ascii") for m in matches]
    need(len(names) == len(set(names)) == len(re.findall(rb"^fn ", raw, re.M)),
         "complete unique function census")
    return {name: match[0] for name, match in zip(names, matches)}


def pinned(path, size, digest):
    raw = path.read_bytes()
    need(len(raw) == size and sha(raw) == digest, "complete fixed helper: " + str(path))
    return raw


def transform(parent):
    need(len(parent) == PARENT_BYTES and sha(parent) == PARENT_SHA,
         "complete fixed original four-argument image16 source")
    before = inventory(parent)
    need(list(before) == ["f" + str(i) for i in range(44)],
         "all 44 functions in original order")
    basis = pinned(ROOT / "basis-f8.hepta", BASIS_BYTES, BASIS_SHA)
    replacement = pinned(ROOT / "hoisted-f8.hepta", HOISTED_BYTES, HOISTED_SHA)
    need(before["f8"] == basis and sha(before["f13"]) == GET_SHA,
         "complete original lookup and read-only eight-byte getter")
    need(list(inventory(replacement)) == ["f8"], "one replacement function")
    need(parent.count(basis) == 1, "one complete original lookup")
    source = parent.replace(basis, replacement, 1)
    need(len(source) == SOURCE_BYTES and sha(source) == SOURCE_SHA,
         "complete candidate source identity")
    after = inventory(source)
    changed = [name for name in before if before[name] != after[name]]
    need(list(after) == list(before) and changed == ["f8"],
         "exactly one changed function, no added or removed function")
    need(all(after[name] == before[name] for name in before if name != "f8"),
         "all other 43 complete functions are byte-identical")
    need(source.count(replacement) == 1
         and source.replace(replacement, basis, 1) == parent,
         "entire original source recovered, including header and order")
    need(pinned(ROOT / "basis-f8.hepta", BASIS_BYTES, BASIS_SHA) == basis
         and pinned(ROOT / "hoisted-f8.hepta", HOISTED_BYTES, HOISTED_SHA) == replacement,
         "complete helpers unchanged after derivation")
    report = dict(
        schema="heptatorch.linker-lookup-hoist.source.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE_ONLY",
        parent=dict(bytes=PARENT_BYTES, sha256=PARENT_SHA),
        source=dict(bytes=SOURCE_BYTES, sha256=SOURCE_SHA),
        functions=44, changed_functions=changed, added_functions=[],
        unchanged_complete_functions=43, complete_source_inverse=True,
        function_inventory=[
            dict(name=name, parent_bytes=len(before[name]),
                 parent_sha256=sha(before[name]), bytes=len(after[name]),
                 sha256=sha(after[name]), unchanged=before[name] == after[name])
            for name in before],
        helpers=dict(
            basis=dict(bytes=BASIS_BYTES, sha256=BASIS_SHA),
            hoisted=dict(bytes=HOISTED_BYTES, sha256=HOISTED_SHA),
            original_getter=dict(bytes=len(before["f13"]), sha256=GET_SHA)),
        exact_change=dict(
            global_count="read once at the first original loop-condition position",
            row_name="read after the first query byte, then reuse through the inner loop",
            zero_size="never read a row name pointer or query/name byte",
            table_growth="each invocation rereads the current count; no cross-call cache"),
        conditions=dict(
            single_threaded_original_lookup=True,
            original_getter_has_no_writes=True,
            no_other_calls_in_original_or_candidate_lookup=True,
            original_initialized_global_rows_maximum=8192),
        unchanged=dict(
            all_workspace_bytes=True, workspace_capacity=True,
            original_30_second_deadline=True, output_bytes_required=True,
            strong_weak_duplicate_selection=True, first_equal_row_selection=True,
            undefined_symbol_handling=True, original_validation_functions=True,
            module_and_stack_contracts=True, instruction_decoder=True,
            relocation_order_and_bitmap=True, application_startup=True),
        native_executed=False, performance_measured=False,
        full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    parent = args.parent.read_bytes()
    source, report = transform(parent)
    args.output.mkdir(parents=True, exist_ok=False)
    source_path = args.output / "linker.hepta"
    report_path = args.output / "source-admission.json"
    source_path.write_bytes(source)
    need(source_path.read_bytes() == source, "complete emitted source readback")
    need(args.parent.read_bytes() == parent, "entire parent unchanged after derivation")
    report["parent"]["path"] = str(args.parent.resolve())
    report["source"]["path"] = str(source_path.resolve())
    report_path.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n",
                           encoding="utf-8")
    need(json.loads(report_path.read_text(encoding="utf-8")) == report,
         "complete emitted admission readback")
    print(json.dumps(dict(status=report["status"], source_sha256=SOURCE_SHA,
                         functions=44, changed_functions=["f8"],
                         unchanged_complete_functions=43,
                         native_executed=False, performance_measured=False),
                     sort_keys=True))


if __name__ == "__main__":
    main()
