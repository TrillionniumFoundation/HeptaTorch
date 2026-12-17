#!/usr/bin/env python3
"""Actual original-client controls only: no HIA, Torch, or original35 cases."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "report.json"
REPO = ROOT / "repo"
RESULT = dict(schema="heptatorch.original35.standard-process-controls.v1",
              status="RUNNING", HIA_executed=False, Torch_executed=False,
              original35_executed=False, actual_original_client_children=0,
              actual_original_requests=0, positives=[], negatives=[])


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


def bind(path, expected=None):
    path = Path(path)
    assert path.is_absolute() and path.resolve(strict=True) == path
    before = path.stat()
    assert before.st_nlink == 1
    raw = path.read_bytes()
    after = path.stat()
    assert tuple(getattr(before, k) for k in ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")) == tuple(getattr(after, k) for k in ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns"))
    assert len(raw) == before.st_size and (expected is None or sha(raw) == expected)
    return raw


def refuse(name, action):
    try:
        action()
    except (AssertionError, ValueError, FileNotFoundError) as error:
        RESULT["negatives"].append(dict(name=name, rejected=True, type=type(error).__name__, error=str(error)))
    else:
        raise AssertionError("negative control accepted: " + name)


def mutate(path, transform, check, name):
    old = path.read_bytes()
    try:
        value = json.loads(old)
        transform(value)
        dump(path, value)
        refuse(name, check)
    finally:
        path.write_bytes(old)


def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
    RESULT["python"] = dict(path=sys.executable, version=sys.version)
    helper = load(REPO / "tools/current_runtime/successor_image16_v1/full35_standard_process_identity.py",
                  "actual_standard_original_identity")
    wire = load(REPO / "tests/differentiable_view_native_review/protocol.py", "actual_unchanged_protocol")
    original = wire.Session
    script = "#!" + sys.executable + "\n" + r'''import os,struct
def read(n):
    raw=b""
    while len(raw)<n:
        part=os.read(0,n-len(raw))
        if not part:
            if not raw:return None
            raise RuntimeError("partial frame")
        raw+=part
    return raw
while True:
    head=read(16)
    if head is None:break
    magic,size=struct.unpack("<8sQ",head)
    assert magic==b"HTOWNR01" and 0<=size<=1<<20
    body=read(size)
    assert body is not None and len(body)==size
    response=b"HTORSP03"+struct.pack("<3Q",3,0,0)
    out=b"HTOWNS01"+struct.pack("<Q",len(response))+response
    while out:
        at=os.write(1,out);assert at>0;out=out[at:]
'''
    binary = ROOT / "mock-standard-transport"
    binary.write_text(script)
    binary.chmod(0o755)
    expected_image = sha(binary.read_bytes())
    payloads = [wire.packet([(53,)]), wire.packet([(53,)]), wire.packet([(60, 1729)])]
    captures, transports, children = [], [], []
    proofs = []
    for index in range(2):
        folder = ROOT / ("actual-child-%02d" % index)
        folder.mkdir()
        capture, transport = folder / "identity", folder / "raw"
        session = helper.construct_session(wire, binary, directory=transport, capture_directory=capture,
                                           expected_image_sha256=expected_image, bind=bind)
        RESULT["actual_original_client_children"] += 1
        assert wire.Session is original
        children.append(session.pid)
        for payload in payloads:
            response = session.exchange(payload)
            assert wire.parse(response) == (0, [])
            RESULT["actual_original_requests"] += 1
        session.finish()
        proof = helper.readback(capture, bind)
        assert proof["expected_native_process"]["minimum_entry_calls"] == 3
        assert sorted(proof["expected_native_process"]["wire_sha256_counts"].values()) == [1, 2]
        assert helper.same(proof, helper.readback(capture, bind))
        captures.append(str(capture))
        transports.append(str(transport))
        proofs.append(proof)
    assert children[0] != children[1]
    population = helper.readback_population(captures, transports, bind)
    assert population["complete_native_processes"] == 2
    assert population["complete_original_wire_occurrences"] == 6
    assert helper.same(population, helper.readback_population(captures, transports, bind))
    one = helper.readback_population(captures[:1], transports[:1], bind)
    assert one["complete_native_processes"] == 1
    RESULT["positives"] += ["same original protocol class restored after each actual constructor",
                            "two actual children with original client and complete original finish",
                            "all six original request occurrences, including two identical bodies per child",
                            "complete one-session and two-session independent population readback"]
    capture = Path(captures[0])
    binding = capture / "binding.json"
    check = lambda: helper.readback(capture, bind)
    changes = [
      ("boolean constructor call count", lambda v: v.__setitem__("original_constructor_calls", True)),
      ("class restoration missing", lambda v: v.__setitem__("original_protocol_class_restored", False)),
      ("arguments changed", lambda v: v.__setitem__("original_arguments_forwarded_unchanged", False)),
      ("identity imported from trace", lambda v: v.__setitem__("identity_from_hardware_trace", True)),
      ("wrong complete producer", lambda v: v["producer"].__setitem__("sha256", "0"*64)),
      ("wrong fixed reader", lambda v: v["fixed_identity_reader"].__setitem__("sha256", "0"*64)),
      ("wrong original loaded source", lambda v: v["original_loaded_sources"]["protocol"].__setitem__("sha256", "0"*64)),
      ("wrong original loaded source after", lambda v: v["original_loaded_sources_after"]["protocol"].__setitem__("sha256", "0"*64)),
      ("other actual transport", lambda v: v.__setitem__("transport_directory", transports[1])),
      ("wrong actual executable", lambda v: v.__setitem__("expected_image_sha256", "0"*64)),
    ]
    for name, change in changes:
        mutate(binding, change, check, name)
    extra = capture / "extra.bin"
    extra.write_bytes(b"extra")
    try:
        refuse("unaccounted capture member", check)
    finally:
        extra.unlink()
    saved = binding.read_bytes()
    binding.unlink()
    try:
        refuse("missing complete binding", check)
    finally:
        binding.write_bytes(saved)
    request = Path(transports[0]) / "requests.frames.bin"
    saved = request.read_bytes()
    request.write_bytes(saved[:-1])
    try:
        refuse("truncated original request stream", check)
    finally:
        request.write_bytes(saved)
    terminal = capture / "original-client/sessions/000000/terminal.json"
    mutate(terminal, lambda v: v.__setitem__("original_finish_completed", False), check,
           "incomplete original finish")
    refuse("additional successful child omitted from original population",
           lambda: helper.readback_population(captures, transports[:1], bind))
    refuse("missing original child", lambda: helper.readback_population(captures[:1], transports, bind))
    refuse("duplicate child capture", lambda: helper.readback_population([captures[0]]*2, transports, bind))
    refuse("duplicate original transport", lambda: helper.readback_population(captures, [transports[0]]*2, bind))
    refuse("reordered original population", lambda: helper.readback_population(captures, transports[::-1], bind))
    refuse("empty original population", lambda: helper.readback_population([], [], bind))
    original_run = wire.Session.run
    wire.Session.run = lambda self, commands: None
    try:
        failed_root = ROOT / "changed-loaded-method"
        failed_root.mkdir()
        refuse("changed whole loaded original numerical method",
               lambda: helper.construct_session(wire, binary, directory=failed_root/"raw",
                   capture_directory=failed_root/"identity", expected_image_sha256=expected_image, bind=bind))
        assert not (failed_root/"raw").exists() and not (failed_root/"identity").exists()
    finally:
        wire.Session.run = original_run
    assert not helper.ACTIVE_WIRES and wire.Session is original
    assert helper.same(population, helper.readback_population(captures, transports, bind))
    dump(ROOT / "complete-original-population.json", population)
    dump(ROOT / "complete-one-original-session.json", one)
    RESULT.update(status="PASS_ACTUAL_ORIGINAL_CLIENT_IDENTITY_CONTROLS_ONLY",
                  original_client_sha256=helper.basis(bind)[0].CLIENT_SHA,
                  original_protocol_sha256=helper.basis(bind)[0].PROTOCOL_SHA,
                  producer_sha256=sha(Path(helper.__file__).read_bytes()),
                  actual_child_pids=children,
                  original_request_body_sha256_counts=[p["expected_native_process"]["wire_sha256_counts"] for p in proofs],
                  complete_population_sha256=sha((ROOT/"complete-original-population.json").read_bytes()),
                  complete_population_bytes=(ROOT/"complete-original-population.json").stat().st_size,
                  all_original_methods_restored=True,
                  original35_qualified=False, family_observation_qualified=False)
    assert len(RESULT["negatives"]) == 21
    dump(REPORT, RESULT)
    print(json.dumps({k:RESULT[k] for k in ("status","actual_original_client_children","actual_original_requests","producer_sha256")}, sort_keys=True))
    print(json.dumps(dict(report=str(REPORT),bytes=REPORT.stat().st_size,sha256=sha(REPORT.read_bytes()),
                          positives=len(RESULT["positives"]),negatives=len(RESULT["negatives"])), sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        RESULT.update(status="FAIL", error=traceback.format_exc())
        dump(REPORT, RESULT)
        raise
