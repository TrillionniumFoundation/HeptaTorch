#!/usr/bin/env python3
"""Execute the two-run admission and literal-source controls without network access."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback


def need(value, label):
    if not value:
        raise ValueError(label)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def read_pinned(root, pin):
    path = root / pin["path"]
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical pinned source " + pin["path"])
    raw = path.read_bytes()
    need(identity(raw) == {key: pin[key] for key in ("bytes", "sha256", "blob_sha")},
         "complete source identity " + pin["path"])
    return path, raw


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--inspection-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "exact isolated CPython3.12")
    root = args.repository.absolute()
    need(root.resolve(strict=True) == root, "canonical repository")
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh canonical control output")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.two-original-failure-recovery.source-controls.v1",
                  status="FAIL_SOURCE_CONTROLS", actual_CPython=True, actual_HTTP=False,
                  actual_native=False, actual_Torch=False, recovery_executed=False,
                  original_job_log_refetched=False, checks=[], error=None)
    failure = None
    try:
        inspection_path = Path(__file__).absolute().parent / "source-inspection.json"
        inspection_raw = inspection_path.read_bytes()
        need(hashlib.sha256(inspection_raw).hexdigest() == args.inspection_sha256,
             "complete fixed source inspection")
        inspection = json.loads(inspection_raw)
        need(inspection["schema"] == "heptatorch.two-original-failure-recovery.source-inspection.v1",
             "fixed inspection schema")
        _, controls_raw = read_pinned(root, inspection["controls"])
        need(controls_raw == Path(__file__).read_bytes(), "whole executing controls")
        original_path, original_raw = read_pinned(root, inspection["original_reader"])
        original_input_raw = inspection["original_input_complete_utf8"].encode("utf-8")
        need(identity(original_input_raw) ==
             {key: inspection["original_input"][key] for key in ("bytes", "sha256", "blob_sha")},
             "whole original input from immutable 2c2e8cdb snapshot")
        scoped_path, scoped_raw = read_pinned(root, inspection["reader"])
        original = original_raw.decode("utf-8", "strict")
        scoped = scoped_raw.decode("utf-8", "strict")
        original_input = json.loads(original_input_raw)
        inputs = []
        for item in inspection["inputs"]:
            _, raw = read_pinned(root, item["pin"])
            inputs.append(json.loads(raw))
        need(len(inputs) == 2, "exact two input documents")
        compile(original_raw, str(original_path), "exec", dont_inherit=True, optimize=0)
        spec = importlib.util.spec_from_file_location("two_original_failures_source_controls", scoped_path)
        module = importlib.util.module_from_spec(spec)
        exec(compile(scoped_raw, str(scoped_path), "exec", dont_inherit=True, optimize=0), module.__dict__)

        def passed(name, run):
            run()
            report["checks"].append(dict(name=name, status="PASS"))

        def rejected(name, config):
            try:
                module.admit_original(config)
            except ValueError as error:
                report["checks"].append(dict(name=name, status="PASS",
                                             rejected_type=type(error).__name__, message=str(error)))
            else:
                raise AssertionError("fixed tuple admitted: " + name)

        def literal_inverse():
            edits = inspection["reader_literal_edits"]
            need(len(edits) == 2, "only helper insertion and original guard replacement")
            current = original
            for edit in edits:
                need(current.count(edit["before"]) == 1, "one complete forward boundary")
                current = current.replace(edit["before"], edit["after"], 1)
            need(current == scoped, "whole literal forward equals executing reader")
            for edit in reversed(edits):
                need(current.count(edit["after"]) == 1, "one complete inverse boundary")
                current = current.replace(edit["after"], edit["before"], 1)
            need(current == original, "whole literal inverse equals original a268 reader")
            need(scoped.count("        admit_original(config)\n") == 1,
                 "main calls the closed admission exactly once")

        def unchanged_definitions():
            def definitions(text):
                return {node.name: ast.get_source_segment(text, node)
                        for node in ast.parse(text).body
                        if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
            before, after = definitions(original), definitions(scoped)
            need(set(after) == set(before) | {"admit_original"}, "one additional admission definition")
            for name in before:
                if name != "main":
                    need(before[name] == after[name], "byte-identical original definition " + name)
            report["unchanged_original_definitions"] = sorted(set(before) - {"main"})

        passed("whole-literal-forward-and-inverse", literal_inverse)
        passed("all-original-reader-definitions-except-main-byte-identical", unchanged_definitions)
        keys = inspection["tuple_keys"]
        need(len(keys) == 9 and keys[0] == "repository", "complete nine-field tuple")

        for index, config in enumerate(inputs):
            def valid(config=config):
                need(config["limits"] == original_input["limits"] == inspection["limits"],
                     "all original limits unchanged")
                need(config["program_identity"] == identity(scoped_raw),
                     "input binds the complete executing scoped reader")
                need(config["required_roles"] == ["collection-report"], "complete original collection mandatory")
                need(len(config["selectors"]) == 18, "complete fixed selector population")
                module.admit_original(config)
            passed("valid-complete-tuple-" + str(index), valid)

        for index, config in enumerate(inputs):
            other = inputs[1 - index]
            for key in keys[1:]:
                need(config[key] != other[key], "independent original tuple field")
                mixed = copy.deepcopy(config)
                mixed[key] = other[key]
                rejected("reject-crossmixed-" + str(index) + "-" + key, mixed)

        rejected("reject-original-allocation-tuple", original_input)
        unrelated = copy.deepcopy(inputs[0])
        unrelated["repository"] = "unrelated/repository"
        rejected("reject-unrelated-repository", unrelated)
        unrelated = copy.deepcopy(inputs[1])
        unrelated["original_run"] += 1
        rejected("reject-unrelated-run", unrelated)
        incomplete = copy.deepcopy(inputs[0])
        del incomplete["original_job"]
        rejected("reject-missing-job", incomplete)
        wrong_type = copy.deepcopy(inputs[1])
        wrong_type["original_run"] = float(wrong_type["original_run"])
        rejected("reject-numerically-equal-float-run", wrong_type)
        need(len(report["checks"]) == 25, "all 25 source controls executed")
        report.update(status="PASS_25_SOURCE_CONTROLS_ONLY",
                      original_reader=inspection["original_reader"],
                      reader=inspection["reader"], inputs=inspection["inputs"],
                      complete_input_limits=inspection["limits"])
    except BaseException as error:
        failure = error
        report["error"] = traceback.format_exc()
    finally:
        body = encoded(report)
        path = output / "source-controls.json"
        with path.open("xb") as stream:
            stream.write(body)
        need(path.read_bytes() == body, "whole saved source controls")
        print(body.decode("utf-8"), end="", flush=True)
    if failure is not None:
        raise failure


if __name__ == "__main__":
    main()
