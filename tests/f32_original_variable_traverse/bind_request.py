#!/usr/bin/env python3
"""Bind actual completed inputs for the unchanged original variable traversal GC method; do not run it."""
import argparse
import json
import os
from pathlib import Path
import stat
import sys

sys.dont_write_bytecode = True
SUITE = Path(__file__).resolve().parent
ROOT = SUITE.parents[1]
sys.path.insert(0, str(SUITE))
from common import SCHEMA, METHOD, require, pin, enc, check_inputs

REFERENCE_PYTHON_CONTENT = {
    "bytes": 32185208,
    "sha256": "56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574",
}

def ordinary_file(value):
    p = Path(value).expanduser().absolute()
    require(not any(x.is_symlink() for x in (p, *p.parents)), "no symlink in a bound input path")
    p = p.resolve(strict=True)
    st = p.stat()
    require(stat.S_ISREG(st.st_mode), "ordinary bound file")
    raw = p.read_bytes()
    return p, raw, {"path": str(p), **pin(raw)}

def prepare_request(source=None, cold=None, client_root=None, reference_python=None):
    values = {"source": source, "cold": cold, "client_root": client_root,
              "reference_python": reference_python}
    missing = [key for key, value in values.items() if value is None]
    require(not missing, "binding inputs required: " + ", ".join(missing))
    _, source_raw, source_pin = ordinary_file(source)
    _, cold_raw, cold_pin = ordinary_file(cold)
    S, K = json.loads(source_raw), json.loads(cold_raw)
    require(K["source"] == source_pin, "cold report must name this exact source report")
    require(isinstance(K.get("native"), dict)
            and all(key in K["native"] for key in ("path", "bytes", "sha256")),
            "actual native identity must come from the cold report")
    native = {key: K["native"][key] for key in ("path", "bytes", "sha256")}
    _, _, reference_pin = ordinary_file(reference_python)
    require({key: reference_pin[key] for key in ("bytes", "sha256")} == REFERENCE_PYTHON_CONTENT,
            "the fixed original reference interpreter content")
    clients = Path(client_root).expanduser().absolute()
    require(not any(x.is_symlink() for x in (clients, *clients.parents)), "ordinary client directory")
    clients = clients.resolve(strict=True)
    require(clients.is_dir(), "actual client root")
    _, _, manifest_pin = ordinary_file(SUITE / "PACKAGE_FILES.json")
    q = {
        "schema": SCHEMA,
        "source": source_pin,
        "cold": cold_pin,
        "native": native,
        "reference_python": reference_pin,
        "client_root": str(clients),
        "entry_manifest": manifest_pin,
        "device": "cpu",
        "dtype": "torch.float32",
        "requires_grad": True,
        "method": METHOD,
        "reference_timeout_seconds": 300,
        "native_timeout_seconds": 300,
        "native_exchange_timeout_seconds": 10,
        "allow_unverified_local": False,
        "generic_variable_gc_test": True,
        "mean_graph_qualification": False,
        "node_lifetime_qualification": False,
    }
    fixed, _, actual_source, actual_cold = check_inputs(q, ROOT, SUITE)
    require(actual_source == S and actual_cold == K, "same complete source/cold records after validation")
    mapping = fixed["graph_mapping"]
    require(mapping["path"] == "FIXED_UPSTREAM_GRAPH_MAPPING.json",
            "package-relative graph mapping")
    require(pin((SUITE / mapping["path"]).read_bytes()) ==
            {key: mapping[key] for key in ("bytes", "sha256")}, "whole fixed graph mapping")
    return q

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", type=Path, required=True, help="actual SOURCE_PROOF.json")
    ap.add_argument("--cold", type=Path, required=True, help="actual successful cold65 REPORT.json")
    ap.add_argument("--client-root", type=Path, required=True)
    ap.add_argument("--reference-python", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True, help="new request JSON outside the repository")
    args = ap.parse_args()
    require(sys.flags.dont_write_bytecode and not sys.flags.optimize, "run with -B and without -O")
    destination = args.output.expanduser().absolute()
    require(not any(x.is_symlink() for x in (destination, *destination.parents)),
            "ordinary outside request path")
    destination = destination.resolve(strict=False)
    require(not destination.is_relative_to(ROOT) and not destination.exists(),
            "new request file outside the repository")
    q = prepare_request(args.source, args.cold, args.client_root, args.reference_python)
    raw = enc(q)
    destination.parent.mkdir(parents=True, exist_ok=True)
    require(not any(x.is_symlink() for x in (destination, *destination.parents)),
            "unchanged outside request parent")
    with destination.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    require(destination.read_bytes() == raw, "whole request readback")
    print(json.dumps({"status": "BOUND_INPUTS_ONLY_NOT_EXECUTED",
                      "request": {"path": str(destination), **pin(raw)},
                      "test_execution_started": False,
                      "mean_graph_qualified": False}, sort_keys=True), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
