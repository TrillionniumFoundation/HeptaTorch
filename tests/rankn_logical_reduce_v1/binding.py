"""Bind every native build artifact and the complete logical-reduction bodies."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE_SHA256 = "c30f09ad43576e5e899a2000c10a7767b627586c7f08576e11520fc663ca4f69"


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def bind(report_path, binary, source_sha256=SOURCE_SHA256):
    inherited = module(ROOT / "tests/rankn_join_promotion_v1/binding.py", "logical_original_native_artifacts")
    result = inherited.bind(report_path, binary, source_sha256)
    composer = module(ROOT / "tools/current_runtime/rankn_logical_reduce_v1/compose.py", "logical_native_source")
    raw = composer.read(Path(report_path).resolve().parent / "runtime.hepta", source_sha256)
    functions = composer.functions(raw)
    lock = json.loads(composer.read(composer.HERE / "source-lock.json"))
    for filename, expected in lock["added_files"].items():
        body = composer.read(composer.HERE / "added" / filename, expected)
        for name, complete in composer.functions(body).items():
            composer.need(functions.get(name) == complete, "complete native logical-reduction body: " + name)
    for name, expected in lock["dependencies"].items():
        composer.need(composer.sha(functions[name]) == expected, "complete fixed inherited logical dependency: " + name)
    derive = module(composer.HERE / "derive.py", "logical_native_specializations")
    for name, body in derive.specialize(functions).items():
        composer.need(functions[name] == body, "exact specialization of compiled original function: " + name)
    wrapper = composer.read(composer.HERE / "command.hepta", lock["command_sha256"])
    matches = [name for name, body in functions.items()
               if body.replace(("fn " + name + "(").encode(), b"fn command(", 1) == wrapper]
    composer.need(len(matches) == 1, "one whole logical-reduction dispatcher in the executed chain")
    result.update(logical_reduce_kernels=True, exact_constructor_specializations=True,
                  dispatcher_symbol=matches[0], fixed_dependency_count=len(lock["dependencies"]))
    return result
