"""Independent processes for eight unchanged archived original35 populations.

The original observer constructors and original finish bodies execute unchanged.
This reader adds live /proc birth capture and rereads whole original transports.
It never infers a PID, birth tick, expected frame or population from hardware trace.
"""
import argparse
import ast
import collections
import contextlib
import hashlib
import importlib.util
import json
import marshal
import os
from pathlib import Path
import runpy
import stat
import struct
import sys
import traceback
import types

SCHEMA = "heptatorch.original35.archived-process-identity.v1"
BASIS_SHA = "02cf458d97b8220502abc30781a0a2d8d9783b0b304067c214b28e86e3f6d167"
RESOURCE_SHA = "e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b"
CLASSIFIER_SHA = "7fd5bcd4730cc8a920a3e80c906cf211f9592c561ad16ed986229aa0647900e7"
CLASSIFIER_BASIS_SHA = "cb1f451e4fbfabb5803abb638420119b4140b5d35d5afb8e0d2e53f1186b4c63"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
GROUPS = ("half47", "f64_48", "asstrided16", "bool27", "original76", "integral24", "sum32", "sum_f32_17")
COUNTS = dict(half47=47, f64_48=48, asstrided16=16, bool27=36, original76=76,
              integral24=29, sum32=32, sum_f32_17=33)
OBSERVERS = dict(asstrided16="asstrided", original76="legacy",
                 bool27="integral", integral24="integral", sum32="integral", sum_f32_17="integral")
MIB = 1048576

def need(value, message):
    if not value:
        raise ValueError("archived original35 identities: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def same(left, right):
    return encoded(left) == encoded(right)

def strict(raw):
    def pairs(rows):
        out = {}
        for key, value in rows:
            need(key not in out, "no duplicate JSON member")
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def whole(path, bind=None, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical complete file")
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1, "unique regular complete file")
    raw = path.read_bytes()
    b = path.lstat()
    names = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(a, n) == getattr(b, n) for n in names) and len(raw) == a.st_size,
         "complete physical input unchanged during read")
    digest = sha(raw)
    need(expected is None or digest == expected, "whole fixed file SHA")
    if bind is not None:
        need(bind(path, digest) == raw, "same complete bytes bound by original reader")
    return raw, dict(path=str(path), bytes=len(raw), sha256=digest, mode=stat.S_IMODE(a.st_mode))

def write(path, raw):
    path = Path(path)
    with path.open("xb") as stream:
        stream.write(raw); stream.flush(); os.fsync(stream.fileno())

def dump(path, value):
    write(path, encoded(value))

def source_paths():
    here = Path(__file__).resolve().parent
    return [Path(__file__).resolve(), here / "full35_archived_process_basis.json",
            here / "resource_process_identity.py", here / "full35_entry_classifier.py",
            here / "full35_entry_classifier_basis.json"]

def loaded(path, pin, name, bind=None):
    raw, row = whole(path, bind, pin)
    module = types.ModuleType(name); module.__file__ = str(Path(path).absolute())
    sys.modules[name] = module
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, row

def basis(bind=None):
    paths = source_paths()
    raw, record = whole(paths[1], bind, BASIS_SHA)
    data = strict(raw)
    need(data["schema"] == "heptatorch.original35.archived-observer-basis.v1"
         and set(data["observers"]) == {"legacy", "integral", "asstrided"}
         and set(data["capturing"]) == {"half47", "f64_48"}, "complete fixed source population")
    for name, row in data["observers"].items():
        old, new = row["original_text"].encode(), row["derived_text"].encode()
        need((len(old), sha(old)) == (row["bytes"], row["sha256"])
             and (len(new), sha(new)) == (row["derived_bytes"], row["derived_sha256"]),
             "complete original and existing tag-derived observer")
        pairs = [(b"HTTOCP08", b"HTSINT02"), (b"HTOTOCP8", b"HTOSIN02")] if name == "asstrided" else [
            (b"HTSINT01", b"HTSINT02"), (b"HTOSIN01", b"HTOSIN02")]
        restored = new
        for before, after in reversed(pairs):
            need(restored.count(after) == 1 and before not in restored, "one original tag substitution")
            restored = restored.replace(after, before)
        need(restored == old, "entire original observer inverse")
    return data, record

def resource(bind=None):
    return loaded(source_paths()[2], RESOURCE_SHA, "archive8_fixed_original_client_identity", bind)[0]

def _code(parent, name, line=None):
    found = [c for c in parent.co_consts if isinstance(c, types.CodeType)
             and c.co_name == name and (line is None or c.co_firstlineno == line)]
    need(len(found) == 1, "one complete compiled original definition " + name)
    return found[0]

