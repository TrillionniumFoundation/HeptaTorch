#!/usr/bin/env python3
"""Run or independently read the complete6773 object route after the unchanged37-function native gate."""
import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import traceback
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
BASE = ROOT / "tools/current_runtime/public_dtype_sysv_v1/build.py"
BASE_SHA = "c439f8354c0c2f94f2b3d32d0f7d8590ca5047c5ee5806db47861840c8adf19f"
PARENT_READER = ROOT / "tests/layout_memory_format_qualification_v1/readback.py"
PARENT_SHA = "4f8025c35f3e57f182af0cc636816d384ca03cc3123166fde7d4116a133774ce"
FRESH_PARENT = HERE / "parent_readback.py"
FRESH_PARENT_SHA = "338b790034c41823c1e5fae4f8318f6ff2ce595cafda8e60ece6a069f289cb4a"
PARENT_ARGUMENTS = ("upstream", "first", "second", "shared", "reference",
                    "native_reference", "property_reference", "object_reference", "layout_reference")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def same(left, right):
    # JSON object keys are text on disk. Preserve the full original values and
    # array order while admitting the one lossless integer-key representation.
    # Reject aliases such as {1: x, "1": y}; ordinary text "01" stays distinct.
    def normalize(value):
        if type(value) is dict:
            result = {}
            for key, child in value.items():
                need(type(key) in (str, int), "exact string or integer JSON object key")
                name = str(key) if type(key) is int else key
                need(name not in result, "one-to-one JSON object key representation")
                result[name] = normalize(child)
            return result
        if type(value) in (list, tuple):
            return [normalize(child) for child in value]
        return value
    return json.dumps(normalize(left), sort_keys=True, separators=(",", ":"), allow_nan=False) == \
           json.dumps(normalize(right), sort_keys=True, separators=(",", ":"), allow_nan=False)


def bootstrap():
    raw = BASE.read_bytes()
    need(identity(raw)["sha256"] == BASE_SHA, "complete unchanged original input/process/receipt API")
    spec = importlib.util.spec_from_file_location("public_layout_original_builder", BASE)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(BASE), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(BASE.read_bytes() == raw, "complete original infrastructure unchanged while loaded")
    return value


def load(path, inputs, name, pin=None):
    raw = inputs.read(path, pin)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(inputs.read(path, pin) == raw, "complete actual module unchanged while loading")
    return value


def parent(args, output, inputs, phase):
    reader = load(FRESH_PARENT, inputs, "layout_object_fresh_complete_original_native_reader",
                  dict(sha256=FRESH_PARENT_SHA))
    values = {name: Path(getattr(args, name)).resolve(strict=True) for name in PARENT_ARGUMENTS}
    values.update(application=Path(args.native_production).resolve(strict=True), output=Path(output).absolute())
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        result, fresh_receipts = reader.qualify(SimpleNamespace(**values), phase, inputs)
    need(result["schema"] == "heptatorch.layout-memory-format.qualification.v1"
         and result["status"] == "PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_TWO_COLD_NATIVE_WITH_ORIGINAL_DTYPE_OBJECT_LIFETIMES_READBACK"
         and result["actual_foreign_scalar_calls"] == 857056
         and result["actual_property_calls"] == 96400
         and result["actual_independent_layout_memory_format_Python_observations"] == 7043
         and result["layout_memory_format_CPython_frontend_qualified"] is False
         and result["native_executed"] is False and result["Torch_reexecuted"] is False,
         "the whole original eleven-export/two-cold/old dtype lifecycle gate runs without relaxation")
    lines = [json.loads(line) for line in stdout.getvalue().splitlines() if line]
    need(lines and lines[-1]["status"] == result["status"],
         "complete original reader emitted its real final result")
    for path, expected in result["inputs"].items():
        inputs.read(path, expected)
    need(same(inputs.json(output), result), "whole original native final readback retained at its fresh output")
    return result, dict(source=dict(path=str(PARENT_READER), **identity(inputs.read(PARENT_READER))),
        complete_stdout=stdout.getvalue(), output=dict(path=str(output), **identity(inputs.read(output))),
        retained_native_executed=False,
        adapter=dict(path=str(FRESH_PARENT), **identity(inputs.read(FRESH_PARENT))),
        complete_fresh_parent_receipts=fresh_receipts)


