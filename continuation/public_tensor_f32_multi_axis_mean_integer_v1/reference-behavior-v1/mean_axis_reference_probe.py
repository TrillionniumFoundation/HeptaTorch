#!/usr/bin/env python3
"""Observe a fixed finite mean-dimension population through the original Torch boundary."""
import argparse
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import struct
import sys
import traceback
import types
import warnings

PREFIX = "continuation/public_tensor_f32_multi_axis_mean_integer_v1/reference-behavior-v1/"
ORIGINAL_FIXTURE = json.loads(r'''{"path":"continuation/public_tensor_f32_multi_axis_mean_v1/native-qualification-v1/fixture-input.json","blob_sha":"2dd30782732e9b68a1b28b93567a4bce48c7f18e","bytes":28819,"sha256":"b495c913a66220d809df286501689e4f96520d4892f33221f446730741ec7be0"}''')
ORIGINAL_DRIVER = json.loads(r'''{"path":"continuation/public_tensor_f32_multi_axis_mean_v1/native-qualification-v1/run_multi_axis_mean.py","blob_sha":"a6740327b6ad4ef39245b38056d887960f6f9b6c","bytes":79256,"sha256":"679cd969e08e67e7eed80cc5889a5e41f9d37ee55c8bd6ae8d3d659a3a217db1"}''')
REPORT_LIMIT = 16 * (1 << 20)
CASE_COUNT = 25
CHILD_SECONDS = 600


def need(value, message):
    if not value:
        raise ValueError("fixed mean-axis reference probe: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def whole(path, pin=None, maximum=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical complete regular file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "one complete regular file")
        if maximum is not None:
            need(before.st_size <= maximum, "fixed complete report byte bound")
        raw = stream.read() if maximum is None else stream.read(maximum + 1)
        after = os.fstat(stream.fileno())
        need(len(raw) == before.st_size and stream.read(1) == b"", "complete EOF")
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    final = path.stat()
    need(all(getattr(before, key) == getattr(after, key) == getattr(final, key) for key in fields),
         "whole physical input unchanged")
    if pin is not None:
        need(identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
             "all three complete fixed source identities")
    return raw


def module(root, pin, name):
    path = root / pin["path"]
    raw = whole(path, pin)
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(whole(path, pin) == raw, "module source unchanged")
    return result


def complete_error(error):
    return dict(type=type(error).__name__, type_module=type(error).__module__,
                message=str(error), notes=list(getattr(error, "__notes__", [])),
                traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)))


def load(args):
    root = args.repository.absolute()
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True)
         and root == Path(__file__).resolve(strict=True).parents[3], "exact isolated producer root")
    path = args.input.absolute()
    need(path == root / PREFIX / "reference-input.json", "fixed probe input path")
    raw = whole(path, maximum=1 << 20)
    need(hashlib.sha256(raw).hexdigest() == args.input_sha256, "caller-bound complete probe input")
    pin = dict(path=path.relative_to(root).as_posix(), **identity(raw))
    P = json.loads(raw)
    need(P["schema"] == "heptatorch.mean151.fixed-Torch-axis-reference-input.v1"
         and P["original_fixture"] == ORIGINAL_FIXTURE
         and P["original_driver"] == ORIGINAL_DRIVER,
         "exact historical source parents")
    need(P["bounds"] == dict(child_seconds=CHILD_SECONDS, reference_children=1,
                             cases=CASE_COUNT, max_input_elements=6,
                             max_result_json_bytes=REPORT_LIMIT),
         "fixed single-process finite population and original deadline")
    script = Path(__file__).resolve(strict=True)
    need(root / P["program"]["path"] == script, "fixed new probe program")
    whole(script, P["program"])
    F = json.loads(whole(root / ORIGINAL_FIXTURE["path"], ORIGINAL_FIXTURE))
    expected_files = F["files"] + [ORIGINAL_FIXTURE, P["program"]]
    need(P["files"] == expected_files and len({p["path"] for p in expected_files}) == len(expected_files),
         "complete original54 files plus original fixture and new program")
    for source_pin in expected_files:
        whole(root / source_pin["path"], source_pin)
    need(len(P["cases"]) == CASE_COUNT and len({row["name"] for row in P["cases"]}) == CASE_COUNT,
         "all distinct fixed reference cases")
    for case in P["cases"]:
        need(set(case) == {"name", "family", "shape", "dim", "keepdim", "requires_grad"},
             "closed finite observation case")
        need(case["shape"] in ([2, 3], [2]) and type(case["keepdim"]) is bool
             and type(case["requires_grad"]) is bool and math.prod(case["shape"]) <= 6,
             "small explicit F32 shape and real autograd choice")
    original = module(root, ORIGINAL_DRIVER, "mean151_probe_original_driver")
    return root, P, pin, F, original


