#!/usr/bin/env python3
"""Source-only rejection controls for exact Original35 alias-entry dispatch."""
import argparse
import json
from pathlib import Path
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from successor import CONTROLS, SLOTS, Successor, need, sha


def packet(commands):
    need(len(commands) == 1 and len(commands[0]) <= 8, "one complete source-control packet")
    command = commands[0]
    return b"HTORCH03" + struct.pack("<3Q", 1, 96, 0) + struct.pack("<8Q", *(tuple(command) + (0,) * (8 - len(command))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and __debug__ and not sys.flags.optimize,
         "isolated unoptimized CPython3.12")
    need(not args.output.exists(), "fresh source-control output")
    repository = HERE.parents[1]
    outcomes, inputs = [], {}
    rows = {label: {"spec": {"dtype": slot[0], "physical_hex": slot[3]}}
            for label, slot in SLOTS.items()}

    def read(path, expected=None):
        raw = Path(path).read_bytes()
        need(expected is None or sha(raw) == expected, "complete original test source")
        inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
        return raw

    context = types.SimpleNamespace(read=read, repository=repository,
        rows_by_label=rows, proof={"source_controls_only": True},
        library=types.SimpleNamespace(case=types.SimpleNamespace(
            packet=lambda opcode, token: packet([(opcode, token)]))))
    wire = types.SimpleNamespace(packet=packet)

    def check(label, callback, refuses=False):
        error = None
        try:
            callback()
        except ValueError as caught:
            error = str(caught)
        need((error is not None) == refuses, "source control outcome: " + label)
        outcomes.append(dict(label=label, status="PASS", expected_refusal=refuses, error=error))

    def entry(group, fallback):
        path = repository / "tools/current_runtime/rankn_original35_common_v1/original" / (group + "_controls.py")
        raw = read(path, CONTROLS[group][0])
        code = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
        original, = [value for value in code.co_consts
                     if isinstance(value, types.CodeType) and value.co_name == "entry_controls"]
        return types.FunctionType(original, {"reject": fallback, "__builtins__": __builtins__}, "entry_controls")

    for group in ("half", "f64"):
        events, delegated = [], []
        original = entry(group, lambda *args, **kwargs: delegated.append((args, kwargs)))
        successor = Successor(context)
        successor.success = lambda *args: events.append(args) or 0
        adapted, accepted = successor.prepare_entry(original, wire)
        dispatcher = adapted.__globals__["reject"]
        labels = [label for label, slot in SLOTS.items() if slot[2] == group]
        check(group + "/entire-original-bytecode",
              lambda: need(adapted.__code__ is original.__code__ and original.__globals__["reject"]
                           is not adapted.__globals__["reject"], "only the copied reject global changed"))
        marker = object()
        check(group + "/prior-dispatcher",
              lambda: dispatcher(marker, "unrelated-label", b"original-packet", 7, exact=marker))
        need(delegated == [((marker, "unrelated-label", b"original-packet", 7), {"exact": marker})]
             and not accepted and not events, "unchanged original prior call arguments")
        check(group + "/unexpected-keyword", lambda: dispatcher(marker, labels[0], b"", 7, changed=True), True)
        if len(labels) == 2:
            check(group + "/out-of-order-label", lambda: dispatcher(marker, labels[1], b"", 7), True)
        for label in labels:
            check(group + "/ordered-" + label, lambda label=label: dispatcher(marker, label, b"", 7))
        need(accepted == labels and len(events) == len(labels), "every exact ordered label accepted once")
        check(group + "/duplicate-original-slot", lambda: dispatcher(marker, labels[-1], b"", 7), True)
        path = Path(original.__code__.co_filename)
        forged = compile("def entry_controls(driver):\n    return 0\n", str(path),
                         "exec", dont_inherit=True, optimize=0)
        forged_code, = [value for value in forged.co_consts if isinstance(value, types.CodeType)]
        altered = types.FunctionType(forged_code, original.__globals__, "entry_controls")
        check(group + "/forged-callable-with-original-filename",
              lambda: Successor(context).prepare_entry(altered, wire), True)
        changed_context = types.SimpleNamespace(**vars(context))
        changed_context.read = lambda path: read(path) + b"# whole source mutation\n"
        check(group + "/changed-whole-control-file",
              lambda: Successor(changed_context).prepare_entry(original, wire), True)

    successor = Successor(context)
    for label, (dtype, role, _, literal) in SLOTS.items():
        driver = types.SimpleNamespace(live={role: 0x100000001})
        body = packet([(55, driver.live[role])])
        check(label + "/exact-packet",
              lambda: successor.request(label, body, 7, driver, wire))
        check(label + "/wrong-opcode",
              lambda: successor.request(label, packet([(19, driver.live[role])]), 7, driver, wire), True)
        check(label + "/wrong-original-status",
              lambda: successor.request(label, body, 0, driver, wire), True)
        check(label + "/wrong-capability",
              lambda: successor.request(label, packet([(55, driver.live[role] + 1)]), 7, driver, wire), True)
        bad = types.SimpleNamespace(**vars(context))
        bad.rows_by_label = {key: {"spec": dict(row["spec"])} for key, row in rows.items()}
        bad.rows_by_label[label]["spec"]["physical_hex"] = "00"
        check(label + "/changed-original-input",
              lambda: Successor(bad).request(label, body, 7, driver, wire), True)

    for path in (HERE / "successor.py", Path(__file__).resolve()):
        read(path)
    need("torch" not in sys.modules, "no Torch in source-only controls")
    report = dict(status="PASS_EXACT_ALIAS_ENTRY_SOURCE_CONTROLS_ONLY",
        controls=len(outcomes), negative_controls=sum(row["expected_refusal"] for row in outcomes),
        outcomes=outcomes, inputs=inputs, native_executed=False, Torch_executed=False,
        actual_lifetimes_qualified=False, original35_qualified=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: report[key] for key in ("status", "controls", "negative_controls")}, sort_keys=True))


if __name__ == "__main__":
    main()