def parent_equal(left, left_receipt, right, right_receipt, inputs):
    adapter = load(FRESH_PARENT, inputs, "layout_object_compare_complete_parent_receipts",
                   dict(sha256=FRESH_PARENT_SHA))
    for result, receipt in ((left, left_receipt), (right, right_receipt)):
        need(set(receipt) == {"source", "complete_stdout", "output", "retained_native_executed",
                             "adapter", "complete_fresh_parent_receipts"}
             and receipt["source"] == dict(path=str(PARENT_READER),
                 **identity(inputs.read(PARENT_READER, dict(sha256=PARENT_SHA))))
             and receipt["adapter"] == dict(path=str(FRESH_PARENT),
                 **identity(inputs.read(FRESH_PARENT, dict(sha256=FRESH_PARENT_SHA))))
             and receipt["retained_native_executed"] is False,
             "the entire saved parent receipt binds both complete current physical sources")
        output = Path(receipt["output"]["path"]).resolve(strict=True)
        raw = inputs.read(output)
        need(receipt["output"] == dict(path=str(output), **identity(raw))
             and same(json.loads(raw), result)
             and receipt["complete_fresh_parent_receipts"]["output"] == str(output),
             "every independent original parent verdict is still present with its full exact bytes")
        lines = [json.loads(line) for line in receipt["complete_stdout"].splitlines() if line]
        need(lines and lines[-1]["status"] == result["status"],
             "each complete source-bound original gate retained its real final stdout record")
    return adapter.equal(left, left_receipt["complete_fresh_parent_receipts"],
                         right, right_receipt["complete_fresh_parent_receipts"], inputs)


def modules(inputs):
    names = ("capture", "cases", "observer", "ownership", "rows", "compare", "traces",
             "readback", "host_adapter")
    result = {name: load(HERE / (name+".py"), inputs, "public_layout_object_"+name) for name in names}
    result["serialization"] = load(ROOT / "tools/public_layout_memory_format_v1/serialization.py",
        inputs, "public_layout_object_serialization")
    for name, path in (
        ("common", "tests/layout_memory_format_reference_v1/common.py"),
        ("reference", "tests/layout_memory_format_reference_v1/readback.py"),
        ("actual", "tests/layout_memory_format_qualification_v1/actual.py"),
        ("loader", "tests/layout_memory_format_qualification_v1/loader.py"),
        ("original_traces", "tests/public_dtype_object_v1/traces.py"),
        ("shared", "tests/public_dtype_shared_linker_v1/readback.py")):
        result[name] = load(ROOT / path, inputs, "public_layout_original_"+name)
    return result


def references(args, inputs, active):
    reference, actual = active["reference"].read(args.layout_reference, inputs)
    packed, population = active["actual"].metadata(actual)
    native = Path(args.native_production).resolve(strict=True)
    need(inputs.read(native / "actual-layout-memory-format-reference-packed.raw") == packed
         and same(inputs.json(native / "actual-layout-memory-format-reference.json"), actual),
         "complete fresh independent reference exactly matches the whole admitted37-function native input")
    old_words = active["original_traces"].expectations(
        inputs.read(native / "actual-property-reference-packed.raw"),
        inputs.read(native / "actual-object-reference-packed.raw"))
    prefix = Path(reference["complete_cpp_custody"]["complete_private_before"]["prefix"])
    serialization_source = prefix / "lib/python3.12/site-packages/torch/serialization.py"
    inputs.read(serialization_source)
    return reference, actual, packed, population, old_words, serialization_source


