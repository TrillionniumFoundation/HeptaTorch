"""Execute the original offline reader ancestry and complete corrected160 JSON join.

Only archived source and data are consumed. No native binary, Torch collector,
runtime observer, private rescan or external process is invoked.
"""
import argparse
import ast
import contextlib
import hashlib
import importlib
import io
import json
import os
from pathlib import Path
import runpy
import stat
import sys
import traceback


def need(ok, why):
    if not ok:
        raise ValueError(why)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size <= 128 * 1024 * 1024,
         "bounded complete regular single-link input " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, k) == getattr(after, k) for k in fields) and len(raw) == before.st_size,
         "whole input identity before and after " + str(path))
    return raw


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode()


def write(path, raw):
    with Path(path).open("xb") as stream:
        stream.write(raw)
    need(read(path) == raw, "whole output readback " + str(path))


def definitions(raw):
    text = raw.decode("utf-8")
    return {n.name: ast.get_source_segment(text, n) for n in ast.parse(text).body
            if isinstance(n, (ast.FunctionDef, ast.ClassDef))}


def source_admission(root, output):
    parent = root / "parent"
    previous_argv = sys.argv
    captured = io.StringIO()
    try:
        sys.argv = [str(parent / "reader/admit_reader.py"), "--directory", str(parent),
                    "--config", str(parent / "source-admission-config.json"),
                    "--config-sha256", "6030cade804d3bce6c2edc82c8dd18e56181a4e9e20f31f55df708c607eeea04",
                    "--output", str(output / "original-parent-admission.json")]
        with contextlib.redirect_stdout(captured):
            runpy.run_path(str(parent / "reader/admit_reader.py"), run_name="__main__")
    finally:
        sys.argv = previous_argv
    write(output / "original-parent-admission.stdout", captured.getvalue().encode())
    old = json.loads(read(output / "original-parent-admission.json"))
    need(old["status"] == "PASS_SINGLE_DIV80_COMPLETE_OFFLINE_READER_SOURCE_INVERSES",
         "complete original80 and earlier original reader gates actually executed")
    ledger = json.loads(read(root / "reader/whole-direct-inverses.json"))
    rows = {}
    unchanged = {
        "join_reports.py": ("pairs", "parse", "encode", "released_constant_contract", "main"),
        "restore_reports.py": ("need", "sha", "pin", "read", "write", "restore", "main"),
    }
    for name, row in ledger["module_inverses"].items():
        original = row["whole_original_source"].encode()
        actual = read(root / "reader" / name)
        need(pin(original) == row["original"] == pin(read(parent / "reader" / name)),
             "whole immediate original source " + name)
        need(pin(actual) == row["derived"], "whole derived source " + name)
        forward = original.decode()
        for edit in row["edits"]:
            need(type(edit["count"]) is int and edit["count"] > 0
                 and forward.count(edit["before"]) == edit["count"], "exact whole forward edit domain " + name)
            forward = forward.replace(edit["before"], edit["after"])
        need(forward.encode() == actual, "entire source forward equality " + name)
        backward = forward
        for edit in reversed(row["edits"]):
            need(backward.count(edit["after"]) == edit["count"], "exact whole inverse edit domain " + name)
            backward = backward.replace(edit["after"], edit["before"])
        need(backward.encode() == original, "entire original source inverse equality " + name)
        a, b = definitions(original), definitions(actual)
        for function in unchanged.get(name, ()):
            need(a[function] == b[function], "whole unchanged original function " + name + ":" + function)
        old_guards = [n for n in ast.walk(ast.parse(original)) if isinstance(n, ast.Call)
                      and isinstance(n.func, ast.Name) and n.func.id == "need"]
        new_guards = [n for n in ast.walk(ast.parse(actual)) if isinstance(n, ast.Call)
                      and isinstance(n.func, ast.Name) and n.func.id == "need"]
        need(len(old_guards) == len(new_guards), "complete original guard call census " + name)
        rows[name] = dict(original=pin(original), derived=pin(actual), edits=len(row["edits"]),
                          whole_inverse_exact=True, whole_forward_exact=True,
                          whole_unchanged_functions=list(unchanged.get(name, ())),
                          original_guard_calls=len(old_guards), derived_guard_calls=len(new_guards))
    old_codec = read(parent / "reader/exact_json.py")
    new_codec = read(root / "reader/exact_json.py")
    need(new_codec.startswith(old_codec), "whole original token-preserving codec prefix unchanged")
    codec_text = new_codec.decode()
    emitters = [ast.get_source_segment(codec_text, n) for n in ast.walk(ast.parse(codec_text))
                if isinstance(n, ast.FunctionDef) and n.name == "emit"]
    need(len(emitters) == 2 and emitters[0] == emitters[1],
         "complete exact encoder emit body unchanged in streaming interface")
    report = dict(status="PASS_CORRECTED160_COMPLETE_PARENT_AND_DIRECT_READER_SOURCE_INVERSES",
                  original_parent_admission=pin(read(output / "original-parent-admission.json")),
                  parent_result=old, modules=rows, streaming_codec=pin(new_codec),
                  original_emit_bytes=pin(emitters[0].encode()),
                  full160_data_join_executed=False, physical_Owner_join_executed=False,
                  native_Torch_or_observer_executed=False, runtime_qualification_claimed=False)
    write(output / "source-admission.json", encoded(report))
    return report


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__,
         "isolated original assertions enabled, no site or bytecode")
    config_raw = read(args.config)
    need(pin(config_raw)["sha256"] == args.sha256, "complete frozen execution configuration")
    config = json.loads(config_raw)
    root, output = Path(config["root"]), Path(config["output"])
    need(not output.exists(), "fresh complete typed output")
    for path, wanted in config["inputs"].items():
        raw = read(path)
        need(pin(raw) == wanted, "complete frozen input " + path)
        if path.endswith(".py"):
            ast.parse(raw)
    output.mkdir(parents=True, exist_ok=False)
    blocked = []
    def audit(event, arguments):
        if event.startswith(("subprocess.", "socket.")) or event in ("os.system", "os.fork", "os.forkpty",
                                                                  "os.exec", "os.posix_spawn"):
            blocked.append(event)
            raise RuntimeError("pure archived-data gate rejects process/network " + event)
        if event == "import" and arguments and str(arguments[0]).split(".")[0] == "torch":
            blocked.append("import torch")
            raise RuntimeError("pure archived-data gate rejects Torch")
    sys.addaudithook(audit)
    phase = "complete_original_parent_and_direct_source_admission"
    try:
        admission = source_admission(root, output)
        phase = "whole_original_report_copies"
        reports = output / "reports"
        reports.mkdir()
        for kind, entry in config["reports"].items():
            raw = read(entry["path"])
            need(pin(raw) == entry["pin"], "entire original " + kind + " report bytes")
            write(reports / entry["name"], raw)
        phase = "complete160_typed_join"
        sys.path.insert(0, str(root / "reader"))
        join = importlib.import_module("join_reports")
        result = join.verify(reports, Path(config["reference"]), root / "inputs/cases.json", root / "inputs/outer.json")
        raw = join.exact_json.encode(result, pretty=True) + b"\n"
        write(output / "typed-join.json", raw)
        phase = "all_complete_inputs_and_outputs_reread"
        for path, wanted in config["inputs"].items():
            need(pin(read(path)) == wanted, "all complete immutable inputs reread " + path)
        need(read(args.config) == config_raw and blocked == [], "frozen config and no attempted workload/network")
        final = dict(status="PASS_CORRECTED160_COMPLETE_ORIGINAL_TYPED_REPORT_JOIN",
                     source_admission=pin(read(output / "source-admission.json")), typed_join=pin(raw),
                     totals=result["totals"], integer_census=result["integer_census"],
                     complete_native_and_replay_canonical_roundtrip=True, inputs=config["inputs"],
                     config=pin(config_raw), original_runtime_or_reference_reexecuted=False,
                     original_observer_executed=False, current_private_environment_rescanned=False,
                     physical_Owner_archive_join_claimed=False, process_network_or_Torch_attempts=blocked,
                     source_lineage_or_numeric_qualification_transferred_to_other_images=False,
                     full_pytorch_rewrite_complete=False)
        write(output / "report.json", encoded(final))
        print(json.dumps({k: final[k] for k in ("status", "totals", "integer_census")}, sort_keys=True))
    except BaseException as error:
        failure = dict(status="FAIL_PRESERVED", phase=phase, error_type=type(error).__name__, error=str(error),
                       traceback=traceback.format_exc(), blocked_attempts=blocked, config=pin(config_raw),
                       native_Torch_or_observer_executed=False)
        write(output / "failure.json", encoded(failure))
        raise


if __name__ == "__main__":
    main()
