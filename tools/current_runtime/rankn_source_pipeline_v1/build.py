#!/usr/bin/env python3
"""Rebuild the fixed 1660-function source once per original constructor node.

No original source or predicate is rewritten. The isolated dependency loader
memoizes only complete source/report pairs already produced in this invocation.
Older constructors still make their original ancestor calls and compare their
complete bytes, but those calls read this invocation's pinned completed nodes.
"""
import argparse
import builtins
import copy
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import re
import stat
import time
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MANIFEST_SHA256 = "fe15c2a8a61105ee879a04610ff6e015723fabdbb835ba367353b10448879874"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def document(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def read(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode),
         "ordinary canonical complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda value: (value.st_dev, value.st_ino, value.st_mode, value.st_size,
                              value.st_mtime_ns, value.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "complete stable input: " + str(path))
    need(expected is None or sha(raw) == expected, "entire fixed bytes: " + str(path))
    return raw


class Proxy:
    def __init__(self, original, **overrides):
        self.original = original
        self.overrides = overrides

    def __getattr__(self, name):
        return self.overrides[name] if name in self.overrides else getattr(self.original, name)


class Pipeline:
    def __init__(self, output, manifest):
        self.output, self.manifest = output, manifest
        self.stages = {row["name"]: row for row in manifest["stages"]}
        self.composers = {(ROOT / row["composer"]).resolve(): row["name"]
                          for row in manifest["stages"]}
        self.repository_inputs = {(ROOT / name).resolve(): record
                                  for name, record in manifest["repository_inputs"].items()}
        self.completed = {}
        self.generated = {}
        self.active = None
        self.loaded_code = set()
        self.calls = []
        self.executions = []
        self.importlib_proxy = Proxy(
            __import__("importlib"), util=Proxy(importlib.util, spec_from_file_location=self.spec))
        self.report = dict(
            schema="heptatorch.rankn-source-pipeline.build.v1", status="CHECKING_REPOSITORY_INPUTS",
            manifest_sha256=MANIFEST_SHA256,
            original_composer_source_bytes_unchanged=True,
            dependency_mode="fresh invocation-only complete source/report memoization",
            historical_cached_sources_used=False, historical_receipts_used=False,
            historical_native_executed=False, native_executed=False, torch_executed=False,
            runtime_qualified=False, full_pytorch_rewrite_complete=False,
            executions=self.executions, memoized_dependency_calls=self.calls,
        )

    def save(self):
        target = self.output / "build.json"
        temporary = self.output / "build.json.tmp"
        temporary.write_bytes(document(self.report))
        temporary.replace(target)

    def pinned(self, path):
        path = Path(path).resolve(strict=True)
        need(path in self.repository_inputs, "declared repository input: " + str(path))
        record = self.repository_inputs[path]
        raw = read(path, record["sha256"])
        need(len(raw) == record["bytes"], "complete repository input extent")
        return raw

    def spec(self, name, location, *args, **kwargs):
        path = Path(location).resolve(strict=True)
        need(path in self.repository_inputs and path.suffix == ".py",
             "declared original Python dependency: " + str(path))
        spec = importlib.util.spec_from_file_location(name, path, *args, **kwargs)
        pipeline = self

        class Loader:
            def create_module(self, unused):
                return None

            def exec_module(self, module):
                raw = pipeline.pinned(path)
                builtins.exec(compile(raw, str(path), "exec"), module.__dict__)
                pipeline.configure(module.__dict__, path, dependency=True)

        spec.loader = Loader()
        return spec

    def dependency_exec(self, code, namespace=None, locals_namespace=None):
        need(isinstance(namespace, dict) and locals_namespace is None,
             "original explicit module namespace for source loading")
        need(isinstance(code, types.CodeType), "original compiled Python dependency")
        path = Path(code.co_filename).resolve(strict=True)
        need(path in self.repository_inputs and path.suffix == ".py",
             "declared manually loaded Python dependency")
        raw = self.pinned(path)
        # Execute the complete pinned source directly, avoiding any bytecode cache.
        builtins.exec(compile(raw, str(path), "exec"), namespace)
        self.configure(namespace, path, dependency=True)

    def configure(self, namespace, path, dependency):
        self.loaded_code.add(path)
        namespace["importlib"] = self.importlib_proxy
        namespace["exec"] = self.dependency_exec
        if dependency and path in self.composers:
            name = self.composers[path]
            original = namespace["compose"]
            signature = inspect.signature(original)

            def completed_parent(*args, **kwargs):
                need(name in self.completed, "dependency must already be freshly constructed: " + name)
                row = self.completed[name]
                request = signature.bind(*args, **kwargs)
                planned = signature.bind(*row["arguments"])
                for argument, value in request.arguments.items():
                    if value is not None:
                        need(argument in planned.arguments
                             and self.argument_identity(value) == self.argument_identity(planned.arguments[argument]),
                             "exact declared parent argument for " + name + "." + argument)
                source = read(row["source_path"], row["source_sha256"])
                report_raw = read(row["report_path"], row["report_sha256"])
                need(report_raw == document(row["report"]), "entire original fresh source receipt")
                self.calls.append(dict(
                    caller=self.active, dependency=name,
                    source_sha256=row["source_sha256"], original_report_sha256=row["report_sha256"],
                    report_from_actual_execution=self.executions.index(row["execution"]),
                    supplied_arguments=self.argument_labels(args), supplied_keywords=self.argument_labels(kwargs),
                    source_and_original_report_read_back=True, original_composer_reexecuted=False,
                ))
                return source, copy.deepcopy(row["report"])

            namespace["compose"] = completed_parent

    def argument_identity(self, value):
        if isinstance(value, dict):
            return {key: self.argument_identity(item) for key, item in value.items()}
        if value is None:
            return None
        path = Path(value).resolve(strict=True)
        if path in self.repository_inputs:
            return sha(self.pinned(path))
        need(path in self.generated, "current invocation generated source argument")
        return sha(read(path, self.generated[path]))

    def argument_labels(self, value):
        if isinstance(value, dict):
            return {key: self.argument_labels(item) for key, item in value.items()}
        if isinstance(value, (tuple, list)):
            return [self.argument_labels(item) for item in value]
        return None if value is None else str(value)

    def arguments(self, specification):
        if isinstance(specification, dict):
            if set(specification) == {"repository"}:
                path = ROOT / specification["repository"]
                self.pinned(path)
                return path
            return {key: self.arguments(item) for key, item in specification.items()}
        need(specification in self.completed, "prior explicit source dependency: " + specification)
        return self.completed[specification]["source_path"]

    def check_receipt_inputs(self, receipt):
        count = 0
        for group in ("inputs", "parent_inputs"):
            for spelling, record in receipt.get(group, {}).items():
                path = Path(spelling).resolve(strict=True)
                if path in self.repository_inputs:
                    raw = self.pinned(path)
                else:
                    need(path in self.generated, "receipt references only repository or this run's sources")
                    raw = read(path, self.generated[path])
                need(sha(raw) == record["sha256"] and len(raw) == record["bytes"],
                     "entire unchanged original receipt input: " + str(path))
                count += 1
        return count

    def run(self):
        for path in self.repository_inputs:
            self.pinned(path)
        self.report.update(status="CONSTRUCTING", repository_input_count=len(self.repository_inputs))
        self.save()
        for stage in self.manifest["stages"]:
            started = time.monotonic()
            name = stage["name"]
            self.active = name
            arguments = [self.arguments(item) for item in stage["arguments"]]
            path = ROOT / stage["composer"]
            raw = self.pinned(path)
            need(sha(raw) == stage["composer_sha256"], "complete production composer pin")
            namespace = dict(__file__=str(path), __name__="pipeline_original_" + name)
            builtins.exec(compile(raw, str(path), "exec"), namespace)
            self.configure(namespace, path.resolve(), dependency=False)
            calls_before = len(self.calls)
            source, receipt = namespace["compose"](*arguments)
            need(isinstance(source, bytes) and isinstance(receipt, dict),
                 "complete original source constructor result")
            need(sha(source) == stage["source_sha256"] == receipt["source_sha256"]
                 and len(source) == stage["source_bytes"]
                 and len(re.findall(rb"^fn ", source, re.M)) == stage["functions"] == receipt["functions"],
                 "complete fixed stage source identity: " + name)
            need(receipt.get("native_executed", False) is False
                 and receipt.get("runtime_qualified", False) is False,
                 "original source construction does not transfer runtime qualification")
            bound_inputs = self.check_receipt_inputs(receipt)
            directory = self.output / "layers" / name
            directory.mkdir(parents=True, exist_ok=False)
            source_path, report_path = directory / "aggregate.hepta", directory / "source-admission.json"
            source_path.write_bytes(source)
            report_raw = document(receipt)
            report_path.write_bytes(report_raw)
            need(read(source_path, stage["source_sha256"]) == source
                 and read(report_path, sha(report_raw)) == report_raw,
                 "complete newly constructed source and original receipt readback")
            self.generated[source_path] = stage["source_sha256"]
            execution = dict(
                name=name, composer=stage["composer"], composer_sha256=sha(raw),
                source_sha256=sha(source), source_bytes=len(source), functions=stage["functions"],
                original_report_sha256=sha(report_raw), original_report_bytes=len(report_raw),
                source_path=str(source_path), original_report_path=str(report_path),
                explicit_arguments=self.argument_labels(arguments), original_composer_executions=1,
                memoized_ancestor_calls=len(self.calls) - calls_before,
                original_receipt_inputs_verified=bound_inputs, elapsed_seconds=time.monotonic() - started,
            )
            self.executions.append(execution)
            self.completed[name] = dict(
                source_path=source_path, report_path=report_path,
                source_sha256=sha(source), report_sha256=sha(report_raw),
                report=copy.deepcopy(receipt), arguments=arguments, execution=execution,
            )
            self.save()
            print(json.dumps(dict(stage=name, functions=stage["functions"],
                                  source_sha256=sha(source), elapsed_seconds=execution["elapsed_seconds"]),
                             sort_keys=True), flush=True)
        final = self.completed[self.manifest["final_stage"]]
        source = read(final["source_path"], self.manifest["source_sha256"])
        need(len(source) == self.manifest["source_bytes"], "complete final source extent")
        (self.output / "aggregate.hepta").write_bytes(source)
        need(read(self.output / "aggregate.hepta", self.manifest["source_sha256"]) == source,
             "entire published source readback")
        for path in self.repository_inputs:
            self.pinned(path)
        for row in self.completed.values():
            read(row["source_path"], row["source_sha256"])
            read(row["report_path"], row["report_sha256"])
            self.check_receipt_inputs(row["report"])
        self.active = None
        self.report.update(
            status="PASS_COMPLETE_ORIGINAL_SOURCE_DAG",
            source_sha256=sha(source), source_bytes=len(source), functions=self.manifest["functions"],
            source_stages=len(self.completed), original_composer_executions=len(self.executions),
            memoized_dependency_call_count=len(self.calls),
            original_python_sources_loaded=len(self.loaded_code),
            all_repository_and_generated_inputs_unchanged=True,
            complete_original_reports_retained=True,
            aggregate_path=str(self.output / "aggregate.hepta"),
        )
        self.save()
        return self.report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    raw = read(HERE / "manifest.json", MANIFEST_SHA256)
    manifest = json.loads(raw)
    need(manifest["schema"] == "heptatorch.rankn-source-pipeline.manifest.v1"
         and len(manifest["stages"]) == 35 and manifest["functions"] == 1660,
         "complete fixed source DAG manifest")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    launcher_raw = read(HERE / "build.py")
    pipeline = Pipeline(output, manifest)
    pipeline.report["launcher_sha256"] = sha(launcher_raw)
    pipeline.report["launcher_bytes"] = len(launcher_raw)
    started = time.monotonic()
    try:
        report = pipeline.run()
        need(read(HERE / "build.py") == launcher_raw
             and read(HERE / "manifest.json", MANIFEST_SHA256) == raw,
             "complete launcher and manifest remain unchanged")
        report["elapsed_seconds"] = time.monotonic() - started
        report["launcher_and_manifest_unchanged"] = True
        pipeline.save()
    except BaseException as error:
        pipeline.report.update(status="FAIL", error_type=type(error).__name__, error=str(error),
                               active_stage=pipeline.active)
        pipeline.save()
        raise
    print(json.dumps({key: report[key] for key in (
        "status", "functions", "source_bytes", "source_sha256", "source_stages",
        "original_composer_executions", "memoized_dependency_call_count",
        "native_executed", "runtime_qualified", "full_pytorch_rewrite_complete")}, sort_keys=True))


if __name__ == "__main__":
    main()

