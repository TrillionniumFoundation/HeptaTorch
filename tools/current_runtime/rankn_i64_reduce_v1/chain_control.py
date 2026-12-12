#!/usr/bin/env python3
"""Native positive create147 -> reduce148 -> read147 request-reference controls."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import traceback

ROOT = Path(__file__).resolve().parents[3]
SOURCE = "ce381ac5bf9ffcbcc55b91bd6de2d094d6bd2ee1acf8aa19d4fcfdd833764899"
IMAGE = "2dd3f26d8c4137809cecc6127d9ceff8ad77ca92814f599b0fd274d8d3e2e94c"

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary", type=Path, required=True)
    p.add_argument("--build-report", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args(); a.output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.rankn-i64-reduce.chain-control.v1", status="FAIL",
                  native_executed=False, torch_executed=False, rows=[])
    test = None
    try:
        tests = ROOT / "tests/rankn_tensor"
        protocol = ROOT / "tests/wrapped_scalar_resource_review/portable07b/protocol.py"
        paths = [Path(__file__).resolve(), protocol, protocol.with_name("owner_client.py")]
        paths += [tests / name for name in ("qualify.py", "observer.py", "cases.py")]
        report["inputs"] = {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
        q = load(tests / "qualify.py", "rankn_chain_support")
        w = load(protocol, "rankn_chain_wire")
        binding = q.bind_build(a.build_report.resolve(), a.binary.resolve())
        q.need(binding["source_sha256"] == SOURCE and binding["native_sha256"] == IMAGE
               and binding["functions"] == 1353, "exact complete1353 source and image")
        report["build"] = binding
        test = q.Test(w, a.binary.resolve(), a.output / "native")
        report["native_executed"] = True
        physical = struct.pack("<2q", -3, 7)
        row = dict(dtype=2, shape=[1]*63+[2], strides=[2]*63+[1],
                   offset=0, storage_elements=2, physical_hex=physical.hex())
        for action, wanted in ((1, 4), (2, -21), (3, -3), (4, 7)):
            response = test.call([test.create_command(row), (148, 1, action, w.reference(1)),
                                  (147, 1, 3, w.reference(2))], label="positive-chain-action"+str(action))
            source, result = response[0]["value"], response[1]["value"]
            q.need(response[1]["payload"] == b"" and response[2]["value"] == result
                   and response[2]["payload"] == struct.pack("<q", wanted), "whole successful reference chain")
            memory = q.observe.Memory(test.owner("chain-physical-action"+str(action))["bytes"])
            original, reduced = memory.tensor(source), memory.tensor(result)
            q.need(original["shape"] == row["shape"] and original["strides"] == row["strides"]
                   and original["physical_hex"] == physical.hex() and original["version"] == 0,
                   "created input retains geometry, values and version")
            q.need(reduced["dtype"] == 2 and reduced["rank"] == 0 and reduced["numel"] == 1
                   and reduced["storage_bytes"] == 8 and reduced["offset"] == reduced["version"] == 0
                   and reduced["storage"] != original["storage"]
                   and reduced["version_handle"] != original["version_handle"]
                   and reduced["logical_hex"] == struct.pack("<q", wanted).hex(), "fresh scalar output ownership")
            memory.geometry_holds()
            report["rows"].append(dict(action=action, result=wanted, source=original, output=reduced))
            test.release(source, "release-input")
            test.release(result, "release-result")
        memory = q.observe.Memory(test.owner("released-all")["bytes"])
        q.need(memory.live_tensor_count() == 0 and not memory.geometry_holds(), "no remaining public or geometry owners")
        test.finish()
        report.update(status="PASS_POSITIVE_REQUEST_REFERENCE_CHAINS", frames=test.session.frames, actions=4)
        test = None
        for path, digest in report["inputs"].items():
            q.need(hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest, "executed sources unchanged")
        report["inputs_unchanged"] = True
    except BaseException as error:
        if test is not None:
            report["child_exit_after_failure"] = test.failure()
        report["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    (a.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k not in ("inputs", "build", "rows")}, sort_keys=True))
    if report["status"] != "PASS_POSITIVE_REQUEST_REFERENCE_CHAINS":
        raise SystemExit(1)

if __name__ == "__main__":
    main()
