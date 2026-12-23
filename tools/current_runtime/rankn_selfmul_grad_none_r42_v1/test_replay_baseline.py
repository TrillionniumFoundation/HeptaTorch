"""Pure stdlib tests; all replay processes are in-memory test doubles."""

import argparse
import contextlib
import copy
import importlib.util
import io
import json
from pathlib import Path
import struct
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock


MODULE_PATH = Path(__file__).with_name("replay_baseline.py")
SPEC = importlib.util.spec_from_file_location("r42_replay_baseline_test_subject", MODULE_PATH)
replay = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(replay)


def encoded(value):
    return (json.dumps(value, sort_keys=True, allow_nan=False) + "\n").encode()


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return {"path": str(path), **replay.pin(raw)}


def envelope(magic, body):
    return magic + struct.pack("<Q", len(body)) + body


def request_frame(value=1):
    body = b"HTORCH03" + struct.pack("<3Q", 1, 96, 0)
    body += struct.pack("<8Q", 96, value, 4, 0, 0, 0, 0, 0)
    return envelope(b"HTOWNR01", body)


def response_frame(value=1, status=0, payload=b""):
    if status:
        body = b"HTORSP03" + struct.pack("<3Q", 3, 0, status)
    else:
        body = b"HTORSP03" + struct.pack("<3Q", 3, 1, 0)
        body += struct.pack("<4Q", 96, 0, value, len(payload)) + payload
    return envelope(b"HTOWNS01", body)


def make_trace(directory, image, requests=None, responses=None, clean=True):
    requests = [request_frame()] if requests is None else requests
    responses = [response_frame()] if responses is None else responses
    events = []
    for ordinal, (request, response) in enumerate(zip(requests, responses), 1):
        events.append({"frame": ordinal, "status": replay.response_status(response),
                       "request": replay.pin(request), "response": replay.pin(response)})
    files = {"requests.frames.bin": b"".join(requests), "responses.frames.bin": b"".join(responses),
             "frames.jsonl": b"".join(encoded(event) for event in events),
             "stderr.bin": b"", "stdout-after-responses.bin": b""}
    transport = {"pid": 123, "exit_code": 0 if clean else 9, "clean_eof": clean,
                 "process_stopped": True, "binary_before": image, "binary_after": image,
                 "attempted_frames": len(requests), "completed_frames": len(responses),
                 "cleanup_errors": [], "automatic_request_retry": False,
                 "error": None if clean else "test close failure"}
    for name, field in (("requests.frames.bin", "requests.frames.bin"),
                        ("responses.frames.bin", "responses.frames.bin"),
                        ("frames.jsonl", "frames.jsonl"), ("stderr.bin", "stderr"),
                        ("stdout-after-responses.bin", "stdout_after_responses")):
        transport[field] = replay.pin(files[name])
    files["transport.json"] = encoded(transport)
    for name, raw in files.items():
        put(directory / name, raw)
    return transport


class FakeNativeError(RuntimeError):
    def __init__(self, status):
        self.status = status
        super().__init__("fake refusal " + str(status))


def fake_native(responses, image, clean=True, fail_frame=None):
    instances = []

    class FakeSession:
        def __init__(self, binary, *, expected_sha256, trace_directory, timeout):
            if expected_sha256 != image["sha256"]:
                raise ValueError("wrong fake image")
            self.directory = trace_directory
            self.requests = []
            self.responses = []
            self.closed = False
            self.timeout = timeout
            instances.append(self)

        def exchange(self, body):
            self.requests.append(envelope(b"HTOWNR01", body))
            if len(self.requests) == fail_frame:
                raise OSError("fake transport broke; no retry")
            response = responses[len(self.requests) - 1]
            self.responses.append(response)
            status = replay.response_status(response)
            if status:
                raise FakeNativeError(status)
            return ()

        def close(self):
            self.closed = True
            make_trace(self.directory, image, self.requests, self.responses, clean=clean)
            if not clean:
                raise OSError("fake nonzero process exit")

    return SimpleNamespace(NativeSession=FakeSession, NativeError=FakeNativeError, instances=instances)


class TemporaryTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="heptatorch-r42-replay-unit-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.no_processes = mock.patch("subprocess.Popen", side_effect=AssertionError("unit test must not start a process"))
        self.no_processes.start()
        self.addCleanup(self.no_processes.stop)


