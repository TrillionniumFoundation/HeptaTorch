#!/usr/bin/env python3
"""Pure framing controls for the explicit historical-to-common opcode bridge."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("closure_bridge_controls", HERE / "adapter.py")
    a = importlib.util.module_from_spec(spec); spec.loader.exec_module(a)
    frozen = a.document((HERE / "frozen.json").read_bytes())
    path = HERE / "vendor/where48/wire/protocol.py"
    wire = a.load(path, "closure_original_protocol_controls",
                  frozen["files"]["vendor/where48/wire/protocol.py"]["sha256"])
    a.bridge(wire)
    payload = b"".join(struct.pack("<Q", n) for n in range(140, 210))
    codes = list(range(152, 165)) + [0, 100, 147, 185, 186, 189, 203, (1 << 64) - 1]
    commands = [(code, 1, 1, 162, wire.Payload(payload, 16), len(payload), 163, 164) for code in codes]
    actual = wire.packet(commands)
    historical = wire.original_packet(commands)
    allowed = {32 + 64 * i + j for i, code in enumerate(codes) if code in a.MAPPING for j in range(8)}
    a.need(len(actual) == len(historical)
           and all(actual[i] == historical[i] for i in range(len(actual)) if i not in allowed),
           "all operand/payload/alignment bytes are unchanged even when equal to an opcode")
    for i, code in enumerate(codes):
        a.need(struct.unpack_from("<Q", actual, 32 + 64 * i)[0] == a.MAPPING.get(code, code),
               "every explicit record maps exactly once")
    response_codes = [a.MAPPING.get(code, code) for code in codes]
    records = b"".join(struct.pack("<4Q", code, 0, 162, len(payload)) + payload for code in response_codes)
    raw = b"HTORSP03" + struct.pack("<3Q", 3, len(codes), 0) + records
    status, result = wire.parse(raw)
    a.need(status == 0 and [r["opcode"] for r in result] == codes
           and all(r["value"] == 162 and r["payload"] == payload for r in result),
           "response reconstruction changes only declared response opcodes")
    negatives = []
    def reject(name, data):
        try:
            wire.parse(data)
        except (AssertionError, ValueError, struct.error) as error:
            negatives.append(dict(name=name, bytes=len(data), sha256=a.sha(data), reason=str(error)))
            return
        raise AssertionError("malformed actual response accepted: " + name)
    for code in range(152, 165):
        reject("old-closure-response-" + str(code),
               b"HTORSP03" + struct.pack("<3Q", 3, 1, 0) + struct.pack("<4Q", code, 0, 162, 0))
    reject("truncated-response", raw[:-1])
    reject("extra-response-byte", raw + b"\0")
    reject("wrong-response-version", b"HTORSP03" + struct.pack("<3Q", 4, 0, 0))
    reject("failure-with-records", b"HTORSP03" + struct.pack("<3Q", 3, 1, 2))
    for status in (1, 2, 5, 7):
        response = b"HTORSP03" + struct.pack("<3Q", 3, 0, status)
        a.need(wire.parse(response) == (status, []), "unchanged native refusal status and empty body")
    result = dict(schema="heptatorch.closure-common.wire-controls.v1",
        status="PASS_EXPLICIT_OPCODE_TRANSLATION_CONTROLS", mapping=a.MAPPING,
        request_records=len(codes), same_value_payload_bytes=len(payload),
        response_records=len(codes), refused_response_mutations=negatives,
        unchanged_refusal_statuses=[1, 2, 5, 7],
        source_schema_only=True, native_executed=False, torch_executed=False,
        thirteen_native_routes_qualified=False, semantic_qualification_transferred=False)
    a.save(args.output, result)
    print(json.dumps(dict(status=result["status"], request_records=len(codes),
                         refused_response_mutations=len(negatives), native_executed=False), sort_keys=True))


if __name__ == "__main__":
    main()