def pin_observer(module, variant, replacements=None, bind=None):
    data, fixed = basis(bind); row = data["observers"][variant]
    raw = row["derived_text"].encode()
    compiled = compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0)
    tree = ast.parse(raw); definitions = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            definitions[node.name] = node
        elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if isinstance(node.value, ast.Name) and node.value.id in definitions:
                definitions[node.targets[0].id] = definitions[node.value.id]
            elif isinstance(node.value, ast.Lambda):
                definitions[node.targets[0].id] = node
    reader = resource(bind); codes = {}
    replacements = {} if replacements is None else replacements
    for name, node in definitions.items():
        actual = module.__dict__.get(name)
        if isinstance(node, ast.ClassDef):
            need(isinstance(actual, type) and actual.__module__ == module.__name__, "original local observer class")
            class_code = _code(compiled, node.name, node.lineno)
            for method in node.body:
                if not isinstance(method, ast.FunctionDef):
                    continue
                live = actual.__dict__.get(method.name)
                if isinstance(live, (staticmethod, classmethod)):
                    live = live.__func__
                key = (name, method.name)
                if key in replacements:
                    replacement, original = replacements[key]
                    need(live is replacement, "only declared surrounding method")
                    live = original
                need(isinstance(live, types.FunctionType) and live.__globals__ is module.__dict__,
                     "original method and namespace")
                expected = _code(class_code, method.name, method.lineno)
                need(reader.code_identity(live.__code__) == reader.code_identity(expected),
                     "whole original observer method code " + name + "." + method.name)
                codes[name + "." + method.name] = sha(marshal.dumps(reader.code_identity(expected)))
        else:
            need(isinstance(actual, types.FunctionType) and actual.__globals__ is module.__dict__,
                 "original top-level function namespace")
            if isinstance(node, ast.Assign):
                expected = _code(compiled, "<lambda>", node.value.lineno)
            else:
                expected = _code(compiled, node.name, node.lineno)
            need(reader.code_identity(actual.__code__) == reader.code_identity(expected),
                 "complete original observer function " + name)
            codes[name] = sha(marshal.dumps(reader.code_identity(expected)))
    return dict(variant=variant, source_basis=fixed, original_sha256=row["sha256"],
                derived_sha256=row["derived_sha256"], original_bytes=row["bytes"],
                derived_bytes=row["derived_bytes"], whole_original_inverse_exact=True,
                complete_loaded_method_codes=codes)

def capture_policy(root, kind):
    need(kind in OBSERVERS, "one declared archived constructor group")
    root = Path(root).absolute()
    need(root.resolve(strict=False) == root and not root.is_symlink(), "canonical future capture root")
    _, producer = whole(__file__)
    _, source_basis = basis()
    policy = dict(schema=SCHEMA, producer=producer, basis=source_basis, image_sha256=IMAGE,
                  groups=list(OBSERVERS), hardware_trace_used=False)
    root.mkdir(parents=True, exist_ok=True)
    path = root / "policy.json"
    try:
        dump(path, policy)
    except FileExistsError:
        need(same(strict(whole(path)[0]), policy), "same independent capture root policy")
    group = root / kind; group.mkdir(exist_ok=True)
    need(group.resolve(strict=True) == group and not group.is_symlink(), "canonical group capture")
    return group, policy

def _terminal(self, kind, reader, bind):
    session = self.s
    need(type(session.pid) is int and type(session.frames) is int and session.frames > 0
         and type(session.exit_code) is int and session.exit_code == 0, "original actual clean child exit")
    need(all(getattr(session, name, None) is None for name in ("input", "output", "stderr"))
         and session.requests.closed and session.responses.closed, "original close and complete transport archives")
    raw, transport_file = whole(Path(session.directory) / "transport.json", bind)
    transport = strict(raw)
    need(type(transport["pid"]) is int and type(transport["frames"]) is int
         and type(transport["exit_code"]) is int and transport["pid"] == session.pid
         and transport["frames"] == session.frames and transport["exit_code"] == session.exit_code
         and transport["executable_sha256"] == IMAGE and transport["responses_before_stdin_eof"] is True,
         "original transport identifies same complete child")
    ordinary = {"pid", "frames", "executable_sha256", "rows", "exit_code", "responses_before_stdin_eof"}
    extra = {"stdout_eof", "stderr_eof", "stderr_bytes", "stderr_sha256", "extra_stdout_bytes",
             "extra_stdout_sha256", "complete_owner_boundaries", "owner_blobs", "full_transition_recomputed",
             "forced_cleanup", "cleanup_errors"}
    need(set(transport) == ordinary | (extra if OBSERVERS[kind] == "integral" else set()),
         "whole original transport schema")
    files = dict(transport=transport_file)
    if OBSERVERS[kind] == "integral":
        need(transport["stdout_eof"] is True and transport["stderr_eof"] is True
             and transport["forced_cleanup"] is False and transport["cleanup_errors"] == []
             and type(transport["stderr_bytes"]) is int and type(transport["extra_stdout_bytes"]) is int
             and transport["stderr_bytes"] == transport["extra_stdout_bytes"] == 0
             and type(transport["complete_owner_boundaries"]) is int
             and transport["complete_owner_boundaries"] == session.frames,
             "unchanged full original Owner/EOF finish")
        for name, field in (("stderr.bin", "stderr"), ("extra-stdout-after-frames.bin", "extra_stdout")):
            data, record = whole(Path(session.directory) / name, bind)
            need(data == b"" and transport[field + "_sha256"] == sha(data), "complete original empty trailing stream")
            files[field] = record
    requests, files["requests"] = whole(Path(session.directory) / "requests.frames.bin", bind)
    responses, files["responses"] = whole(Path(session.directory) / "responses.frames.bin", bind)
    req, res = reader.frames(requests, b"HTOWNR01"), reader.frames(responses, b"HTOWNS01", response=True)
    need(len(req) == len(res) == session.frames == len(transport["rows"]), "all original frame occurrences")
    rows = [dict(frame=i+1, pid=session.pid, response_bytes=r["body_bytes"], stdin_open=True) for i, r in enumerate(res)]
    need(same(rows, transport["rows"]) and same(rows, session.rows), "complete exact original receive rows")
    _, image = whole(session.executable, bind, IMAGE)
    return dict(transport=transport, files=files, image=image,
                original_finish_successful=True, stdout_EOF=True, stderr_EOF=True,
                original_input_closed=True, original_output_closed=True, original_stderr_closed=True,
                original_requests_closed=True, original_responses_closed=True,
                complete_request_frames=req, complete_response_frames=res)

