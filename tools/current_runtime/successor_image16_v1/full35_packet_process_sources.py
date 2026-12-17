"""Reversible packet-launcher observations and complete original populations.

The unchanged cat4/base270 transport owns Popen, pipes, numerical assertions and
cleanup. This module only installs the already qualified independent birth/wire
observer around that original module, then joins it to the original suite's
whole report and transport population. It does not perform numerical replay.
"""
import ast
import hashlib
import json
import math
import struct
from pathlib import Path
import sys
import types

SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
IDENTITY_SHA = "aba3fb3b0b179d79508ce19f74f8395bba9773743e496b71d69060a656e59e24"
BASIS_SHA = "e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b"
REWRITE_SHA = "0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"
CASES_SHA = "f8f635548b1e9fd421c9b1af44dc57d82b33f8d3e8a476c19fa906ee4b095d5e"
RUN270_SHA = "93b042b0a7be2c5bd050a239784e7981d6d022152d1d4d181ad41be47f99361f"
CAT = "tests/current_runtime_cat4/run.py"
BASE = "tests/current_runtime270.py"
ORIGINALS = {
    CAT: (11060, "97fc3c409bb64228c8202b6f4a4d840d2467c5b70b268a898a741d1aed5a54fc"),
    BASE: (10447, "2e54cfb121ca56d641c0feca30ede4992d1fad505f7a4ea5bd399e966a4392d7"),
}
PREFIX = "_original35_packet_"


def need(value, message):
    if not value:
        raise ValueError("original35 packet source/population: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def same(a, b):
    if type(a) is not type(b):
        return False
    if type(a) is dict:
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if type(a) in (tuple, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if type(a) is float:
        return math.isfinite(a) and math.isfinite(b) and struct.pack(">d", a) == struct.pack(">d", b)
    return type(a) in (str, int, bool, type(None)) and a == b


def integer(value, minimum=0):
    return type(value) is int and value >= minimum


def strict(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "duplicate JSON field")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("nonfinite JSON constant: " + value)
    result = json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)
    need(same(result, result), "complete finite JSON scalar domain")
    return result


def canonical(path, directory=False):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink()
         and (path.is_dir() if directory else path.is_file()), "canonical complete actual path")
    return path


def whole(path, bind=None, expected=None):
    path = canonical(path)
    before = path.stat()
    need(before.st_nlink == 1, "independent complete input file")
    raw = path.read_bytes() if bind is None else bind(path, expected)
    need(type(raw) is bytes, "complete input bytes")
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(tuple(getattr(before, k) for k in fields) == tuple(getattr(after, k) for k in fields)
         and len(raw) == after.st_size, "whole input unchanged during read")
    digest = sha(raw)
    need(expected is None or digest == expected, "entire fixed input identity")
    return raw, dict(path=str(path), bytes=len(raw), sha256=digest, mode=after.st_mode & 511)


def source_paths():
    own = Path(__file__).resolve()
    return [own, own.with_name("full35_packet_process_identity.py"),
            own.with_name("resource_process_identity.py")]


def load_identity():
    here = Path(__file__).resolve().parent
    path = here / "full35_packet_process_identity.py"
    raw, _ = whole(path, expected=IDENTITY_SHA)
    whole(here / "resource_process_identity.py", expected=BASIS_SHA)
    module = types.ModuleType("_original35_whole_packet_identity")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(whole(path, expected=IDENTITY_SHA)[0] == raw, "whole observer unchanged after loading")
    return module


def output_capture(capture_root, kind, output):
    need(kind in ("cat4", "base270"), "one explicit original packet suite")
    root = Path(capture_root).absolute()
    need(root.resolve(strict=False) == root and not root.is_symlink(), "canonical frozen observation root")
    output = Path(output).absolute()
    need(output.resolve(strict=False) == output and not output.is_symlink(), "canonical original suite output")
    need(not output.is_relative_to(root) and not root.is_relative_to(output),
         "the observation tree cannot change original output files")
    return root / kind / sha(str(output).encode())


