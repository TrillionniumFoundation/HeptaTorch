#!/usr/bin/env python3
"""Whole frozen sources and exact original H binding for independent AD-view replay."""
import contextlib
import hashlib
import importlib.util
import json
import os
import stat
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
B = Path("/home/qq/heptatorch-work/20261210-96be4b2d")
EXPECTED_HERE = B / "HeptaTorch/tools/current_runtime/tensor_rankn_adview1542_pure4_v1"
PRODUCER = B / "HeptaTorch/tools/current_runtime/tensor_rankn_adview1542_native4_v1"
WATCH = {}
DECODERS = {
    "boundary.py": (1287, "611630530603590c98c49a7213f0c96b97f04e9bc9d3c0d87c749d26ab45a2cc"),
    "evidence.py": (15249, "3d9e0048dc0c5416efa9882a83d5c6a8e2898d43b43391ce807d02307af3087a"),
    "replay.py": (10105, "c505636e26328c1adcfe24b5932560101ab82b7fe00a7cf5bd295ce8f8fbe1b2"),
    "transport.py": (2535, "f1dd870aa9d1a06dc48938eaf69fb245f01f0ab9adc9d37402ea1fc406e317aa"),
}

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)

def whole_file(row, *, body=False):
    need(isinstance(row, dict) and set(row) == {"path", "bytes", "sha256", "mode"},
         "complete explicitly bound physical identity")
    path = Path(row["path"])
    first = path.lstat()
    need(path.is_absolute() and stat.S_ISREG(first.st_mode) and first.st_nlink == 1,
         ("real single-link regular file", str(path)))
    need(stat.S_IMODE(first.st_mode) == row["mode"], ("exact frozen mode", str(path)))
    digest = hashlib.sha256()
    parts = [] if body else None
    size = 0
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(descriptor, "rb") as stream:
        need(identity(os.fstat(stream.fileno())) == identity(first), "path/open identity")
        while True:
            piece = stream.read(1 << 20)
            if not piece:
                break
            digest.update(piece)
            size += len(piece)
            if body:
                parts.append(piece)
        need(identity(os.fstat(stream.fileno())) == identity(first), "whole physical read stability")
    need(identity(path.lstat()) == identity(first), "post-read path remains the same inode/version")
    need(size == row["bytes"] == first.st_size and digest.hexdigest() == row["sha256"],
         ("full bytes and SHA256", str(path)))
    return b"".join(parts) if body else dict(path=str(path), bytes=size,
        sha256=digest.hexdigest(), mode=stat.S_IMODE(first.st_mode),
        dev=first.st_dev, ino=first.st_ino, nlink=first.st_nlink,
        mtime_ns=first.st_mtime_ns, ctime_ns=first.st_ctime_ns)

def execution_guard(event,args):
    denied=("subprocess.","socket.","ctypes.","os.exec","os.spawn","os.posix_spawn")
    if event in("os.fork","os.forkpty","os.system")or event.startswith(denied):
        raise AssertionError("pure replay forbids process/network/foreign execution: "+event)
    if event=="import"and str(args[0]).split(".")[0]=="torch":
        raise AssertionError("pure replay never imports Torch")
    if event=="open"and isinstance(args[0],(str,bytes,os.PathLike)):
        p=os.fsdecode(args[0]);need(not(p=="/proc"or p.startswith("/proc/")),"pure replay never reads process memory")


def local_name(name):
    path = Path(name)
    need(type(name) is str and not path.is_absolute() and path.parts and
         all(part not in ("", "..") for part in path.parts), "exact relative source member")
    return path

def read_pin(path, pin):
    path = Path(path).absolute()
    need(type(pin) is dict and set(pin) == {"bytes", "sha256", "mode"},
         "three complete frozen physical source fields")
    need(path.resolve(strict=True) == path, "no linked source path component")
    first = path.lstat()
    raw = whole_file(dict(path=str(path), **pin), body=True)
    last = path.lstat()
    need(identity(first) == identity(last), "same current source inode before/after complete read")
    observed = dict(pin=dict(pin), metadata=list(identity(first)))
    need(str(path) not in WATCH or WATCH[str(path)] == observed,
         "all current source bytes/modes/identities remain unchanged")
    WATCH[str(path)] = observed
    return raw

