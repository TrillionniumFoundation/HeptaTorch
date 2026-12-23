"""Five native bounded-API refusals; separate from the original Torch24 parity.

These controls exercise only the explicitly documented command115 scope. Their
cause7 expectation follows the frozen si_dispatch_sum/to_command source. They
are not PyTorch observations and never expand the supported dtype schema.
"""
import json
from pathlib import Path
import struct
import traceback

from admit_reference24 import require, sha

CONTROLS = (
    ("Bool_explicit_Bool_outside_integral_scope", 1, b"\x01\x00", 1),
    ("Bool_explicit_F32_outside_integral_scope", 1, b"\x01\x00", 0),
    ("I64_explicit_Bool_outside_integral_scope", 2, struct.pack("<2Q", 1, (1<<64)-1), 1),
    ("I64_explicit_F32_outside_integral_scope", 2, struct.pack("<2Q", 1, (1<<64)-1), 0),
    ("F32_explicit_I64_outside_integral_scope", 0, struct.pack("<2I", 0x3f800000, 0xbf800000), 2),
)

def write_json(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")

def run_controls(observer, owner, args, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    reports = []
    for index, (name, dtype, raw, target_dtype) in enumerate(CONTROLS):
        directory = output/("control-%02d" % index)
        directory.mkdir(exist_ok=False)
        native, error, checks, observations = None, None, [], {}
        def check(label, actual, expected):
            row = {"label":label, "actual":actual, "expected":expected, "check":actual == expected}
            checks.append(row)
            require(row["check"], "bounded-api-control", control=name, label=label)
        try:
            native = observer.Native(args.binary, args.source, args.protocol, directory)
            generator = native.one(60, 1729)["value"]
            token = native.create(dtype, [2], raw, requires=0)
            rng_before = native.one(63, generator)["payload"]
            before, before_record, before_raw = native.capture_owner("bounded-dtype-before")
            command = (115, token, (1<<64)-1, 0, 0, target_dtype, 0, 0)
            request = native.w.packet([command])
            response = native.s.exchange(request)
            status, records = native.w.parse(response)
            after, after_record, after_raw = native.capture_owner("bounded-dtype-after")
            observations.update(command=list(command), frame_status=status,
                record_count=len(records), request_hex=request.hex(), request_sha256=sha(request),
                response_hex=response.hex(), response_sha256=sha(response),
                before_owner=before_record, after_owner=after_record)
            # No expected numerical Tensor is constructed. These are pure
            # publication/refusal invariants on the actual source-held bytes.
            check("native-cause7", status, 7)
            check("refusal-has-no-records", records, [])
            check("complete-owner-pointer", after["pointer"], before["pointer"])
            check("complete-owner-length", after["length"], before["length"])
            check("complete-owner-SHA", sha(after_raw), sha(before_raw))
            check("complete-owner-byte-equality", after_raw == before_raw, True)
            check("whole-structural-state", owner.semantic(after) == owner.semantic(before), True)
            rng_after = native.one(63, generator)["payload"]
            check("all5056-RNG-byte-length", len(rng_before), 5056)
            check("all5056-RNG-unchanged", rng_after.hex(), rng_before.hex())
            native.one(41, token)
            native.one(66, generator)
            check("final-owner-audit", native.one(53)["value"], 1)
        except BaseException as failure:
            error = {"type":type(failure).__name__, "message":str(failure),
                     "traceback":traceback.format_exc()}
        finally:
            if native is not None:
                try:
                    native.finish()
                except BaseException as failure:
                    cleanup = {"type":type(failure).__name__, "message":str(failure)}
                    if error is None:
                        error = {"type":"EOF_FAILURE", "cleanup":cleanup}
                    else:
                        error["EOF_failure"] = cleanup
        report = {"index":index,"name":name,"status":"PASS" if error is None else "FAIL",
            "scope":"native bounded dtype dispatch only","Torch_parity_claim":False,
            "reference_case":None,"checks":checks,"observations":observations,"error":error,
            "frames":native.s.frames if native is not None else 0,
            "exit_code":native.s.exit_code if native is not None else None,
            "complete_frame_count":len(native.boundaries) if native is not None else 0,
            "complete_frame_owner_blobs":native.owner_blobs if native is not None else {},
            "full_transition_recomputed":False,"schema_closure":False,"full_project_status":"HOLD"}
        write_json(directory/"report.json",report)
        reports.append(report)
    require(len(reports) == 5 and [r["index"] for r in reports] == list(range(5)),
            "all-five-bounded-control-records")
    result = {"schema":"heptatorch.sum-integral.bounded-dtype-controls.v1",
        "status":"PASS_BOUNDED_API_CONTROLS_ONLY" if all(r["status"]=="PASS" for r in reports) else "FAIL",
        "case_count":5,"passed":sum(r["status"]=="PASS" for r in reports),
        "failed":sum(r["status"]!="PASS" for r in reports),"cases":reports,
        "native_executed":True,"Torch_executed":False,"compiler_executed":False,
        "Torch_parity_claim":False,"schema_closure":False,"full_project_status":"HOLD"}
    write_json(output/"report.json",result)
    return result