def checked_report(kind, output, repository, expected_image, bind=None):
    """Derive the complete transport list only from original suite artifacts."""
    need(kind in ("cat4", "base270") and expected_image == IMAGE, "fixed actual2831 packet image")
    output, repository = canonical(output, True), canonical(repository, True)
    raw, row = whole(output / "report.json", bind)
    report = strict(raw)
    need(report["source_sha256"] == SOURCE and report["native_sha256"] == expected_image,
         "the original complete report selects the same actual source and image")
    sources, records = {}, {}
    records[str(output / "report.json")] = row
    paths, transports = [], []
    if kind == "cat4":
        case_path = repository / "tests/current_runtime_cat4/cases.json"
        case_raw, case_file = whole(case_path, bind, CASES_SHA)
        definitions = strict(case_raw)
        sources[str(case_path)] = case_file
        need(definitions["schema"] == "heptatorch.cat4.fixed-fixtures.v1"
             and len(definitions["cases"]) == 4
             and report["schema"] == "heptatorch.current-runtime.cat4.v1"
             and report["status"] == "PASS_CAT4_ONLY" and report["prepare_only"] is False
             and report["native_executed"] is True and report["Torch_executed"] is False
             and report["all_inputs_unchanged"] is True and report["input_recheck_errors"] == []
             and type(report["original_success_cases_qualified"]) is int
             and report["original_success_cases_qualified"] == 3
             and type(report["capacity_controls_passed"]) is int and report["capacity_controls_passed"] == 1,
             "complete original four-case success/capacity population")
        cases = report["cases"]
        need(type(cases) is list and len(cases) == 4
             and [x["name"] for x in cases] == [x["name"] for x in definitions["cases"]],
             "the original four complete fixture names and order")
        for index, (item, case) in enumerate(zip(definitions["cases"], cases)):
            wanted = ("PASS_ORIGINAL_SUCCESS_BYTES" if item["mode"] == "original-success-exact"
                      else "PASS_EXPANDED_CAPACITY_CONTROL")
            need(case["status"] == wanted and case["native_executed"] is True
                 and case["mode"] == item["mode"] and type(case["original_status"]) is int
                 and case["original_status"] == item["legacy_status"], "one actual original cat4 case")
            directory = output / ("%02d-" % index + item["name"])
            case_raw, case_file = whole(directory / "case.json", bind)
            need(same(strict(case_raw), case), "all original cat4 case fields agree with the whole suite report")
            path = directory / "native/transport.json"
            transport_raw, transport_file = whole(path, bind)
            transport = strict(transport_raw)
            need(same(transport, case["transport"]), "entire original cat4 transport receipt")
            records[str(directory / "case.json")] = case_file
            records[str(path)] = transport_file
            paths.append(str(path)); transports.append(transport)
        native_processes, frames = 4, 4
    else:
        need(report["schema"] == "heptatorch.current701-original270.v1"
             and report["status"] == "PASS_CURRENT701_ORIGINAL270" and report["error"] is None
             and report["native_executed"] is True and report["Torch_executed"] is True
             and report["all_inputs_unchanged"] is True and type(report["inputs_unchanged"]) is dict
             and report["inputs_unchanged"] and all(x is True for x in report["inputs_unchanged"].values()),
             "complete actual original270 success and unchanged original inputs")
        for key, wanted in (("expected_cases", 270), ("cases", 270), ("expected_frames", 284), ("frames", 284)):
            need(type(report[key]) is int and report[key] == wanted, "original270 strict complete case/frame denominator")
        need(report["current_adapter"]["status"] == "PASS", "original actual-build adapter completed")
        original_raw, original_file = whole(output / "original-report.json", bind, report["original_report"]["sha256"])
        need(type(report["original_report"]["bytes"]) is int and len(original_raw) == report["original_report"]["bytes"],
             "complete original270 numerical report extent")
        original = strict(original_raw)
        need(original["status"] == "PASS" and original["setup_error"] is None
             and type(original["failed_cases"]) is int and original["failed_cases"] == 0
             and type(original["expected_cases"]) is int and original["expected_cases"] == 270
             and type(original["cases"]) is int and original["cases"] == 270
             and type(original["rows"]) is list and len(original["rows"]) == 270
             and all(x["status"] == "PASS" for x in original["rows"])
             and original["native_executable_sha256"] == expected_image
             and original["native_unchanged_during_run"] is True,
             "every original270 numerical row belongs to this actual unchanged image")
        records[str(output / "original-report.json")] = original_file
        cases = report["native_cases"]
        need(type(cases) is list and len(cases) == 270
             and all(type(x["case"]) is str for x in cases)
             and len({x["case"] for x in cases}) == 270
             and [x["case"] for x in cases] == [x["case"] for x in original["rows"]],
             "one new original execution for every original numerical row")
        need(sum(type(x["expected_status"]) is int and x["expected_status"] != 0 for x in cases) == 14
             and sum(len(x["requests"]) for x in cases) == 284,
             "all fourteen same-process refusal pairs and 284 actual requests")
        for index, case in enumerate(cases):
            need(case["status"] == "PASS_ACTUAL_TRANSPORT" and case["error"] is None
                 and case["native_started"] is True and case["executed_image_sha256"] == expected_image
                 and type(case["native_exit"]) is int and case["native_exit"] == 0
                 and case["stdout_EOF"] is True and case["stderr_EOF"] is True
                 and type(case["stderr_bytes"]) is int and case["stderr_bytes"] == 0
                 and type(case["unexpected_stdout_bytes"]) is int and case["unexpected_stdout_bytes"] == 0
                 and type(case["expected_status"]) is int and case["expected_status"] in (0, 2, 5, 7)
                 and len(case["requests"]) == (2 if case["expected_status"] else 1)
                 and case["same_process_success_prefix_and_refusal"] is bool(case["expected_status"]),
                 "each complete original270 actual native process and its original frame population")
            path = output / "native" / (str(index).zfill(3) + "-" + sha(case["case"].encode())[:16]) / "transport.json"
            transport_raw, transport_file = whole(path, bind)
            need(same(strict(transport_raw), case), "whole original270 transport equals its original complete ledger row")
            records[str(path)] = transport_file
            paths.append(str(path)); transports.append(case)
        native_processes, frames = 270, 284
    need(len(paths) == len(set(paths)) == native_processes, "complete unique original transport population")
    return dict(kind=kind, output=str(output), repository=str(repository), expected_image_sha256=expected_image,
        original_report=report, original_report_file=row, complete_original_transport_paths=paths,
        complete_original_transport_rows=transports, original_population_sources=sources,
        complete_original_population_files=records, native_processes=native_processes, original_wire_frames=frames,
        original_numerical_and_Owner_replay_still_required=True)