def read_contract(expected):
    need(HERE == EXPECTED_HERE and len(expected) == 64 and
         all(c in "0123456789abcdef" for c in expected), "fixed pure package and explicit complete contract SHA")
    path = HERE / "source-contract.json"
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1 and
         stat.S_IMODE(first.st_mode) == 0o644, "ordinary frozen pure contract")
    return read_pin(path, dict(bytes=first.st_size, sha256=expected, mode=0o644))

def verify_sources(expected):
    raw = read_contract(expected)
    contract = json.loads(raw)
    need(contract["schema"] == "adview1542-fixed4-independent-pure-contract-v1" and
         contract["package"] == str(EXPECTED_HERE) and
         contract["producer_directory"] == str(PRODUCER), "one independent pure reader namespace")
    need(contract["native_job_id"] == "1a2730e7c66-10ced-16970" and
         contract["native_request_digest"] ==
         "c4f297e2120816eaebb64a8bcb98f70cd4b038d92c09648adf4c9540b1dfdeb3" and
         contract["source_authority_sha256"] ==
         "3bf2ccfbd5120afd96794389368d3484d5e6fe4210e66035f1b312f24cd37564",
         "actual native16970 and actual SOURCE166b0")
    need(contract["candidate_sha256"] ==
         "329fe04842794bd90747d20506154481533aacf67e4947f9c5953b7591a6a6e1" and
         contract["native_sha256"] ==
         "f2652d95b47ea949fa69dfc963c5fa96a6096a217dc0c1c75669bce6e89ce7f8" and
         contract["indices"] == [36, 37, 38, 39], "own1542 image and all four original reference rows")
    local = contract["local_files"]
    need(type(local) is dict and "source-contract.json" not in local and
         set(DECODERS) <= set(local), "complete nonrecursive independent source manifest")
    for name, pin in local.items():
        read_pin(HERE / local_name(name), pin)
    for name, pin in DECODERS.items():
        need((local[name]["bytes"], local[name]["sha256"]) == pin,
             "whole original protocol/Owner/evidence decoder unchanged")
    producer = contract["producer_files"]
    need(type(producer) is dict and len(producer) == 112 and
         producer["source-contract.json"] == contract["producer_contract"],
         "all112 exact original producer source endpoints")
    for name, pin in producer.items():
        read_pin(PRODUCER / local_name(name), pin)
    pc = json.loads(read_pin(PRODUCER / "source-contract.json", contract["producer_contract"]))
    need(pc["files"] == {name: pin for name, pin in producer.items()
                        if name != "source-contract.json"},
         "entire original111-entry producer source contract, no substitution")
    need(read_pin(HERE / "origin/producer-qualify.py", local["origin/producer-qualify.py"]) ==
         read_pin(PRODUCER / "qualify.py", producer["qualify.py"]),
         "whole projection ancestor equals the actual native qualifier")
    derivation = json.loads(read_pin(HERE / "projection-derivation.json",
                                     local["projection-derivation.json"]))
    before = derivation["before"]["text"]
    after = derivation["after"]["text"]
    need(before.encode() == read_pin(PRODUCER / "qualify.py", producer["qualify.py"]) and
         after.encode() == read_pin(HERE / "projection.py", local["projection.py"]),
         "whole native report projection endpoints")
    current = before
    for edit in derivation["edits"]:
        need(type(edit["before"]) is str and edit["before"] and
             type(edit["after"]) is str and edit["after"] and
             current.count(edit["before"]) == 1, "one complete original report transition")
        current = current.replace(edit["before"], edit["after"], 1)
    need(current == after, "entire projection forward transformation")
    for edit in reversed(derivation["edits"]):
        need(current.count(edit["after"]) == 1, "one complete inverse report transition")
        current = current.replace(edit["after"], edit["before"], 1)
    need(current == before, "whole original native qualifier recovered")
    request = contract["native_request"]
    encoded = json.dumps(request, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=False, allow_nan=False).encode()
    need(sha(encoded) == contract["native_request_canonical_sha256"] and
         contract["native_request_canonical_sha256"] ==
         "b44b5d24708aa33d6738778bd48e47a5236da40e3863d554b5ca2b1f83f3ea3a",
         "the exact previously approved native request, not a reconstructed replacement")
    need(request["host"] == "ai395" and request["cwd"] == str(B) and
         request["env"] == {} and request["timeout_seconds"] == 7200 and
         request["cpu_quota_percent"] == 100 and request["memory_max_bytes"] == 8589934592 and
         request["idempotency_key"] == "nativeops-adview1542-original151e2-view4-native-v1",
         "unchanged original native budget/environment/key")
    return contract

