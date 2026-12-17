"""Reuse the complete cold-build binder and additionally admit this repair."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE_SHA256 = "142453196def52ef9245d16f68244ffcc0e420d9d6247b65888b8a6c04fe58b1"


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def bind(report_path, binary, source_sha256=SOURCE_SHA256):
    parent = module(ROOT / "tests/rankn_rounding_v1/binding.py", "legacy_f64_complete_build")
    bound = parent.bind(report_path, binary, source_sha256)
    compose = module(ROOT / "tools/current_runtime/f64_rounding_nan_v1/compose.py", "legacy_f64_composer")
    runtime = parent.read(Path(report_path).resolve().parent / "runtime.hepta")
    functions = compose.functions(runtime)
    historical = compose.functions(compose.read(ROOT / compose.ORIGINAL, compose.ORIGINAL_SHA256))[compose.NAME]
    parent.need(functions[compose.NAME] == compose.WRAPPER
                and functions[compose.ALIAS] == compose.alias(historical),
                "complete repair wrapper and symbol-only historical body in compiled source")
    bound["legacy_f64_nan_repair"] = True
    return bound
