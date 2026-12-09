#!/usr/bin/env python3
"""Exercise the exact v2 pin-cache helpers against private physical mutations.

Only the five complete helper definitions are compiled from the actual project
source. The private two-file fixture supplies expected identities; no target,
real1009 source proof, native execution or numerical qualification is inferred.
"""
import argparse
import ast
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import tempfile

HERE = Path(__file__).resolve().parent
HELPERS = ("sha", "need", "read", "_pin_index", "pinned")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def run(fixture_root):
    need(sys.flags.isolated and not sys.flags.optimize, "isolated enabled helper controls")
    path = HERE / "project.py"
    need(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1,
         "actual single-link complete project implementation")
    raw = path.read_bytes()
    tree = ast.parse(raw)
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in HELPERS]
    need(tuple(node.name for node in selected) == HELPERS, "all five exact helper definitions in original order")
    module = ast.Module(body=selected, type_ignores=[])
    namespace = dict(hashlib=hashlib, Path=Path, PurePosixPath=PurePosixPath, stat=stat, lru_cache=lru_cache)
    # AST nodes and complete bodies are used unchanged, including the original
    # lru_cache decorator. No approximation of pinned() is tested here.
    exec(compile(module, str(path), "exec", dont_inherit=True, optimize=0), namespace)
    directory = Path(tempfile.mkdtemp(prefix="full33-pin-cache-", dir=fixture_root)).resolve(strict=True)
    before = {"alpha.py": b"# complete physical target A\n", "beta.py": b"# complete physical target B\n"}
    expected = {str(directory / name):sha(value) for name, value in before.items()}
    enumerations = []
    for name, value in before.items():
        (directory / name).write_bytes(value)
    namespace["RUNTIME"] = directory
    def input_inventory():
        enumerations.append(True)
        return {spelling:sha(namespace["read"](Path(spelling), digest)) for spelling, digest in expected.items()}
    namespace["input_inventory"] = input_inventory
    rejected = []
    def reject(label, function):
        try:
            function()
        except (ValueError, AssertionError, TypeError) as error:
            rejected.append(dict(control=label, exception=type(error).__name__, message=str(error)))
        else:
            raise AssertionError("physical/cache mutation accepted: " + label)
    try:
        pinned = namespace["pinned"]
        need(pinned("alpha.py") == before["alpha.py"]
             and pinned("alpha.py") == before["alpha.py"] and len(enumerations) == 1,
             "two full physical target reads use one expected-index enumeration")
        initial_cache = namespace["_pin_index"].cache_info()._asdict()
        need(initial_cache["misses"] == 1 and initial_cache["hits"] == 1, "only expected-index lookup is cached")
        alpha, beta = directory / "alpha.py", directory / "beta.py"
        alpha.write_bytes(b"# mutated after index warmup\n")
        reject("changed-target-bytes-after-cache-warmup", lambda:pinned("alpha.py"))
        alpha.write_bytes(before["alpha.py"])
        need(pinned("alpha.py") == before["alpha.py"], "restored complete physical target reopens successfully")
        beta.write_bytes(b"# unrequested source changed\n")
        reject("fresh-entire-fixture-closure-detects-unrequested-change", input_inventory)
        beta.write_bytes(before["beta.py"])
        (directory / "unlisted.py").write_bytes(b"# not an admitted input\n")
        reject("existing-undeclared-target", lambda:pinned("unlisted.py"))
        for spelling in ("", ".", "./alpha.py", "x/../alpha.py", "../alpha.py", str(alpha)):
            reject("noncanonical-or-escaping-path:" + spelling, lambda spelling=spelling:pinned(spelling))
        beta.unlink()
        beta.symlink_to(alpha)
        reject("declared-path-replaced-by-symbolic-link", lambda:pinned("beta.py"))
        beta.unlink()
        os.link(alpha, beta)
        reject("declared-path-replaced-by-hard-link", lambda:pinned("beta.py"))
        reject("target-with-added-hard-link", lambda:pinned("alpha.py"))
        beta.unlink()
        beta.mkdir()
        reject("declared-path-replaced-by-directory", lambda:pinned("beta.py"))
        beta.rmdir()
        os.mkfifo(beta)
        reject("declared-path-replaced-by-fifo", lambda:pinned("beta.py"))
        beta.unlink()
        beta.write_bytes(before["beta.py"])
        need(input_inventory() == expected and pinned("alpha.py") == before["alpha.py"]
             and pinned("beta.py") == before["beta.py"], "both restored complete physical targets admitted")
        need(namespace["_pin_index"]() == expected
             and all(isinstance(value, str) and len(value) == 64
                     for value in namespace["_pin_index"]().values()), "cache holds only immutable expected identities")
        need(path.read_bytes() == raw, "entire actual project implementation unchanged")
        lines = raw.splitlines(keepends=True)
        definitions = {}
        for node in selected:
            start = min([node.lineno] + [item.lineno for item in node.decorator_list])
            segment = b"".join(lines[start - 1:node.end_lineno])
            definitions[node.name] = dict(complete_source_segment_sha256=sha(segment),
                unchanged_AST_sha256=sha(ast.dump(node, include_attributes=False).encode()))
        return dict(schema="heptatorch.successor-extensions.pin-cache-controls.v2",
            status="PASS_PHYSICAL_PIN_CACHE_HELPER_CONTROLS_ONLY", pin_index_version=2,
            project_sha256=sha(raw), exact_helper_definitions=definitions,
            fixture_inputs={name:dict(bytes=len(value), sha256=sha(value)) for name, value in before.items()},
            cold_index_enumerations_before_controls=1, initial_cache=initial_cache,
            controls=len(rejected), rejected=rejected,
            cached_target_bytes=False, all_complete_target_bytes_reopened=True,
            entire_current1009_source_admission_performed=False,
            native_execution_performed=False, Torch_executed=False,
            numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    finally:
        shutil.rmtree(directory)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh helper-control evidence output required")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    report = run(args.output.parent.resolve(strict=True))
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps(dict(status=report["status"], controls=report["controls"],
        project_sha256=report["project_sha256"], native_execution_performed=False)), flush=True)


if __name__ == "__main__":
    main()