def module(path, name, pin):
    need(name not in sys.modules, "one explicit fresh reader module identity")
    raw = read_pin(path, pin)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

@contextlib.contextmanager
def producer(contract):
    names = ("admit", "cases", "source_binding", "native", "gate", "adview_observer")
    need(all(name not in sys.modules for name in names), "no preloaded producer module shadow")
    old_path = list(sys.path)
    try:
        sys.path.insert(0, str(PRODUCER))
        value = module(PRODUCER / "qualify.py", "_adview1542_complete_native_qualifier_for_pure",
                       contract["producer_files"]["qualify.py"])
        for name in ("admit", "cases", "native", "gate", "adview_observer"):
            need(Path(sys.modules[name].__file__).absolute() == PRODUCER / (name + ".py"),
                 "actual whole producer module path")
        yield value
    finally:
        sys.path[:] = old_path
    need(sys.path == old_path, "original import path restored after pure replay")

def bind_native_authority(contract, E):
    row = contract["native_authority"]
    need(set(row) == {"path", "bytes", "sha256", "mode"} and row["mode"] == 0o600,
         "one fixed external original H authority")
    raw = read_pin(Path(row["path"]), {key: row[key] for key in ("bytes", "sha256", "mode")})
    need(E.read(row["path"], row["sha256"]) == raw, "same whole original authority in independent decoder")
    value = json.loads(raw)
    need(type(value) is dict and
         set(value) == {"schema", "job_id", "request", "launch_raw", "terminal_raw", "output_pages_raw"} and
         value["schema"] == contract["native_authority_schema"] and
         value["job_id"] == contract["native_job_id"],
         "complete original six-field native authority")
    need(E.canonical(value["request"]) == E.canonical(contract["native_request"]),
         "every original request field equals the frozen approved request")
    launch = E.verify_actual_launch(value["launch_raw"], value["job_id"], value["request"])
    original_launch = E.unpack_raw_tool(value["launch_raw"])
    need(original_launch["reused"] is False and
         launch["request_digest"] == contract["native_request_digest"],
         "original single actual first launch and exact durable digest")
    status, streams = E.complete_h_authority(value["terminal_raw"], value["output_pages_raw"], value["job_id"])
    need(streams["stderr"] == b"" and len(streams["stdout"]) == 13495 and
         streams["stdout"].endswith(b"\n"), "complete actual native stdout and empty stderr")
    return dict(job_id=value["job_id"], authority_sha256=row["sha256"],
                request=contract["native_request"], launch=launch, terminal=status,
                stdout_bytes=len(streams["stdout"]), stdout_sha256=sha(streams["stdout"]),
                stderr_bytes=0, original_first_launch_preserved=True), streams

def finish_sources(expected):
    verify_sources(expected)
    for name, observed in list(WATCH.items()):
        read_pin(Path(name), observed["pin"])
    return dict(source_files=len(WATCH),
                complete_bytes_modes_and_current_identities_unchanged=True,
                files=dict(WATCH))

def put(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    descriptor = os.open(Path(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(raw)
    need(Path(path).read_bytes() == raw, "complete create-only pure output")
    return dict(bytes=len(raw), sha256=sha(raw), mode=0o600)
