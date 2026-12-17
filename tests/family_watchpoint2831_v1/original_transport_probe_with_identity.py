#!/usr/bin/env python3
"""Exercise six actual frames with the complete original OwnerSession transport.

This is a monitor integration probe. It is not original35, does not replace its
Owner readers, and does not establish a source-family noninterference theorem.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

NATIVE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
CLIENT = "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
PROTOCOL = "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--wire-directory", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    binary, directory, output = args.binary.resolve(), args.wire_directory.resolve(), args.output.resolve()
    assert not output.exists()
    paths = [binary, directory / "owner_client.py", directory / "protocol.py", Path(__file__).resolve()]
    before = {str(p): identity(p.read_bytes()) for p in paths}
    assert before[str(binary)] == dict(bytes=10674176, sha256=NATIVE)
    assert before[str(directory / "owner_client.py")]["sha256"] == CLIENT
    assert before[str(directory / "protocol.py")]["sha256"] == PROTOCOL
    output.mkdir(parents=True)
    spec = importlib.util.spec_from_file_location("original2831_monitor_probe_protocol", directory / "protocol.py")
    wire = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wire)
    rows, owners = [], []
    session = wire.Session(binary, directory=output / "original-transport")
    birth_stat = Path(f"/proc/{session.pid}/stat").read_bytes()
    birth_fields = birth_stat.decode().rsplit(")", 1)[1].split()
    native_birth = dict(pid=session.pid, start_ticks=int(birth_fields[19]), image_sha256=NATIVE)
    (output / "native-birth-stat.txt").write_bytes(birth_stat)
    failure, finish_failure = None, None

    def observe(label):
        value = session.owner()
        raw = value["bytes"]
        digest = identity(raw)
        path = output / ("owner-%02d.bin.gz" % len(owners))
        compressed = gzip.compress(raw, 9, mtime=0)
        path.write_bytes(compressed)
        assert gzip.decompress(path.read_bytes()) == raw
        family = struct.unpack_from("<Q", raw, 4088)[0] if raw else None
        assert not raw or len(raw) >= 4096
        assert family in (None, 0), (label, family)
        row = dict(label=label, pid=session.pid, pointer=value["pointer"], length=value["length"],
                   live=value["live"], family_word=family, raw=digest,
                   preserved_gzip=dict(path=str(path), **identity(compressed)))
        owners.append(row)
        return row

    def execute(label, commands):
        previous = observe(label + ":before")
        result = session.run(commands)
        following = observe(label + ":after")
        rows.append(dict(label=label, frame=session.frames,
                         opcodes=[x[0] for x in commands],
                         records=[dict(opcode=x["opcode"], value=x["value"], payload_hex=x["payload"].hex())
                                  for x in result], before=previous["raw"], after=following["raw"]))
        return result

    try:
        assert execute("empty-initial", []) == []
        records = execute("create-literal-F32", [wire.full((2,), 1.5)])
        token = records[0]["value"]
        assert token > 0 and not records[0]["payload"]
        metadata = wire.meta(execute("read-complete-metadata", [(13, token)])[0])
        assert metadata["rank"] == 1 and metadata["numel"] == 2 and metadata["shape"] == [2, 0, 0, 0]
        assert metadata["requires_grad"] == 0 and metadata["storage_offset"] == 0
        payload = execute("read-literal-F32-bytes", [(39, token, 0, 2)])[0]
        assert payload["value"] == 2 and payload["payload"] == bytes.fromhex("0000c03f0000c03f")
        execute("drop-public-tensor", [(41, token)])
        assert execute("empty-after-drop", []) == []
    except BaseException as error:
        failure = repr(error)
    finally:
        try:
            session.finish()
        except BaseException as error:
            finish_failure = repr(error)
        after = {str(p): identity(p.read_bytes()) for p in paths}
        report = dict(schema="heptatorch.actual2831.original_transport_monitor_probe.v1",
                      status="PASS_SIX_FRAME_ORIGINAL_TRANSPORT_PROBE_ONLY" if failure is None and finish_failure is None
                             and before == after and len(rows) == 6 else "FAIL",
                      inputs_before=before, inputs_after=after, all_input_bytes_unchanged=before == after,
                      frames=session.frames, native_pid=session.pid, native_exit_code=session.exit_code,
                      requests=rows, complete_owner_byte_observations=owners,
                      error=failure, finish_error=finish_failure,
                      original_transport_unchanged=True, original_numeric_suites_executed=False,
                      complete_original35_qualified=False, internal_write_trace_evidence_required_separately=True)
        report["native_process_identity"] = dict(native_birth, exit_code=session.exit_code)
        report["native_process_identity_source"] = "independent live original Session PID /proc stat"
        (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    assert report["status"] == "PASS_SIX_FRAME_ORIGINAL_TRANSPORT_PROBE_ONLY", report
    print(json.dumps({k: report[k] for k in ("status", "frames", "native_pid", "native_exit_code")}, sort_keys=True))


if __name__ == "__main__":
    main()
