"""Bind the complete native build and exact isolated arg-reduction kernels."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE_SHA256 = "f8f2c3122f788691fff9c57d9e162c462afee9c97f88b3cb5c266020f4ba6940"


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def bind(report_path, binary, source_sha256=SOURCE_SHA256):
    inherited = module(ROOT / "tests/f64_rounding_nan_v1/binding.py", "arg_inherited_build")
    bound = inherited.bind(report_path, binary, source_sha256)
    compose = module(ROOT / "tools/current_runtime/rankn_arg_reduce_v1/compose.py", "arg_source_compose")
    runtime = compose.read(Path(report_path).resolve().parent / "runtime.hepta", source_sha256)
    functions = compose.functions(runtime)
    lock = json.loads(compose.read(compose.HERE / "source-lock.json"))
    for relative, expected in lock["kernels"].items():
        raw = compose.read(compose.HERE / "added" / relative, expected)
        for name, body in compose.functions(raw).items():
            compose.need(functions.get(name) == body, "exact compiled arg-reduction body: " + name)
    for name, expected in lock["dependencies"].items():
        compose.need(compose.sha(functions[name]) == expected, "exact inherited native dependency: " + name)
    wrappers = [name for name, body in functions.items()
                if body.replace(("fn " + name + "(").encode(), b"fn command(", 1) == compose.WRAPPER]
    compose.need(len(wrappers) == 1, "one exact arg-reduction dispatcher wrapper in the compiled chain")
    bound["arg_reduce_kernels"] = True
    return bound
