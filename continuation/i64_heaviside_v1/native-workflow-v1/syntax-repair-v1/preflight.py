EXPECTED_INPUT = {"path":"continuation/i64_heaviside_v1/native-workflow-v1/workflow-input.json","blob_sha":"64ee0258557257ff987d70ed5ee053c6d6caf696","bytes":101468,"sha256":"ccec1281969479fc0192be8b8c7ad7d82bd89067d0d119ce6c93261374d8d9a4"}
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback

STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")

def need(condition, message):
    if not condition:
        raise ValueError(message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def fields(value):
    return {name: getattr(value, name) for name in STAT_FIELDS}

def read_fixed(root, pin):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
         and type(pin["bytes"]) is int and pin["bytes"] >= 0, "complete fixed input descriptor")
    relative = Path(pin["path"])
    need(not relative.is_absolute() and str(relative) == pin["path"]
         and all(part not in ("", ".", "..") for part in relative.parts),
         "canonical relative fixed input")
    path = root / relative
    need(path.resolve(strict=True) == path
         and not any(part.is_symlink() for part in (path, *path.parents)), "no input symlinks")
    before = fields(path.lstat())
    need(stat.S_ISREG(before["st_mode"]), "regular complete fixed input")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        need(fields(os.fstat(stream.fileno())) == before, "same opened complete input")
        raw = stream.read(pin["bytes"] + 1)
        need(fields(os.fstat(stream.fileno())) == before, "opened input stable after complete read")
    need(fields(path.lstat()) == before, "all nine input fields stable")
    found = identity(raw)
    need(found == {key: pin[key] for key in found}, "all three complete input identities")
    return raw, dict(path=str(path), identity=found, stat=before)

root, output, mode = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
report = dict(schema="heptatorch.i64-heaviside.actual-runtime-compilation.v1", status="ENTERED",
              input=EXPECTED_INPUT, mode=mode, files=[], failures=[], primary=None,
              expected_files=175, expected_python_modules=94,
              actual_CPython=sys.implementation.name == "cpython",
              actual_SOURCE_controls=False, actual_HIA=False, actual_Torch=False,
              native_numeric_qualification=False, complete_runtime_compilation=False)
exit_code = 1
try:
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
         and sys.flags.optimize == 0, "actual CPython3.12 -I -S -B without optimization")
    need(mode in ("source", "native") and root.is_absolute()
         and root.resolve(strict=True) == root and Path.cwd() == root, "exact current checkout")
    workspace = Path(os.environ["GITHUB_WORKSPACE"])
    temporary = Path(os.environ["RUNNER_TEMP"])
    need(root == workspace / (".heaviside-" + mode + "-current")
         and output == temporary / ("heptatorch-heaviside-" + mode + "-"
             + os.environ["GITHUB_RUN_ID"] + "-" + os.environ["GITHUB_RUN_ATTEMPT"] + "-preflight")
         and output.resolve(strict=True) == output and output.is_dir()
         and not output.is_relative_to(workspace), "fresh separate preflight evidence directory")
    raw, input_fact = read_fixed(root, EXPECTED_INPUT)
    W = json.loads(raw)
    need(W["schema"] == "heptatorch.i64-heaviside.workflow-input.v1"
         and W["file_count"] == 175 and W["python_count"] == 94
         and W["full_file_bytes"] == 9571787
         and type(W["files"]) is list and len(W["files"]) == 175
         and len({pin["path"] for pin in W["files"]}) == 175
         and sum(pin["path"].endswith(".py") for pin in W["files"]) == 94,
         "unchanged complete175 ordered inputs and94 complete Python modules")
    context = {name: os.environ[name] for name in W["public_context_fields"]}
    need(context["GITHUB_JOB"] == W["execution"][mode]["job"]
         and (root / ".git/HEAD").read_bytes() == (context["GITHUB_SHA"] + "\n").encode(),
         "actual job and detached current head")
    report.update(input_fact=input_fact, actual_context=context,
                  actual_python=dict(executable=str(Path(sys.executable).resolve(strict=True)),
                                     version=sys.version, pid=os.getpid(),
                                     isolated=sys.flags.isolated, no_site=sys.flags.no_site,
                                     dont_write_bytecode=sys.flags.dont_write_bytecode,
                                     optimize=sys.flags.optimize))
    complete_bytes, compiled = 0, 0
    for pin in W["files"]:
        row = dict(pin=pin, complete_read=False, python=pin["path"].endswith(".py"),
                   compiled=False, error=None)
        try:
            raw, fact = read_fixed(root, pin)
            row.update(complete_read=True, fact=fact)
            complete_bytes += len(raw)
            if row["python"]:
                compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
                row["compiled"] = True
                compiled += 1
        except BaseException as error:
            row["error"] = dict(type=type(error).__name__, message=str(error),
                                traceback=traceback.format_exc())
            report["failures"].append(dict(path=pin["path"], error=row["error"]))
        report["files"].append(row)
    report.update(complete_file_bytes=complete_bytes, actual_compiled_modules=compiled)
    need(len(report["files"]) == 175 and complete_bytes == W["full_file_bytes"]
         and compiled == 94 and report["failures"] == [],
         "every fixed runtime input read and every full Python module compiled before entry")
    report.update(status="PASS_ACTUAL_CPYTHON_ALL175_INPUTS_AND94_MODULES",
                  complete_runtime_compilation=True)
    exit_code = 0
except BaseException as error:
    report.update(status="FAIL_ACTUAL_RUNTIME_COMPILATION_PRESERVED",
                  primary=dict(type=type(error).__name__, message=str(error),
                               traceback=traceback.format_exc()))
raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
with (output / "report.json").open("xb") as stream:
    need(stream.write(raw) == len(raw), "complete preflight report write")
    stream.flush()
    os.fsync(stream.fileno())
need((output / "report.json").read_bytes() == raw, "complete preflight report readback")
print(json.dumps(dict(status=report["status"], report=identity(raw),
                      compiled=report.get("actual_compiled_modules", 0),
                      failures=len(report["failures"]), actual_HIA=False, actual_Torch=False),
                 sort_keys=True, allow_nan=False), flush=True)
raise SystemExit(exit_code)
