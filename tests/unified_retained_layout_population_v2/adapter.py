"""Admit one complete observed Torch warning without changing any original result."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/unified_retained_layout_population_v1"
OWN = ("adapter.py", "run.py", "replay.py", "warning-lock.json")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    before = path.stat()
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.stat()
    fields = lambda x: (x.st_dev, x.st_ino, x.st_size, x.st_mode, x.st_mtime_ns, x.st_ctime_ns)
    need(fields(before) == fields(after), "complete warning provenance file stable")
    return dict(bytes=before.st_size, sha256=digest)


def profile():
    raw = (HERE / "warning-lock.json").read_bytes()
    value = json.loads(raw)
    need(value["schema"] == "heptatorch.layout240.observed-reference-warning.v1",
         "explicit captured-warning profile")
    for relative, pin in value["frozen_population_sources"].items():
        need(identity(ROOT / relative) == pin, "every complete first population producer unchanged")
    return value


def previous():
    profile()
    spec = importlib.util.spec_from_file_location("layout240_warning_original_adapter", ORIGINAL / "adapter.py")
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def read_warning(directory, rows, observed):
    lock = profile()
    path = Path(directory) / "process.stderr"
    expected = bytes.fromhex(lock["whole_stderr_hex"])
    need(path.read_bytes() == expected and identity(path) == lock["stderr"],
         "every byte of the one complete observed warning; no warning filtered or discarded")
    need(rows[0]["id"] == observed[0]["id"] == lock["case_id"], "fixed first actual layout recipe")
    actual = observed[0]
    leaf = actual["initial"]["leaf"]["snapshot"]
    need({key: leaf[key] for key in ("shape", "strides")} == lock["parameter_geometry"],
         "full warning parameter geometry equals the actual reference input")
    for event in actual["backwards"]:
        gradient = event["after"]["leaf_gradient"]["snapshot"]
        need({key: gradient[key] for key in ("shape", "strides")} == lock["gradient_geometry"],
             "full warning gradient geometry equals both actual recorded backward results")
    sources = {}
    for name, pin in lock["Torch_source_files"].items():
        actual_pin = identity(pin["path"])
        need(actual_pin == {key: pin[key] for key in ("bytes", "sha256")},
             "complete fixed actual Torch warning source: " + name)
        sources[name] = pin
    failed = lock["first_strict_capture"]
    need(identity(failed["path"]) == {key: failed[key] for key in ("bytes", "sha256")},
         "whole original strict capture failure remains preserved")
    failed_report = json.loads(Path(failed["path"]).read_bytes())
    need(failed_report["status"] == "FAIL_STAGE_ATTEMPT_PRESERVED" and failed_report["exit_code"] == 1,
         "the original strict supervisor is not reclassified")
    return dict(status="PASS_EXACT_COMPLETE_OBSERVED_WARNING_AND_ACTUAL_GRADIENT_ASSOCIATION",
        stderr=lock["stderr"], message=expected.decode(), Torch_source_files=sources,
        case_id=lock["case_id"], parameter_geometry=lock["parameter_geometry"],
        gradient_geometry=lock["gradient_geometry"], complete_original_stderr_preserved=True,
        unexpected_warning_or_extra_byte_accepted=False, first_strict_collector_remains_failed=True,
        original_failed_supervisor=failed,
        native_warning_emission_parity_qualified=False)


def engine():
    parent = previous()
    result = parent.engine()
    support = result.support
    inherited = result.POPULATION_SUPPORT_PROOF["reference"]
    source = parent.derivation.original(parent.derivation.OLD + "support.py").decode()
    for edit in inherited["edits"]:
        need(source.count(edit["before"]) == edit["occurrences"], "complete inherited240 reference specialization")
        source = source.replace(edit["before"], edit["after"])
    need(hashlib.sha256(source.encode()).hexdigest() == inherited["derived_sha256"], "entire first240 reader source")
    source, proof = parent.derivation.specialize(source, [
        ('and process["stderr_bytes"] == 0 and process["collector_sha256"]',
         'and process["stderr_bytes"] == CAPTURED_WARNING_BYTES and process["collector_sha256"]', 1),
    ], "complete observed warning custody admission")
    definition = next(node for node in ast.parse(source).body
                      if isinstance(node, ast.FunctionDef) and node.name == "read_reference")
    environment = dict(support.read_reference.__globals__, CAPTURED_WARNING_BYTES=profile()["stderr"]["bytes"])
    exec(compile(ast.Module(body=[definition], type_ignores=[]), str(HERE / "derived-warning-reader.py"), "exec"), environment)
    original_reader = environment["read_reference"]
    def reader(directory):
        rows, actual, receipt = original_reader(directory)
        receipt["complete_observed_warning"] = read_warning(directory, rows, actual)
        receipt["warning_reader_derivation"] = proof
        return rows, actual, receipt
    old_paths = support.source_paths
    support.source_paths = lambda: sorted(set(old_paths() + [HERE / name for name in OWN]))
    support.read_reference = reader
    result.POPULATION_SUPPORT_PROOF["warning_admission"] = proof
    return result


def native():
    parent = previous()
    source, proof = parent.derive("run")
    value = types.ModuleType("layout240_warning_complete_native")
    value.__file__ = str(parent.previous.ORIGINAL / "run.py")
    value.__dict__.update(_load_complete_original_engine=engine)
    exec(compile(source, str(HERE / "derived-run.py"), "exec", dont_inherit=True, optimize=0), value.__dict__)
    value.DERIVATION = proof
    return value


def replay():
    parent = previous()
    source, proof = parent.derive("replay")
    value = types.ModuleType("layout240_warning_complete_pure")
    value.__file__ = str(parent.previous.ORIGINAL / "replay.py")
    value.__dict__.update(_load_complete_current_native=native)
    exec(compile(source, str(HERE / "derived-replay.py"), "exec", dont_inherit=True, optimize=0), value.__dict__)
    value.DERIVATION = proof
    return value