class HeaderTests(unittest.TestCase):
    def complete_report(self):
        return {**copy.deepcopy(replay.HEADER_GATES), "expected_products": copy.deepcopy(replay.V24_PRODUCTS),
                "phases": [{"name": name, "status": "PASS", "exit_code": 0} for name in replay.PHASE_NAMES]}

    def test_fixed_population_is_36_phases_22_groups_2457_original_sessions(self):
        self.assertEqual(len(replay.PHASE_NAMES), 36)
        self.assertEqual(len(set(replay.PHASE_NAMES)), 36)
        self.assertEqual(len(replay.POPULATIONS), 22)
        self.assertEqual(sum(row[1] for row in replay.POPULATIONS.values()), 2457)
        self.assertEqual(replay.EXPECTED_SESSIONS, 2457)

    def test_complete_header_passes(self):
        replay.validate_header(self.complete_report())

    def test_every_phase_is_required(self):
        for ordinal in range(36):
            with self.subTest(ordinal=ordinal):
                report = self.complete_report()
                del report["phases"][ordinal]
                with self.assertRaises(ValueError):
                    replay.validate_header(report)

    def test_duplicates_reordering_and_partial_status_fail(self):
        variants = []
        report = self.complete_report()
        report["phases"][-1] = report["phases"][0]
        variants.append(report)
        report = self.complete_report()
        report["phases"].reverse()
        variants.append(report)
        for status in ("RUNNING", "PASS_SOURCE_ONLY", "FAILURES_PRESERVED"):
            report = self.complete_report()
            report["status"] = status
            variants.append(report)
        for report in variants:
            with self.subTest(report=report["status"]):
                with self.assertRaises(ValueError):
                    replay.validate_header(report)

    def test_missing_or_changed_summary_gate_fails(self):
        for name in replay.HEADER_GATES:
            with self.subTest(name=name):
                report = self.complete_report()
                del report[name]
                with self.assertRaises(ValueError):
                    replay.validate_header(report)

    def test_other_image_or_source_is_rejected(self):
        for product in replay.V24_PRODUCTS:
            report = self.complete_report()
            report["expected_products"][product]["sha256"] = "f" * 64
            with self.subTest(product=product), self.assertRaises(ValueError):
                replay.validate_header(report)

    def test_boolean_is_not_an_integer_exit_or_count(self):
        report = self.complete_report()
        report["phases"][0]["exit_code"] = False
        with self.assertRaises(ValueError):
            replay.validate_header(report)

    def test_json_duplicates_and_nonfinite_constants_are_rejected(self):
        for raw in (b'{"status":"FAIL","status":"PASS"}', b'{"count":NaN}', b'{"count":Infinity}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                replay.parse(raw)


class FramingTests(unittest.TestCase):
    def test_complete_frames_are_preserved_without_command_reencoding(self):
        requests = [request_frame(2), envelope(b"HTOWNR01", b"malformed application control")]
        self.assertEqual(list(replay.frames(b"".join(requests), b"HTOWNR01")), requests)

    def test_truncation_magic_and_size_are_rejected(self):
        valid = request_frame()
        bad = (valid[:8], valid[:-1], valid + b"trailing", b"BADMAGIC" + valid[8:],
               b"HTOWNR01" + struct.pack("<Q", replay.MAX_BODY_BYTES + 1))
        for raw in bad:
            with self.subTest(raw=raw[:16]), self.assertRaises(ValueError):
                list(replay.frames(raw, b"HTOWNR01"))

    def test_nonzero_refusal_is_valid_protocol_not_automatically_failure(self):
        self.assertEqual(replay.response_status(response_frame(status=7)), 7)
        self.assertEqual(replay.response_status(response_frame(status=100)), 100)
        self.assertEqual(replay.response_status(response_frame(payload=b"\x00\xff")), 0)

    def test_application_response_extent_and_atomicity(self):
        invalid = [b"HTORSP03" + struct.pack("<3Q", 3, 1, 7),
                   b"HTORSP03" + struct.pack("<3Q", 4, 0, 0),
                   b"HTORSP03" + struct.pack("<3Q", 3, 1, 0),
                   response_frame()[16:] + b"trailing",
                   response_frame()[16:-1]]
        for body in invalid:
            with self.subTest(body=body[:32]), self.assertRaises(ValueError):
                replay.response_status(envelope(b"HTOWNS01", body))

    def test_signed_zero_payloads_and_length_differences_remain_differences(self):
        positive = response_frame(payload=struct.pack("<d", 0.0))
        negative = response_frame(payload=struct.pack("<d", -0.0))
        self.assertFalse(replay.byte_comparison(positive, negative)["equal"])
        self.assertEqual(replay.byte_comparison(b"prefix", b"prefix-more")["first_different_byte"], 6)
        self.assertIsNone(replay.byte_comparison(positive, positive)["first_different_byte"])


class TraceTests(TemporaryTest):
    def setUp(self):
        super().setUp()
        self.image = replay.pin(b"not an executable")
        self.trace = self.root / "actual"
        self.requests = [request_frame(), request_frame(2)]
        self.responses = [response_frame(), response_frame(status=7)]
        make_trace(self.trace, self.image, self.requests, self.responses)

    def inspect(self):
        return replay.inspect_trace(replay.BaselineReader(self.root), "actual", self.image)

    def change_transport(self, name, value):
        path = self.trace / "transport.json"
        document = json.loads(path.read_bytes())
        document[name] = value
        path.write_bytes(encoded(document))

    def test_complete_trace_proves_counts_and_full_file_identities(self):
        source, requests = self.inspect()
        self.assertEqual(requests, self.requests)
        self.assertEqual(source["counts"]["frames"], 2)
        self.assertEqual(source["counts"]["refused_frames"], 1)
        self.assertEqual(source["counts"]["response_statuses"], {"0": 1, "7": 1})
        self.assertEqual(set(source["files"]), set(replay.TRACE_FILES))

    def test_terminal_and_frame_count_failures_are_not_pass(self):
        variants = {"exit_code": 1, "clean_eof": False, "process_stopped": False,
                    "cleanup_errors": ["lost child"], "error": "failure", "automatic_request_retry": True,
                    "attempted_frames": 3, "completed_frames": 1, "pid": 0}
        for name, value in variants.items():
            with self.subTest(name=name):
                make_trace(self.trace, self.image, self.requests, self.responses)
                self.change_transport(name, value)
                with self.assertRaises(ValueError):
                    self.inspect()

    def test_unrelated_old_image_is_rejected(self):
        self.change_transport("binary_before", replay.pin(b"another image"))
        with self.assertRaises(ValueError):
            self.inspect()

    def test_image_changed_during_session_is_rejected(self):
        self.change_transport("binary_after", replay.pin(b"another image"))
        with self.assertRaises(ValueError):
            self.inspect()

    def test_trace_byte_tampering_is_rejected(self):
        for filename in replay.TRACE_FILES[:-1]:
            with self.subTest(filename=filename):
                make_trace(self.trace, self.image, self.requests, self.responses)
                path = self.trace / filename
                path.write_bytes(path.read_bytes() + b"x")
                with self.assertRaises(ValueError):
                    self.inspect()

    def test_rebound_event_still_must_match_full_frame(self):
        event_path = self.trace / "frames.jsonl"
        events = [json.loads(line) for line in event_path.read_bytes().splitlines()]
        events[0]["request"] = replay.pin(b"different frame")
        raw = b"".join(encoded(event) for event in events)
        event_path.write_bytes(raw)
        self.change_transport("frames.jsonl", replay.pin(raw))
        with self.assertRaisesRegex(ValueError, "event request identity"):
            self.inspect()

    def test_empty_native_trace_is_not_a_qualified_session(self):
        make_trace(self.trace, self.image, [], [])
        with self.assertRaisesRegex(ValueError, "nonempty"):
            self.inspect()

    def test_same_bytes_with_changed_physical_identity_are_detected(self):
        reader = replay.BaselineReader(self.root)
        reader.read("actual/requests.frames.bin")
        path = self.trace / "requests.frames.bin"
        raw = path.read_bytes()
        replacement = self.root / "replacement"
        replacement.write_bytes(raw)
        replacement.replace(path)
        with self.assertRaisesRegex(ValueError, "baseline input changed"):
            reader.unchanged()

    def test_external_reference_traversal_symlink_and_hardlink_are_rejected(self):
        reader = replay.BaselineReader(self.root)
        for relative in ("../outside", str(self.root.parent / "outside")):
            with self.subTest(relative=relative), self.assertRaises(ValueError):
                reader.read(relative)
        symlink = self.root / "linked"
        symlink.symlink_to(self.trace, target_is_directory=True)
        with self.assertRaises(ValueError):
            reader.read("linked/transport.json")
        hardlink = self.root / "hardlink"
        hardlink.hardlink_to(self.trace / "transport.json")
        with self.assertRaises(ValueError):
            reader.read("actual/transport.json")


class MembershipTests(TemporaryTest):
    def setUp(self):
        super().setUp()
        self.identifiers = ["case-" + str(ordinal) for ordinal in range(16)]
        for identifier in self.identifiers:
            (self.root / "regression16/cases" / identifier / "native").mkdir(parents=True)
            (self.root / "regression16/cases" / identifier / "replay").mkdir()
        (self.root / "reference-evidence/old-image/native").mkdir(parents=True)
        self.reader = replay.BaselineReader(self.root)

    def test_only_fixed_original_session_paths_are_selected(self):
        paths = replay.population_paths(self.reader, "regression16", self.identifiers)
        self.assertEqual(len(paths), 16)
        self.assertTrue(all(path.endswith("/native") for name, path in paths))
        self.assertTrue(all("replay" not in path and "reference" not in path for name, path in paths))

    def test_filtered_duplicate_or_additional_cases_cannot_pass(self):
        for identifiers in (self.identifiers[:-1], self.identifiers[:-1] + [self.identifiers[0]],
                            self.identifiers + ["extra"]):
            with self.subTest(identifiers=identifiers), self.assertRaises(ValueError):
                replay.population_paths(self.reader, "regression16", identifiers)

    def test_extra_directory_or_changed_membership_is_rejected(self):
        replay.population_paths(self.reader, "regression16", self.identifiers)
        (self.root / "regression16/cases/unaccounted").mkdir()
        with self.assertRaises(ValueError):
            self.reader.unchanged()


class BaselineValidationTests(TemporaryTest):
    def setUp(self):
        super().setUp()
        self.baseline = self.root / "baseline"
        self.baseline.mkdir()
        self.report = {**copy.deepcopy(replay.HEADER_GATES), "products": {}, "phases": []}
        products = {}
        for name, filename in (("image", "heptatorch"), ("runtime", "runtime.hepta"), ("manifest", "manifest.json")):
            raw = ("fixed fake " + name).encode()
            products[name] = replay.pin(raw)
            self.report["products"][name] = put(self.baseline / "native" / filename, raw)
        build = {"status": "PASS_NATIVE_BUILD_ONLY", "units_planned": 42, "units": [{}] * 42,
                 "processes": [{}] * 43, "objects_reused": False, "all_inputs_unchanged": True, "link_exit": 0,
                 "native_sha256": products["image"]["sha256"], "source_sha256": products["runtime"]["sha256"],
                 "manifest_sha256": products["manifest"]["sha256"], "functions": 3964, "complete_core_bodies_matched": 3964}
        self.report["products"]["build"] = put(self.baseline / "native/build.json", encoded(build))
        modules = {}
        for name in ["_native.py"] + ["module" + str(ordinal) + ".py" for ordinal in range(12)]:
            raw = ("fixed original " + name).encode()
            put(self.baseline / "client/heptatorch" / name, raw)
            modules[name] = replay.pin(raw)
        index = encoded(modules)
        put(self.baseline / "client/client-index.json", index)
        self.products_patch = mock.patch.object(replay, "V24_PRODUCTS", products)
        self.index_patch = mock.patch.object(replay, "CLIENT_INDEX", replay.pin(index))
        self.module_patch = mock.patch.object(replay, "NATIVE_MODULE", modules["_native.py"])
        for patcher in (self.products_patch, self.index_patch, self.module_patch):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.report["expected_products"] = products
        for name in replay.PHASE_NAMES:
            phase = {"name": name, "status": "PASS", "exit_code": 0, "files": {}}
            terminal = {"status": "PASS", "supervisor_status": "PASS", "started": True,
                        "exit_code": 0, "process_stopped": True, "cleanup_complete": True,
                        "timed_out": False, "exception": None, "entry_streams_closed": True,
                        "all_child_stream_descriptors_closed": True}
            data = {"request.json": encoded({"automatic_retry": False, "argv": ["original-controller"]}),
                    "terminal.json": encoded(terminal), "supervision.json": encoded({"status": "PASS"}),
                    "stdout.bin": b"", "stderr.bin": b""}
            for filename, raw in data.items():
                phase["files"][filename] = put(self.baseline / "phases" / name / filename, raw)
            self.report["phases"].append(phase)
        self.save_report()

    def save_report(self):
        put(self.baseline / "report.json", encoded(self.report))

    def change_phase(self, filename, document):
        phase = self.report["phases"][-1]
        path = self.baseline / "phases" / phase["name"] / filename
        phase["files"][filename] = put(path, encoded(document))
        self.save_report()

    def test_complete_retained_output_is_sufficient_without_a_repository(self):
        report, phases = replay.validate_baseline(replay.BaselineReader(self.baseline))
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(len(phases), 36)

    def test_missing_phase_artifact_is_rejected(self):
        phase = self.report["phases"][-1]
        (self.baseline / "phases" / phase["name"] / "supervision.json").unlink()
        with self.assertRaises(FileNotFoundError):
            replay.validate_baseline(replay.BaselineReader(self.baseline))

    def test_failed_real_phase_terminal_cannot_hide_behind_pass_report(self):
        path = self.baseline / "phases/launcher-controls/terminal.json"
        document = json.loads(path.read_bytes())
        document["cleanup_complete"] = False
        self.change_phase("terminal.json", document)
        with self.assertRaisesRegex(ValueError, "cleanup_complete"):
            replay.validate_baseline(replay.BaselineReader(self.baseline))

    def test_filtered_phase_request_is_rejected_even_with_pass_summary(self):
        self.change_phase("request.json", {"automatic_retry": False, "argv": ["driver", "--case=one"]})
        with self.assertRaisesRegex(ValueError, "filtered"):
            replay.validate_baseline(replay.BaselineReader(self.baseline))

    def test_changed_original_client_is_rejected(self):
        (self.baseline / "client/heptatorch/_native.py").write_bytes(b"current mutable client")
        with self.assertRaises(ValueError):
            replay.validate_baseline(replay.BaselineReader(self.baseline))

    def test_rebound_source_only_build_is_not_a_qualified_native_build(self):
        path = self.baseline / "native/build.json"
        build = json.loads(path.read_bytes())
        build["processes"] = []
        self.report["products"]["build"] = put(path, encoded(build))
        self.save_report()
        with self.assertRaisesRegex(ValueError, "not source-only"):
            replay.validate_baseline(replay.BaselineReader(self.baseline))

    def test_incomplete_baseline_fails_before_candidate_or_native_loading(self):
        self.report["status"] = "RUNNING"
        self.save_report()
        output = self.root / "replay-output"
        args = argparse.Namespace(baseline=self.baseline, binary=self.root / "never-opened-image",
                                  expected_image_sha256="0" * 64, output=output, timeout=1.0)
        with mock.patch.object(replay, "load_native") as loader, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(replay.run(args), 2)
        loader.assert_not_called()
        report = json.loads((output / "report.json").read_bytes())
        self.assertEqual(report["status"], "FAILURES_PRESERVED")
        self.assertFalse(report["whole_pytorch_complete"])
        self.assertFalse(report["independent_mathematical_oracle"])
        self.assertFalse(report["counts"]["complete_population"])
        self.assertEqual(report["counts"]["attempted_sessions"], 0)
        self.assertEqual(report["counts"]["not_run_sessions"], 2457)


class ReplayTests(TemporaryTest):
    def setUp(self):
        super().setUp()
        self.baseline = self.root / "baseline"
        self.baseline.mkdir()
        self.output = self.root / "output"
        self.output.mkdir()
        self.binary = self.root / "not-executable-image"
        self.binary.write_bytes(b"unit-test candidate")
        self.image = replay.pin(self.binary.read_bytes())
        self.product_patch = mock.patch.object(replay, "V24_PRODUCTS", {"image": self.image})
        self.product_patch.start()
        self.addCleanup(self.product_patch.stop)

    def source(self, requests, responses):
        make_trace(self.baseline / "actual", self.image, requests, responses)
        reader = replay.BaselineReader(self.baseline)
        source, unused = replay.inspect_trace(reader, "actual", self.image)
        source.update(id="unit/case", population="unit", phase="unit")
        return reader, source

    def execute(self, requests, baseline_responses, candidate_responses, **options):
        reader, source = self.source(requests, baseline_responses)
        native = fake_native(candidate_responses, self.image, **options)
        result = replay.replay_session(reader, source, self.binary, self.image, self.output, native, 1.0)
        return result, native

    def test_full_request_frames_and_refusals_are_replayed_exactly(self):
        requests = [request_frame(), envelope(b"HTOWNR01", b"bad application"), request_frame(3)]
        responses = [response_frame(), response_frame(status=100), response_frame(3)]
        result, native = self.execute(requests, responses, responses)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["submitted_frames"], 3)
        self.assertEqual(native.instances[0].requests, requests)
        self.assertTrue(native.instances[0].closed)
        trace = Path(result["actual_native_trace"])
        self.assertEqual((trace / "requests.frames.bin").read_bytes(), b"".join(requests))
        self.assertEqual((trace / "responses.frames.bin").read_bytes(), b"".join(responses))
        self.assertEqual(result["actual_transport"]["completed_frames"], 3)
        self.assertTrue(result["actual_transport"]["clean_eof"])

    def test_candidate_response_difference_is_a_real_fail_and_preserves_whole_session(self):
        requests = [request_frame(), request_frame(2)]
        responses = [response_frame(), response_frame(2)]
        result, native = self.execute(requests, responses, [response_frame(999), response_frame(2)])
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(len(native.instances[0].requests), 2)
        self.assertFalse(result["responses.frames.bin"]["equal"])
        self.assertIsNotNone(result["responses.frames.bin"]["first_different_byte"])
        saved = json.loads((Path(result["actual_native_trace"]).parent / "result.json").read_bytes())
        self.assertEqual(saved["status"], "FAIL")

    def test_unexpected_native_refusal_is_not_silently_accepted(self):
        requests = [request_frame(), request_frame(2)]
        responses = [response_frame(), response_frame(2)]
        result, native = self.execute(requests, responses, [response_frame(status=7), response_frame(2)])
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["submitted_frames"], 2)
        self.assertEqual(result["actual"]["counts"]["refused_frames"], 1)
        self.assertTrue(native.instances[0].closed)

    def test_close_failure_preserves_terminal_and_never_passes(self):
        result, native = self.execute([request_frame()], [response_frame()], [response_frame()], clean=False)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["actual_transport"]["exit_code"], 9)
        self.assertFalse(result["actual_transport"]["clean_eof"])
        self.assertTrue(native.instances[0].closed)

    def test_broken_exchange_is_closed_without_retry(self):
        requests = [request_frame(), request_frame(2)]
        responses = [response_frame(), response_frame(2)]
        result, native = self.execute(requests, responses, responses, fail_frame=1)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["submitted_frames"], 1)
        self.assertEqual(len(native.instances), 1)
        self.assertEqual(len(native.instances[0].requests), 1)
        self.assertTrue(native.instances[0].closed)
        self.assertEqual(result["actual_transport"]["completed_frames"], 0)

    def test_changed_selected_baseline_fails_before_native_start(self):
        reader, source = self.source([request_frame()], [response_frame()])
        path = self.baseline / "actual/requests.frames.bin"
        path.write_bytes(request_frame(2))
        native = fake_native([response_frame()], self.image)
        result = replay.replay_session(reader, source, self.binary, self.image, self.output, native, 1.0)
        self.assertEqual(result["status"], "FAIL")
        self.assertFalse(result["native_started"])
        self.assertEqual(native.instances, [])

    def test_partial_population_cannot_be_complete_even_if_every_attempt_passes(self):
        result, native = self.execute([request_frame()], [response_frame()], [response_frame()])
        counts = replay.aggregate([result], [result["source"]])
        self.assertFalse(counts["complete_population"])
        self.assertEqual(counts["passed_sessions"], 1)
        self.assertEqual(counts["not_run_sessions"], 2456)
        self.assertEqual(counts["clean_exit_eof_sessions"], 1)


if __name__ == "__main__":
    unittest.main()
