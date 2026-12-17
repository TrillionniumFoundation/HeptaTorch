"""Exercise meaningful fail-closed controls on actual command source predicates."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--canonical", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    spec = importlib.util.spec_from_file_location("actual_command_dispatch_controls", root / "command_dispatch.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    inputs = [Path(__file__).resolve(), args.source, args.canonical, *module.source_paths()]
    before = {str(p): p.read_bytes() for p in inputs}
    module.need(not args.output.exists() and sys.flags.isolated and sys.flags.no_site
                and sys.flags.dont_write_bytecode and __debug__, "new report and isolated asserted execution")
    module.need(module.sha(before[str(args.source)]) == module.SOURCE
                and module.sha(before[str(args.canonical)]) == module.CANONICAL, "entire actual fixed sources")
    actual = module.functions(before[str(args.source)])
    old = module.functions(before[str(args.canonical)])
    basis = module.load(root / "command_routes_basis.py", module.BASIS, "control_original_command_routes")
    guard = module.load(root / "bounded_guard.py", module.GUARD, "control_actual_bounded_guard")
    controls = []

    def rejected(label, name, first, second, verify, *, replacements=1):
        raw = actual[name]
        module.need(raw.count(first) == replacements, "exact controlled source mutation: " + label)
        module.need(replacements == 1, "one position-bound mutation per control")
        position = raw.index(first)
        changed = raw[:position] + second + raw[position + len(first):]
        restored = changed[:position] + first + changed[position + len(second):]
        module.need(changed != raw and restored == raw, "whole position-bound control mutation inverse")
        candidate = dict(actual, **{name: changed})
        try:
            verify(candidate)
        except Exception as error:
            controls.append(dict(name=label, function=name, status="REJECTED_AS_REQUIRED",
                original=module.identity(raw), mutated=module.identity(changed),
                before=first.decode(), after=second.decode(), replacements=replacements, byte_offset=position,
                error_type=type(error).__name__, error=str(error)))
        else:
            raise AssertionError("negative control was incorrectly admitted: " + label)

    prefix = lambda a: module.command_prefixes(a, guard)
    suffix = lambda a: module.command_family_suffix(a, guard, basis)
    frame = lambda a: module.frame_family_induction(a, old, guard, basis)
    entry = lambda a: module.entry_protocol(a, old, basis)
    lookup = lambda a: module.lookup_domains(a, old, guard)
    argument = lambda a: module.command_argument_domain(a, old, basis)
    retained = lambda a: module.retained_bodies(a, old, basis)

    rejected("new prefix mutation call", "command", b'"function":"getr"', b'"function":"putw"', prefix)
    # Change every six-argument target in the outermost actual wrapper. Its
    # entire original opcode interval must still reach a reordered delegation.
    lines = re.findall(rb'^  [^\n]+ = call\(([^\n]+)\) \{"function":"([^"\n]+)"\}\n', actual["command"], re.M)
    targets = [(arguments, target) for arguments, target in lines if len(arguments.split(b",")) == 6]
    module.need(targets, "actual outer six-argument delegation exists")
    original_prefix = prefix(actual)[0]
    selected = next(row["function"] for row in original_prefix["actual"]["calls"]
                    if row["function"] in {target.decode() for arguments, target in targets})
    arguments, target = next((a, t) for a, t in targets if t.decode() == selected)
    pieces = arguments.split(b",")
    reordered = b",".join([pieces[1], pieces[0], *pieces[2:]])
    rejected("original prefix argument reorder", "command",
        b'call(' + arguments + b') {"function":"' + target + b'"}',
        b'call(' + reordered + b') {"function":"' + target + b'"}', prefix)
    rejected("tail request field changed", module.FAMILY_WRAPPER,
        b'  v57:u64 = const() {"value":16}\n', b'  v57:u64 = const() {"value":24}\n', suffix)
    rejected("tail state status field changed", module.FAMILY_WRAPPER,
        b'  v46:u64 = const() {"value":0}\n', b'  v46:u64 = const() {"value":8}\n', suffix)
    rejected("family220 selects wrong complete dispatcher", module.FAMILY_WRAPPER,
        b'"function":"ua2071_command"', b'"function":"ua2019_command"', suffix)
    rejected("original tail return transformed", module.FAMILY_WRAPPER,
        b'block return(v109:u64)\n  ret(v109)\n',
        b'block return(v109:u64)\n  incorrect:u64 = const() {"value":0}\n  ret(incorrect)\n', suffix)
    rejected("frame loop skips a record", "ua_frame_family",
        b'  v69:u64 = const() {"value":1}\n', b'  v69:u64 = const() {"value":2}\n', frame)
    rejected("frame reads a different record width", "ua_frame_family",
        b'  v30:u64 = const() {"value":64}\n', b'  v30:u64 = const() {"value":65}\n', frame)
    rejected("frame guard depends on unproved index", "ua_frame_family",
        b'  v35:bool = compare.eq(v33,v34)\n', b'  v35:bool = compare.eq(v26,v34)\n', frame)
    rejected("original opcode enters a new family", "ua_frame_family",
        b'  v34:u64 = const() {"value":168}\n', b'  v34:u64 = const() {"value":119}\n', frame)
    rejected("entry changes original argument order", "entry",
        b'call(v32,v33,v34,v35) {"function":"ua2019_entry"}',
        b'call(v33,v32,v34,v35) {"function":"ua2019_entry"}', entry)
    rejected("entry overwrites family with different value", "entry",
        b'call(v34,v38,v36) {"function":"putw"}',
        b'call(v34,v38,v38) {"function":"putw"}', entry)
    rejected("valid rejects original rank4", "valid",
        b'  v6:u64 = const() {"value":4}\n', b'  v6:u64 = const() {"value":3}\n', lookup)
    rejected("public count changes original zero visibility", "native_softmin_protocol_public_count",
        b'  v2:bool = compare.eq(v0,v1)\n', b'  v2:bool = compare.ne(v0,v1)\n', lookup)
    rejected("argument bypasses original dtype3 refusal", "command_argument",
        b'  typed_detach_selected_dtype:bool = bool.or(v123,v138)\n',
        b'  typed_detach_selected_dtype:bool = bool.or(v133,v138)\n', argument)
    rejected("retained original entry byte changed", "ua2019_entry",
        b'  v140:u64 = const() {"value":108}\n', b'  v140:u64 = const() {"value":107}\n', retained)

    positive = {
        "all_original_prefixes": len(prefix(actual)),
        "all_complete_tail_cells": suffix(actual)["complete_cells"],
        "all_complete_entry_cells": entry(actual)["complete_cells"],
        "all_original_opcode_dtype_cells": argument(actual)["complete_cases"],
    }
    module.need(len(controls) == 16 and positive == {
        "all_original_prefixes": 4, "all_complete_tail_cells": 324,
        "all_complete_entry_cells": 96, "all_original_opcode_dtype_cells": 480},
        "complete expected positive and negative control denominator")
    module.need(all(p.read_bytes() == before[str(p)] for p in inputs), "every whole input remained unchanged")
    result = dict(schema="heptatorch.successor-image16.command-dispatch-controls.v1",
        status="PASS_16_FAIL_CLOSED_CONTROLS_AND_FOUR_COMPLETE_POSITIVE_DOMAINS",
        negative_controls=controls, negative_control_count=len(controls), positive_domains=positive,
        all_whole_inputs_unchanged=True,
        inputs={str(p): module.identity(before[str(p)]) for p in inputs},
        numerical_qualification_added=False, native_executed=False, Torch_executed=False)
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "negative_control_count", "positive_domains")}, sort_keys=True))


if __name__ == "__main__":
    main()