def population_join(original, observed):
    need(observed["status"] == "PASS_COMPLETE_INDEPENDENT_ORIGINAL_PACKET_PROCESS_IDENTITIES"
         and observed["installation"]["kind"] == original["kind"]
         and observed["installation"]["expected_image_sha256"] == original["expected_image_sha256"]
         and type(observed["complete_native_processes"]) is int
         and observed["complete_native_processes"] == original["native_processes"]
         and type(observed["complete_original_wire_occurrences"]) is int
         and observed["complete_original_wire_occurrences"] == original["original_wire_frames"]
         and observed["original_transport_paths"] == sorted(original["complete_original_transport_paths"]),
         "entire independent observed population equals the complete original ledger")
    need(len(observed["processes"]) == original["native_processes"]
         and len(observed["expected_native_processes"]) == original["native_processes"],
         "no successful or failed extra child is hidden")
    by_path = {}
    for process in observed["processes"]:
        path = process["files"]["transport"]["path"]
        need(path not in by_path, "no duplicate independently observed original transport")
        by_path[path] = process
    need(set(by_path) == set(original["complete_original_transport_paths"]),
         "bidirectional original case/independent process correspondence")
    for path, row in zip(original["complete_original_transport_paths"],
                         original["complete_original_transport_rows"]):
        process = by_path[path]
        need(process["context"]["transport_directory"] == str(Path(path).parent),
             "the captured actual Popen call belongs to its original directory")
        if original["kind"] == "base270":
            need(process["context"]["case"] == row["case"]
                 and type(process["context"]["expected_status"]) is int
                 and process["context"]["expected_status"] == row["expected_status"],
                 "full original270 case and failure-prefix identity")
    return dict(schema="heptatorch.original35.packet-whole-population-join.v1",
        status="PASS_COMPLETE_ORIGINAL_PACKET_PROCESS_POPULATION",
        kind=original["kind"], native_processes=original["native_processes"],
        original_wire_frames=original["original_wire_frames"],
        complete_original_population=original, complete_independent_population=observed,
        expected_native_processes=observed["expected_native_processes"],
        complete_original_case_and_process_population=True,
        original_numerical_qualification=False, original35_qualified=False)


