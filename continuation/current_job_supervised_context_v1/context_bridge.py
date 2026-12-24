#!/usr/bin/env python3
"""Verify an actual parent's public job context across the original clean supervisor.

This module never writes os.environ and never grants SOURCE, build, Runtime,
Torch, Owner, numerical or full-domain admission. Consumers must run their
complete original validators using the independently verified context.
"""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys

SCHEMA = "heptatorch.actual-parent-supervised-context.v1"
BASE_ENVIRONMENT = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
CONTEXT_FIELDS = (
    "GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
    "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
    "GITHUB_WORKSPACE", "RUNNER_TEMP", "HIA_CANONICAL_NATIVE_SOURCE_DIR",
    "UNION_SCOPE", "MSE4005_SCOPE", "HIA_COMMON_SOURCE_DIR",
)
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
MAXIMUM_RECORD_BYTES = 8 * 1024 * 1024
MAXIMUM_SOURCE_BYTES = 64 * 1024 * 1024
MAXIMUM_PROC_BYTES = 262144
RECORD_SHA_TOKEN = "{complete_context_record_sha256}"
FILE_SHA_PREFIX = "{complete_context_file_sha256:"
SUPERVISOR_IDENTITY = {
    "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
}
AUTHORITY = {
    "SOURCE_admission_granted": False,
    "build_admission_granted": False,
    "native_execution_granted": False,
    "Torch_execution_granted": False,
    "Owner_admission_granted": False,
    "numerical_qualification_granted": False,
    "full_domain_qualification_granted": False,
}


def need(value, message):
    if not value:
        raise ValueError(message)


def same_value(left, right):
    """Complete JSON-native equality including every repeated value's type."""
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(same_value(left[key], right[key]) for key in left)
    if type(left) is list:
        return len(left) == len(right) and all(same_value(a, b) for a, b in zip(left, right))
    return left == right


def identity(raw):
    need(type(raw) is bytes, "complete immutable bytes")
    return {
        "blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def reject_constant(value):
        raise ValueError("non-finite JSON constant")
    need(type(raw) is bytes, "whole JSON bytes")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=reject_constant)


def encode(value):
    raw = (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False) + "\n").encode("utf-8")
    need(decode(raw) == value, "complete JSON-native exact round trip")
    return raw


def checked_pin(pin, *, absolute):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"},
         "closed four-field full-byte pin")
    need(type(pin["path"]) is str and pin["path"] and "\0" not in pin["path"],
         "explicit pin path")
    path = PurePosixPath(pin["path"])
    need(path.is_absolute() is absolute and str(path) == pin["path"]
         and ".." not in path.parts and "." not in path.parts,
         "normalized exact pin path")
    need(type(pin["bytes"]) is int and 0 < pin["bytes"] <= MAXIMUM_SOURCE_BYTES,
         "bounded nonempty complete source bytes")
    for field, size in (("blob_sha", 40), ("sha256", 64)):
        need(type(pin[field]) is str and len(pin[field]) == size
             and all(char in "0123456789abcdef" for char in pin[field]),
             "exact lowercase complete-byte identity")
    return dict(pin)


def whole(path, expected=None, *, maximum=MAXIMUM_SOURCE_BYTES):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path,
         "canonical whole input path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and not path.is_symlink() and 0 < before.st_size <= maximum,
         "ordinary single-link bounded whole input")
    first = {key: getattr(before, key) for key in STAT_FIELDS}
    with path.open("rb") as stream:
        opened = {key: getattr(os.fstat(stream.fileno()), key) for key in STAT_FIELDS}
        need(opened == first, "same complete input opened")
        raw = stream.read(before.st_size + 1)
        after_open = {key: getattr(os.fstat(stream.fileno()), key) for key in STAT_FIELDS}
    after = {key: getattr(path.lstat(), key) for key in STAT_FIELDS}
    need(len(raw) == before.st_size and first == opened == after_open == after,
         "whole input and physical identity remain stable")
    actual = identity(raw)
    if expected is not None:
        expected = checked_pin(expected, absolute=True)
        need(str(path) == expected["path"]
             and actual == {key: expected[key] for key in ("blob_sha", "bytes", "sha256")},
             "complete three-identity input match")
    return raw, {"path": str(path), "identity": actual, "stat": first}


