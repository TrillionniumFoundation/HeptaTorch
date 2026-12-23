"""Preserve old no-grad refusals and qualify the explicit self-multiply extension."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import struct
import subprocess
import sys


IMAGE = "159438bc0b4de4386303500fcfc37557ad74dadba29c6172edb4ce37b9365068"
HELPER = "acd6f6503d21d0a7022eb996cc4498fa51096211455e12fb29560cb1a39af80b"
DRIVERS = {
    "view": ("tools/current_runtime/rankn_f64_regression_r41_v1",
             "ca5517bc2244737868a6471d538e1518c89e4c7dcaac7247b28dd462c2e0a39e",
             "view", "GradMode-disabled tracked self-multiply", "self-mul-rank"),
    "leaf": ("tools/current_runtime/rankn_leaf_selfmul_r41_v1/frozen-leaf16",
             "17edc3b7162fc4027777570104d5f5c75d3650532c192d53d6de5b97ddc6c334",
             "leaf", "GradMode-disabled leaf square", "leaf-self-mul-rank"),
}
EXPECTED_DIFFERENCES = {population + "/" + prefix + str(rank) + "-normal_backward"
                        for population, prefix in (("self-mul16", "self-mul-rank"),
                                                   ("leaf-selfmul16", "leaf-self-mul-rank"))
                        for rank in (5, 64)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path):
    return json.loads(path.read_text())


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def frames(raw):
    offset = 0
    result = []
    while offset < len(raw):
        require(len(raw) - offset >= 16, "complete frame envelope")
        size = 16 + struct.unpack_from("<Q", raw, offset + 8)[0]
        require(size <= len(raw) - offset, "complete frame body")
        result.append(raw[offset:offset + size])
        offset += size
    return result


def wire_transition(root):
    report = read(root / "report.json")
    counts = report["counts"]
    require(report["status"] == "FAILURES_PRESERVED" and report.get("error") is None
            and report["candidate_image"]["sha256"] == IMAGE
            and report["all_selected_baseline_inputs_unchanged"] is True
            and report["candidate_image_unchanged"] is True
            and counts["complete_population"] is True and counts["attempted_sessions"] == 2457
            and counts["passed_sessions"] == 2453 and counts["failed_sessions"] == 4
            and counts["native_completed_frames"] == counts["expected_frames"] == 228140
            and counts["clean_exit_eof_sessions"] == 2457,
            "complete original replay with exactly four preserved domain differences required")
    failed = [row for row in report["results"] if row["status"] != "PASS"]
    require(len(failed) == 4 and {row["id"] for row in failed} == EXPECTED_DIFFERENCES,
            "only the four original no-grad refusal sessions can differ")
    differences = []
    for row in failed:
        result = read(root / row["result"])
        original = Path(report["baseline"]) / result["source"]["trace"]
        actual = Path(result["actual_native_trace"])
        requests_raw = (original / "requests.frames.bin").read_bytes()
        require(requests_raw == (actual / "requests.frames.bin").read_bytes(), "complete original requests replayed")
        expected_raw = (original / "responses.frames.bin").read_bytes()
        actual_raw = (actual / "responses.frames.bin").read_bytes()
        require(pin(expected_raw) == result["responses.frames.bin"]["expected"]
                and pin(actual_raw) == result["responses.frames.bin"]["actual"], "recorded full response identities")
        requests, expected, observed = frames(requests_raw), frames(expected_raw), frames(actual_raw)
        require(len(requests) == len(expected) == len(observed), "all original requests completed")
        first = next(index for index, (left, right) in enumerate(zip(expected, observed)) if left != right)
        require(first > 0, "mode-disable request precedes the extension")
        command = struct.unpack_from("<8Q", requests[first], 48)
        previous = struct.unpack_from("<8Q", requests[first - 1], 48)
        require(previous[:2] == (60130, 0) and command[:2] == (2, 3)
                and command[2] == command[3] and command[2] > 0 and command[4:] == (0, 0, 0, 0),
                "first divergence must be a valid no-grad self-multiply")
        require(len(expected[first]) == 48 and struct.unpack_from("<Q", expected[first], 40)[0] == 7,
                "original first response must be the exact unsupported-domain refusal")
        require(len(observed[first]) == 80 and struct.unpack_from("<3Q", observed[first], 24) == (3, 1, 0),
                "extension response must be a single ordinary success")
        opcode, error, handle, payload = struct.unpack_from("<4Q", observed[first], 48)
        require(opcode == 2 and error == payload == 0 and handle > 0, "valid untracked result handle")
        differences.append({"id": row["id"], "first_changed_frame": first + 1,
                            "old_status": 7, "new_status": 0,
                            "remaining_fixed_handle_replay_is_not_a_semantic_oracle": True})
    return {"report": pin((root / "report.json").read_bytes()), "counts": counts,
            "unchanged_sessions": 2453, "preserved_differences": differences}


def execute(script, client, binary, output, expected_exit, log_root):
    log_root.mkdir(parents=True, exist_ok=False)
    argv = [sys.executable, "-I", "-S", "-B", str(script), "--client", str(client),
            "--binary", str(binary), "--expected-image-sha256", IMAGE, "--output", str(output)]
    with (log_root / "stdout.bin").open("xb") as stdout, (log_root / "stderr.bin").open("xb") as stderr:
        process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr, start_new_session=True)
        try:
            code = process.wait(timeout=600)
        except BaseException:
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
            raise
    save(log_root / "process.json", {"argv": argv, "pid": process.pid, "exit_code": code,
                                     "expected_exit": expected_exit, "automatic_retry": False})
    require(code == expected_exit, "exact original/extended driver exit required")
    report = read(output / "report.json")
    require(report["cases"] == 16 and report["complete_population"] is True
            and report["image"]["sha256"] == IMAGE and len(report["results"]) == 16
            and all(row["lifetime"]["status"] == "PASS" and row["wire_replay"] is True for row in report["results"]),
            "complete sixteen-case execution, cleanup and wire replay required")
    return report


def main():
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
            "run with unoptimized python3 -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "client", "binary", "wire-replay", "positive-cases", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    root, client, binary, output = (path.absolute() for path in (args.repository, args.client, args.binary, args.output))
    require(pin(binary.read_bytes())["sha256"] == IMAGE and not output.exists(), "fixed image and absent output required")
    output.mkdir(parents=True, exist_ok=False)
    result = {"schema": "heptatorch.selfmul-no-grad.domain-extension.r42.v1", "status": "RUNNING",
              "whole_pytorch_rewrite_complete": False, "original_refusal_tests_modified": False}
    save(output / "report.json", result)
    try:
        result["complete_original_wire"] = wire_transition(args.wire_replay.absolute())
        positive = read(args.positive_cases / "report.json")
        require(positive["status"] == "PASS" and positive["cases"] == positive["passed"] == 20
                and positive["complete_population"] is True and positive["image"]["sha256"] == IMAGE
                and all(row["lifetime"]["status"] == "PASS" and row["wire_replay"] is True for row in positive["results"]),
                "all twenty independent rational/ownership positive cases required")
        result["positive_cases"] = pin((args.positive_cases / "report.json").read_bytes())
        transitions = []
        for kind, (relative, digest, tensor, label, prefix) in DRIVERS.items():
            original_path = root / relative / "self_mul_controls.py"
            original = original_path.read_bytes()
            helper_path = root / relative / "run.py"
            helper = helper_path.read_bytes()
            require(pin(original)["sha256"] == digest and pin(helper)["sha256"] == HELPER,
                    "complete unchanged original controller and oracle bytes required")
            original_out = output / (kind + "-original16")
            original_report = execute(original_path, client, binary, original_out, 2, output / "phases" / (kind + "-original16"))
            failures = [row for row in original_report["results"] if row["status"] != "PASS"]
            require(original_report["status"] == "FAILURES_PRESERVED" and original_report["passed"] == 14
                    and original_report["failed"] == len(failures) == 2
                    and {row["id"] for row in failures} == {prefix + str(rank) + "-normal_backward" for rank in (5, 64)},
                    "preserve exactly the two original unsupported-mode assertions")
            for failure in failures:
                observation = read(original_out / "cases" / failure["id"] / "result.json")
                require(observation["error"]["type"] == "AssertionError"
                        and observation["error"]["message"] == label + ": operation unexpectedly succeeded",
                        "preserve the original positive-admission failure without relabeling it")
            before = ('        with api.no_grad():\n'
                      '            events.append({"disabled_gradmode_refusal": refusal(\n'
                      '                api, lambda: ' + tensor + ' * ' + tensor + ', 7, "' + label + '")})\n').encode()
            after = ('        with api.no_grad():\n'
                     '            untracked = ' + tensor + ' * ' + tensor + '\n'
                     '        need(untracked.shape == shape and untracked.dtype is api.float64, "complete no-grad geometry")\n'
                     '        need(untracked.to_bytes() == pack([product(value, value) for value in values]), "independent no-grad squares")\n'
                     '        need(not untracked.requires_grad and untracked.is_leaf and untracked.grad is None, "native no-grad result")\n'
                     '        need(untracked.metadata().storage_id != ' + tensor + '.metadata().storage_id, "independent no-grad Storage")\n'
                     '        need(untracked.metadata().version_id != ' + tensor + '.metadata().version_id, "independent no-grad Version")\n'
                     '        events.append({"disabled_gradmode_positive": snapshot(untracked)})\n'
                     '        untracked.release()\n').encode()
            require(original.count(before) == 1, "one exact no-grad refusal block")
            extended = original.replace(before, after, 1)
            require(extended.count(after) == 1 and extended.replace(after, before, 1) == original,
                    "complete original controller byte inverse; all remaining checks unchanged")
            generated = output / "generated" / kind
            generated.mkdir(parents=True, exist_ok=False)
            (generated / "self_mul_controls.py").write_bytes(extended)
            (generated / "run.py").write_bytes(helper)
            derivation = {"original": {"path": str(original_path), **pin(original)}, "extended": pin(extended),
                          "unchanged_oracle": pin(helper), "original_block": before.decode(), "extended_block": after.decode(),
                          "complete_original_byte_inverse": True, "all_other_controller_bytes_unchanged": True}
            save(generated / "DERIVATION.json", derivation)
            extended_out = output / (kind + "-extended16")
            extended_report = execute(generated / "self_mul_controls.py", client, binary, extended_out, 0,
                                      output / "phases" / (kind + "-extended16"))
            require(extended_report["status"] == "PASS" and extended_report["passed"] == 16
                    and extended_report["failed"] == 0 and extended_report["runner"] == pin(extended)
                    and original_path.read_bytes() == original and helper_path.read_bytes() == helper,
                    "complete extended population passes with unchanged original source and oracle")
            transitions.append({"kind": kind, "original_passed": 14, "original_failures_preserved": 2,
                                "extended_passed": 16, "extended_cases": 16,
                                "original_report": pin((original_out / "report.json").read_bytes()),
                                "extended_report": pin((extended_out / "report.json").read_bytes()),
                                "derivation": derivation})
        result.update(status="PASS_DOMAIN_EXTENSION_WITH_PRESERVED_LEGACY_REFUSALS", transitions=transitions,
                      original_unchanged_sessions=2453, original_refusal_failures_preserved=4,
                      extended_complete_cases_passed=32, independent_positive_cases_passed=20,
                      fixed_wire_replay_differences_were_not_ignored=True)
    except BaseException as error:
        result.update(status="FAILURES_PRESERVED", error={"type": type(error).__name__, "message": str(error)})
    save(output / "report.json", result)
    print(json.dumps({key: value for key, value in result.items() if isinstance(value, (str, int, bool))}), flush=True)
    return 0 if result["status"] == "PASS_DOMAIN_EXTENSION_WITH_PRESERVED_LEGACY_REFUSALS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