def inspect_colds(args, inputs, original):
    report_path = Path(args.native_production).resolve(strict=True) / "report.json"
    report = inputs.json(report_path)
    need(report["schema"] == "heptatorch.layout-memory-format.native-build.v1"
         and report["status"] == "PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_TWO_COLD_NATIVE_WITH_ORIGINAL_DTYPE_OBJECT_LIFETIMES"
         and len(report["cold"]) == len(original["actual_cold_libraries"]) == 2,
         "both original complete cold producers are required, with no historical success substitution")
    for index, cold in enumerate(report["cold"]):
        directory = Path(cold["directory"]).resolve(strict=True)
        library = directory / "libheptatorch_layout_memory_format.so"
        need(original["actual_cold_libraries"][index] == dict(path=str(library), **identity(inputs.read(library)))
             and cold["arguments"]["qualification"]["actual_public_cases"] == 30186
             and cold["objects"]["qualification"]["actual_property_observations"] == 329
             and cold["objects"]["qualification"]["actual_owner_modes"] == 4,
             "same exact two native images retain every complete original dtype argument/object/lifetime gate")
    return report


def capture_argv(active, library, call, dtype, adapter, serialization_source, output):
    return [str(Path(sys.executable).resolve()), "-I", "-S", "-B",
        str(Path(active["capture"].__file__).resolve()), "--library", str(library),
        "--sha256", identity(library.read_bytes())["sha256"],
        "--call-adapter", call["path"], "--call-adapter-sha256", call["sha256"],
        "--dtype-adapter", dtype["path"], "--dtype-adapter-sha256", dtype["sha256"],
        "--object-adapter", adapter["path"], "--object-adapter-sha256", adapter["sha256"],
        "--serialization-source", str(serialization_source), "--output", str(output)]


