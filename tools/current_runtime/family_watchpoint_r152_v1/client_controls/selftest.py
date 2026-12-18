"""Own-process IPC contract checks; no native tensor execution or tracing."""
import errno
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import client

CASES = {
    "fragmented": None,
    "maximum_message": None,
    "truncated_header": "complete response framing",
    "truncated_body": "complete response framing",
    "oversized_response": "response length within 4MiB",
    "oversized_request": "request length within 4MiB",
    "trailing_response": "one complete response",
    "duplicate_json_key": "duplicate JSON key",
    "nonfinite_json": "non-finite JSON",
    "false_ack": "explicit successful",
    "integer_ack": "explicit successful",
    "outside_report": "report remains within",
    "wrong_start": "exact ancestor incarnation",
    "wrong_uid": "trace descriptor UID",
    "wrong_source": "exact actual a38",
    "wrong_server_pin": "caller-bound complete server source",
    "descriptor_symlink": "ELOOP",
    "private_mode": "mode0700",
    "report_symlink": "ELOOP",
    "descriptor_changed": "entire immutable descriptor readback",
    "different_peer": "SO_PEERCRED exact ancestor",
    "wrong_native_image": "complete actual running executable",
}
REPORT = b'{"fixture_only":true,"family_invariance_classified":false}\n'


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(path):
    return client.identity(Path(path).read_bytes())


def worker(case, output):
    expected = CASES[case]
    try:
        with client.discover(pin(__file__), timeout_seconds=4) as connection:
            if case == "oversized_request":
                acknowledgement = connection._rpc(dict(op="fixture", padding="x" * client.MAX_MESSAGE))
            elif case == "wrong_native_image":
                child = subprocess.Popen([sys.executable, "-I", "-S", "-B", "-c", "import time; time.sleep(10)"])
                try:
                    row = client.process_identity(child.pid)
                    acknowledgement = connection.register(pid=child.pid, start_ticks=row["start_ticks"],
                        binary_sha256=client.NATIVE_SHA256, source_sha256=client.SOURCE_SHA256,
                        case="transport-fixture-only", session_index=0)
                finally:
                    child.terminate()
                    child.wait(timeout=5)
            else:
                acknowledgement = connection._rpc(dict(op="transport_fixture_only", case=case))
            observation = connection.read_report(acknowledgement, return_bytes=True)
            need(observation["raw"] == REPORT and observation["sha256"] == hashlib.sha256(REPORT).hexdigest(),
                 "complete report bytes and independent digest")
            need(observation["whole_file_readback"] and observation["family_invariance_classified"] is False
                 and observation["native_qualification_granted"] is False, "transport never grants a family proof")
        need(expected is None, "expected a rejection for " + case)
        result = dict(case=case, outcome="ACCEPTED_COMPLETE_FRAGMENTED_PROTOCOL", passed=True)
    except BaseException as error:
        matches = (isinstance(error, OSError) and error.errno == errno.ELOOP) if expected == "ELOOP" else (
            expected is not None and expected in str(error))
        result = dict(case=case, outcome="REJECTED" if matches else "UNEXPECTED_FAILURE",
                      error_type=type(error).__name__, message=str(error), passed=matches)
    print(json.dumps(result, sort_keys=True), flush=True)
    return 0 if result["passed"] else 1