def bind_observer(module, *, kind, capture_root):
    """Wrap only original constructor and original observer.finish; no wire replacement."""
    need(__debug__ and not sys.flags.optimize and kind in OBSERVERS, "fixed enabled original assertions")
    existing = module.__dict__.get("_full35_archived_identity")
    if existing is not None:
        need(existing["kind"] == kind and existing["root"] == str(Path(capture_root).absolute()), "same explicit observer binding")
        pin_observer(module, OBSERVERS[kind], existing["replacements"])
        return module
    variant = OBSERVERS[kind]
    before = pin_observer(module, variant)
    data, _ = basis()
    base_name = data["observers"][variant]["class_name"]
    base = getattr(module, base_name); native = module.Native
    original_init = base.__dict__["__init__"]; original_finish = native.__dict__["finish"]
    replacements = {}
    reader = resource()
    active = set()

    def surrounding_init(self, *args, **kwargs):
        need(not hasattr(self, "_archive8_capture"), "one actual original constructor per object")
        need(id(self) not in active, "no recursive original constructor")
        active.add(id(self))
        try:
            original_init(self, *args, **kwargs)
            session = self.s
            need(type(session.pid) is int and session.pid > 0 and session.frames == 0
                 and session.exit_code is None, "live child before first original Tensor request")
            wire_before = reader.pin_wire(self.w, None)
            image_bytes, image_record = whole(session.executable, None, IMAGE)
            first = (Path("/proc") / str(session.pid) / "stat").read_bytes()
            birth = reader.birth(first, session.pid, os.getpid())
            actual_exe = (Path("/proc") / str(session.pid) / "exe").read_bytes()
            second = (Path("/proc") / str(session.pid) / "stat").read_bytes()
            need(reader.birth(second, session.pid, os.getpid())["start_ticks"] == birth["start_ticks"]
                 and sha(actual_exe) == IMAGE and actual_exe == image_bytes,
                 "live independent process birth and actual complete mapped ELF")
            directory = Path(session.directory).absolute()
            need(directory.resolve(strict=True) == directory and directory.is_dir(), "original actual raw directory")
            group, policy = capture_policy(capture_root, kind)
            key = sha(str(directory).encode()); target = group / key; target.mkdir(exist_ok=False)
            (target / "finishes").mkdir()
            write(target / "birth.proc-stat.bin", first)
            launch = dict(schema=SCHEMA, kind=kind, capture_key=key, transport_directory=str(directory),
                pid=session.pid, parent_pid=os.getpid(), birth=birth, image=image_record,
                source_observer=before, original_wire=wire_before, policy=policy,
                original_constructor_completed=True, frames_at_birth=0,
                original_constructor_and_wire_bodies_unchanged=True, hardware_trace_used=False)
            dump(target / "launch.json", launch)
            self._archive8_capture = dict(target=target, launch=launch, finishes=0)
        finally:
            active.remove(id(self))

    def surrounding_finish(self, *args, **kwargs):
        state = getattr(self, "_archive8_capture", None)
        if state is None:
            original_finish(self, *args, **kwargs)
            raise ValueError("original cleanup completed without a successful independent constructor capture")
        index = state["finishes"]; state["finishes"] += 1
        path = state["target"] / "finishes" / ("%06d.json" % index)
        try:
            result = original_finish(self, *args, **kwargs)
            need(result is None, "exact original finish return")
            current = pin_observer(module, variant, replacements)
            need(same(current, before), "all complete original observer code unchanged after finish")
            wire_after = reader.pin_wire(self.w, None)
            need(same(wire_after, state["launch"]["original_wire"]), "all original wire source/methods unchanged")
            terminal = _terminal(self, kind, reader, None)
            dump(path, dict(schema=SCHEMA, status="PASS_ORIGINAL_ARCHIVED_FINISH", index=index,
                 original_return_is_None=True, original_finish_body_unchanged=True,
                 original_wire_after=wire_after, observer_after=current, terminal=terminal))
            return result
        except BaseException:
            if not path.exists():
                dump(path, dict(schema=SCHEMA, status="FAIL_ORIGINAL_ARCHIVED_FINISH", index=index,
                     error=traceback.format_exc()))
            raise

    replacements[(base_name, "__init__")] = (surrounding_init, original_init)
    replacements[("Native", "finish")] = (surrounding_finish, original_finish)
    base.__init__ = surrounding_init; native.finish = surrounding_finish
    module._full35_archived_identity = dict(kind=kind, root=str(Path(capture_root).absolute()), replacements=replacements)
    need(same(pin_observer(module, variant, replacements), before), "only two explicit surrounding hooks")
    return module

@contextlib.contextmanager
def observer_loader(observer_path, *, kind, capture_root):
    """Surround one original module load; the original observer file stays exact."""
    path = Path(observer_path).absolute()
    data, _ = basis()
    need(kind in OBSERVERS, "one declared original observer loader")
    original_raw, original_file = whole(path, None, data["observers"][OBSERVERS[kind]]["derived_sha256"])
    original = importlib.util.spec_from_file_location
    calls = []
    class Loader:
        def __init__(self, delegate):
            self.delegate = delegate
        def create_module(self, spec):
            method = getattr(self.delegate, "create_module", None)
            return method(spec) if method is not None else None
        def exec_module(self, module):
            need(not calls, "exactly one original observer module execution")
            self.delegate.exec_module(module)
            bind_observer(module, kind=kind, capture_root=capture_root)
            calls.append(module)
    def wrapped(name, location, *args, **kwargs):
        spec = original(name, location, *args, **kwargs)
        if Path(location).absolute() == path:
            need(Path(location).resolve(strict=True) == path and spec is not None and spec.loader is not None,
                 "exact original observer loader path")
            spec.loader = Loader(spec.loader)
        return spec
    importlib.util.spec_from_file_location = wrapped
    try:
        yield
        need(len(calls) == 1, "original observer loaded once and fully captured")
        need(whole(path)[0] == original_raw, "entire original observer file unchanged")
    finally:
        need(importlib.util.spec_from_file_location is wrapped, "only declared import scope")
        importlib.util.spec_from_file_location = original

