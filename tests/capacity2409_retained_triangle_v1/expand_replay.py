#!/usr/bin/env python3
"""Read every retained expansion request, response and Owner using the original predicates."""
import argparse
import ast
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def shared_transport():
    """Replay the entire original reader with its one native import bound to the actual producer."""
    path = HERE / "replay.py"
    original = path.read_bytes()
    native.s.need(len(original) == 12125 and native.s.sha(original) ==
                  "a1c017aae95c2a0459f1ef702047e58168e63e85ba80c5d917cbae05dc987d83",
                  "complete unchanged physical replay source")
    before = b'native = load(HERE / "native.py", "triangle_recorded_predicates")\n'
    after = b'native = _complete_shared_native\n'
    native.s.need(original.count(before) == 1 and after not in original,
                  "one entire original native-module import")
    derived = original.replace(before, after)
    native.s.need(len(derived) == 12092 and native.s.sha(derived) ==
                  "169cbcaaa879faf20d4747fc2beb37b8f0ca226dea1837975a41ee22b5add772"
                  and derived.count(after) == 1 and derived.replace(after, before) == original,
                  "full physical reader derivation and complete source inverse")
    def definitions(raw):
        text = raw.decode()
        return {node.name: ast.get_source_segment(text, node)
                for node in ast.parse(text).body
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    old_definitions, current_definitions = definitions(original), definitions(derived)
    native.s.need(old_definitions == current_definitions and bool(old_definitions),
                  "every complete original transport, Owner, CAS and numerical-reader definition is unchanged")
    shared = native.triangle
    shared_path = HERE / "native.py"
    native.s.need(Path(shared.__file__).resolve(strict=True) == shared_path.resolve(strict=True)
                  and native.s.sha(shared_path.read_bytes()) ==
                  "ee1b88c229bf7c98b047d2c41756ece3b11ef74cc580b3466e4da8034f5420bd"
                  and shared.s is native.s,
                  "actual complete native/expand producer and its live support module")
    spec = importlib.util.spec_from_file_location("retained_expand_shared_complete_raw_transport", path)
    value = importlib.util.module_from_spec(spec)
    value.__dict__["_complete_shared_native"] = shared
    exec(compile(derived, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    native.s.need(value.native is shared and value.s is native.s
                  and value.s.wire.Payload is native.s.wire.Payload
                  and path.read_bytes() == original,
                  "unchanged actual serializer consumes the actual producer's identical Payload class")
    proof = dict(schema="heptatorch.expand3997.complete-shared-replay-source.v1",
        original=dict(bytes=len(original), sha256=native.s.sha(original)),
        derived=dict(bytes=len(derived), sha256=native.s.sha(derived)),
        complete_original_source_inverse=True,
        complete_original_definitions_unchanged=sorted(old_definitions),
        actual_original_native_module_shared=True, actual_original_support_module_shared=True,
        actual_original_Payload_class_shared=True, payload_conversion_used=False,
        native_executed=False, torch_executed=False)
    return value, proof


native = module(HERE / "expand_native.py", "retained_expand_complete_recorded_predicates")
transport, SHARED_TRANSPORT = shared_transport()
s = native.s


def shared_payload_abi():
    """Exercise every complete original packet recipe and the real foreign-class refusal before native work."""
    s.need(transport.native is native.triangle and transport.s is s
           and transport.s.wire.Payload is s.wire.Payload,
           "one actual native/support/Payload instance for every retained expansion request")
    planned = s.fixed.cases() + native.fixtures.cases()
    s.need(len(planned) == len({row["id"] for row in planned}) == 3997,
           "all161 fixed and3836 actual-reference packet recipes")
    records, payloads, total_bytes = [], 0, 0
    for row in planned:
        commands = [s.create(row["input"])]
        if row["action"] == 1:
            commands.append(s.expand(s.wire.reference(1), row["sizes"]))
            expected_payloads = 3
        else:
            s.need(row["action"] == 2, "the complete original two-action expansion domain")
            commands.append(s.create(row["other"]))
            commands.append((225, 1, 2, s.wire.reference(1), s.wire.reference(2), 0, 0, 0))
            expected_payloads = 4
        actual = [word for command in commands for word in command
                  if isinstance(word, s.wire.Payload)]
        s.need(len(actual) == expected_payloads
               and all(isinstance(word, transport.s.wire.Payload) for word in actual),
               "all original geometry/data/sizes Payload objects reach the same physical reader class")
        produced, consumed = s.wire.packet(commands), transport.s.wire.packet(commands)
        s.need(produced == consumed, "all complete actual serializer bytes agree without conversion")
        records.append(dict(id=row["id"], bytes=len(produced), sha256=s.sha(produced)))
        payloads += len(actual)
        total_bytes += len(produced)
    protocol_path = Path(s.wire.__file__).resolve(strict=True)
    protocol_raw = protocol_path.read_bytes()
    foreign = module(protocol_path, "retained_expand_deliberately_foreign_original_Payload")
    s.need(foreign.Payload is not s.wire.Payload and protocol_path.read_bytes() == protocol_raw,
           "source-identical independent Payload class is a real distinct-class control")
    rejected = []
    for name, serializer in (("producer", s.wire.packet), ("physical-reader", transport.s.wire.packet)):
        try:
            serializer([(147, foreign.Payload(b"complete-original-foreign-class-control"))])
        except TypeError as error:
            s.need("Payload" in str(error), "original parser rejected the actual foreign Payload")
            rejected.append(name)
        else:
            raise AssertionError("complete original serializer accepted a foreign Payload class")
    s.need(rejected == ["producer", "physical-reader"],
           "both actual complete serializer call sites retain their original class boundary")
    digest = s.sha((json.dumps(records, sort_keys=True, separators=(",", ":")) + "\n").encode())
    return dict(status="PASS_COMPLETE_EXPAND3997_SHARED_PAYLOAD_ABI", cases=len(records),
        actual_payload_objects=payloads, complete_request_bytes=total_bytes,
        all_complete_packet_identities_sha256=digest,
        complete_shared_transport_source=SHARED_TRANSPORT,
        actual_original_serializers_executed=True, payload_conversion_used=False,
        source_identical_foreign_Payload_controls=rejected,
        native_executed=False, torch_executed=False)


def main():
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "unoptimized pure reader Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    shared_abi = shared_payload_abi()
    root = args.native.resolve(strict=True)
    report_bytes = (root / "report.json").read_bytes()
    report = json.loads(report_bytes)
    build = native.triangle.bind(args.runtime.resolve(strict=True),
                                 args.build_report.resolve(strict=True))
    planned, reference = native.rows(args.reference)
    s.need(report["schema"] == "heptatorch.int32-retained-expand.native.v1"
           and report["status"] == "PASS_COMPLETE_EXPAND3997_AND_MIXED_TRUE_VIEW_LIFECYCLES"
           and report["native_executed"] is True
           and report["actual_Torch_reference_compared"] is True
           and report["build"] == build and report["reference"] == reference
           and report["cases"] == len(planned) == 3997
           and report["actual_reference_cases"] == 3836
           and report["mathematical_cases"] == 161,
           "complete same-image expansion and actual-reference population")
    required = {path.relative_to(native.ROOT).as_posix()
                for path in native.triangle.producer_paths()}
    s.need(set(report["sources"]) == required, "exact entire original and current producer census")
    for relative, digest in report["sources"].items():
        archived = (root / "producer" / relative).read_bytes()
        s.need(s.sha(archived) == digest
               and (native.ROOT / relative).read_bytes() == archived,
               ("complete producer remains unchanged", relative))
    results = transport.json_lines(root / "cases.jsonl")
    s.need(len(results) == len(planned), "complete original result population")
    sessions = report["sessions"]
    expected = [f"batch-{index:04d}" for index in range((len(planned) + 31) // 32)] + ["controls"]
    s.need([row["directory"] for row in sessions] == expected and len(sessions) == 126,
           "complete actual batching including original and mixed controls")
    replayed, completed = [], []
    cursor = 0
    for session in sessions[:-1]:
        run = transport.Replay(root / session["directory"], build)
        count = min(32, len(planned) - cursor)
        for _ in range(count):
            result = s.execute(run, planned[cursor])
            result["session"] = session["directory"]
            s.need(result == results[cursor],
                   "entire original expansion numerical, physical and lifetime predicates replay")
            completed.append(result)
            cursor += 1
        replayed.append(run.finish(session))
    control = transport.Replay(root / "controls", build)
    controls = native.mixed_controls(control)
    s.need(controls == report["controls"],
           "all unchanged protocol controls and every mixed true-view lifecycle replay")
    replayed.append(control.finish(sessions[-1]))
    s.need(cursor == len(planned)
           and sum(row["outcome"] == "success" for row in completed) == report["successes"] == 3772
           and sum(row["outcome"] == "error" for row in completed) == report["argument_refusals"] == 225,
           "all original and added successful and refused inputs consumed")
    for key in ("frames", "owner_observations", "rollback_frames"):
        s.need(sum(row[key] for row in replayed) == report[key],
               "complete actual and replayed physical observation counts: " + key)
    inventory = []
    for path in sorted(root.rglob("*")):
        s.need(not path.is_symlink(), "no evidence symlink redirection")
        if path.is_file():
            raw = path.read_bytes()
            inventory.append(dict(path=path.relative_to(root).as_posix(),
                                  bytes=len(raw), sha256=s.sha(raw)))
    s.need((root / "report.json").read_bytes() == report_bytes
           and native.triangle.bind(args.runtime.resolve(strict=True),
                                    args.build_report.resolve(strict=True)) == build
           and native.read_reference(args.reference)[1] == reference,
           "complete report, current image and actual reference unchanged during pure readback")
    s.need(all(s.sha((native.ROOT / path).read_bytes()) == digest
               for path, digest in report["sources"].items()),
           "all original and current producers unchanged after replay")
    args.output.mkdir(parents=True, exist_ok=False)
    inventory_raw = (json.dumps(inventory, sort_keys=True, separators=(",", ":")) + "\n").encode()
    (args.output / "input-inventory.json").write_bytes(inventory_raw)
    result = dict(schema="heptatorch.int32-retained-expand.pure-replay.v1",
        status="PASS_COMPLETE_EXPAND3997_TRUE_VIEW_RAW_REPLAY",
        original_report_sha256=s.sha(report_bytes), build=build, reference=reference,
        population_sha256=reference["population_sha256"], cases=len(completed),
        complete_shared_payload_abi=shared_abi,
        successes=report["successes"], argument_refusals=report["argument_refusals"],
        controls=controls, frames=report["frames"],
        owner_observations=report["owner_observations"],
        rollback_frames=report["rollback_frames"], sessions=replayed,
        complete_owner_bytes_read=sum(row["complete_owner_bytes_read"] for row in replayed),
        complete_files_read=len(inventory), input_inventory_sha256=s.sha(inventory_raw),
        actual_native_execution_in_this_reader=False, torch_execution_in_this_reader=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    native.dump(args.output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "cases", "successes",
        "argument_refusals", "frames", "owner_observations", "rollback_frames",
        "complete_owner_bytes_read", "complete_files_read")}, sort_keys=True))


if __name__ == "__main__":
    main()
