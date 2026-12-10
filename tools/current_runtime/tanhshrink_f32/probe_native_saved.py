#!/usr/bin/env python3
"""Observe real native saved-intermediate ownership before the complete gate.

No Torch is executed and no numerical qualification is awarded by this probe.
The full matrix and physical reader remain separate required gates.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def load(path, name, digest):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    args.output.mkdir(parents=True, exist_ok=False)
    q = load(ROOT / "tools/current_runtime/empty_saved_view_lifetime/qualify.py",
             "tanhshrink_native_saved_probe_capture", "9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7")
    strict = load(ROOT / "tools/current_runtime/parameterized_elu_layout_f32/qualify.py",
                  "tanhshrink_native_saved_probe_helpers", "83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539")
    ctx = q.helpers()
    owners = q.Owners(args.output)
    Capture = q.capture_session_class(ctx["wire"])
    native = Capture(args.build / "heptatorch", args.output / "native", owners)
    processes = []
    rows = []
    try:
        ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
        for requires in (0, 1):
            baseline = ctx["life"].counts(native.owner(), ctx["Memory"])
            raw = struct.pack("<ff", 0.5, -1.0)
            native.phase = "saved-probe-create-%d" % requires
            root = ctx["prod"].create(ctx["wire"],native,0,(2,),raw,requires)
            target = native.run([(3,65552,root)])[0]["value"]
            meta = ctx["prod"].meta(ctx["wire"],native,target)
            physical, node = ctx["prod"].physical(native,ctx["Memory"],target,meta)
            row = dict(requires_grad=requires, output_metadata=meta,
                       output_hex=physical.hex(), saved_handle=node[35], graph_operation=node[5])
            releases = [target,root]
            if requires:
                assert node[35] != 0 and node[36] == node[37] == 0 and node[5] == 73
                saved = native.run([(56,node[35])])[0]["value"]
                saved_meta = ctx["prod"].meta(ctx["wire"],native,saved)
                saved_raw, _ = ctx["prod"].physical(native,ctx["Memory"],saved,saved_meta)
                seed = ctx["prod"].create(ctx["wire"],native,0,(2,),struct.pack("<ff",1.0,1.0),0)
                assert native.run([(29,target,seed)])[0]["value"] == 1
                gradient = native.run([(11,root)])[0]
                row.update(saved_metadata=saved_meta, saved_hex=saved_raw.hex(),
                           gradient_hex=gradient["payload"].hex())
                releases = [saved,seed] + releases
            else:
                assert node[35] == node[36] == node[37] == node[5] == 0
            strict.release(native,*releases)
            terminal = ctx["life"].counts(native.owner(),ctx["Memory"])
            ctx["life"].assert_results(baseline,terminal,0)
            row["terminal_counts"] = terminal
            rows.append(row)
        strict.finish_session(native,ctx,args.output,processes,"tanhshrink-saved-probe",0,len(rows))
        native = None
        report = dict(schema="heptatorch.tanhshrink-f32.native-saved-probe.v1",
            status="PASS_BOUNDED_NATIVE_SAVED_TOPOLOGY_ONLY", rows=rows, native_executed=True,
            Torch_executed=False, numerical_qualification_transferred=False,
            source_sha256=hashlib.sha256((args.build/"runtime.hepta").read_bytes()).hexdigest(),
            native_sha256=hashlib.sha256((args.build/"heptatorch").read_bytes()).hexdigest(),
            owner_files=owners.records, processes=processes)
        strict.dump(args.output/"report.json",report)
        print(json.dumps({k:v for k,v in report.items() if k not in ("owner_files","processes")}),flush=True)
    finally:
        if native is not None:
            native.finish()


if __name__ == "__main__":
    main()