def original_command(command, *, kind, capture_root, observer):
    """Keep the complete original argv for the same-process runpy entry wrapper."""
    if "--prepare-only" in command:
        return command
    need(type(command) is list and len(command) > 4 and command[1:4] == ["-I", "-S", "-B"]
         and kind == "original76", "original isolated archived Python launcher")
    path = Path(command[4]).absolute()
    need(path.resolve(strict=True) == path, "canonical whole original reader")
    need(command.count("--observer") == 1
         and Path(command[command.index("--observer")+1]).absolute() == Path(observer).absolute(),
         "original actual observer argument")
    whole(path)
    return command[:4] + [str(Path(__file__).resolve()), "--original-reader", str(path),
        "--observer", str(Path(observer).absolute()), "--kind", kind,
        "--capture-root", str(Path(capture_root).absolute()), "--"] + command[5:]

def original_main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--original-reader", type=Path, required=True)
    parser.add_argument("--observer", type=Path, required=True)
    parser.add_argument("--kind", choices=["original76"], required=True)
    parser.add_argument("--capture-root", type=Path, required=True)
    parser.add_argument("original_args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    values = args.original_args
    need(values and values[0] == "--", "explicit complete original argument separator")
    original = Path(args.original_reader).absolute()
    raw, _ = whole(original)
    old_argv = sys.argv
    try:
        sys.argv = [str(original)] + values[1:]
        with observer_loader(args.observer, kind=args.kind, capture_root=args.capture_root):
            try:
                runpy.run_path(str(original), run_name="__main__")
            except SystemExit as result:
                need(result.code in (None, 0), "original complete reader exited successfully")
        need(whole(original)[0] == raw, "entire original comparison source unchanged")
        return 0
    finally:
        sys.argv = old_argv

def bind_dependency(path, historical_sha256, bind, policy_path):
    """A declared source inverse replaces no original dependency predicate."""
    policy = strict(whole(policy_path, bind)[0])
    path = Path(path).absolute()
    row = policy["targets"]["tests/current_runtime_legacy/run.py"]
    need(str(path) == row["path"] and historical_sha256 == row["before_sha256"],
         "original whole legacy helper identity")
    raw = whole(path, bind, row["after_sha256"])[0]
    restored = raw
    for edit in reversed(row["changes"]):
        before, after = bytes.fromhex(edit["before_hex"]), bytes.fromhex(edit["after_hex"])
        need(restored.count(after) == edit["count"], "declared complete legacy identity inverse")
        restored = restored.replace(after, before)
    need(sha(restored) == historical_sha256 and len(restored) == row["before_bytes"],
         "original dependency whole bytes retained behind exact inverse")
    return raw

def _classified(raw, reader, classify_session_body):
    frames = reader.frames(raw, b"HTOWNR01")
    details = []
    counts = collections.Counter()
    for row in frames:
        at = row["stream_offset"] + 16
        body = raw[at:at + row["body_bytes"]]
        result = classify_session_body(body)
        need(type(result) is dict and type(result.get("reached_entry")) is bool,
             "fixed source-bound body classifier result")
        if result["reached_entry"]:
            counts[row["body_sha256"]] += 1
        details.append(dict(frame=row["frame"], body_bytes=row["body_bytes"],
                            body_sha256=row["body_sha256"], classification=result))
    return details, dict(sorted(counts.items()))

def readback_capture(target, *, kind, original_transport, bind, classify_session_body):
    target = Path(target).absolute(); transport = Path(original_transport).absolute()
    need(target.resolve(strict=True) == target and target.is_dir()
         and {p.name for p in target.iterdir()} == {"birth.proc-stat.bin", "launch.json", "finishes"},
         "one whole successful capture; failed attempts cannot be dropped")
    launch = strict(whole(target / "launch.json", bind)[0])
    reader = resource(bind)
    birth_raw, birth_file = whole(target / "birth.proc-stat.bin", bind)
    need(type(launch["pid"]) is int and type(launch["parent_pid"]) is int and launch["pid"] > 0
         and launch["parent_pid"] > 0, "strict independent original birth identifiers")
    actual_birth = reader.birth(birth_raw, launch["pid"], launch["parent_pid"])
    need(same(actual_birth, launch["birth"]) and launch["schema"] == SCHEMA
         and launch["kind"] == kind and type(launch["frames_at_birth"]) is int
         and launch["frames_at_birth"] == 0 and launch["hardware_trace_used"] is False
         and launch["original_constructor_completed"] is True
         and launch["original_constructor_and_wire_bodies_unchanged"] is True,
         "original independently observed live constructor")
    need(launch["transport_directory"] == str(transport)
         and launch["capture_key"] == target.name == sha(str(transport).encode()),
         "independent original transport selects exactly its capture")
    _, producer = whole(__file__, bind)
    data, fixed_basis = basis(bind)
    expected_policy = dict(schema=SCHEMA, producer=producer, basis=fixed_basis, image_sha256=IMAGE,
                           groups=list(OBSERVERS), hardware_trace_used=False)
    need(same(launch["policy"], expected_policy), "complete fixed source observation policy")
    observer = launch["source_observer"]
    selected = data["observers"][OBSERVERS[kind]]
    example = types.ModuleType("archive8_frozen_original_observer_for_readback")
    example.__file__ = "<complete-original-observer>"
    sys.modules[example.__name__] = example
    exec(compile(selected["derived_text"], example.__file__, "exec", dont_inherit=True, optimize=0), example.__dict__)
    need(same(observer, pin_observer(example, OBSERVERS[kind], bind=bind)), "independent complete original observer code reconstruction")
    need(observer["variant"] == OBSERVERS[kind]
         and observer["original_sha256"] == selected["sha256"]
         and observer["derived_sha256"] == selected["derived_sha256"]
         and same(observer["source_basis"], fixed_basis) and observer["whole_original_inverse_exact"] is True,
         "complete fixed original observer relation")
    source_raw = {}
    for name, pin in (("protocol", reader.PROTOCOL_SHA), ("client", reader.CLIENT_SHA)):
        row = launch["original_wire"][name]
        source_raw[name], record = whole(row["path"], bind, pin)
        need(same(row, record), "unchanged original whole protocol/client")
    codes = reader.source_code_manifest(source_raw["protocol"], source_raw["client"],
        launch["original_wire"]["protocol"]["path"], launch["original_wire"]["client"]["path"])
    need(same(codes, launch["original_wire"]["original_loaded_method_codes"]), "whole original loaded wire methods")
    names = sorted(p.name for p in (target / "finishes").iterdir())
    need(names and names == ["%06d.json" % i for i in range(len(names))], "every original finish attempt retained")
    finishes = []
    for index, name in enumerate(names):
        finished = strict(whole(target / "finishes" / name, bind)[0])
        need(finished["schema"] == SCHEMA and finished["status"] == "PASS_ORIGINAL_ARCHIVED_FINISH"
             and type(finished["index"]) is int and finished["index"] == index
             and finished["original_return_is_None"] is True
             and finished["original_finish_body_unchanged"] is True
             and same(finished["original_wire_after"], launch["original_wire"])
             and same(finished["observer_after"], observer), "complete original successful finish and source identities")
        terminal = finished["terminal"]
        for flag in ("original_finish_successful", "stdout_EOF", "stderr_EOF", "original_input_closed",
                     "original_output_closed", "original_stderr_closed", "original_requests_closed",
                     "original_responses_closed"):
            need(terminal[flag] is True, "whole original finish assertion " + flag)
        for row in terminal["files"].values():
            _, actual = whole(row["path"], bind, row["sha256"])
            need(same(row, actual), "each complete terminal raw file remains unchanged")
        image, image_row = whole(launch["image"]["path"], bind, IMAGE)
        need(same(image_row, launch["image"]) and same(image_row, terminal["image"]) and image,
             "complete same original native image")
        actual = strict(whole(transport / "transport.json", bind)[0])
        need(same(actual, terminal["transport"]), "complete actual original transport receipt")
        requests = whole(transport / "requests.frames.bin", bind)[0]
        responses = whole(transport / "responses.frames.bin", bind)[0]
        req, res = reader.frames(requests, b"HTOWNR01"), reader.frames(responses, b"HTOWNS01", response=True)
        need(same(req, terminal["complete_request_frames"]) and same(res, terminal["complete_response_frames"])
             and len(req) == len(res) == actual["frames"], "all complete original frames, including duplicates")
        rows = [dict(frame=i+1, pid=launch["pid"], response_bytes=r["body_bytes"], stdin_open=True)
                for i, r in enumerate(res)]
        need(same(rows, actual["rows"]) and type(actual["pid"]) is int and actual["pid"] == actual_birth["pid"]
             and type(actual["exit_code"]) is int and actual["exit_code"] == 0
             and actual["executable_sha256"] == IMAGE and actual["responses_before_stdin_eof"] is True,
             "exact original process/rows/terminal")
        simulated_session = types.SimpleNamespace(pid=actual["pid"], frames=actual["frames"],
            exit_code=actual["exit_code"], rows=actual["rows"], directory=transport,
            executable=Path(launch["image"]["path"]), input=None, output=None, stderr=None,
            requests=types.SimpleNamespace(closed=True), responses=types.SimpleNamespace(closed=True))
        recomputed = _terminal(types.SimpleNamespace(s=simulated_session), kind, reader, bind)
        need(same(recomputed, terminal), "every complete original transport, EOF, stream and source field independently reconstructed")
        finishes.append(finished)
    details, counts = _classified(requests, reader, classify_session_body)
    expected = dict(pid=actual_birth["pid"], start_ticks=actual_birth["start_ticks"],
                    image_sha256=IMAGE, exit_code=0, minimum_entry_calls=sum(counts.values()),
                    wire_sha256_counts=counts)
    return dict(kind=kind, transport_directory=str(transport), launch=launch, birth_file=birth_file,
                original_finishes=finishes, complete_frames=details, expected_native_process=expected,
                expected_population_from_original_report=True, hardware_trace_used=False)

def _original_capture_source(kind, report, bind):
    data, fixed = basis(bind)
    selected = data["capturing"][kind]
    records = report["inputs"]
    need(type(records) is dict and records, "complete original archived input ledger")
    required = {selected["native_sha256"], resource(bind).PROTOCOL_SHA, resource(bind).CLIENT_SHA}
    found = {}
    for name, row in records.items():
        if row.get("sha256") not in required:
            continue
        raw, actual = whole(name, bind, row["sha256"])
        need(type(row["bytes"]) is int and row["bytes"] == len(raw)
             and type(row["mode"]) is int and row["mode"] == actual["mode"], "complete original source row")
        if "identity" in row:
            st = Path(name).stat()
            physical = [st.st_dev, st.st_ino, st.st_size, st.st_mode, st.st_mtime_ns, st.st_ctime_ns]
            need(same(physical, row["identity"]), "original exact physical source identity")
        found.setdefault(row["sha256"], []).append(actual)
    need(set(found) == required, "fixed complete CapturingSession, protocol and client actually bound")
    native_raw = whole(found[selected["native_sha256"]][0]["path"], bind)[0]
    need(native_raw == selected["native_text"].encode(), "whole fixed original capture producer")
    return dict(basis=fixed, complete_loaded_sources=found,
                unchanged_original_live_proc_birth=True, no_added_session_wrapper=True)

def original_capturing_session(kind, folder, case, bind, classify_session_body):
    rawdir = Path(folder) / "raw"
    reader = resource(bind)
    raw, receipt_file = whole(rawdir / "transport.json", bind)
    receipt = strict(raw)
    fields = {"schema", "pid", "start_ticks", "frames", "exit_code", "actual_proc_exe_sha256",
        "selected_native_sha256", "stdout_EOF", "stderr_EOF", "stderr_bytes", "stderr_sha256",
        "extra_stdout_bytes", "extra_stdout_sha256", "forced_cleanup", "errors", "request_stream_sha256",
        "response_stream_sha256", "status", "selected_image_unchanged"}
    need(set(receipt) == fields and receipt["schema"] == "heptatorch.f64.tensor-actual-transport.v1"
         and receipt["status"] == "PASS", "complete original CapturingSession receipt")
    need(all(type(receipt[k]) is int for k in ("pid", "start_ticks", "frames", "exit_code", "stderr_bytes", "extra_stdout_bytes"))
         and receipt["pid"] > 0 and receipt["start_ticks"] > 0 and receipt["frames"] > 0
         and receipt["exit_code"] == receipt["stderr_bytes"] == receipt["extra_stdout_bytes"] == 0,
         "strict original actual identity and clean terminal")
    need(receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["selected_image_unchanged"] is True and receipt["forced_cleanup"] is False
         and receipt["errors"] == [] and receipt["actual_proc_exe_sha256"] == receipt["selected_native_sha256"] == IMAGE,
         "actual complete original mapped image, birth and two-stream EOF")
    need(case["status"] == "PASS" and case["error"] is None and case["native_started"] is True
         and type(case["frames"]) is int and case["frames"] == receipt["frames"]
         and same(case["transport"], receipt), "whole original case and actual transport agree")
    files = dict(transport=receipt_file)
    for name, key in (("stderr.bin", "stderr"), ("extra-stdout-after-frames.bin", "extra_stdout")):
        body, files[key] = whole(rawdir / name, bind, receipt[key+"_sha256"])
        need(body == b"", "complete original empty trailing streams")
    requests, files["requests"] = whole(rawdir / "requests.frames.bin", bind, receipt["request_stream_sha256"])
    responses, files["responses"] = whole(rawdir / "responses.frames.bin", bind, receipt["response_stream_sha256"])
    req, res = reader.frames(requests, b"HTOWNR01"), reader.frames(responses, b"HTOWNS01", response=True)
    intents_raw, files["intents"] = whole(rawdir / "request-intents.jsonl", bind)
    need(not intents_raw or intents_raw.endswith(b"\n"), "complete original intent JSONL EOF")
    intents = [strict(line) for line in intents_raw.splitlines()]
    expected = [dict(frame=row["frame"], intended_bytes=row["framed_bytes"], intended_sha256=row["framed_sha256"]) for row in req]
    need(same(intents, expected) and len(req) == len(res) == receipt["frames"],
         "all original request intents, actual writes, responses and duplicate occurrences")
    details, counts = _classified(requests, reader, classify_session_body)
    process = dict(pid=receipt["pid"], start_ticks=receipt["start_ticks"], image_sha256=IMAGE, exit_code=0,
                   minimum_entry_calls=sum(counts.values()), wire_sha256_counts=counts)
    return dict(kind=kind, transport_directory=str(rawdir), original_transport=receipt,
                files=files, complete_request_frames=req, complete_response_frames=res,
                complete_classifications=details, complete_original_intents=intents,
                expected_native_process=process, independent_birth_from_original_capture=True,
                identity_from_hardware_trace=False)

class Inputs:
    """No payload cache; every comparison rereads all whole input bytes."""
    def __init__(self, checked, bind):
        need(type(checked) is dict, "original complete qualification checked_inputs")
        self.checked, self.bind, self.rows, self.physical = checked, bind, {}, {}
    def read(self, path, pin=None):
        path = Path(path).absolute()
        raw, row = whole(path, self.bind, pin)
        key = str(path)
        if key in self.checked:
            expected = self.checked[key]
            for name in ("bytes", "sha256", "mode"):
                need(name in expected and type(expected[name]) is type(row[name])
                     and expected[name] == row[name], "full original qualification input row")
        if key in self.rows:
            need(same(self.rows[key], row), "same complete input across all rereads")
        st = path.stat()
        physical = [st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_nlink]
        if key in self.physical:
            need(same(physical, self.physical[key]), "same current physical input across all rereads")
        self.rows[key], self.physical[key] = row, physical
        return raw
    def json(self, path, pin=None):
        return strict(self.read(path, pin))
    def recheck(self):
        for name, row in list(self.rows.items()):
            self.read(name, row["sha256"])

def _child_reports(inputs, folder, rows, count):
    need(type(rows) is list and len(rows) == count
         and all(type(row.get("index")) is int for row in rows)
         and sorted(row["index"] for row in rows) == list(range(count)),
         "every fixed original case index exactly once")
    paths = []
    for row in rows:
        need(row["status"] == "PASS", "every original case passed")
        child = folder / ("case-%02d" % row["index"])
        complete = inputs.json(child / "report.json")
        need(all(key in complete and same(complete[key], value) for key, value in row.items()),
             "whole recorded original case fields match actual case report")
        paths.append(child / "raw")
    return paths

def original_plan(kind, directory, report, inputs):
    """Use fixed original report/recipe paths, never capture discovery."""
    paths, evidence = [], {}
    if kind in ("half47", "f64_48"):
        need(report["status"] == "PASS" and report["native_executed"] is True
             and report["all_inputs_unchanged"] is True and report["native_children"] == COUNTS[kind]
             and type(report["native_children"]) is int, "complete original archived numeric population")
        numeric, boundary = (26, 16) if kind == "half47" else (33, 12)
        plans = [("numeric_groups", ["numeric-%02d" % i for i in range(numeric)]),
                 ("boundary_cases", ["boundary-%02d" % i for i in range(boundary)]),
                 ("entry_groups", ["entry-00"]),
                 ("allocation_controls", ["allocation-%02d" % i for i in range(4)] if kind == "half47" else [
                     "allocation-cast", "allocation-binary"])]
        cases = []
        for name, names in plans:
            rows = report[name]
            need(type(rows) is list and len(rows) == len(names), "complete fixed original category")
            for row, relative in zip(rows, names):
                case = inputs.json(directory / relative / "report.json")
                need(same(row, case), "all original case report fields unchanged")
                paths.append(directory / relative / "raw")
                cases.append(case)
        evidence.update(cases=cases, original_capture_sources=_original_capture_source(kind, report, inputs.read))
    elif kind == "original76":
        suites = [("view26", 26), ("scalar32", 32), ("view14", 14), ("input4", 4)]
        need([(row["name"], row["expected_cases"]) for row in report["native_suites"]] == suites
             and report["status"] == "PASS" and report["native_executed"] is True
             and report["cases"] == report["passed_cases"] == 76 and report["failed_cases"] == 0,
             "all four complete original76 suites")
        for row, (name, count) in zip(report["native_suites"], suites):
            inner = inputs.json(directory / name / "report.json", row["report_sha256"])
            need(inner["status"] == "PASS" and inner["all_inputs_unchanged"] is True
                 and inner["cases"] == inner["passed_cases"] == count and inner["failed_cases"] == 0,
                 "whole original76 inner report")
            paths += _child_reports(inputs, directory / name, inner["rows"], count)
    elif kind == "sum32":
        need(report["status"] == "PASS" and report["case_count"] == report["passed"] == 32
             and report["failed"] == report["blocked"] == 0 and report["all_inputs_unchanged"] is True,
             "complete original Sum32")
        paths += _child_reports(inputs, directory, report["cases"], 32)
    elif kind == "asstrided16":
        need(report["status"] == "PASS" or report["status"].startswith("PASS_"), "original AsStrided gate passed")
        for name, count in (("copy4", 4), ("reduction4", 4), ("lanes2", 2), ("branches6", 6)):
            worker = inputs.json(directory / name / "worker.json")
            need(worker["status"] == "PASS_ORIGINAL_REPLAY" and worker["native_executed"] is True
                 and worker["all_inputs_unchanged"] is True and worker["cases"] == count,
                 "complete original AsStrided worker")
            inner = inputs.json(directory / name / "actual/report.json")
            need(inner["status"] == "PASS" and inner["cases"] == inner["passed"] == count and inner["failed"] == 0,
                 "complete original AsStrided comparisons")
            paths += _child_reports(inputs, directory / name / "actual", inner["rows"], count)
    else:
        need(kind in ("bool27", "integral24", "sum_f32_17"), "one complete historical observer suite")
        recorded = report["transport"]
        need(type(recorded["children"]) is int and recorded["children"] == COUNTS[kind]
             and len(recorded["rows"]) == COUNTS[kind]
             and recorded["all_exit_zero"] is True and recorded["all_stdout_eof"] is True
             and recorded["all_stderr_eof"] is True and recorded["complete_owner_boundaries"] is True,
             "whole original independent transport census")
        base = directory if kind == "sum_f32_17" else directory / "original"
        for row in recorded["rows"]:
            relative = Path(row["path"])
            need(not relative.is_absolute() and ".." not in relative.parts
                 and relative.name == "transport.json" and relative.parent.name == "raw",
                 "original native transport is inside its actual suite")
            if kind == "sum_f32_17":
                need(relative.parts[0] in ("original", "extension"), "actual 31+2 F32 populations only")
            path = base / relative
            raw = inputs.read(path, row["sha256"])
            receipt = strict(raw)
            need(type(row["frames"]) is int and row["frames"] == receipt["frames"]
                 and row["pid"] == receipt["pid"] and type(row["pid"]) is int,
                 "original report independently binds actual PID and every frame")
            paths.append(path.parent)
        need(sum(inputs.json(path / "transport.json")["frames"] for path in paths) == recorded["frames"],
             "complete original transport frame denominator")
        if kind == "sum_f32_17":
            need(sum(p.is_relative_to(directory / "original") for p in paths) == 31
                 and sum(p.is_relative_to(directory / "extension") for p in paths) == 2,
                 "retain 31 original including expected failures plus two explicit extensions")
    need(len(paths) == COUNTS[kind] and len(set(map(str, paths))) == len(paths), "fixed complete independent native population")
    for path in paths:
        need(path.resolve(strict=True) == path and path.is_relative_to(directory), "canonical original raw population")
    actual = {str(p) for p in directory.rglob("transport.json") if p.parent.name == "raw"}
    need(actual == {str(p / "transport.json") for p in paths},
         "no actual raw transport omitted or supplemented by historical archive copies")
    return paths, evidence

def readback_population(repository, native_root, complete_qualification, bind, classify_session_body):
    """Complete eight-group identities after the unchanged original35 reader."""
    repository, native_root = Path(repository).absolute(), Path(native_root).absolute()
    need(repository.resolve(strict=True) == repository and native_root.resolve(strict=True) == native_root,
         "canonical original repository and actual complete native output")
    qualification = complete_qualification
    need(type(qualification) is dict and qualification["status"] == "PASS_CURRENT_RUNTIME_FOCUSED"
         and qualification["all_suites_executed"] is True and qualification["all_inputs_unchanged"] is True
         and qualification["input_recheck_errors"] == [] and qualification["executed_cases_total"] == 16365,
         "the complete unchanged numerical/Owner reader is independently mandatory")
    inputs = Inputs(qualification["checked_inputs"], bind)
    own = {str(p):inputs.read(p) for p in source_paths()}
    classifier, _ = loaded(source_paths()[3], CLASSIFIER_SHA, "archive8_fixed_entry_classifier", inputs.read)
    inputs.read(source_paths()[4], CLASSIFIER_BASIS_SHA)
    reader = resource(inputs.read)
    need(isinstance(classify_session_body, types.FunctionType)
         and reader.code_identity(classify_session_body.__code__) == reader.code_identity(classifier.classify_session_body.__code__)
         and sha(inputs.read(Path(classify_session_body.__globals__["__file__"]))) == CLASSIFIER_SHA,
         "exact source-bound classifier, not trace-derived expected frames")
    config = inputs.json(repository / "tools/current_runtime/successor_admission/run-config.json")
    record = config["archived_process_sources"]
    policy_path = repository / record["policy"]
    policy = inputs.json(policy_path, record["policy_sha256"])
    need(policy["schema"] == SCHEMA and policy["native_sha256"] == IMAGE
         and policy["groups"] == list(GROUPS), "complete frozen archive population policy")
    capture = Path(policy["capture_root"])
    need(capture.is_absolute() and capture.resolve(strict=True) == capture and not capture.is_relative_to(repository),
         "actual separate archive capture root")
    groups, all_processes, seen = {}, [], set()
    suite_rows = {row["name"]:row for row in qualification["suites"]}
    need(len(suite_rows) == len(qualification["suites"]) == 35, "all original suite names exactly once")
    for kind in GROUPS:
        row = suite_rows[kind]
        need(row["status"] == "PASS" and row["qualified"] is True, "original required suite qualifies")
        report_row = row["original_report"]
        path = native_root / report_row["path"]
        need(path == native_root / kind / "report.json", "exact original suite report route")
        raw = inputs.read(path, report_row["sha256"])
        need(type(report_row["bytes"]) is int and len(raw) == report_row["bytes"], "whole original suite report bytes")
        report = strict(raw)
        need(report["native_sha256"] == IMAGE, "same actual cold native image for every archived group")
        paths, plan = original_plan(kind, native_root / kind, report, inputs)
        proofs = []
        if kind in ("half47", "f64_48"):
            for directory, case in zip(paths, plan["cases"]):
                proofs.append(original_capturing_session(kind, directory.parent, case, inputs.read, classify_session_body))
            plan = dict(original_capture_sources=plan["original_capture_sources"], original_case_count=len(paths))
        else:
            group = capture / kind
            need(group.resolve(strict=True) == group and group.is_dir(), "actual canonical independent group capture")
            expected_keys = {sha(str(path).encode()) for path in paths}
            need({p.name for p in group.iterdir()} == expected_keys, "all attempts bidirectionally equal original report population")
            for directory in paths:
                proofs.append(readback_capture(group / sha(str(directory).encode()), kind=kind,
                    original_transport=directory, bind=inputs.read, classify_session_body=classify_session_body))
        expected = [proof["expected_native_process"] for proof in proofs]
        for process in expected:
            key = (process["pid"], process["start_ticks"])
            need(key not in seen, "each actual native birth belongs to exactly one original archived population")
            seen.add(key); all_processes.append(process)
        groups[kind] = dict(expected_native_processes=expected, original_report=inputs.rows[str(path)],
             required_original_native_processes=COUNTS[kind], original_transport_directories=list(map(str, paths)),
             source_and_original_plan=plan, complete_process_proofs=proofs,
             expected_population_from_capture_directory=False, hardware_trace_used_for_expectations=False)
    need(set(p.name for p in capture.iterdir()) == {"policy.json", *OBSERVERS},
         "no extra or missing archive capture group")
    actual_policy = inputs.json(capture / "policy.json")
    data, basis_record = basis(inputs.read)
    need(same(actual_policy, dict(schema=SCHEMA, producer=whole(__file__, inputs.read)[1], basis=basis_record,
         image_sha256=IMAGE, groups=list(OBSERVERS), hardware_trace_used=False)), "actual capture producer source contract")
    need(len(all_processes) == sum(COUNTS.values()) == 317, "all eight original native process populations")
    inputs.recheck()
    return dict(schema=SCHEMA, status="PASS_COMPLETE_EIGHT_ARCHIVED_PROCESS_POPULATIONS",
         groups=groups, expected_native_processes=all_processes, source_inputs=inputs.rows,
         all_original_inputs_unchanged=True, native_processes=len(all_processes),
         all_raw_frame_occurrences_preserved=True, expected_population_from_original_qualification=True,
         original_numerical_reader_required=True, hardware_trace_used_for_identity=False,
         hardware_family_qualification_granted=False, original35_qualified=False)

if __name__ == "__main__":
    raise SystemExit(original_main())
