"""Public paired-client example; run with the generated runtime/python.py."""
import argparse, hashlib, json, struct
from pathlib import Path
import heptatorch as ht
from heptatorch_runtime import open_session, image_path

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    need(not output.exists() and output.parent.is_dir(), "absent output with existing parent")
    output.mkdir(mode=0o700)
    words = [(0.0,-0.0),(-1.25,2.5),(3.75,-4.5),
             (0.125,-0.0625),(-3.0,0.0),(0.0,5.0)]
    literal = b"".join(struct.pack("<ff",real,imag) for real,imag in words)
    cases = [("complex64_rank5", ht.complex64, (1,2,1,1,3), literal),
             ("complex128_rank64_empty", ht.complex128, tuple([1]*30+[0]+[1]*33), b"")]
    rows = []
    trace = output / "trace"
    with open_session(trace_directory=trace) as session:
        need(session.audit() is True, "initial native lifetime")
        for name, dtype, shape, raw in cases:
            tensor = session.from_bytes(raw, shape, dtype=dtype)
            need(tensor.to_bytes() == raw and tensor.shape == shape and tensor.dtype == dtype,
                 "complete public complex dtype/shape/value roundtrip")
            need(tensor._version == 0 and tensor.requires_grad is False and tensor.is_leaf is True,
                 "native public owner metadata")
            with ht.no_grad():
                need(tensor.to_bytes() == raw and tensor._version == 0, "paired no_grad transport")
            need(ht.is_grad_enabled(), "gradient mode restored")
            row = {"name":name,"dtype":dtype.name,"shape":list(shape),
                   "strides":list(tensor.stride()),"numel":tensor.numel(),
                   "data_hex":raw.hex(),"version":tensor._version}
            tensor.release()
            need(session.audit() is True, "released native lifetime")
            rows.append(row)
    terminal = json.loads((trace/"transport.json").read_bytes())
    need(terminal["exit_code"] == 0 and terminal["process_stopped"] is True
         and terminal["clean_eof"] is True and terminal["error"] is None
         and terminal["cleanup_errors"] == []
         and terminal["attempted_frames"] == terminal["completed_frames"]
         and terminal["stderr"]["bytes"] == 0
         and terminal["stdout_after_responses"]["bytes"] == 0,
         "native session complete clean terminal")
    report = {"schema":"heptatorch.complex-rankn-entry.example.r40.v1",
              "status":"PASS_PAIRED_PUBLIC_COMPLEX_EXAMPLE","cases":len(rows),"observations":rows,
              "image_path":image_path,"client_path":ht.__file__,
              "native_frames":terminal["completed_frames"],"lifetime_pass":True,
              "native_exit_zero_dual_eof":True,"torch_executed":False,
              "new_independent_numerical_cases":False,"full_pytorch_rewrite_complete":False}
    raw = (json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
    (output/"report.json").write_bytes(raw)
    print(json.dumps({"status":report["status"],"cases":len(rows),
                      "native_frames":report["native_frames"],
                      "report_sha256":hashlib.sha256(raw).hexdigest()},sort_keys=True))

if __name__ == "__main__":
    main()
