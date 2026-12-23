"""Strict shared I/O and process records for the complex fill capacity reproduction."""
import hashlib,json,os,signal,stat,subprocess,sys,time
from pathlib import Path,PurePosixPath

FIELDS = ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid",
          "st_size","st_mtime_ns","st_ctime_ns")
WATCH = {}

def need(ok, message):
    if not ok:
        raise RuntimeError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)

def physical(value):
    return {key: str(getattr(value, key)) for key in FIELDS}

def direct(path):
    path = Path(path)
    need(path.is_absolute() and ".." not in path.parts, "absolute canonical path required")
    need(not any(p.is_symlink() for p in (path, *path.parents)), "symlinked path refused")
    return path

def relative(name):
    path = PurePosixPath(name)
    need(type(name) is str and name and not path.is_absolute()
         and path.as_posix() == name and ".." not in path.parts and "\\" not in name,
         "canonical relative path required")
    return path

def read(path, expected=None, watch=True):
    path = direct(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "single regular file required: " + str(path))
    raw = path.read_bytes()
    after = physical(path.lstat())
    need(physical(before) == after, "input changed during complete read")
    pin = {"path": str(path), "bytes": len(raw), "sha256": sha(raw), "physical": after}
    if expected:
        need(pin["bytes"] == expected["bytes"] and pin["sha256"] == expected["sha256"],
             "complete pinned input mismatch: " + str(path))
    if watch:
        need(str(path) not in WATCH or WATCH[str(path)] == pin,
             "previously accepted input changed")
        WATCH[str(path)] = pin
    return raw, pin

def put(path, raw):
    path = direct(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete write required")
        stream.flush()
        os.fsync(stream.fileno())
    return read(path, watch=False)[1]

def unchanged():
    for name, pin in tuple(WATCH.items()):
        _, actual = read(Path(name), pin)
        need(actual == pin, "input bytes or nine physical fields changed")

def phase(output, label, argv, timeout):
    directory = output / "phases" / label
    directory.mkdir(parents=True)
    request = {"argv": [str(x) for x in argv], "cwd": str(output),
               "environment": {"PATH": "/usr/bin:/bin"}, "stdin_bytes": 0,
               "timeout_seconds": timeout, "automatic_retry": False}
    put(directory / "request.json", encoded(request))
    started = time.monotonic()
    timed_out = False
    with (directory / "stdout").open("xb") as stdout, (directory / "stderr").open("xb") as stderr:
        child = subprocess.Popen(request["argv"], stdin=subprocess.DEVNULL,
            stdout=stdout, stderr=stderr, cwd=output, env=request["environment"],
            start_new_session=True, close_fds=True)
        try:
            code = child.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(child.pid, signal.SIGTERM)
            try:
                code = child.wait(timeout=3)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                code = child.wait(timeout=10)
    terminal = {"exit_code": code, "timed_out": timed_out,
                "elapsed_seconds": time.monotonic() - started,
                "stdout_eof": True, "stderr_eof": True,
                "stdout": read(directory / "stdout", watch=False)[1],
                "stderr": read(directory / "stderr", watch=False)[1],
                "automatic_retry": False}
    terminal_pin = put(directory / "terminal.json", encoded(terminal))
    need(code == 0 and not timed_out, "phase failed: " + label)
    return {"label": label, "request": read(directory / "request.json", watch=False)[1],
            "terminal": terminal_pin, "exit_code": code}


def guard():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "run with unoptimized Python -I -S -B")

def index(package, digest):
    raw, pin = read(package / "INPUTS.json")
    need(sha(raw) == digest, "fixed complex fill capacity input index")
    value = parse(raw)
    need(value["schema"] == "heptatorch.complex-fill-capacity72.source-inputs.r40.v1", "input schema")
    for name, item in value["files"].items():
        read(package / relative(name), item)
    return value

def module(path, pin, name):
    import types
    raw, _ = read(path, pin)
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value
