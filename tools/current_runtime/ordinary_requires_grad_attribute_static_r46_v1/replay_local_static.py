#!/usr/bin/env python3
"""Replay only the preserved two-context source transform and verifier."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types

STATUS = "PASS_ORDINARY_REQUIRES_GRAD_ATTRIBUTE_PORTABLE_STATIC"

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode("utf-8")

def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def checked_read(path):
    path = Path(path)
    assert not path.is_symlink(), ("symlink", str(path))
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    try:
        before = os.fstat(fd)
        assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read()
        after = os.fstat(fd)
        assert (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) == (
            after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns)
        assert len(raw) == after.st_size
        return raw
    finally:
        os.close(fd)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    options = parser.parse_args()
    package = Path(__file__).resolve().parent
    lock_raw = checked_read(package / "LOCK.json")
    lock = json.loads(lock_raw)
    assert lock["schema"] == "requires-grad-attribute-portable-static-v1"
    assert lock["expected_status"] == STATUS
    expected = lock["members"]
    actual = set()
    for path in package.rglob("*"):
        assert not path.is_symlink(), str(path)
        if path.is_file():
            actual.add(path.relative_to(package).as_posix())
        else:
            assert path.is_dir()
    assert actual == set(expected) | {"LOCK.json"}, ("complete member set", sorted(actual ^ (set(expected) | {"LOCK.json"})))
    data = {}
    for rel, record in expected.items():
        part = Path(rel)
        assert not part.is_absolute() and ".." not in part.parts
        raw = checked_read(package / part)
        assert identity(raw) == {key: record[key] for key in ("bytes", "sha256")}, rel
        assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == record["git_blob"], rel
        data[rel] = raw
    output = Path(options.output).absolute()
    assert not output.exists()
    assert output != package and package not in output.parents and output not in package.parents
    output.mkdir(parents=True, exist_ok=False)
    output = output.resolve()

    def audit(event, args):
        if event in ("subprocess.Popen", "os.system", "os.fork", "os.posix_spawn", "ctypes.dlopen") or event.startswith("socket.") or event.startswith("os.exec"):
            raise RuntimeError("static replay forbids process/network/native execution: " + event)
        if event == "open":
            target, mode = args[0], args[1] or ""
            flags = args[2] if len(args) > 2 else 0
            writing = any(c in mode for c in "wax+") or bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
            if writing:
                assert not isinstance(target, int)
                absolute = Path(os.path.abspath(os.fspath(target)))
                assert output in absolute.parents, ("write outside output", str(absolute))
        if event in ("os.mkdir", "os.remove", "os.rmdir", "os.rename", "os.replace"):
            for target in args[:2] if event in ("os.rename", "os.replace") else args[:1]:
                if isinstance(target, (str, bytes, os.PathLike)):
                    absolute = Path(os.path.abspath(os.fsdecode(target)))
                    assert absolute == output or output in absolute.parents
    sys.addaudithook(audit)

    def load_json(rel):
        return json.loads(data[rel])
    def original(rel):
        return data["original/" + rel]
    manifest = load_json("original/FILES.json")
    assert manifest["count"] == 36 and len(manifest["members"]) == 36
    assert manifest["bytes"] == sum(x["bytes"] for x in manifest["members"].values()) == 1483696
    for rel, record in manifest["members"].items():
        assert identity(original(rel)) == {key: record[key] for key in ("bytes", "sha256")}
    report = load_json("original/REPORT.json")
    handoff = load_json("original/HANDOFF.json")
    source_status = "PASS_CLIENT_REQUIRES_GRAD_ATTRIBUTE_STATIC_ONLY"
    assert report["status"] == handoff["status"] == source_status
    authority = load_json("ORIGINAL_AUTHORITY.json")
    raw_authority = {}
    for name, record in authority["raw_runtime_files"].items():
        raw = data[record["member"]]
        assert identity(raw) == {key: record[key] for key in ("bytes", "sha256")}
        raw_authority[name] = raw
    assert set(raw_authority) == {"request.json", "started.json", "exit.json", "stdin.bin", "stdout.log", "stderr.log"}
    request = json.loads(raw_authority["request.json"])
    started = json.loads(raw_authority["started.json"])
    terminal = json.loads(raw_authority["exit.json"])
    witness = load_json("authority/exit.witness.json")
    for obj in (request, started, terminal, witness):
        assert obj["job_id"] == authority["job_id"] and obj["launch_nonce"] == authority["launch_nonce"]
    assert witness["exit_sha256"] == identity(raw_authority["exit.json"])["sha256"]
    assert terminal["exit_code"] == 0 and terminal["cancelled"] is False and terminal["timed_out"] is False
    assert terminal["output_complete"] is True and terminal["output_durable"] is True
    assert terminal["terminal_publication_protocol"] == witness["terminal_publication_protocol"] == 1
    for stream in ("stdout", "stderr"):
        count = len(raw_authority[stream + ".log"])
        assert terminal["log_bytes"][stream] == {"seen": count, "stored": count}
        assert terminal["log_errors"][stream] is None and terminal["log_synced"][stream] is True
        assert terminal["log_truncated"][stream] is False
    assert len(raw_authority["stdout.log"]) == 567 and raw_authority["stderr.log"] == b""
    assert raw_authority["stdin.bin"] == original("REQUEST.json")
    assert authority["stdin_alias"] == {"runtime_file": "stdin.bin", "member": "original/REQUEST.json", "same_bytes": True}
    assert request["executable"] == "/usr/bin/python3"
    assert request["args"] == ["-I", "-B", "-S", "-c", original("CONTROLLER.py").decode()]
    assert request["timeout_seconds"] == 1200 and request["memory_max_bytes"] == 4294967296
    assert request["env"] == {} and request["nice"] == 0
    assert request["cwd"] == authority["original_resources"]["cwd"]
    q = json.loads(raw_authority["stdin.bin"])
    assert q["controller"].encode() == original("CONTROLLER.py")
    assert q["transform"].encode() == original("TRANSFORM.py")
    assert q["verifier"].encode() == original("INDEPENDENT_VERIFIER.py")
    assert q["regression"].encode() == original("regression_real_native.py")
    lines = raw_authority["stdout.log"].decode().splitlines()
    assert len(lines) == 1
    result = json.loads(lines[0])
    assert result["status"] == source_status and result["actual_native_regression"] is None
    assert result["added_bytes_each_context"] == 1584
    for name, rel in (("report", "REPORT.json"), ("handoff", "HANDOFF.json")):
        assert {key: result[name][key] for key in ("bytes", "sha256")} == identity(original(rel))

    T = types.ModuleType("original_requires_grad_transform")
    V = types.ModuleType("original_requires_grad_verifier")
    exec(compile(original("TRANSFORM.py"), str(package / "original/TRANSFORM.py"), "exec"), T.__dict__)
    exec(compile(original("INDEPENDENT_VERIFIER.py"), str(package / "original/INDEPENDENT_VERIFIER.py"), "exec"), V.__dict__)
    setter = original("upstream/THPVariable_set_requires_grad.cpp").decode()
    errors = original("upstream/error_messages.h").decode()
    inverse = load_json("original/MAIN_AND_FROZEN4410_EXACT_CLIENT_FORWARD_INVERSES.json")
    assert T.ADDITION == inverse["same_exact_addition"] and len(T.ADDITION.encode()) == 1584
    contexts = {}
    for label, stem in (("current_main", "main-client"), ("frozen4410", "frozen4410-client")):
        before = original(stem + "/before.py").decode()
        after = original(stem + "/after.py").decode()
        assert T.transform(before) == after
        assert T.inverse(after) == before and T.transform(T.inverse(after)) == after
        verified = V.verify(before, after, T.ADDITION, setter, errors)
        assert verified == report["finite_static_results"][label]
        record = inverse[label]
        assert identity(before.encode()) == record["before_identity"]
        assert identity(after.encode()) == record["after_identity"]
        edits = record["exact_edits"]
        assert len(edits) == 1 and edits[0]["before"] == "" and edits[0]["after"] == T.ADDITION
        offset = edits[0]["before_offset"]
        assert offset == edits[0]["after_offset"]
        assert before.encode()[:offset] + T.ADDITION.encode() + before.encode()[offset:] == after.encode()
        assert after.encode()[:offset] + after.encode()[offset + len(T.ADDITION.encode()):] == before.encode()
        contexts[label] = verified
    assert original("client-fragment/heptatorch/_tensor.py") == original("frozen4410-client/after.py")
    membership = load_json("original/SOURCE82_CLIENT14_UNCHANGED_MEMBERSHIP_AND_CLIENT_INVERSE.json")
    assert len(membership["source82_before"]) == len(membership["source82_after"]) == 82
    assert membership["source82_before"] == membership["source82_after"]
    cb, ca = membership["client14_before"], membership["client14_after"]
    assert len(cb) == len(ca) == 14 and set(cb) == set(ca)
    target = "heptatorch/_tensor.py"
    assert all(cb[name] == ca[name] for name in cb if name != target)
    assert {key: cb[target][key] for key in ("bytes", "sha256")} == identity(original("frozen4410-client/before.py"))
    assert {key: ca[target][key] for key in ("bytes", "sha256")} == identity(original("frozen4410-client/after.py"))
    assert len(report["all14_original_limits"]) == 14 and report["all14_original_limits"] == q["limits"]
    assert report["changed_HIA_functions"] == report["changed_HIA_owners"] == []
    for flag in ("source_admission_executed", "compiler_executed", "cold_executed", "native_executed", "Torch_executed", "upstream_method_executed"):
        assert report[flag] is False
    unbound = load_json("original/REAL_NATIVE_REGRESSION_UNBOUND.json")
    assert unbound["status"] == "PREPARED_NOT_EXECUTED"
    assert unbound["finite_case_count_when_actually_run"] == 13
    for field in ("actual_source", "actual_cold", "actual_native_image", "actual_native_image_sha256", "actual_complete_client14_root", "actual_native_regression"):
        assert unbound[field] is None
    local = {
        "status": STATUS,
        "original_status": source_status,
        "lock": identity(lock_raw),
        "verified_payload_members": len(expected),
        "original_members": 36,
        "original_member_bytes": manifest["bytes"],
        "original_full0_authority": {"job_id": authority["job_id"], "launch_nonce": authority["launch_nonce"], "raw_six_files": True, "terminal_witness": True, "stdout_bytes": 567, "stderr_bytes": 0},
        "contexts": contexts,
        "source82_identity_only": True,
        "client14_membership_and_one_client_inverse": True,
        "all96_source_files_reread": False,
        "same_exact_inserted_bytes": 1584,
        "native_regression_cases_prepared": 13,
        "actual_native_regression": None,
        "actual_source": None,
        "actual_cold": None,
        "compiler_or_native_or_Torch_executed": False,
        "original_controller_or_client_or_regression_executed": False,
        "upstream_test_methods_executed": False,
        "new_qualification_count": 0,
    }
    raw = enc(local)
    (output / "REPORT.json").write_bytes(raw)
    print(json.dumps({"status": STATUS, "report": dict(path=str(output / "REPORT.json"), **identity(raw)), "original_members": 36, "contexts": sorted(contexts), "native_regression_executed": False}, sort_keys=True))

if __name__ == "__main__":
    main()
