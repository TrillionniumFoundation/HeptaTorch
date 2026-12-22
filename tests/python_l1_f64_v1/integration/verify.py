#!/usr/bin/env python3
"""Recheck the final F64 L1 client on the independently rebuilt HIA image."""
import io
import json
from pathlib import Path
import struct
import sys
import tarfile

OBSERVERS = Path(__file__).resolve().parents[2] / "python_module_state_hooks_v1"
sys.path.insert(0, str(OBSERVERS))
from observe import compare
from verify import frames, pair, pin, require


def verify_current(root):
    archive_pin = {
        "bytes": 254112,
        "sha256": "e044fc254b31e299a59c2ad452a0b17c42e815b58cc68f664b556926b8b2d7ca",
    }
    raw = (root / "records.tar.gz").read_bytes()
    require(pin(raw) == archive_pin, "current-client archive changed")
    members = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as archive:
        for entry in archive:
            require(entry.isfile() and not entry.name.startswith("/")
                    and ".." not in Path(entry.name).parts and entry.name not in members,
                    "unsafe or duplicate archive member")
            members[entry.name] = archive.extractfile(entry).read()
    require(len(members) == 420, "current-client inventory changed")

    def record(name):
        return json.loads(members[name])

    integration = record("integration.json")
    require(integration == json.loads((root / "report.json").read_text()),
            "published integration record differs")
    require(integration["F64_L1_candidate_included"] and integration["native"] == {
        "bytes": 14458880,
        "sha256": "7a8ca50004adc92456114f9ad86c02588dab85afd1c818331166f35436bf156a",
    }, "final native/client composition changed")
    require(pin(members["run_final_integration.py"]) == integration["controller"],
            "actual controller bytes changed")
    require(len(integration["processes"]) == 6, "integration subprocess population changed")
    for process in integration["processes"]:
        prefix = "processes/" + process["name"]
        require(process == record(prefix + ".json") and process["exit_code"] == 0,
                "failed or altered integration subprocess")
        for stream in ("stdout", "stderr"):
            require(pin(members[prefix + "." + stream]) == process[stream],
                    "integration subprocess output changed")
    manifest = record("source-manifest.json")
    require(manifest == integration["source_inputs"], "source inventory changed")
    for name, expected in manifest.items():
        require(pin(members[name]) == expected, "source bytes changed: " + name)
    for observer in ("observe.py", "observe_native.py"):
        require(pin((OBSERVERS / observer).read_bytes()) ==
                manifest["tests/python_module_state_hooks_v1/" + observer],
                "frozen observer changed")
    for label, reference, candidate, expected in (
        ("control", "reference/actual_reference.json", "control.json", 41),
        ("native", "reference/native_reference.json", "native.json", 14),
    ):
        result = compare(record(reference), record(candidate))
        require(result == record(label + "-comparison.json") and result["pass"]
                and result["passed"] == expected, label + " comparison failed")
    for label, expected in (("nn", 16), ("optim", 25)):
        report = record(label + "/report.json")
        require(report["status"] == "PASS" and report["passed"] == report["total"] == expected,
                label + " recorded regression failed")

    trace_names = sorted(name for name in members if name.endswith("/transport.json"))
    expected_traces = {item["path"]: item for item in integration["traces"]}
    require(len(expected_traces) == len(trace_names) == 56, "native session population changed")
    total_frames = 0
    for name in trace_names:
        directory, transport = name.rsplit("/", 1)[0], record(name)
        prefix = directory + "/"
        require(transport["process_stopped"] and not transport["automatic_request_retry"]
                and not transport["cleanup_errors"] and transport["clean_eof"]
                and transport["exit_code"] == 0 and transport["error"] is None,
                "unclean native session")
        require(transport["binary_before"] == transport["binary_after"] == integration["native"],
                "native image changed")
        for filename, field in (
            ("requests.frames.bin", "requests.frames.bin"),
            ("responses.frames.bin", "responses.frames.bin"),
            ("frames.jsonl", "frames.jsonl"),
            ("stderr.bin", "stderr"),
            ("stdout-after-responses.bin", "stdout_after_responses"),
        ):
            require(pin(members[prefix + filename]) == transport[field], "native trace changed")
        require(not members[prefix + "stderr.bin"] and not members[prefix + "stdout-after-responses.bin"],
                "unexpected native process output")
        requests = frames(members[prefix + "requests.frames.bin"], b"HTOWNR01")
        responses = frames(members[prefix + "responses.frames.bin"], b"HTOWNS01")
        events = [json.loads(line) for line in members[prefix + "frames.jsonl"].splitlines()]
        require(len(requests) == len(responses) == len(events) == transport["attempted_frames"]
                == transport["completed_frames"], "incomplete native traffic")
        for index, (request, response, event) in enumerate(zip(requests, responses, events), 1):
            require(event["frame"] == index and "transport_error" not in event, "invalid event sequence")
            pair(request, response, event, {b"HTORCH03": 0, b"HTINSP01": 1})
        expected = expected_traces[directory]
        require(expected["frames"] == len(events) and expected["transport"] == pin(members[name])
                and expected["commands"] == sum(struct.unpack_from("<Q", request, 24)[0]
                                                for request in requests),
                "integration trace identity changed")
        total_frames += len(events)
    require(total_frames == integration["native_frames"] == 1648, "native frame total changed")
    return {"pass": True, "archive_files": len(members), "source_inputs": len(manifest),
            "control_cases": 41, "native_checkpoint_cases": 14, "nn_regression_cases": 16,
            "sgd_regression_cases": 25, "native_sessions": len(trace_names),
            "native_frames": total_frames, "new_native_execution": False}


if __name__ == "__main__":
    print(json.dumps(verify_current(Path(__file__).resolve().parent), indent=2))
