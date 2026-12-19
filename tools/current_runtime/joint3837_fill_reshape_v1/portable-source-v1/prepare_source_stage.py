#!/usr/bin/env python3
"""Bind the complete successor source gate to the original retained800 parent gate."""
import argparse
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUT_LOCK = dict(bytes=13821, sha256="c9dc59e96fd1567859a677366431798996d0248eff0d456b9a6e1c05da1849fa")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def identity(info):
    return [info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns]


def checked_read(path, expected, inputs):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1
         and stat.S_IMODE(before.st_mode) == 0o644, "ordinary original source mode")
    raw = path.read_bytes()
    need(identity(before) == identity(path.lstat())
         and pin(raw) == {key: expected[key] for key in ("bytes", "sha256")},
         "complete original source input: " + str(path))
    row = dict(**pin(raw), physical=identity(before))
    key = str(path.resolve())
    need(key not in inputs or row == inputs[key], "source input changed")
    inputs[key] = row
    return raw


def relative(name):
    path = Path(name)
    need(not path.is_absolute() and path.parts and ".." not in path.parts and "\\" not in name,
         "relative closed package path")
    return path


def prepare(repository, output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "run with python3 -I -S -B")
    os.umask(0o022)
    repository = repository.resolve(strict=True)
    output = output.absolute()
    need(not output.exists() and not output.is_symlink(), "choose a new preparation directory")
    spec_inputs = {}
    spec_raw = checked_read(HERE / "portable-stage-inputs.json", INPUT_LOCK, spec_inputs)
    spec = json.loads(spec_raw)
    need(spec["basis_files"] == 34 and spec["parent_admission_files"] == 9
         and len(spec["files"]) == 43, "complete original stage and retained800 gate")
    need(len({r["repository_path"] for r in spec["files"]}) == 43
         and len({r["target_path"] for r in spec["files"]}) == 43, "unique complete input and target sets")
    inputs = {}
    files = {}
    for row in spec["files"]:
        need(row["mode"] == 0o644, "unchanged original source mode")
        raw = checked_read(repository / relative(row["repository_path"]), row, inputs)
        need(hashlib.sha1(b"blob " + str(len(raw)).encode() + bytes([0]) + raw).hexdigest()
             == row["git_blob"], "whole original public Git blob")
        files[relative(row["target_path"]).as_posix()] = raw
    old_lock = json.loads(files["stage-lock.json"])
    old_names = {r["path"] for r in old_lock["files"]}
    need(len(old_names) == len(old_lock["files"]) == 33
         and old_names | {"stage-lock.json"} == {r["target_path"] for r in spec["files"]
             if not r["target_path"].startswith("parent-admission-retain800/")},
         "entire original34 stage closure")
    for row in old_lock["files"]:
        need(pin(files[row["path"]]) == {key: row[key] for key in ("bytes", "sha256")},
             "all original stage members agree with original source lock")
    original = files["source_stage.py"].decode()
    before = "  A=module(HERE/'parent-admission/admission.py','f64reshape113_complete_original3836_parent_admission')"
    after = "  A=module(HERE/'parent-admission-retain800/admission.py','f64reshape113_complete_original3836_parent_admission')"
    anchor = "  for row in lock['files']:read(HERE/row['path'],row)\n"
    verification = """  original_stage=read(HERE/'basis-source_stage.py');current_stage=read(HERE/'source_stage.py');stage_inverse=json.loads(read(HERE/'portable-stage-inverse.json'))
  need(pin(original_stage)==stage_inverse['original']and pin(current_stage)==stage_inverse['derived'],'whole portable source stage identities')
  restored_stage=current_stage
  for edit in reversed(stage_inverse['changes']):
   old_text=edit['before'].encode();new_text=edit['after'].encode();need(restored_stage.count(new_text)==edit['count'],'complete portable stage inverse count');restored_stage=restored_stage.replace(new_text,old_text)
  need(restored_stage==original_stage,'whole source stage restores exact original without removing any source gate')
"""
    edits = [dict(before=before, after=after, count=1),
             dict(before=anchor, after=anchor + verification, count=1)]
    current = original
    for edit in edits:
        need(current.count(edit["before"]) == edit["count"], "whole original edit count")
        current = current.replace(edit["before"], edit["after"])
    restored = current
    for edit in reversed(edits):
        need(restored.count(edit["after"]) == edit["count"], "whole inverse edit count")
        restored = restored.replace(edit["after"], edit["before"])
    need(restored == original, "entire original source gate restored")
    compile(current, "portable-source-stage", "exec")
    inverse = dict(schema="heptatorch.whole-source-inverse.v1", original=pin(original.encode()),
                   derived=pin(current.encode()), changes=edits, original_complete_gate_preserved=True,
                   original_grammar_SSA_ABI_DAG_controls_preserved=True)
    files["basis-source_stage.py"] = original.encode()
    files["basis-stage-lock.json"] = files.pop("stage-lock.json")
    files["portable-stage-inverse.json"] = dump(inverse)
    files["source_stage.py"] = current.encode()
    need(len(files) == 45, "complete45 new stage members before lock")
    files["stage-lock.json"] = dump(dict(schema="heptatorch.portable.source-stage-lock.v1",
        files=[dict(path=name, **pin(raw), mode=0o644) for name, raw in sorted(files.items())]))
    for name, row in list(inputs.items()):
        checked_read(Path(name), row, inputs)
    need(checked_read(HERE / "portable-stage-inputs.json", INPUT_LOCK, spec_inputs) == spec_raw,
         "complete input lock unchanged")
    output.mkdir(parents=True, exist_ok=False)
    package = output / "package"
    for name, raw in files.items():
        path = package / relative(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
        path.chmod(0o644)
        need(path.read_bytes() == raw, "complete prepared source readback")
    need({p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file()} == set(files),
         "exact complete46 source closure")
    report = dict(schema="heptatorch.joint3837.portable-source-stage-preparation.v1",
        status="PASS_COMPLETE_ORIGINAL_STAGE_RETAIN800_PARENT_ADAPTER_PREPARED",
        original_files=34, retained800_parent_files=9, prepared_files=46,
        original_stage=pin(original.encode()), prepared_stage=pin(current.encode()),
        whole_inverse_changes=2, source_lock=pin(files["stage-lock.json"]),
        repository_inputs=inputs, input_lock=pin(spec_raw),
        parent_admission_executed=False, successor_source_checks_executed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        original35_qualified=False, full_rewrite_closed=False)
    (output / "report.json").write_bytes(dump(report))
    (output / "report.json").chmod(0o644)
    return report


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = prepare(args.repository, args.output)
    print(json.dumps({key: report[key] for key in (
        "status", "original_files", "retained800_parent_files", "prepared_files",
        "whole_inverse_changes")}, sort_keys=True))


if __name__ == "__main__":
    main()
