"""Materialize one pinned data-only capsule and call its controller in process."""
import ast
import collections
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import runpy
import stat
import sys
import traceback

EXPECTED_PACKET_BYTES = 639587
EXPECTED_PACKET_SHA256 = "2350237f220245bfe495184d2a127f4cdebf759af12e91d5ddc5791f8ee9f3a8"
ROOT = Path("/data/heptatorch-owner-corrected160-physical-r158-v1")
CONFIG_SHA256 = "75553ca1982eb3694c927fb94377cc2f91a851a272ffd530345a67d70d2ca24b"


def need(ok, why):
    if not ok:
        raise ValueError(why)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique(items):
    value = {}
    for key, item in items:
        need(key not in value, "unique capsule JSON keys")
        value[key] = item
    return value


def no_float(value):
    raise ValueError("capsule metadata cannot contain unbound floating values")


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def safe(name):
    need(type(name) is str and name and not name.startswith("/"), "relative source file")
    p = PurePosixPath(name)
    need(str(p) == name and all(x not in ("", ".", "..") for x in p.parts),
         "canonical source file path")
    return name


def read_regular(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular single-link source file")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
        need(all(getattr(before, key) == getattr(os.fstat(stream.fileno()), key) for key in fields),
             "same exact opened source file")
        raw = stream.read()
        after = path.lstat()
        need(all(getattr(before, key) == getattr(after, key) ==
                 getattr(os.fstat(stream.fileno()), key) for key in fields),
             "complete source identity stable")
    need(len(raw) == before.st_size, "complete exact source extent")
    return raw


def write(path, raw):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as output:
        output.write(raw)
    need(read_regular(path) == raw, "every new source byte reread")


attempted = collections.Counter()
def audit(event, values):
    if (event.startswith("socket.") or event.startswith("subprocess.")
            or event in ("os.system", "os.fork", "os.forkpty", "os.posix_spawn",
                         "os.posix_spawnp", "os.exec", "pty.spawn")):
        attempted[event] += 1
        raise RuntimeError("data-only bootstrap forbids network and external execution")
    if event == "import" and values and str(values[0]).split(".")[0] == "torch":
        attempted["torch_import"] += 1
        raise RuntimeError("data-only bootstrap forbids Torch import")
sys.addaudithook(audit)
created = False
try:
    packet_path = Path("/data/heptatorch-owner-corrected160-physical-capsule-r158-v1.json")
    packet_before = packet_path.lstat()
    need(stat.S_ISREG(packet_before.st_mode) and packet_before.st_nlink == 1
         and packet_before.st_size == EXPECTED_PACKET_BYTES <= 1048576,
         "complete bounded regular single-link staged capsule")
    packet_fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    packet_fd = os.open(packet_path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(packet_fd, "rb") as packet_input:
        need(all(getattr(packet_before, field) == getattr(os.fstat(packet_input.fileno()), field)
                 for field in packet_fields), "same exact opened staged capsule")
        raw = packet_input.read(EXPECTED_PACKET_BYTES + 1)
        packet_after = packet_path.lstat()
        need(all(getattr(packet_before, field) == getattr(packet_after, field)
                 == getattr(os.fstat(packet_input.fileno()), field)
                 for field in packet_fields), "complete staged capsule unchanged during bounded read")
    need(len(raw) == EXPECTED_PACKET_BYTES <= 1048576
         and hashlib.sha256(raw).hexdigest() == EXPECTED_PACKET_SHA256,
         "one complete frozen capsule within stdin limit")
    packet = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_int=int,
                        parse_float=no_float, parse_constant=no_float)
    need(packet["schema"] == "heptatorch.corrected160.complete-data-only-physical-capsule.r158.v1"
         and packet["root"] == str(ROOT) and packet["source_directory"] == "source"
         and packet["controller"] == "controller.py"
         and packet["controller_config"] == "controller-config.json"
         and packet["controller_config_pin"]["sha256"] == CONFIG_SHA256,
         "exact capsule, controller, and isolated root")
    need(type(packet["files"]) is dict and len(packet["files"]) == 19,
         "all nineteen complete frozen source files")
    prepared = {}
    ast_files = []
    for name, row in sorted(packet["files"].items()):
        safe(name)
        need(type(row) is dict and set(row) == {"text", "bytes", "sha256"}
             and type(row["text"]) is str, "whole source row")
        value = row["text"].encode("utf-8")
        need(pin(value) == {key: row[key] for key in ("bytes", "sha256")},
             "every complete source byte pin")
        if name.endswith(".py"):
            ast.parse(value, filename=name)
            compile(value, name, "exec", dont_inherit=True)
            ast_files.append(name)
        prepared[name] = value
    need(pin(prepared["controller-config.json"]) == packet["controller_config_pin"],
         "complete exact execution config bytes")
    need(not ROOT.exists(), "new isolated single-use physical join root")
    ROOT.mkdir(mode=0o700)
    created = True
    source = ROOT / "source"
    source.mkdir(mode=0o700)
    for name, value in prepared.items():
        path = source
        for component in PurePosixPath(name).parts[:-1]:
            path = path / component
            if path.exists():
                need(stat.S_ISDIR(path.lstat().st_mode), "real newly created source directory")
            else:
                path.mkdir(mode=0o700)
        write(source / name, value)
    observed = []
    for base, directories, names in os.walk(source, followlinks=False):
        for name in directories:
            need(stat.S_ISDIR((Path(base) / name).lstat().st_mode), "no symbolic source directory")
        for name in names:
            path = Path(base) / name
            observed.append(path.relative_to(source).as_posix())
    need(sorted(observed) == sorted(prepared), "exact complete source census")
    stage = dict(status="PASS_COMPLETE_FROZEN_DATA_ONLY_SOURCE_MATERIALIZATION",
                 packet=pin(raw), files={name: pin(value) for name, value in prepared.items()},
                 compiled_without_execution=ast_files,
                 controller_not_yet_executed=True,
                 network_process_Torch_attempts=dict(attempted))
    write(ROOT / "stage-report.json", encode(stage))
    print(json.dumps(dict(status=stage["status"], packet=stage["packet"],
                          files=len(prepared), AST=len(ast_files)), sort_keys=True), flush=True)
    sys.argv = [str(source / "controller.py"), "--config", str(source / "controller-config.json"),
                "--sha256", CONFIG_SHA256]
    runpy.run_path(str(source / "controller.py"), run_name="__main__")
    for name, value in prepared.items():
        need(read_regular(source / name) == value, "whole frozen source bytes reread after data join")
    need(not attempted, "no process, network, or Torch attempts")
    actual = read_regular(ROOT / "work/report.json")
    result = json.loads(actual.decode("utf-8"), object_pairs_hook=unique,
                        parse_int=int, parse_float=no_float, parse_constant=no_float)
    need(result["status"] == "PASS_FROZEN_CORRECTED160_DATA_ONLY_EXTRACTION_AND_UNCHANGED_PHYSICAL_READER",
         "complete independent data-only controller actually passed")
    summary = dict(status="PASS_COMPLETE_FROZEN_DATA_ONLY_PHYSICAL_JOIN",
                   packet=pin(raw), stage_report=pin(encode(stage)),
                   controller_report=pin(actual), all19_source_files_reread=True,
                   network_process_Torch_attempts=dict(attempted),
                   original_native_Torch_observer_restarted=False,
                   interior_frame_family_invariance_claimed=False,
                   full_pytorch_rewrite_complete=False)
    write(ROOT / "complete-bootstrap-report.json", encode(summary))
    print(json.dumps(summary, sort_keys=True), flush=True)
except BaseException as exc:
    if created:
        failure = dict(status="FAIL_PRESERVED", error=repr(exc),
                       traceback=traceback.format_exc(),
                       packet_expected=dict(bytes=EXPECTED_PACKET_BYTES,
                                            sha256=EXPECTED_PACKET_SHA256),
                       network_process_Torch_attempts=dict(attempted),
                       original_native_Torch_observer_restarted=False)
        write(ROOT / "bootstrap-failure.json", encode(failure))
    raise