def produce(args):
    need(args.application is None, "producer output is new and is not an old object application")
    output = Path(args.output).absolute()
    need(output == output.resolve() and not output.exists(), "fresh whole object qualification output")
    output.mkdir(parents=True)
    builder = bootstrap()
    inputs = builder.Inputs()
    checker = load(HERE / "check.py", inputs, "public_layout_complete_source_check")
    checked = checker.check(args.upstream)
    for path, value in checked["inputs"].items():
        inputs.read(path, value)
    inputs.read(Path(__file__))
    report = dict(schema="heptatorch.public-layout-memory-format.build.v1",
        status="FAIL_INCOMPLETE_PUBLIC_LAYOUT_MEMORY_FORMAT_OBJECT_GATE",
        cold=[], original_native_production=str(Path(args.native_production).resolve(strict=True)),
        original_arguments={name: str(Path(getattr(args, name)).resolve(strict=True)) for name in PARENT_ARGUMENTS},
        source_preflight=checked, old_native_sources_modified=False,
        original_complete_dtype_gates_replaced=False, references_reexecuted_here=False)
    def save():
        report["inputs"] = dict(inputs.rows)
        builder.dump(output / "report.json", report)
    try:
        original_before, original_receipt = parent(args, output / "native-parent-before.json", inputs, "before")
        report["complete_parent_before"] = original_before
        report["complete_parent_before_receipt"] = original_receipt
        production = inspect_colds(args, inputs, original_before)
        active = modules(inputs)
        before, actual, packed, population, old_words, serialization_source = references(args, inputs, active)
        builder.dump(output / "reference-before.json", before)
        report["complete_reference_before"] = before
        report["metadata_population"] = population
        sys.path.insert(0, str(Path(args.upstream).resolve(strict=True)))
        from tools import hia_selfhost_process_owner as owner
        environment = {"PATH":"/usr/bin:/bin", "LANG":"C.UTF-8", "LC_ALL":"C.UTF-8", "TZ":"UTC"}
        for index, cold in enumerate(production["cold"]):
            directory = output / ("first" if index == 0 else "second")
            directory.mkdir()
            library = Path(cold["directory"]) / "libheptatorch_layout_memory_format.so"
            item = dict(directory=str(directory), library=dict(path=str(library), **identity(inputs.read(library))))
            report["cold"].append(item)
            save()
            def completed(receipt, path, expected=0):
                try:
                    return builder.completed_owner(receipt, path, inputs, expected)
                except BaseException:
                    print(json.dumps(dict(stage=str(path), complete_receipt=receipt,
                        complete_stderr=(Path(path) / "stderr.raw").read_bytes().decode("utf-8", "backslashreplace")),
                        sort_keys=True, allow_nan=False), flush=True)
                    raise
            item["object_adapter"] = active["host_adapter"].build(directory, inputs, builder, owner,
                                                                 environment, completed)
            call, dtype = cold["call_adapter"]["binary"], cold["object_adapter"]["binary"]
            adapter = item["object_adapter"]["binary"]
            running, observed = directory / "objects-process", directory / "objects"
            running.mkdir()
            argv = capture_argv(active, library, call, dtype, adapter, serialization_source, observed)
            receipt = owner.run_owned(argv, cwd=str(directory), env=environment,
                stdout_path=running / "stdout.raw", stderr_path=running / "stderr.raw",
                receipt_path=running / "owner.json", qualification_seconds=180)
            stdout = completed(receipt, running)
            inspection = cold["library"]["inspection"]
            conclusion = active["readback"].read(observed, library, inspection, before, actual, packed, old_words,
                active, inputs, call, dtype, adapter, serialization_source)
            builder.dump(directory / "object-readback.json", conclusion)
            item.update(actual=receipt, actual_argv=argv, actual_stdout=identity(stdout),
                        qualification=conclusion)
            save()
            need(conclusion["complete_actual_report"]["process"]["pid"] == receipt["qualification_pid"],
                 "the entire object capture belongs to its actual supervised original child")
            need(conclusion["status"] == "PASS_COMPLETE6773_LAYOUT_MEMORY_FORMAT_OBJECTS_AND_LIFETIMES",
                 "complete actual object mismatches are preserved in object-readback.json")
        left, right = report["cold"]
        need(inputs.read(left["object_adapter"]["binary"]["path"]) ==
             inputs.read(right["object_adapter"]["binary"]["path"])
             and left["object_adapter"]["profile"] == right["object_adapter"]["profile"],
             "both independently compiled host object transports agree in full")
        original_after, after_receipt = parent(args, output / "native-parent-after.json", inputs, "after")
        need(parent_equal(original_before, original_receipt, original_after, after_receipt, inputs),
             "all original native/source/reference/lifetime gates remain identical after new object execution")
        after, after_actual, after_packed, after_population, after_old_words, after_serialization = references(args, inputs, active)
        need(same(before, after) and same(actual, after_actual) and packed == after_packed
             and same(population, after_population) and old_words == after_old_words
             and serialization_source == after_serialization,
             "all7043 raw observations, sources, private files and original words remain unchanged")
        builder.dump(output / "reference-after.json", after)
        report.update(status="PASS_COMPLETE_TWO_COLD6773_LAYOUT_MEMORY_FORMAT_OBJECTS",
            complete_parent_after=original_after, complete_parent_after_receipt=after_receipt,
            complete_reference_after=after, complete_reference_requests=7043,
            actual_primary_object_requests=2*6773, actual_additional_lifetime_contexts=18,
            actual_partial_failure_controls=12, actual_wrong_host_context_controls=6,
            actual_new_owned_processes=4, actual_new_host_compile_processes=2, actual_new_capture_processes=2,
            actual_new_object_dlopen_calls=22, actual_new_object_dlclose_calls=22,
            actual_new_object_dlsym_export_calls=54,
            actual_new_HIA_calls=sum(row["qualification"]["actual_HIA_calls"] for row in report["cold"]),
            original_foreign_scalar_calls=original_before["actual_foreign_scalar_calls"],
            original_foreign_scalar_calls_recounted_as_new=False,
            unimplemented_factory_reference_rows=270, factory_candidate_credit=0,
            global_Torch_namespace_or_Tensor_backend_qualified=False,
            pure_HIA_CPython_frontend_qualified=False, public_acceptance_promoted=False,
            complete_source_after=checker.check(args.upstream), all_inputs=inputs.recheck())
        need(same(report["complete_source_after"], checked), "complete current source gate remains unchanged")
        save()
        print(json.dumps(dict(status=report["status"], actual_primary_object_requests=13546,
            complete_reference_requests=7043, actual_new_HIA_calls=report["actual_new_HIA_calls"],
            actual_new_owned_processes=4, factory_candidate_credit=0), sort_keys=True), flush=True)
        return report
    except BaseException:
        report["traceback"] = traceback.format_exc()
        save()
        raise