def canonical_directory(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical live directory")
    info = path.lstat()
    need(stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid(),
         "current-user live directory")
    return path


def proc_bytes(pid, name):
    need(type(pid) is int and pid > 1 and name in ("stat", "cmdline", "environ"),
         "one exact live process input")
    parent = Path("/proc") / str(pid)
    need(parent.stat().st_uid == os.getuid(), "same-user live process")
    with (parent / name).open("rb") as stream:
        raw = stream.read(MAXIMUM_PROC_BYTES + 1)
    need(0 < len(raw) <= MAXIMUM_PROC_BYTES, "bounded complete live process input")
    return raw


def process_start(pid):
    raw = proc_bytes(pid, "stat")
    head, separator, tail = raw.rpartition(b") ")
    need(separator == b") " and head.startswith(str(pid).encode("ascii") + b" ("),
         "exact live process stat")
    fields = tail.split()
    need(len(fields) >= 20 and fields[0] in (b"R", b"S", b"D", b"Z", b"T", b"t", b"X", b"I", b"P"),
         "complete process stat fields")
    parent, start = int(fields[1]), int(fields[19])
    need(parent >= 1 and start > 0 and fields[0] not in (b"Z", b"X"),
         "live exact-starttime process")
    return {"pid": pid, "parent_pid": parent, "start_ticks": start}


def utf8_public(raw, message):
    try:
        return raw.decode("utf-8")
    except UnicodeError:
        raise ValueError(message) from None


def process_snapshot(pid):
    before = process_start(pid)
    raw = proc_bytes(pid, "cmdline")
    need(raw.endswith(b"\0"), "complete NUL-terminated process argv")
    argv = [utf8_public(value, "process argv must be UTF-8") for value in raw[:-1].split(b"\0")]
    need(len(argv) >= 4 and all(value and "\0" not in value for value in argv),
         "complete nonempty actual Python process argv")
    base = Path("/proc") / str(pid)
    cwd = Path(os.readlink(base / "cwd"))
    executable = Path(os.readlink(base / "exe"))
    canonical_directory(cwd)
    need(executable.is_absolute() and executable.resolve(strict=True) == executable
         and executable.is_file() and not executable.is_symlink(),
         "complete live canonical interpreter")
    need(process_start(pid) == before and proc_bytes(pid, "cmdline") == raw,
         "same live process incarnation and argv")
    return dict(before, cwd=str(cwd), executable=str(executable), argv=argv)


def selected_actual_environment(pid):
    raw = proc_bytes(pid, "environ")
    need(raw.endswith(b"\0"), "complete NUL-terminated live parent environment")
    selected, names = {}, set()
    selected_names = {name.encode("ascii"): name for name in CONTEXT_FIELDS}
    for entry in raw[:-1].split(b"\0"):
        name, separator, value = entry.partition(b"=")
        need(separator == b"=" and name and name not in names,
             "well-formed distinct live parent environment names")
        names.add(name)
        if name in selected_names:
            selected[selected_names[name]] = utf8_public(value, "public job context must be UTF-8")
    need(proc_bytes(pid, "environ") == raw, "same live selected parent environment read")
    # Unselected names and values never leave this function.
    need(set(selected) == set(CONTEXT_FIELDS)
         and all(type(value) is str and value and "\0" not in value for value in selected.values()),
         "all fourteen complete public current-job fields")
    return {name: selected[name] for name in CONTEXT_FIELDS}


def current_selected_environment():
    need(all(name in os.environ for name in CONTEXT_FIELDS),
         "actual producer owns all fourteen current-job fields")
    result = {name: os.environ[name] for name in CONTEXT_FIELDS}
    need(all(type(value) is str and value and "\0" not in value for value in result.values()),
         "complete actual selected current-job context")
    return result


def source_program(root, pin):
    root = canonical_directory(root)
    pin = checked_pin(pin, absolute=False)
    path = root / pin["path"]
    absolute_pin = dict(pin, path=str(path))
    raw, fact = whole(path, absolute_pin)
    return path, raw, fact


def argv_program(snapshot):
    argv = snapshot["argv"]
    if argv[1:4] == ["-I", "-S", "-B"]:
        offset = 4
    elif argv[1:3] == ["-I", "-B"]:
        offset = 3
    else:
        raise ValueError("exact original isolated interpreter flags")
    need(len(argv) > offset, "complete actual Python script argument")
    path = Path(argv[offset])
    if not path.is_absolute():
        path = Path(snapshot["cwd"]) / path
    need(path.resolve(strict=True).is_file(), "actual original script exists")
    return path.resolve(strict=True), offset


def checked_sources(sources):
    need(type(sources) is dict and 2 <= len(sources) <= 32
         and {"bridge", "supervisor"}.issubset(sources),
         "closed source set includes this bridge and original supervisor")
    result = {}
    for name, pin in sources.items():
        need(type(name) is str and name and len(name) <= 80
             and all(char.isalnum() or char in "_-" for char in name),
             "explicit complete source role")
        pin = checked_pin(pin, absolute=True)
        raw, fact = whole(pin["path"], pin)
        result[name] = {"pin": pin, "fact": fact}
    need(result["bridge"]["pin"]["path"] == str(Path(__file__).resolve(strict=True)),
         "whole exact executing bridge module")
    need({key: result["supervisor"]["pin"][key] for key in ("blob_sha", "bytes", "sha256")}
         == SUPERVISOR_IDENTITY, "whole unchanged original clean supervisor")
    return result


def checked_children(children, record_path, sources):
    need(type(children) is list and 1 <= len(children) <= 3,
         "one to three exact supervised child templates")
    roles = set()
    for child in children:
        need(type(child) is dict
             and set(child) == {"role", "argv", "cwd", "program", "dynamic_files"},
             "closed exact supervised child template")
        role = child["role"]
        need(type(role) is str and role and role != "parent" and role not in roles
             and len(role) <= 80 and all(char.isalnum() or char in "_-" for char in role),
             "unique exact supervised child role")
        roles.add(role)
        canonical_directory(child["cwd"])
        need(child["program"] in sources, "whole explicitly bound child program")
        argv = child["argv"]
        need(type(argv) is list and len(argv) >= 8
             and all(type(value) is str and value and "\0" not in value for value in argv)
             and argv.count(RECORD_SHA_TOKEN) == 1 and argv.count(str(record_path)) == 1,
             "exact child argv includes one record path and one whole-record SHA")
        executable = Path(argv[0])
        need(executable.is_absolute() and executable.resolve(strict=True) == executable
             and executable.is_file() and not executable.is_symlink(),
             "actual complete canonical child interpreter path")
        program, _ = argv_program({"argv": argv, "cwd": child["cwd"]})
        need(str(program) == sources[child["program"]]["pin"]["path"],
             "exact child argv invokes the bound whole program")
        dynamic = child["dynamic_files"]
        need(type(dynamic) is dict and len(dynamic) <= 4, "bounded exact late whole-file arguments")
        for name, path in dynamic.items():
            need(type(name) is str and name and len(name) <= 80
                 and all(char.isalnum() or char in "_-" for char in name)
                 and type(path) is str and Path(path).is_absolute()
                 and str(PurePosixPath(path)) == path and ".." not in PurePosixPath(path).parts,
                 "exact fixed late whole-file path")
            token = FILE_SHA_PREFIX + name + "}"
            need(argv.count(token) == 1, "one typed complete-file SHA placeholder")
        allowed = {FILE_SHA_PREFIX + name + "}" for name in dynamic}
        need(all(not value.startswith(FILE_SHA_PREFIX) or value in allowed for value in argv),
             "no undeclared complete-file argument placeholder")
    return decode(encode(children))


def purpose_value(purpose):
    need(type(purpose) is str and purpose and len(purpose) <= 80
         and all(char.isalnum() or char in "_-" for char in purpose),
         "fixed explicit caller purpose")
    return purpose


def producer_state(producer_root, producer_pin):
    path, raw, fact = source_program(producer_root, producer_pin)
    process = process_snapshot(os.getpid())
    actual_script, offset = argv_program(process)
    need(actual_script == path and process["argv"][1:offset] == ["-I", "-S", "-B"]
         and sys.flags.isolated == sys.flags.no_site == sys.flags.no_user_site
             == sys.flags.ignore_environment == sys.flags.dont_write_bytecode == 1
         and sys.flags.optimize == 0,
         "actual whole producer script under original isolated native flags")
    need(Path(sys.argv[0]).resolve(strict=True) == path
         and Path(sys.executable).resolve(strict=True) == Path(process["executable"]),
         "actual producer Python state agrees with live process")
    interpreter_raw, interpreter = whole(process["executable"])
    context = current_selected_environment()
    need(selected_actual_environment(os.getpid()) == context,
         "actual producer context equals independently read public process context")
    return {
        "process": process,
        "program": fact,
        "interpreter": interpreter,
        "context": context,
    }


def readonly_record(pin):
    pin = checked_pin(pin, absolute=True)
    raw, fact = whole(pin["path"], pin, maximum=MAXIMUM_RECORD_BYTES)
    info = Path(pin["path"]).lstat()
    need(stat.S_IMODE(info.st_mode) == 0o444 and info.st_uid == os.getuid()
         and fact["stat"] == {name: getattr(info, name) for name in STAT_FIELDS},
         "same owned single-link read-only complete context record")
    value = decode(raw)
    need(encode(value) == raw, "one exact canonical complete context record")
    return value, fact


def create_parent_record(path, *, producer_root, producer_pin, purpose, sources, children):
    """Create one actual parent's immutable record before the original spawn."""
    purpose = purpose_value(purpose)
    root = canonical_directory(producer_root)
    producer_pin = checked_pin(producer_pin, absolute=False)
    path = Path(path)
    need(path.is_absolute() and str(PurePosixPath(str(path))) == str(path),
         "absolute normalized fresh parent record path")
    folder = canonical_directory(path.parent)
    need(not (stat.S_IMODE(folder.lstat().st_mode) & 0o022)
         and not path.exists() and not path.is_symlink(),
         "private-parent-directory fresh context record")
    bound_sources = checked_sources(sources)
    templates = checked_children(children, path, bound_sources)
    producer = producer_state(root, producer_pin)
    value = {
        "schema": SCHEMA,
        "purpose": purpose,
        "record_path": str(path),
        "producer_root": str(root),
        "producer_pin": producer_pin,
        "producer": producer,
        "selected_context_fields": list(CONTEXT_FIELDS),
        "sources": bound_sources,
        "children": templates,
        "authority": dict(AUTHORITY),
        "actual_environment_modified": False,
        "unselected_parent_environment_retained": False,
        "original_supervisor_unchanged": True,
    }
    raw = encode(value)
    need(0 < len(raw) <= MAXIMUM_RECORD_BYTES, "bounded complete parent record")
    need(same_value(producer_state(root, producer_pin), producer)
         and same_value(checked_sources(sources), bound_sources),
         "all complete producer and source facts unchanged before record creation")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
    try:
        with os.fdopen(descriptor, "wb", closefd=False) as stream:
            need(stream.write(raw) == len(raw), "complete context record written")
            stream.flush()
            os.fchmod(descriptor, 0o444)
            os.fsync(descriptor)
    finally:
        os.close(descriptor)
    directory_descriptor = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
    try:
        os.fsync(directory_descriptor)
    finally:
        os.close(directory_descriptor)
    pin = dict(path=str(path), **identity(raw))
    saved, fact = readonly_record(pin)
    need(same_value(saved, value) and same_value(producer_state(root, producer_pin), producer)
         and same_value(checked_sources(sources), bound_sources),
         "complete immutable record readback with unchanged actual parent")
    return pin


def checked_record(record_pin, *, producer_root, producer_pin, purpose, sources):
    purpose = purpose_value(purpose)
    root = canonical_directory(producer_root)
    producer_pin = checked_pin(producer_pin, absolute=False)
    record_pin = checked_pin(record_pin, absolute=True)
    record, fact = readonly_record(record_pin)
    need(type(record) is dict and set(record) == {
        "schema", "purpose", "record_path", "producer_root", "producer_pin", "producer",
        "selected_context_fields", "sources", "children", "authority",
        "actual_environment_modified", "unselected_parent_environment_retained", "original_supervisor_unchanged",
    }, "closed whole parent context record")
    need(record["schema"] == SCHEMA and record["purpose"] == purpose
         and record["record_path"] == record_pin["path"]
         and record["producer_root"] == str(root) and same_value(record["producer_pin"], producer_pin)
         and record["selected_context_fields"] == list(CONTEXT_FIELDS)
         and type(record["authority"]) is dict and set(record["authority"]) == set(AUTHORITY)
         and all(value is False for value in record["authority"].values())
         and record["actual_environment_modified"] is False
         and record["unselected_parent_environment_retained"] is False
         and record["original_supervisor_unchanged"] is True,
         "exact caller, source, authority and public-context record contract")
    bound_sources = checked_sources(sources)
    need(same_value(record["sources"], bound_sources), "all complete fixed sources and physical facts unchanged")
    templates = checked_children(record["children"], record_pin["path"], bound_sources)
    producer = record["producer"]
    need(type(producer) is dict and set(producer) == {"process", "program", "interpreter", "context"},
         "complete actual producer facts")
    need(type(producer["context"]) is dict and set(producer["context"]) == set(CONTEXT_FIELDS)
         and all(type(value) is str and value and "\0" not in value for value in producer["context"].values()),
         "closed fourteen-field complete public parent context")
    process = producer["process"]
    need(type(process) is dict and set(process) == {
        "pid", "parent_pid", "start_ticks", "cwd", "executable", "argv",
    }, "closed actual parent process incarnation")
    need(same_value(process_snapshot(process["pid"]), process),
         "same live actual parent PID, start, argv, interpreter and cwd")
    path, raw, program_fact = source_program(root, producer_pin)
    actual_script, offset = argv_program(process)
    need(actual_script == path and process["argv"][1:offset] == ["-I", "-S", "-B"]
         and same_value(producer["program"], program_fact),
         "whole exact isolated parent program remains unchanged")
    interpreter_raw, interpreter_fact = whole(process["executable"])
    need(same_value(producer["interpreter"], interpreter_fact)
         and selected_actual_environment(process["pid"]) == producer["context"],
         "whole live parent interpreter and selected actual job context unchanged")
    need(readonly_record(record_pin)[1] == fact,
         "same complete read-only record after all independent source and process reads")
    return record, fact


def expanded_child(record, record_pin, role):
    matches = [row for row in record["children"] if row["role"] == role]
    need(len(matches) == 1, "one exact declared supervised child role")
    child = matches[0]
    replacements = {RECORD_SHA_TOKEN: record_pin["sha256"]}
    facts = {}
    for name, path in child["dynamic_files"].items():
        raw, fact = whole(path)
        facts[name] = fact
        replacements[FILE_SHA_PREFIX + name + "}"] = fact["identity"]["sha256"]
    argv = [replacements.get(value, value) for value in child["argv"]]
    need(not any(value == RECORD_SHA_TOKEN or value.startswith(FILE_SHA_PREFIX) for value in argv),
         "all exact supervised argument placeholders completely resolved")
    return child, argv, facts


def verify_context(record_pin, *, producer_root, producer_pin, purpose, sources, role):
    """Verify a live producer or its actual directly supervised BASE3 child.

    The returned context is input to the caller's complete original admission
    validators. It is not an environment replacement or an admission result.
    """
    need(type(role) is str and role, "explicit current parent or child role")
    record, fact = checked_record(record_pin, producer_root=producer_root,
        producer_pin=producer_pin, purpose=purpose, sources=sources)
    process = process_snapshot(os.getpid())
    template_result = None
    if role == "parent":
        actual = producer_state(producer_root, producer_pin)
        need(same_value(actual, record["producer"]) and same_value(process, actual["process"]),
             "only the actual original producer may use the parent interface")
        consumer = dict(actual, initial_environment=None)
    else:
        need(dict(os.environ) == BASE_ENVIRONMENT,
             "exact unchanged original three-key child environment")
        need(process["parent_pid"] == os.getppid() == record["producer"]["process"]["pid"],
             "actual immediate supervised parent PID")
        child, argv, dynamic = expanded_child(record, record_pin, role)
        need(process["argv"] == argv and process["cwd"] == child["cwd"]
             and process["executable"] == str(Path(argv[0]).resolve(strict=True)),
             "complete actual child argv, cwd and interpreter match the declared original spawn")
        script, offset = argv_program(process)
        need(str(script) == record["sources"][child["program"]]["pin"]["path"]
             and Path(sys.argv[0]).resolve(strict=True) == script
             and sys.argv[1:] == argv[offset + 1:]
             and Path(sys.executable).resolve(strict=True) == Path(process["executable"])
             and sys.flags.isolated == sys.flags.no_user_site
                 == sys.flags.ignore_environment == sys.flags.dont_write_bytecode == 1
             and sys.flags.optimize == 0
             and sys.flags.no_site == (1 if argv[1:4] == ["-I", "-S", "-B"] else 0),
             "exact actual isolated child state without reconstructed process intent")
        program_raw, program_fact = whole(script, record["sources"][child["program"]]["pin"])
        interpreter_raw, interpreter_fact = whole(process["executable"])
        need(same_value(program_fact, record["sources"][child["program"]]["fact"]),
             "same whole child program and physical source identity")
        consumer = {
            "process": process,
            "program": program_fact,
            "interpreter": interpreter_fact,
            "initial_environment": dict(BASE_ENVIRONMENT),
        }
        template_result = {
            "template": child,
            "expanded_argv": argv,
            "complete_dynamic_files": dynamic,
        }
        need(dict(os.environ) == BASE_ENVIRONMENT,
             "original three-key child environment unchanged through context verification")
    need(process_snapshot(os.getpid()) == process
         and checked_record(record_pin, producer_root=producer_root, producer_pin=producer_pin,
                            purpose=purpose, sources=sources)[1] == fact,
         "whole context, source and both live process incarnations unchanged after verification")
    return {
        "schema": SCHEMA + ".verified",
        "status": "PASS_ACTUAL_PARENT_CONTEXT_ONLY",
        "context": dict(record["producer"]["context"]),
        "record": {"pin": dict(record_pin), "fact": fact},
        "producer": record["producer"],
        "consumer": consumer,
        "role": role,
        "sources": record["sources"],
        "child_template": template_result,
        "authority": dict(AUTHORITY),
    }


def child_command(record_pin, *, producer_root, producer_pin, purpose, sources, role):
    """Return the exact actual spawn arguments only to their live producer."""
    checked = verify_context(record_pin, producer_root=producer_root, producer_pin=producer_pin,
        purpose=purpose, sources=sources, role="parent")
    record, fact = checked_record(record_pin, producer_root=producer_root,
        producer_pin=producer_pin, purpose=purpose, sources=sources)
    need(fact == checked["record"]["fact"] and role != "parent",
         "same complete parent record for a declared supervised child")
    child, argv, dynamic = expanded_child(record, record_pin, role)
    need(checked_record(record_pin, producer_root=producer_root, producer_pin=producer_pin,
                        purpose=purpose, sources=sources)[1] == fact,
         "same whole record after complete dynamic-file argument reads")
    return {
        "argv": argv,
        "cwd": child["cwd"],
        "role": role,
        "record": dict(record_pin),
        "dynamic_files": dynamic,
    }