def readback_population(kind, capture_root, output, repository, expected_image, bind=None):
    original = checked_report(kind, output, repository, expected_image, bind)
    observer = load_identity()
    target = output_capture(capture_root, kind, output)
    observed = observer.readback_population(target, original["complete_original_transport_paths"], bind)
    result = population_join(original, observed)
    need(same(checked_report(kind, output, repository, expected_image, bind), original),
         "all complete original population files unchanged after independent process/wire readback")
    return result


class PacketBinding:
    def __init__(self, transport, *, kind, capture_root, output, repository, binary, expected_image, bind):
        need(expected_image == IMAGE and not sys.flags.optimize, "actual2831 image and original assertions")
        self.kind, self.capture_root, self.output = kind, capture_root, Path(output).absolute()
        self.repository, self.expected_image, self.bind = Path(repository).absolute(), expected_image, bind
        self.observer = load_identity()
        self.actual = self.observer.bind_transport(transport, kind=kind,
            capture_directory=output_capture(capture_root, kind, output),
            binary=binary, expected_image_sha256=expected_image, bind=bind)

    def abort(self, error):
        return self.actual.abort(error)

    def finish(self):
        try:
            original = checked_report(self.kind, self.output, self.repository, self.expected_image, self.bind)
            observed = self.actual.finish(original["complete_original_transport_paths"])
            result = population_join(original, observed)
            reread = readback_population(self.kind, self.capture_root, self.output, self.repository,
                                        self.expected_image, self.bind)
            need(same(result, reread), "all original and independent complete process-population fields rechecked")
            return result
        except BaseException as error:
            if not self.actual.closed:
                self.actual.abort(error)
            raise


def bind_cat4(transport, **kwargs):
    return PacketBinding(transport, kind="cat4", **kwargs)


def bind_base270(runner, **kwargs):
    observer = load_identity()
    path = canonical(runner.__file__)
    raw, _ = whole(path, kwargs["bind"], RUN270_SHA)
    need(len(raw) == 11761, "whole unchanged original270 archive runner")
    observer.pin_functions(runner.__dict__, raw, str(path))
    klass = runner.NativeTransport
    transport = sys.modules.get(klass.__module__)
    need(isinstance(transport, types.ModuleType) and transport.NativeTransport is klass
         and klass.__init__.__globals__ is transport.__dict__
         and klass.execute.__globals__ is transport.__dict__
         and canonical(transport.__file__) == path.parent / "transport.py",
         "the exact original loaded NativeTransport alias and its module")
    return PacketBinding(transport, kind="base270", **kwargs)


def inverse_stage(raw, stage):
    need(stage["whole_file_inverse_exact"] is True and sha(raw) == stage["derived_sha256"],
         "entire actual predecessor source at its recorded stage")
    for row in reversed(stage["replacements"]):
        before, after = row["before"].encode(), row["after"].encode()
        need(type(row["count"]) is int and row["count"] == 1 and raw.count(after) == 1,
             "one complete exact inverse source replacement")
        raw = raw.replace(after, before, 1)
    need(sha(raw) == stage["original_sha256"], "complete preceding original source identity")
    return raw