def fresh(path):
    path = Path(path).absolute()
    need(not path.exists() and path.parent.resolve(strict=True) == path.parent,
         "fresh canonical output below an existing parent")
    path.mkdir()
    return path


def save(base, path, value):
    expected = base.encode(value)
    need(len(expected) <= REPORT_LIMIT, "complete output within fixed JSON bound")
    fact = base.write_bytes(path, expected)
    raw, actual = base.whole(path)
    need(actual == fact and raw == expected and base.encode(base.decode(raw)) == expected
         and base.encode(value) == expected, "complete frozen JSON and unchanged physical identity")
    return fact


def axis_object(spec, events):
    need(type(spec) is dict and "kind" in spec, "explicit axis object declaration")
    kind = spec["kind"]
    if kind == "literal":
        need(set(spec) == {"kind", "value"} and type(spec["value"]) in (int, bool),
             "exact integer or bool literal")
        return spec["value"]
    need(kind in ("int-subclass", "index", "bad-index-float", "raising-index",
                  "changing-index", "int-only"), "closed observed protocol population")
    label = spec["label"]
    counter = [0]

    def record(method):
        counter[0] += 1
        events.append(dict(label=label, method=method, invocation=counter[0]))

    if kind == "int-subclass":
        class IntSubclass(int):
            def __index__(self):
                record("__index__")
                return spec["value"]
        return IntSubclass(spec["value"])
    if kind == "int-only":
        class IntOnly:
            def __int__(self):
                record("__int__")
                return spec["value"]
        return IntOnly()
    class IndexValue:
        def __index__(self):
            record("__index__")
            if kind == "bad-index-float":
                return 1.0
            if kind == "raising-index":
                raise RuntimeError("fixed reference probe __index__ refusal")
            if kind == "changing-index":
                values = spec["values"]
                return values[min(counter[0] - 1, len(values) - 1)]
            return spec["value"]
    return IndexValue()


def dimensions(spec, events):
    need(spec["kind"] in ("scalar", "tuple", "list"), "closed public argument container")
    if spec["kind"] == "scalar":
        need(set(spec) == {"kind", "axis"}, "one explicit scalar argument")
        return axis_object(spec["axis"], events)
    need(set(spec) == {"kind", "axes"} and len(spec["axes"]) == 2,
         "two finite explicitly ordered axes")
    values = [axis_object(axis, events) for axis in spec["axes"]]
    return tuple(values) if spec["kind"] == "tuple" else values


def snapshot(torch, value):
    values = value.detach().cpu().reshape(-1).tolist()
    need(value.device.type == "cpu" and value.dtype == torch.float32,
         "actual CPU F32 observation")
    return dict(shape=list(value.shape), strides=list(value.stride()),
                dtype=str(value.dtype), device=str(value.device), numel=value.numel(),
                requires_grad=bool(value.requires_grad), is_leaf=bool(value.is_leaf),
                grad_fn=None if value.grad_fn is None else type(value.grad_fn).__name__,
                version=int(value._version),
                complete_f32_little_endian=[struct.pack("<f", float(item)).hex() for item in values])


def observe(torch, original_inputs, case):
    events = []
    row = dict(name=case["name"], family=case["family"], complete_case=case,
               forward=dict(status="NOT_ENTERED"), backward=dict(status="NOT_REQUESTED"),
               protocol_events=events, warnings=[], source_predictions_used_as_results=False)
    values = original_inputs(math.prod(case["shape"]))
    x = torch.tensor(values, dtype=torch.float32).reshape(case["shape"]).detach()
    x.requires_grad_(case["requires_grad"])
    row["input_before"] = snapshot(torch, x)
    argument = dimensions(case["dim"], events)
    result = None
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        try:
            result = x.mean(dim=argument, keepdim=case["keepdim"])
            row["forward"] = dict(status="RETURNED", actual_output=snapshot(torch, result))
        except BaseException as error:
            row["forward"] = dict(status="RAISED", complete_error=complete_error(error))
        row["protocol_events_after_forward"] = [dict(item) for item in events]
        if result is not None and case["requires_grad"]:
            try:
                seed = torch.ones_like(result)
                row["backward"] = dict(status="ENTERED", actual_seed=snapshot(torch, seed))
                result.backward(seed)
                row["backward"].update(status="RETURNED",
                    actual_input_gradient=None if x.grad is None else snapshot(torch, x.grad))
            except BaseException as error:
                row["backward"].update(status="RAISED", complete_error=complete_error(error))
        row["warnings"] = [dict(category=warning.category.__name__, message=str(warning.message),
                                 filename=warning.filename, lineno=warning.lineno)
                           for warning in captured]
    row["input_after"] = snapshot(torch, x)
    row["input_value_metadata_and_version_unchanged"] = row["input_after"] == row["input_before"]
    row["input_gradient_present"] = x.grad is not None
    row["protocol_events_after_backward"] = [dict(item) for item in events]
    row["reference_outcome_not_predeclared"] = True
    return row


