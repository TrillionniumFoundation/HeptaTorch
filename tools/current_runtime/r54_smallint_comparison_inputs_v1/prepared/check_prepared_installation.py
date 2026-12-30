"""Complete local payload checks and a clearly rebased create-only fixture."""
import base64
import copy
import hashlib
import json
import lzma
from pathlib import Path
import subprocess
import sys

BASE = Path(__file__).resolve().parent
OUT = BASE / "installation"


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def namespace(code):
    prefix = code[:code.index("resource.setrlimit")]
    value = {"__name__": "isolated_local_installer_validation", "__file__": str(OUT / "INSTALL.py")}
    exec(compile(prefix, str(OUT / "INSTALL.py"), "exec"), value)
    return value


def encoded(raw, ns):
    compressed = lzma.compress(raw, format=lzma.FORMAT_XZ, preset=6)
    transport = enc({"schema": "r54.smallint-classify.comparison-source-transport.v1", "encoding": "xz+base64",
                     "data_base64": base64.b64encode(compressed).decode()})
    ns["FIXED"]["manifest"], ns["FIXED"]["compressed"], ns["FIXED"]["transport"] = pin(raw), pin(compressed), pin(transport)
    return transport


def main():
    code = (OUT / "INSTALL.py").read_text()
    raw = (OUT / "REQUEST.json").read_bytes()
    ns = namespace(code)
    manifest_raw, q = ns["unpack_transport"](raw)
    assert manifest_raw == (OUT / "COMPLETE_SOURCE_BUNDLE.json").read_bytes()
    files, syntax, steps = ns["checked_files"](q)
    assert len(files) == 92 and steps == 17
    outcomes = []

    def reject(name, mutation, expected):
        local = namespace(code)
        try:
            changed = mutation(local)
            decoded, bundle = local["unpack_transport"](changed)
            local["checked_files"](bundle)
        except (ValueError, AssertionError, lzma.LZMAError, UnicodeError, SyntaxError, KeyError) as exc:
            message = str(exc)
            assert expected in message, (name, expected, message)
            outcomes.append({"name": name, "rejected": True, "error_type": type(exc).__name__, "error": message,
                             "expected_error_fragment": expected})
        else:
            raise AssertionError((name, "not rejected"))

    reject("truncated_transport", lambda ns: raw[:-1], "entire fixed compressed transport")
    reject("transport_trailing_bytes", lambda ns: raw + b"\n", "entire fixed compressed transport")

    def changed_transport(ns, mutate):
        t = json.loads(raw); mutate(t); result = enc(t); ns["FIXED"]["transport"] = pin(result); return result

    reject("invalid_base64", lambda ns: changed_transport(ns, lambda t: t.update(data_base64="!")), "Only base64")
    reject("extra_transport_member", lambda ns: changed_transport(ns, lambda t: t.update(unlisted=0)), "closed compressed transport")

    def changed_xz(ns, append=False):
        t = json.loads(raw); c = base64.b64decode(t["data_base64"])
        c = c + c if append else c[:-1]
        t["data_base64"] = base64.b64encode(c).decode()
        result = enc(t); ns["FIXED"]["compressed"], ns["FIXED"]["transport"] = pin(c), pin(result)
        return result

    reject("truncated_original_xz", changed_xz, "complete bounded XZ")
    reject("second_xz_stream", lambda ns: changed_xz(ns, True), "complete bounded XZ")

    def changed_manifest(ns, mutation):
        bundle = copy.deepcopy(q); mutation(bundle); return encoded(enc(bundle), ns)

    reject("wrong_root", lambda ns: changed_manifest(ns, lambda b: b.update(root=b["root"] + "-other")), "closed fixed source bundle")
    reject("missing_member", lambda ns: changed_manifest(ns, lambda b: b["files"].pop()), "all exact source files")
    reject("duplicate_member", lambda ns: changed_manifest(ns, lambda b: b["files"].__setitem__(1, copy.deepcopy(b["files"][0]))), "exact unique source member")
    reject("unlisted_path", lambda ns: changed_manifest(ns, lambda b: b["files"][0].update(path=b["root"] + "/../escape")), "exact closed destination")
    reject("extra_row_field", lambda ns: changed_manifest(ns, lambda b: b["files"][0].update(extra=1)), "closed whole source row")
    reject("changed_member_bytes", lambda ns: changed_manifest(ns, lambda b: b["files"][0].update(whole_utf8=b["files"][0]["whole_utf8"] + "\n")), "whole source pin")

    def duplicate_key(ns):
        bad = manifest_raw.replace(b'{\n', b'{\n  "schema": "duplicate",\n', 1)
        return encoded(bad, ns)

    reject("duplicate_json_key", duplicate_key, "unique JSON key")
    reject("non_utf8_decoded", lambda ns: encoded(b'\xff', ns), "utf-8")

    def expanded(ns):
        previous = ns["FIXED"]["manifest"]
        result = encoded(manifest_raw + b"\n", ns)
        ns["FIXED"]["manifest"] = previous
        return result

    reject("decoded_size_exceeds_declared", expanded, "complete bounded XZ")

    local_root = BASE / "local-create-only-fixture-v1"
    assert not local_root.exists()
    local_q = copy.deepcopy(q); local_q["root"] = str(local_root)
    for row in local_q["files"]:
        row["path"] = str(local_root / row["name"])
    local_ns = namespace(code)
    local_ns["FIXED"]["root"] = str(local_root)
    local_transport = encoded(enc(local_q), local_ns)
    fixed_line = next(line for line in code.splitlines() if line.startswith("FIXED="))
    replacement = "FIXED=json.loads(" + repr(json.dumps(local_ns["FIXED"], sort_keys=True, separators=(",", ":"))) + ")"
    assert code.count(fixed_line) == 1
    fixture = code.replace(fixed_line, replacement, 1)
    assert fixture.replace(replacement, fixed_line, 1) == code
    (OUT / "LOCAL_FIXTURE_CONTROLLER.py").write_text(fixture)
    (OUT / "LOCAL_FIXTURE_REQUEST.json").write_bytes(local_transport)
    completed = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", fixture],
        input=local_transport, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=35, check=False)
    (OUT / "LOCAL_FIXTURE.stdout").write_bytes(completed.stdout)
    (OUT / "LOCAL_FIXTURE.stderr").write_bytes(completed.stderr)
    assert completed.returncode == 0, (completed.returncode, completed.stderr.decode())
    report_raw = (local_root / "MATERIALIZATION_REPORT.json").read_bytes()
    report = json.loads(report_raw)
    assert set(report["files"]) == set(files) and len(report["python_AST_and_compile"]) == len(syntax)
    assert report["complete_route_inverse_steps"] == 17
    for name, source in files.items():
        assert (local_root / name).read_bytes() == source
        assert (local_root / name).lstat().st_nlink == 1 and (local_root / name).stat().st_mode & 0o777 == 0o400
    assert len(list(p for p in local_root.rglob("*") if p.is_file())) == 96
    failed_again = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", fixture],
        input=local_transport, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=35, check=False)
    assert failed_again.returncode != 0 and b"fresh create-only comparison root" in failed_again.stderr
    for name, source in files.items():
        assert (local_root / name).read_bytes() == source
    outcomes.append({"name": "existing_target_is_refused_without_change", "rejected": True,
                     "exit_code": failed_again.returncode, "stdout": pin(failed_again.stdout), "stderr": pin(failed_again.stderr)})
    (OUT / "LOCAL_EXISTING_TARGET.stdout").write_bytes(failed_again.stdout)
    (OUT / "LOCAL_EXISTING_TARGET.stderr").write_bytes(failed_again.stderr)
    (OUT / "LOCAL_FIXTURE_REBASE_INVERSE.json").write_bytes(enc({
        "schema": "r54.smallint-classify.local-fixture-only.whole-inverse.v1",
        "original_controller": {**pin(code.encode()), "whole_utf8": code},
        "local_controller": {**pin(fixture.encode()), "whole_utf8": fixture},
        "single_fixed_data_edit": {"before_utf8": fixed_line, "after_utf8": replacement},
        "H_controller_unchanged": True, "H_executed": False}))
    result = {"status": "PASS_COMPLETE_LOCAL_INSTALLER_PAYLOAD_AND_CREATE_ONLY_FIXTURE_ONLY",
        "full_production_payload": pin(raw), "full_manifest": pin(manifest_raw),
        "original_controller": pin(code.encode()), "complete_files": len(files), "Python_AST_and_compile": len(syntax),
        "original_files": 66, "complete_source_inputs": 88, "route_inverse_steps": steps,
        "negatives": outcomes, "local_fixture": {"controller": pin(fixture.encode()), "request": pin(local_transport),
            "exit_code": completed.returncode, "stdout": pin(completed.stdout), "stderr": pin(completed.stderr),
            "report": {"path": str(local_root / "MATERIALIZATION_REPORT.json"), **pin(report_raw)}},
        "local_fixture_scope": "Only exact output-root/data pins rebase to an isolated local fixture; all92 file bytes identical",
        "actual_reference_executed": False, "actual_native_executed": False, "H_executed": False,
        "qualification": None}
    (OUT / "LOCAL_VALIDATION_REPORT.json").write_bytes(enc(result))
    print(json.dumps({"status": result["status"], "files": len(files), "syntax": len(syntax), "negatives": len(outcomes)}, sort_keys=True))


if __name__ == "__main__":
    main()