def verify(args):
    need(args.application is not None, "independent pure mode requires the complete saved object application")
    application = Path(args.application).resolve(strict=True)
    output = Path(args.output).absolute()
    need(output == output.resolve() and not output.exists()
         and application != output.parent and application not in output.parents,
         "fresh full pure verdict outside the frozen observed application")
    output.parent.mkdir(parents=True, exist_ok=True)
    builder = bootstrap()
    inputs = builder.Inputs()
    checker = load(HERE / "check.py", inputs, "public_layout_pure_complete_source_check")
    checked = checker.check(args.upstream)
    for path, value in checked["inputs"].items():
        inputs.read(path, value)
    inputs.read(Path(__file__))
    report = inputs.json(application / "report.json")
    need(report["schema"] == "heptatorch.public-layout-memory-format.build.v1"
         and report["status"] == "PASS_COMPLETE_TWO_COLD6773_LAYOUT_MEMORY_FORMAT_OBJECTS"
         and report["original_native_production"] == str(Path(args.native_production).resolve(strict=True))
         and report["original_arguments"] ==
             {name: str(Path(getattr(args, name)).resolve(strict=True)) for name in PARENT_ARGUMENTS}
         and same(report["source_preflight"], checked) and same(report["complete_source_after"], checked),
         "the complete saved producer and all actual original inputs/source gates")
    original, original_receipt = parent(args, output.parent / (output.stem+"-native-parent.json"), inputs, "final")
    need(report["complete_parent_before_receipt"]["output"]["path"] ==
             str(application / "native-parent-before.json")
         and report["complete_parent_after_receipt"]["output"]["path"] ==
             str(application / "native-parent-after.json")
         and report["complete_parent_before_receipt"]["complete_fresh_parent_receipts"]["phase"] == "before"
         and report["complete_parent_after_receipt"]["complete_fresh_parent_receipts"]["phase"] == "after",
         "both archived complete gates retain their distinct exact producer phases and paths")
    need(parent_equal(report["complete_parent_before"], report["complete_parent_before_receipt"],
                      original, original_receipt, inputs)
         and parent_equal(report["complete_parent_after"], report["complete_parent_after_receipt"],
                          original, original_receipt, inputs),
         "every original shared/dtype/native/reference gate is requalified in full during pure final readback")
    production = inspect_colds(args, inputs, original)
    active = modules(inputs)
    reference, actual, packed, population, old_words, serialization_source = references(args, inputs, active)
    need(same(reference, report["complete_reference_before"])
         and same(reference, report["complete_reference_after"])
         and same(population, report["metadata_population"]), "same complete fresh actual reference and all7043 rows")
    verified = []
    for index, (cold, item) in enumerate(zip(production["cold"], report["cold"])):
        directory = application / ("first" if index == 0 else "second")
        library = Path(cold["directory"]) / "libheptatorch_layout_memory_format.so"
        need(item["directory"] == str(directory)
             and item["library"] == dict(path=str(library), **identity(inputs.read(library))),
             "each observed object process retains its exact original whole cold image")
        active["host_adapter"].verify(directory, item["object_adapter"], inputs, builder,
                                      active["shared"], Path(args.upstream).resolve(strict=True))
        call, dtype = cold["call_adapter"]["binary"], cold["object_adapter"]["binary"]
        adapter = item["object_adapter"]["binary"]
        running, observed = directory / "objects-process", directory / "objects"
        argv = capture_argv(active, library, call, dtype, adapter, serialization_source, observed)
        need(item["actual_argv"] == argv, "actual object child retained its complete original argv")
        stdout = active["shared"].owned(running, item["actual"], inputs, builder, argv, directory, 180,
                                        Path(args.upstream).resolve(strict=True))
        need(identity(stdout) == item["actual_stdout"], "complete original actual stdout through both EOFs")
        conclusion = active["readback"].read(observed, library, cold["library"]["inspection"],
            reference, actual, packed, old_words, active, inputs, call, dtype, adapter, serialization_source)
        need(conclusion["status"] == "PASS_COMPLETE6773_LAYOUT_MEMORY_FORMAT_OBJECTS_AND_LIFETIMES"
             and same(conclusion, item["qualification"])
             and same(conclusion, inputs.json(directory / "object-readback.json"))
             and conclusion["complete_actual_report"]["process"]["pid"] == item["actual"]["qualification_pid"],
             "all6773 actual outputs, raw callbacks and nine extra lifetimes are independently read in full")
        verified.append(conclusion)
    need(len(production["cold"]) == len(report["cold"]) == len(verified) == 2,
         "both original cold images execute and re-read the entire object population")
    counts = dict(actual_primary_object_requests=13546, actual_additional_lifetime_contexts=18,
        actual_partial_failure_controls=12, actual_wrong_host_context_controls=6,
        actual_new_owned_processes=4, actual_new_host_compile_processes=2,
        actual_new_capture_processes=2, actual_new_object_dlopen_calls=22,
        actual_new_object_dlclose_calls=22, actual_new_object_dlsym_export_calls=54)
    need(all(report[key] == value for key, value in counts.items())
         and report["actual_new_HIA_calls"] == sum(row["actual_HIA_calls"] for row in verified)
         and report["original_foreign_scalar_calls"] == original["actual_foreign_scalar_calls"]
         and report["original_foreign_scalar_calls_recounted_as_new"] is False
         and report["factory_candidate_credit"] == 0
         and report["original_complete_dtype_gates_replaced"] is False,
         "complete disjoint actual process/callback/reference populations without replay double-counting")
    for path, value in report["inputs"].items():
        inputs.read(path, value)
    result = dict(schema="heptatorch.public-layout-memory-format.qualification.v1",
        status="PASS_COMPLETE_TWO_COLD6773_LAYOUT_MEMORY_FORMAT_OBJECTS_READBACK",
        **counts, complete_original_parent=original, complete_original_parent_receipt=original_receipt,
        complete_fresh_reference=reference, complete_original_reference_requests=7043,
        complete_current_source=checked, complete_cold_object_readbacks=verified,
        actual_new_HIA_calls=report["actual_new_HIA_calls"],
        original_foreign_scalar_calls=original["actual_foreign_scalar_calls"],
        original_foreign_scalar_calls_recounted_as_new=False,
        factory_reference_rows_retained=270, factory_candidate_credit=0,
        complete_original_dtype_gates_replaced=False,
        global_Torch_namespace_or_Tensor_backend_qualified=False,
        pure_HIA_CPython_frontend_qualified=False, public_acceptance_promoted=False,
        all_raw_rows_exceptions_warnings_pickle_bytes_and_native_words_revalidated=True,
        reader_native_executed=False, reader_Torch_executed=False,
        inputs=inputs.recheck())
    builder.dump(output, result)
    print(json.dumps(dict(status=result["status"], actual_primary_object_requests=13546,
        actual_new_HIA_calls=result["actual_new_HIA_calls"], factory_candidate_credit=0,
        reader_native_executed=False), sort_keys=True), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (*PARENT_ARGUMENTS, "native_production", "output"):
        parser.add_argument("--"+name.replace("_", "-"), type=Path, required=True)
    parser.add_argument("--application", type=Path)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized complete object producer/reader")
    return verify(args) if args.verify_only else produce(args)


if __name__ == "__main__":
    main()
