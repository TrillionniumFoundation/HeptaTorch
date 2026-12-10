#!/usr/bin/env python3
"""Check the complete local-reader inverse and an optional actual failed launch."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PINS = {
    "run.py": "4ec9151f1ee53648ef4216a8696bea1563a187b7a7536e4ee2312b4d81978b65",
    "run_local.py": "bb4676f10376cd086a3e7342d520bbb8813da68ec9aa35f598a48066078cd394",
    "local_terminal.py": "240725fe0d1669a8b94faf63f32676615fa4665e66329b4f28bba48c836b6284",
    "read_main.py": "fbde33a9a8e034aa499ad7ab19ab13b3adfca3e8ce13b071905c99921246570b",
    "read_main_local.py": "e2426da4ffff5659f4d0a15ad41e19135416818a52250d220731ec4c5b4ffb8a",
    "resource_record.py": "deb1579674d861719d7f0e6e2e6420817b612386b2d3f2306c5d1ca7483b2073",
    "resource_record_local.py": "c24828eb3451787b880a7fc5ecc9808b0b42e718cc7e0e6fed0556f26cd90433",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def definitions(raw):
    text = raw.decode()
    return {node.name: ast.get_source_segment(text, node) for node in ast.parse(text).body
            if isinstance(node, ast.FunctionDef)}


def invert(text, edits):
    for before, after in edits:
        need(text.count(after) == 1, "one complete declared inverse site")
        text = text.replace(after, before, 1)
    return text.encode()


def check_sources():
    sources = {name: (HERE / name).read_bytes() for name in PINS}
    for name, raw in sources.items():
        need(sha(raw) == PINS[name], "complete frozen source: " + name)
    old = definitions(sources["read_main.py"])
    new = definitions(sources["read_main_local.py"])
    edits = [
        (old["outer_terminal"], new["outer_terminal"]),
        ("Pure complete activation-matrix replay from a live, pre-spawn-bound seal.",
         "Pure complete activation replay with a separately recorded actual local outer process."),
        ('"expected-outer-job-id"', '"expected-outer-run-id"'),
        ('case_path=qualifier_path.with_name("cases.py")', 'case_path=q.HERE/"cases.py"'),
    ]
    need(invert(sources["read_main_local.py"].decode(), edits) == sources["read_main.py"],
         "entire original main reader recovered byte for byte")
    untouched = sorted(set(old) - {"outer_terminal", "main", "run"})
    need(all(new[name] == old[name] for name in untouched), "all other complete reader functions unchanged")
    resource = json.loads((HERE / "local-resource-record-derivation.json").read_bytes())
    resource_edits = [(row["before"], row["after"]) for row in resource["edits"]]
    need(len(resource_edits) == 3 and
         invert(sources["resource_record_local.py"].decode(), resource_edits) == sources["resource_record.py"],
         "entire original resource admission recovered byte for byte")
    return dict(source_sha256=PINS, main_reader_whole_byte_inverse=True,
                resource_reader_whole_byte_inverse=True, unchanged_complete_functions=untouched,
                main_reader_declared_changes=len(edits), resource_reader_declared_changes=3)


def check_failed_launch(path):
    path = path.resolve(strict=True)
    raw = path.read_bytes()
    process = json.loads(raw)
    need(process["exit_code"] == 1 and process["timed_out"] is False
         and process["stdout_EOF"] is True and process["stderr_EOF"] is True
         and process["all_inputs_unchanged"] is True, "actual completed early-failure process")
    for channel in ("stdout", "stderr"):
        stream = (path.parent / (channel + ".log")).read_bytes()
        need(len(stream) == process[channel + "_bytes"] and sha(stream) == process[channel + "_sha256"],
             "complete original failure stream through EOF")
    need((path.parent / "stdout.log").read_bytes() == b""
         and b"ValueError: exact supervised execution spec" in (path.parent / "stderr.log").read_bytes(),
         "unchanged live supervisor really refused the incomplete execution spec")
    namespace = {"__name__": "checked_local_terminal"}
    exec(compile((HERE / "local_terminal.py").read_bytes(), str(HERE / "local_terminal.py"), "exec"), namespace)
    class Files:
        def jsonfile(self, source, expected):
            data = Path(source).read_bytes()
            need(sha(data) == expected, "entire actual terminal/intent source")
            return json.loads(data)
    args = SimpleNamespace(outer_terminal_status=path, expected_outer_terminal_sha256=sha(raw),
                           expected_outer_run_id=process["run_id"])
    try:
        namespace["validate"](args, Files(), {}, {}, ROOT, PINS["run.py"], PINS["run_local.py"], need, sha)
    except AssertionError as error:
        need(str(error) == "actual successful local outer process; no remote job status is invented",
             "reader rejects the actual nonzero terminal before admitting a numerical seal")
    else:
        raise AssertionError("reader admitted the actual failed launch")
    return dict(actual_terminal_sha256=sha(raw), actual_exit_code=process["exit_code"],
                actual_run_id=process["run_id"], actual_pid=process["pid"],
                original_failure_preserved=True, reader_rejected_actual_failure=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--failure-process", type=Path)
    args = parser.parse_args()
    report = dict(schema="heptatorch.activation-matrix.local-source-check.v1", **check_sources(),
                  numerical_qualification_completed=False, remote_supervisor_claimed=False)
    if args.failure_process:
        report["actual_failed_launch"] = check_failed_launch(args.failure_process)
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