def loader(path, digest):
    return (
        "import hashlib as _original35_packet_hashlib\n"
        "import types as _original35_packet_types\n"
        "_original35_packet_path = Path(" + repr(str(path)) + ")\n"
        "_original35_packet_raw = _original35_packet_path.read_bytes()\n"
        "if _original35_packet_hashlib.sha256(_original35_packet_raw).hexdigest() != " + repr(digest) + ":\n"
        "    raise ValueError('complete original35 packet source observer changed')\n"
        "_original35_packet_glue = _original35_packet_types.ModuleType('original35_packet_glue')\n"
        "_original35_packet_glue.__file__ = str(_original35_packet_path)\n"
        "exec(compile(_original35_packet_raw, str(_original35_packet_path), 'exec', "
        "dont_inherit=True, optimize=0), _original35_packet_glue.__dict__)\n"
        "if _original35_packet_path.read_bytes() != _original35_packet_raw:\n"
        "    raise ValueError('packet observer source changed during full load')\n"
    )


def cat_rows(capture_root):
    before = "        if not args.prepare_only:\n            for ordinal, (item, blobs, body, inverse, commands, ledger) in enumerate(prepared):\n"
    after = (
        "        if not args.prepare_only:\n"
        "            _original35_packet_binding = _original35_packet_glue.bind_cat4(\n"
        "                transport, capture_root=Path(" + repr(str(capture_root)) + "), output=out, repository=repo,\n"
        "                binary=build / 'heptatorch', expected_image=built['native_sha256'], bind=inputs.bind)\n"
        "            for ordinal, (item, blobs, body, inverse, commands, ledger) in enumerate(prepared):\n"
    )
    printed = "    print(json.dumps({key: report.get(key) for key in ('status', 'source_sha256', 'native_sha256',\n"
    finalized = (
        "    if _original35_packet_binding is not None:\n"
        "        if report['status'] == 'PASS_CAT4_ONLY':\n"
        "            _original35_packet_binding.finish()\n"
        "        else:\n"
        "            _original35_packet_binding.abort(error or report.get('error') or report['status'])\n"
        "    elif report['status'] == 'PASS_CAT4_ONLY':\n"
        "        raise ValueError('successful original cat4 population lacks independent birth identities')\n"
    ) + printed
    init = "    cases, error = [], None\n"
    return [
        ("initialize external observation without changing original state", init, init + "    _original35_packet_binding = None\n"),
        ("observe the original packet module before its first unchanged execute", before, after),
        ("join only after original finally, input recheck and complete original report", printed, finalized),
    ]


def base_rows(capture_root):
    before = "        result = runner.main()\n"
    after = (
        "        if not args.prepare_only:\n"
        "            _original35_packet_binding = _original35_packet_glue.bind_base270(\n"
        "                runner, capture_root=Path(" + repr(str(capture_root)) + "), output=output, repository=ROOT,\n"
        "                binary=directory / 'heptatorch', expected_image=build['native_sha256'], bind=inputs.bind)\n"
    ) + before
    returned = "    return result\n"
    finalized = (
        "    if _original35_packet_binding is not None:\n"
        "        if result == 0 and not args.prepare_only:\n"
        "            _original35_packet_binding.finish()\n"
        "        else:\n"
        "            _original35_packet_binding.abort(error or 'original270 execution failed')\n"
        "    elif result == 0 and not args.prepare_only:\n"
        "        raise ValueError('successful original270 population lacks independent birth identities')\n"
    ) + returned
    init = "    result, proof, error = 1, None, None\n"
    return [
        ("initialize external observation without changing original state", init, init + "    _original35_packet_binding = None\n"),
        ("observe the exact original NativeTransport alias before original main", before, after),
        ("join after the original wrapper finally and all complete original reports", returned, finalized),
    ]


