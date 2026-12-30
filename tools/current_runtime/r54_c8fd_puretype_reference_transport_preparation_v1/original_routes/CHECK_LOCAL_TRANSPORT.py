import ast
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import tempfile

HERE = Path(__file__).resolve().parent


def module(name):
    path = HERE / name
    raw = path.read_bytes()
    ast.parse(raw)
    spec = importlib.util.spec_from_file_location(name.replace(".", "_"), path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value, {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


S, sender_pin = module("SEND_ORIGINAL_REFERENCE.py")
T, transfer_pin = module("TRANSFER_ORIGINAL_REFERENCE.py")
RESULTS = []


def check(ok, label):
    if not ok:
        raise AssertionError(label)


def source_row(path):
    st = path.stat()
    return {"host": "local-fixture-only", "path": str(path), "bytes": st.st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "version": S.read_version(st), "mode": stat.S_IMODE(st.st_mode),
            "uid": st.st_uid, "gid": st.st_gid, "link_count": 1}


def reject(label, action, invariant=lambda: True):
    try:
        action()
    except (ValueError, OSError, KeyError, TypeError) as exc:
        check(invariant(), label + " preserves destination")
        RESULTS.append({"name": label, "rejected": True, "error_type": type(exc).__name__, "error": str(exc)})
        return
    raise AssertionError(label + " unexpectedly accepted")


with tempfile.TemporaryDirectory(prefix="r54-reference-local-") as temp:
    base = Path(temp)
    data = bytes(range(256)) * 1067 + b"\x00\xff\x80lossless-raw-end\x00"
    original = base / "original.bin"
    original.write_bytes(data)
    expected = source_row(original)
    out = io.BytesIO()
    receipt = S.send_original(expected, out)
    check(out.getvalue() == data, "two-pass source all raw bytes")
    check(receipt["first_complete_read"] == receipt["second_complete_stream"], "two-pass equal source")
    RESULTS.append({"name": "complete raw source two-pass local fixture", "passed": True,
                    "bytes": len(data), "sha256": expected["sha256"]})

    for field, changed in [("bytes", len(data) + 1), ("sha256", "0" * 64), ("version", "0:0:0:0:0"), ("mode", 0), ("uid", expected["uid"] + 1), ("link_count", 2)]:
        q = dict(expected, **{field: changed})
        sink = io.BytesIO()
        reject("source wrong " + field, lambda q=q, sink=sink: S.send_original(q, sink), lambda sink=sink: sink.getvalue() == b"")
    link = base / "source-link.bin"
    os.link(original, link)
    reject("source hard link", lambda: S.send_original(expected, io.BytesIO()))
    link.unlink()
    expected = source_row(original)
    symlink = base / "source-symlink.bin"
    symlink.symlink_to(original)
    q = dict(expected, path=str(symlink))
    reject("source symlink", lambda: S.send_original(q, io.BytesIO()))

    class MutatingWriter(io.BytesIO):
        def __init__(self, swap=False):
            super().__init__()
            self.done = False
            self.swap = swap
        def write(self, block):
            if not self.done:
                self.done = True
                if self.swap:
                    original.rename(base / "old-original.bin")
                    original.write_bytes(data)
                else:
                    changed = bytearray(data)
                    changed[-1] ^= 1
                    original.write_bytes(changed)
            return super().write(block)
    reject("source mutation during second complete pass", lambda: S.send_original(expected, MutatingWriter()))
    original.write_bytes(data)
    expected = source_row(original)
    reject("source same-bytes path replacement during second pass", lambda: S.send_original(expected, MutatingWriter(True)))
    original.write_bytes(data)
    expected = source_row(original)
    class ZeroWriter(io.BytesIO):
        def write(self, block):
            return 0
    reject("source output refused a complete write", lambda: S.send_original(expected, ZeroWriter()))

    root = base / "publish-root"
    root.mkdir()
    stage = base / "publish-stage"
    stage.mkdir()
    partial = stage / "partial.bin"
    partial.write_bytes(data)
    root_fd = T.plain_dir(str(root))
    stage_fd = T.plain_dir(str(stage))
    try:
        target = {"path": str(root / "reference-input/reference.zip"), "bytes": len(data), "sha256": expected["sha256"]}
        result = T.publish_verified(stage_fd, "partial.bin", root_fd, target)
        check((root / "reference-input/reference.zip").read_bytes() == data and not partial.exists(), "no-replace publication is exact")
        check((root / "reference-input/reference.zip").stat().st_nlink == 1, "final single link")
        RESULTS.append({"name": "complete atomic no-replace local publication", "passed": True, "row": target})
        partial.write_bytes(b"foreign")
        reject("existing target directory never overwritten", lambda: T.publish_verified(stage_fd, "partial.bin", root_fd, target), lambda: (root / "reference-input/reference.zip").read_bytes() == data and partial.read_bytes() == b"foreign")
    finally:
        os.close(root_fd)
        os.close(stage_fd)

    for kind in ("wrong_bytes", "symlink", "hard_link"):
        r = base / ("reject-root-" + kind)
        d = base / ("reject-stage-" + kind)
        r.mkdir()
        d.mkdir()
        part = d / "partial"
        if kind == "symlink":
            part.symlink_to(original)
        elif kind == "hard_link":
            os.link(original, part)
        else:
            part.write_bytes(b"wrong")
        rf, df = T.plain_dir(str(r)), T.plain_dir(str(d))
        try:
            reject("destination " + kind, lambda: T.publish_verified(df, "partial", rf, {"path": str(r / "reference-input/reference.zip"), "bytes": len(data), "sha256": expected["sha256"]}), lambda: not (r / "reference-input").exists())
        finally:
            os.close(rf)
            os.close(df)
        if kind == "hard_link":
            part.unlink()
    expected = source_row(original)

    pristine_source = T.SOURCE
    T.SOURCE = expected
    receipt = S.send_original(expected, io.BytesIO())
    receipt_raw = T.enc(receipt)
    check(T.validate_source_receipt(receipt_raw) == receipt, "lossless source receipt relation")
    check(T.strict_json(b'{"x":18446744073709551615}')["x"] == 18446744073709551615, "lossless u64 JSON")
    for label, mutate in [
        ("false EOF", lambda q: q.__setitem__("both_reads_reached_EOF", False)),
        ("wrong source identity", lambda q: q["source"].__setitem__("sha256", "1" * 64)),
        ("missing full first pass", lambda q: q.pop("first_complete_read")),
        ("bad second hash", lambda q: q["second_complete_stream"].__setitem__("sha256", "1" * 64)),
        ("after changed", lambda q: q["after"].__setitem__(1, q["after"][1] + 1)),
        ("rounded timestamp", lambda q: q["before"].__setitem__(3, float(q["before"][3]))),
        ("oracle executed", lambda q: q.__setitem__("oracle_executed", True)),
    ]:
        bad = copy.deepcopy(receipt)
        mutate(bad)
        reject("receipt " + label, lambda bad=bad: T.validate_source_receipt(T.enc(bad)))
    reject("duplicate receipt key", lambda: T.strict_json(b'{"x":1,"x":2}'))
    reject("nonfinite receipt", lambda: T.strict_json(b'{"x":NaN}'))
    T.SOURCE = pristine_source

    called = []
    original_reader = T.read_complete
    def never_read(*args, **kwargs):
        called.append(True)
        raise AssertionError("unbound request reached input IO")
    T.read_complete = never_read
    reject("unbound request before all reads and writes", lambda: T.transfer({"ready": False}), lambda: called == [])
    T.read_complete = original_reader

    # The complete parent path below is a local fixture: only constants/data and
    # Popen are replaced. The sender and transfer functions remain the exact
    # frozen production function objects. No SSH or H process is launched.
    host_root = base / "fixture-host"
    installed = host_root / "installed"
    controls = host_root / "controls"
    installed.mkdir(parents=True)
    controls.mkdir()
    T.H = str(host_root)
    T.ROOT = str(installed)
    T.CONTROLS = str(controls)
    T.OUTPUT = str(host_root / "transfer-output")
    T.SOURCE = expected
    sender_path = controls / "SEND_ORIGINAL_REFERENCE.py"
    sender_path.write_bytes((HERE / "SEND_ORIGINAL_REFERENCE.py").read_bytes())
    controller_path = controls / "TRANSFER_ORIGINAL_REFERENCE.py"
    controller_path.write_bytes((HERE / "TRANSFER_ORIGINAL_REFERENCE.py").read_bytes())
    T.__file__ = str(controller_path)
    T.SENDER = {"path": str(sender_path), **sender_pin}
    T.TARGET = {"path": str(installed / "reference-input/reference.zip"), "bytes": len(data), "sha256": expected["sha256"]}
    installation = {"schema": "r54.c8fd.puretype.complete-control-materialization.v1",
                    "status": "PASS_EXACT_CURRENT_CONTROL_MATERIALIZATION_ONLY",
                    "root": str(installed), "installed_fixed_files": 128, "paired_copies": 2,
                    "all_launches_unbound": True, "every_input_reread": True,
                    "native_executed": False, "full_contract_qualified": False, "registry_changed": False,
                    "python_AST_and_compile": list(range(63)), "files": {str(i): {} for i in range(133)}}
    installation_path = installed / "MATERIALIZATION_REPORT.json"
    installation_path.write_bytes(T.enc(installation))
    q = {"schema": "r54.c8fd.puretype.original-reference-transport-request.v1", "ready": True,
         "controller": {"path": str(controller_path), **transfer_pin}, "sender": T.SENDER,
         "source": expected, "root": T.ROOT,
         "installation_report": {"path": str(installation_path), **T.pin(installation_path.read_bytes())},
         "target": T.TARGET, "output": T.OUTPUT, "resources": T.RESOURCES}
    for label, mutate in [("wrong target", lambda x: x["target"].__setitem__("path", str(base / "foreign"))),
                          ("wrong resource", lambda x: x["resources"].__setitem__("wall_alarm_seconds", 60)),
                          ("missing installed report", lambda x: x.__setitem__("installation_report", None))]:
        bad = copy.deepcopy(q)
        mutate(bad)
        reject("request " + label, lambda bad=bad: T.transfer(bad), lambda: not Path(T.OUTPUT).exists() and not (installed / "reference-input").exists())
    class ExactLocalReader:
        def __init__(self, argv, **kwargs):
            check(argv == T.SSH_ARGV and kwargs["start_new_session"] is True and kwargs["close_fds"] is True, "fixed process route")
            self.kwargs = kwargs
            self.pid = 123456789
            self.returncode = None
        def communicate(self, input=None, timeout=None):
            check(input == sender_path.read_bytes() and timeout == T.RESOURCES["ssh_wait_seconds"], "exact frozen script input")
            with os.fdopen(os.dup(self.kwargs["stdout"]), "wb") as sink:
                remote_receipt = S.send_original(expected, sink)
            os.write(self.kwargs["stderr"], T.enc(remote_receipt))
            self.returncode = 0
            return None, None
        def poll(self):
            return self.returncode
    real_popen = T.subprocess.Popen
    T.subprocess.Popen = ExactLocalReader
    try:
        with __import__("contextlib").redirect_stdout(io.StringIO()):
            actual = T.transfer(q)
        check(actual["status"] == "PASS_COMPLETE_ORIGINAL_REFERENCE_RAW_COPY_ONLY", "full local transport parent success")
        check(Path(T.TARGET["path"]).read_bytes() == data and not (Path(T.OUTPUT) / "ARCHIVE.partial").exists(), "full local exact destination")
        check(len(actual["complete_control_and_installation_rereads"]) == 3 and actual["full_contract_qualified"] is False, "full local transport scope")
        RESULTS.append({"name": "complete parent and original sender local fixture", "passed": True,
                        "source_bytes": len(data), "source_sha256": expected["sha256"],
                        "real_network_process": False, "production_functions_unchanged": True,
                        "complete_input_rereads": 3})
    finally:
        T.subprocess.Popen = real_popen

report = {"schema": "r54.c8fd.puretype.reference-transport-local-checks.v1",
          "status": "PASS_LOCAL_TRANSPORT_CONTROLS_ONLY", "source_sender": sender_pin,
          "controller": transfer_pin, "results": RESULTS,
          "positive": sum(x.get("passed") is True for x in RESULTS),
          "negative": sum(x.get("rejected") is True for x in RESULTS),
          "actual_reference_zip_copied": False, "H_process_executed": False,
          "actual_installation_consumed": False, "native_or_oracle_executed": False,
          "actual_ssh_path_tested": False, "full_contract_qualified": False}
(HERE / "LOCAL_CHECKS.json").write_bytes(T.enc(report))
print(json.dumps({"status": report["status"], "positive": report["positive"], "negative": report["negative"]}, sort_keys=True))
