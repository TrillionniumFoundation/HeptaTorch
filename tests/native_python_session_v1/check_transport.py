"""Packet parity and process transport checks; no HIA numerical claims."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bindings/python"))
from heptatorch import (
    NativeError, NativeSession, NativeTimeout, Payload, ProtocolError,
    encode_packet, reference,
)
from heptatorch._native import _parse_response


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


WORKER = r'''
import os,select,struct,sys
from pathlib import Path
mode=Path(__file__).stem
def exact(n):
 b=bytearray()
 while len(b)<n:
  x=os.read(0,n-len(b))
  if not x:return bytes(b)
  b.extend(x)
 return bytes(b)
counter=0
while True:
 h=exact(16)
 if not h:break
 assert len(h)==16 and h[:8]==b"HTOWNR01"
 n=struct.unpack_from("<Q",h,8)[0];body=exact(n);assert len(body)==n
 counter+=1
 if mode=="timeout":
  select.select([0],[],[],30);break
 if mode=="stderr":
  os.write(2,b"unexpected diagnostic");break
 count=struct.unpack_from("<Q",body,8)[0]
 if mode=="refusal"and counter==1:
  response=struct.pack("<8s3Q",b"HTORSP03",3,0,1)
 else:
  response=struct.pack("<8s3Q",b"HTORSP03",3,count,0)
  for i in range(count):
   opcode=struct.unpack_from("<Q",body,32+64*i)[0]
   if mode=="wrong_opcode":opcode+=1
   response+=struct.pack("<4Q",opcode,0,(1<<63)+17,3)+b"xyz"
 header=struct.pack("<8sQ",b"HTOWNS01",len(response))
 if mode=="wrong_magic":header=b"BADMAGIC"+header[8:]
 if mode=="oversize":header=struct.pack("<8sQ",b"HTOWNS01",(1<<20)+1)
 if mode=="eof":
  os.write(1,header[:7]);break
 wire=header+response
 for i in range(0,len(wire),7):os.write(1,wire[i:i+7])
'''


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    basis = Path(__file__).with_name("basis-public_wire.py")
    need(pin(basis.read_bytes()) == {
        "bytes": 10461,
        "sha256": "640b71f0caeb3f305dec76a80f4b0bfa41af395bb57880941353fa691da3609e",
    }, "complete frozen public wire source")
    spec = importlib.util.spec_from_file_location("frozen_public_wire", basis)
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    packets = []
    examples = [
        [], [(53,)], [(13, (1 << 32) | (1 << 24) | 1), (94, reference(1))],
        [(96, 17, 2)], [(96, 17, 3)], [(71, 1, 2, 3, 4, 5, 6)],
        [(72, 1, 2, 3)], [(79, 1, 2, 3, 4)],
        [(6, 17, -1, -(1 << 63))], [(14, 5, (1 << 64) - 1)],
    ]
    for alignment in (1, 2, 4, 8):
        for length in (0, 1, 2, 3, 7, 8, 15, 64):
            examples.append([(200, Payload(b"a", 1),
                              Payload(bytes(range(length)), alignment))])
    for commands in examples:
        prior = [tuple(old.Payload(v.data, v.alignment) if isinstance(v, Payload) else v
                       for v in command) for command in commands]
        actual = encode_packet(commands)
        need(actual == old.packet(prior), "whole packet equality with original public producer")
        packets.append(pin(actual))
    invalid = [
        lambda: encode_packet([()]),
        lambda: encode_packet([tuple(range(9))]),
        lambda: encode_packet([(1, 1 << 64)]),
        lambda: encode_packet([(1, -(1 << 63) - 1)]),
        lambda: encode_packet([(1, 1.5)]),
        lambda: encode_packet([(96, 17, 2), (53,)]),
        lambda: encode_packet([(71,), (53,)]),
        lambda: encode_packet([(1, Payload(b"x" * (1 << 20)))]),
        lambda: encode_packet([(53,)] * 16384),
        lambda: reference(0),
        lambda: reference(16384),
        lambda: Payload(b"x", 3),
        lambda: Payload(1024),
    ]
    for operation in invalid:
        try:
            operation()
        except (TypeError, ValueError):
            pass
        else:
            raise ValueError("invalid caller packet was accepted")
    try:
        _parse_response(struct.pack("<8s3Q", b"HTORSP03", 3, 1, 1))
    except ProtocolError:
        pass
    else:
        raise ValueError("refusal with trial results was accepted")
    controls = []
    for mode in ("partial", "refusal", "wrong_magic", "wrong_opcode", "oversize", "eof", "stderr", "timeout"):
        worker = out / mode
        worker.write_text("#!" + sys.executable + "\n" + WORKER, encoding="utf-8")
        worker.chmod(0o755)
        session = NativeSession(worker, timeout=0.2 if mode == "timeout" else 5,
                                trace_directory=out / (mode + "-trace"))
        if mode in ("partial", "refusal"):
            with session:
                if mode == "refusal":
                    try:
                        session.command(53)
                    except NativeError as error:
                        need(error.status == 1 and not session.closed, "recoverable atomic refusal")
                    else:
                        raise ValueError("missing native refusal")
                result = session.command(53)
                need(result.opcode == 53 and result.value == (1 << 63) + 17
                     and result.payload == b"xyz", "partial-write response with full u64")
        else:
            expected = NativeTimeout if mode == "timeout" else ProtocolError
            try:
                session.command(53)
            except expected:
                need(session.closed, "failed transport closed")
            else:
                raise ValueError("bad transport accepted: " + mode)
        need(session.closed and session._process.poll() is not None and not session.cleanup_errors,
             "owned process stopped with complete cleanup")
        controls.append({"name": mode, "exit_code": session._process.returncode,
                         "expected_transport_outcome_observed": True})
    fault = out / "trace-failure"
    fault.mkdir()
    worker = fault / "refusal"
    worker.write_text("#!" + sys.executable + "\n" + WORKER, encoding="utf-8")
    worker.chmod(0o755)
    session = NativeSession(worker, timeout=5, trace_directory=fault / "trace")
    session._trace_files["frames.jsonl"].close()
    try:
        session.command(53)
    except ValueError:
        need(session.closed and session._process.poll() is not None
             and not session.cleanup_errors, "trace failure closes a refused session")
    else:
        raise ValueError("trace write failure was hidden")
    controls.append({"name": "trace_write_failure_after_native_refusal",
                     "exit_code": session._process.returncode,
                     "expected_transport_outcome_observed": True})
    report = {
        "status": "PASS_FROZEN_PACKET_PARITY_AND_PROCESS_TRANSPORT_CONTROLS",
        "packet_parity_cases": len(packets), "packet_pins": packets,
        "caller_refusals": len(invalid), "atomic_refusal_record_control": True,
        "process_controls": controls, "HIA_native_executed": False,
        "Torch_executed": False, "numerical_qualification_granted": False,
    }
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "packet_pins"}, sort_keys=True))


if __name__ == "__main__":
    main()