def derive(raw, relative, rewrite, *, profile, identity_path, capture_root, original_raw, prior_stages):
    """Append one stage to an existing fully declared original-source history."""
    need(type(raw) is bytes and type(original_raw) is bytes and relative in ORIGINALS,
         "one complete original packet launcher subject")
    need((len(original_raw), sha(original_raw)) == ORIGINALS[relative],
         "entire fixed canonical original launcher")
    need(type(prior_stages) is list, "all preceding complete observer source stages")
    restored = raw
    for stage in reversed(prior_stages):
        restored = inverse_stage(restored, stage)
    need(restored == original_raw, "every earlier stage reverses to the whole fixed original launcher")
    need(rewrite.definitions(raw)["main"] == rewrite.definitions(original_raw)["main"],
         "the entire original numerical launcher main is unchanged before capture")
    need(PREFIX.encode() not in raw, "new observation names cannot shadow the original source")
    need(type(profile.get("functions")) is int and profile["functions"] == 2831
         and type(profile.get("units")) is int and profile["units"] == 54
         and profile.get("source_sha256") == SOURCE and profile.get("native_sha256") == IMAGE,
         "the fixed actual source, native image and whole partition profile")
    own = Path(__file__).resolve()
    identity_path = Path(identity_path).absolute()
    need(identity_path == own.with_name("full35_packet_process_identity.py"),
         "the actual candidate contains both the frozen adapter and its identity reader")
    inputs = {}
    for path, pin in ((own, None), (identity_path, IDENTITY_SHA),
                      (identity_path.with_name("resource_process_identity.py"), BASIS_SHA),
                      (Path(rewrite.__file__), REWRITE_SHA)):
        _, record = whole(path, expected=pin)
        inputs[str(path)] = record
    capture_root = Path(capture_root).absolute()
    candidate = own.parents[3]
    need(capture_root.resolve(strict=False) == capture_root and not capture_root.is_symlink()
         and not capture_root.is_relative_to(candidate) and not candidate.is_relative_to(capture_root),
         "a canonical external capture root cannot change candidate source inputs")
    top = ast.parse(raw).body
    path_imports = [n for n in top if isinstance(n, ast.ImportFrom) and n.module == "pathlib"
                    and any(a.name == "Path" and a.asname is None for a in n.names)]
    traceback_imports = [n for n in top if isinstance(n, ast.Import)
                        and any(a.name == "traceback" and a.asname is None for a in n.names)]
    need(len(path_imports) == len(traceback_imports) == 1
         and path_imports[0].end_lineno < traceback_imports[0].lineno,
         "the actual Path import precedes the explicit observation loader")
    loader_text = loader(own, inputs[str(own)]["sha256"])
    rows = [("whole pinned packet observation loader", "import traceback\n", "import traceback\n" + loader_text)]
    rows += cat_rows(capture_root) if relative == CAT else base_rows(capture_root)
    changes = [dict(label=a, before=b, after=c, count=1) for a, b, c in rows]
    derived, proof = rewrite.derive(raw, changes, ["main"])
    need(inverse_stage(derived, proof) == raw, "the entire actual predecessor source is recovered exactly")
    old, new = rewrite.definitions(raw), rewrite.definitions(derived)
    need(old.keys() == new.keys() and all(old[k] == new[k] for k in old if k != "main"),
         "every original non-main definition, nested save, owner and admission body is unchanged")
    proof["packet_process_identity"] = dict(
        schema="heptatorch.original35.packet-source-observation.v1", target=relative,
        original_whole_source_sha256=sha(original_raw), actual_predecessor_sha256=sha(raw),
        complete_prior_source_stages=prior_stages,
        original_main_sha256=sha(rewrite.definitions(original_raw)["main"]),
        identity_source_inputs=inputs, fixed_actual_profile=dict(profile),
        capture_root=str(capture_root), capture_subdirectory="cat4" if relative == CAT else "base270",
        capture_key="SHA256 of the original absolute suite output path",
        original_cases=4 if relative == CAT else 270, original_frames=4 if relative == CAT else 284,
        original_execute_and_Popen_arguments_unchanged=True,
        original_native_transport_class_and_aliases_unchanged=True,
        original_numerical_and_Owner_assertions_unchanged=True, original_cleanup_and_finally_retained=True,
        whole_original_runner_required=RUN270_SHA if relative == BASE else ORIGINALS[CAT][1],
        original_numeric_replay_required=True, source_only=True, native_execution_performed=False,
        Torch_executed=False, numerical_qualification_transferred=False, original35_qualified=False)
    for path, row in inputs.items():
        need(same(whole(path, expected=row["sha256"])[1], row), "complete production inputs unchanged after derivation")
    return derived, proof