def serve(case, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False, mode=0o700)
    uid = os.getuid()
    base = Path("/tmp/heptatorch-family-watch-r152-%d" % uid)
    base.mkdir(mode=0o700, exist_ok=True)
    row = client.process_identity(os.getpid())
    directory = base / ("%d-%d" % (row["pid"], row["start_ticks"]))
    directory.mkdir(mode=0o700, exist_ok=False)
    descriptor_path = directory / "descriptor.json"
    socket_path = directory / "control.sock"
    session = output / "session"
    session.mkdir(mode=0o700)
    report_path = session / "report.json"
    report_path.write_bytes(REPORT)
    descriptor = dict(schema=client.SCHEMA, source_sha256=client.SOURCE_SHA256,
        native_sha256=client.NATIVE_SHA256, server_source=dict(path=str(Path(__file__).resolve()), **pin(__file__)),
        pid=row["pid"], start_ticks=row["start_ticks"], uid=uid,
        socket=str(socket_path), output=str(output))
    if case == "wrong_start":
        descriptor["start_ticks"] += 1
    elif case == "wrong_uid":
        descriptor["uid"] += 1
    elif case == "wrong_source":
        descriptor["source_sha256"] = "0" * 64
    elif case == "wrong_server_pin":
        descriptor["server_source"]["sha256"] = "0" * 64
    descriptor_path.write_text(json.dumps(descriptor, sort_keys=True) + "\n")
    if case == "descriptor_symlink":
        alternate = directory / "descriptor-original.json"
        descriptor_path.rename(alternate)
        descriptor_path.symlink_to(alternate)
    elif case == "private_mode":
        directory.chmod(0o755)
    elif case == "report_symlink":
        alternate = session / "report-original.json"
        report_path.rename(alternate)
        report_path.symlink_to(alternate)

    def protocol(listener):
        listener.settimeout(1.5)
        try:
            connection, _ = listener.accept()
        except TimeoutError:
            return
        with connection:
            connection.settimeout(2)
            def read_exact(count):
                result = bytearray()
                while len(result) < count:
                    block = connection.recv(count - len(result))
                    if not block:
                        return None
                    result.extend(block)
                return bytes(result)
            header = read_exact(4)
            if header is None:
                return
            length, = struct.unpack("<I", header)
            need(0 < length <= client.MAX_MESSAGE, "own fixture request bound")
            request = read_exact(length)
            need(request is not None and type(json.loads(request)) is dict, "whole fixture request")
            response = dict(ok=True, session_directory=str(session), report_path=str(report_path),
                            fixture_only=True)
            if case == "false_ack":
                response["ok"] = False
            elif case == "integer_ack":
                response["ok"] = 1
            elif case == "outside_report":
                response["report_path"] = str(output / "outside.json")
            if case == "maximum_message":
                response["padding"] = ""
            raw = json.dumps(response, separators=(",", ":")).encode()
            if case == "maximum_message":
                response["padding"] = "x" * (client.MAX_MESSAGE - len(raw))
                raw = json.dumps(response, separators=(",", ":")).encode()
                need(len(raw) == client.MAX_MESSAGE, "exact inclusive4MiB protocol boundary")
            if case == "duplicate_json_key":
                raw = raw[:-1] + b',"ok":true}'
            elif case == "nonfinite_json":
                raw = raw[:-1] + b',"unclassified":NaN}'
            frame = struct.pack("<I", len(raw)) + raw
            if case == "truncated_header":
                frame = frame[:2]
            elif case == "truncated_body":
                frame = frame[:-1]
            elif case == "oversized_response":
                frame = struct.pack("<I", client.MAX_MESSAGE + 1)
            elif case == "trailing_response":
                frame += b"x"
            elif case == "descriptor_changed":
                changed = dict(descriptor, changed_after_connect=True)
                descriptor_path.write_text(json.dumps(changed, sort_keys=True) + "\n")
            step = 7 if case == "fragmented" else 65536
            try:
                for offset in range(0, len(frame), step):
                    connection.sendall(frame[offset:offset + step])
            except BrokenPipeError:
                pass

    listener = None
    delegated = None
    child = None
    try:
        if case == "different_peer":
            reader, writer = os.pipe()
            delegated = os.fork()
            if delegated == 0:
                os.close(reader)
                try:
                    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as own_listener:
                        own_listener.bind(str(socket_path))
                        own_listener.listen(1)
                        os.write(writer, b"1")
                        os.close(writer)
                        protocol(own_listener)
                finally:
                    os._exit(0)
            os.close(writer)
            need(os.read(reader, 1) == b"1", "delegated fixture socket ready")
            os.close(reader)
        else:
            listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            listener.bind(str(socket_path))
            listener.listen(1)
        with (output / "worker.stdout").open("xb") as stdout, (output / "worker.stderr").open("xb") as stderr:
            child = subprocess.Popen([sys.executable, "-I", "-S", "-B", str(Path(__file__).resolve()),
                                      "--worker", case, str(output)], stdout=stdout, stderr=stderr)
            if listener is not None:
                protocol(listener)
            code = child.wait(timeout=8)
        need(code == 0, "fixture worker rejected its intended expectation")
        need((output / "worker.stderr").read_bytes() == b"", "complete fixture worker stderr is empty")
        result = json.loads((output / "worker.stdout").read_bytes())
        need(result["passed"] is True and result["case"] == case, "whole fixture result")
        print(json.dumps(result, sort_keys=True), flush=True)
        return 0
    finally:
        if child is not None and child.poll() is None:
            child.terminate()
            child.wait(timeout=5)
        if listener is not None:
            listener.close()
        if delegated is not None and delegated > 0:
            os.waitpid(delegated, 0)
        shutil.rmtree(directory)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        return worker(sys.argv[2], sys.argv[3])
    if len(sys.argv) > 1 and sys.argv[1] == "--serve":
        return serve(sys.argv[2], sys.argv[3])
    output = HERE / "actual-protocol-controls"
    output.mkdir(exist_ok=False)
    before = {name: pin(HERE / name) for name in ("client.py", "selftest.py")}
    rows = []
    for case in CASES:
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(Path(__file__).resolve()),
                                 "--serve", case, str(output / case)],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
        (output / (case + ".stdout")).write_bytes(result.stdout)
        (output / (case + ".stderr")).write_bytes(result.stderr)
        need(result.returncode == 0 and not result.stderr, "whole fixture " + case + ": " + result.stderr.decode(errors="replace"))
        row = json.loads(result.stdout)
        need(row["case"] == case and row["passed"] is True, "expected exact own-process fixture")
        row.update(stdout=client.identity(result.stdout), stderr=client.identity(result.stderr), exit_code=result.returncode)
        rows.append(row)
    after = {name: pin(HERE / name) for name in before}
    need(before == after, "all frozen transport source unchanged")
    report = dict(schema="heptatorch.family-trace-client.protocol-controls.r152.v1",
                  status="PASS_OWN_PROCESS_IPC_IDENTITY_AND_COMPLETE_FRAMING_CONTROLS",
                  fixtures=rows, fixture_count=len(rows), inputs_before=before, inputs_after=after,
                  actual_tensor_native_executed=False, trace_server_executed=False,
                  ptrace_performed=False, family_invariance_proved=False,
                  original_resource7_qualified=False, original35_qualified=False,
                  public_native_lifecycle_requires_actual_server_execution=True)
    (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=report["status"], fixture_count=len(rows),
                         family_invariance_proved=False), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