def reference(args):
    need(sys.flags.isolated and not sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original private child -I -B flags")
    root, P, pin, F, original = load(args)
    output = fresh(args.output)
    base, adapter, env, helper = original.boundary_environment(root, P, pin, "axis_probe_child", True)
    report = dict(schema="heptatorch.mean151.fixed-Torch-axis-reference-observations.v1",
                  status="ENTERED", input=pin, actual_CPython=True, actual_Torch=False,
                  actual_native=False, old_failed_run_reclassified=False,
                  original_numeric_suite_modified=False, native_qualification_granted=False,
                  fixed_reference=F["fixed_reference"], cases=[], complete_retention_errors=[],
                  boundary_begin_returned=False, boundary_finish_returned=False)
    state = primary = None
    try:
        state = helper.begin(env, output, Path(__file__).resolve(strict=True))
        report["boundary_begin_returned"] = True
        report["actual_Torch"] = True
        report["complete_original_binding"] = state["binding"]
        report["complete_original_provenance"] = state["provenance"]
        torch = state["torch"]
        need(torch.__version__ == F["fixed_reference"]["version"]
             and torch.version.git_version == F["fixed_reference"]["wheel_source_commit"],
             "actual exact fixed wheel version and build commit")
        retained = module(root, F["sum_parent"]["suite"], "mean151_probe_original_input_rule")
        for index, case in enumerate(P["cases"]):
            row = observe(torch, retained.input_values, case)
            fact = save(base, output / "cases" / ("%02d.json" % index), row)
            report["cases"].append(dict(complete_case_file=fact, value=row))
        need(len(report["cases"]) == CASE_COUNT, "entire finite reference population observed")
        report["status"] = "COMPLETE_ACTUAL_FIXED_TORCH_AXIS_REFERENCE_OBSERVATIONS_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_FIXED_TORCH_AXIS_REFERENCE_PROBE"
        report["complete_primary"] = complete_error(error)
    finally:
        if state is not None:
            try:
                helper.finish(state)
                report["boundary_finish_returned"] = True
            except BaseException as error:
                report["complete_retention_errors"].append(dict(role="original_private_finish",
                                                                 complete_error=complete_error(error)))
                if primary is None:
                    primary = error
        try:
            report["complete_source_input_readback"] = env["inputs"].recheck()
        except BaseException as error:
            report["complete_retention_errors"].append(dict(role="source_input_readback",
                                                             complete_error=complete_error(error)))
            if primary is None:
                primary = error
        report["primary_present"] = primary is not None
        if primary is not None:
            report["status"] = "FAIL_FIXED_TORCH_AXIS_REFERENCE_PROBE"
        save(base, output / "reference-observations.json", report)
    if primary is not None:
        raise primary


def collect(args):
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated source-only parent -I -S -B flags")
    root, P, pin, F, original = load(args)
    output = fresh(args.output)
    base, adapter, env, helper = original.boundary_environment(root, P, pin, "axis_probe_parent", False)
    report = dict(schema="heptatorch.mean151.fixed-Torch-axis-reference-collection.v1",
                  status="ENTERED", input=pin, actual_CPython=True, actual_Torch_in_parent=False,
                  actual_native=False, original_run_reexecuted=False, old_failed_run_reclassified=False,
                  numerical_comparison_or_qualification_performed=False, complete_retention_errors=[])
    primary = None
    try:
        compiled = []
        for source_pin in P["files"]:
            if source_pin["path"].endswith(".py"):
                compile(whole(root / source_pin["path"], source_pin), source_pin["path"],
                        "exec", dont_inherit=True, optimize=0)
                compiled.append(source_pin)
        report["complete_compiled_programs"] = compiled
        supervisor = module(root, F["original_roles"]["process"], "mean151_probe_original_supervisor")
        executable = args.python.absolute()
        need(executable.resolve(strict=True) == executable and executable.is_file()
             and not executable.is_symlink(), "actual complete private copied interpreter")
        directory = output / "process"
        directory.mkdir()
        child_output = output / "actual-reference"
        command = [str(executable), "-I", "-B", str(Path(__file__).resolve(strict=True)), "reference",
                   "--repository", str(root), "--input", str(args.input.absolute()),
                   "--input-sha256", args.input_sha256, "--output", str(child_output)]
        report["complete_child_argv"] = command
        adapter.process_intent(env, directory, command, CHILD_SECONDS)
        receipt = supervisor.execute(command, directory, CHILD_SECONDS, cwd=root, mirror_stderr=False)
        report["complete_original_supervisor_receipt"] = receipt
        readback = helper.read(env, child_output, directory, receipt, command, CHILD_SECONDS)
        report["complete_original_private_readback_file"] = save(
            base, output / "complete-original-private-readback.json", readback)
        child_raw, child_fact = base.whole(child_output / "reference-observations.json")
        need(len(child_raw) <= REPORT_LIMIT, "complete child report bound")
        child = base.decode(child_raw)
        report["complete_reference_observations_file"] = child_fact
        report["reference_status"] = child["status"]
        need(child["status"] == "COMPLETE_ACTUAL_FIXED_TORCH_AXIS_REFERENCE_OBSERVATIONS_ONLY"
             and child["actual_Torch"] is True and child["actual_native"] is False
             and child["boundary_begin_returned"] is True and child["boundary_finish_returned"] is True
             and child["primary_present"] is False and child["complete_retention_errors"] == [],
             "complete genuine fixed-reference observation process without hidden failure")
        need(len(child["cases"]) == CASE_COUNT
             and [row["value"]["complete_case"] for row in child["cases"]] == P["cases"],
             "all exact ordered actual cases retained")
        report["complete_case_readbacks"] = []
        for row in child["cases"]:
            fact = row["complete_case_file"]
            saved, actual = base.whole(Path(fact["path"]), fact["identity"])
            need(actual == fact and saved == base.encode(row["value"]),
                 "whole independent physical case and original serialized observation")
            report["complete_case_readbacks"].append(actual)
        need(readback["status"] == "PASS" and readback["original_eleven_checks_unchanged"] is True,
             "entire original installed wheel and eleven custody predicates")
        report.update(status="COMPLETE_ACTUAL_FIXED_TORCH_AXIS_REFERENCE_COLLECTION_ONLY",
                      actual_reference_children=1, observed_cases=CASE_COUNT,
                      actual_Torch_in_child=True, full_original_reference_custody_readback=True)
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_FIXED_TORCH_AXIS_REFERENCE_COLLECTION"
        report["complete_primary"] = complete_error(error)
    finally:
        stderr_path = output / "process" / "runner.stderr"
        if stderr_path.is_file():
            try:
                stderr_raw = whole(stderr_path, maximum=REPORT_LIMIT)
                unused, stderr_fact = base.whole(stderr_path)
                report["complete_child_stderr"] = dict(
                    fact=stderr_fact, identity=identity(stderr_raw),
                    complete_base64=base64.b64encode(stderr_raw).decode("ascii"))
            except BaseException as error:
                report["complete_retention_errors"].append(dict(role="child_stderr",
                                                                 complete_error=complete_error(error)))
                if primary is None:
                    primary = error
        try:
            report["complete_source_input_readback"] = env["inputs"].recheck()
        except BaseException as error:
            report["complete_retention_errors"].append(dict(role="source_input_readback",
                                                             complete_error=complete_error(error)))
            if primary is None:
                primary = error
        report["primary_present"] = primary is not None
        if primary is not None:
            report["status"] = "FAIL_FIXED_TORCH_AXIS_REFERENCE_COLLECTION"
        save(base, output / "collection-report.json", report)
        for role, path in (("mean151-axis-reference-collection", output / "collection-report.json"),
                           ("mean151-axis-reference-observations", output / "actual-reference" / "reference-observations.json")):
            if path.is_file():
                original.emit_complete_json(role, whole(path, maximum=REPORT_LIMIT))
    if primary is not None:
        raise primary


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("collect", "reference"))
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--python", type=Path)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and __debug__, "actual Linux unoptimized CPython3.12")
    need((args.mode == "collect") == (args.python is not None), "one explicit private interpreter only in parent")
    {"collect": collect, "reference": reference}[args.mode](args)


if __name__ == "__main__":
    main()
