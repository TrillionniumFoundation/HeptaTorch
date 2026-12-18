#!/usr/bin/env python3
"""Copy exact original reference/transport sources into a new isolated test repository."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "8de8b4caeb58d0a722f3ae472cd3c46d41d57cfbd01ab2e23087c6e3f8c66830"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("smallreduce_application_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

import argparse
import json
import stat


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    baseline = args.baseline.resolve(strict=True)
    output = args.output.resolve()
    G.need(output != G.ROOT and not output.is_relative_to(G.ROOT) and not output.is_relative_to(baseline),
           "new isolated reference repository outside immutable original checkouts")
    output.mkdir(parents=True, exist_ok=False)
    value = G.contract()
    rows = {}
    sources = {relative: (baseline / relative, expected)
               for relative, expected in value["original_stage_inputs"].items()}
    sources[G.COMMON] = (G.ROOT / G.COMMON, G.COMMON_IDENTITY)
    prefix = "tests/legacy_f32_leaf202_public_reference161_native3434_v1/"
    for name, expected in value["local_inputs"].items():
        sources[prefix + name] = (HERE / name, expected)
    sources[prefix + "contract.json"] = (HERE / "contract.json", G.identity(G.C.read(HERE / "contract.json")[0]))
    for relative, (source, expected) in sorted(sources.items()):
        path = Path(relative)
        G.need(not path.is_absolute() and ".." not in path.parts and path.as_posix() == relative,
               "canonical complete stage role")
        raw, physical = G.C.read(source)
        G.need(G.identity(raw) == expected, "entire original stage source pin")
        destination = output / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(raw)
        destination.chmod(stat.S_IMODE(physical["st_mode"]))
        copied, copied_physical = G.C.read(destination)
        G.need(copied == raw and (physical["st_dev"], physical["st_ino"]) !=
               (copied_physical["st_dev"], copied_physical["st_ino"])
               and stat.S_IMODE(copied_physical["st_mode"]) == stat.S_IMODE(physical["st_mode"]),
               "whole independent current copy and original mode")
        rows[relative] = dict(identity=expected, original_path=str(source), original_physical=physical,
                              current_path=str(destination), current_physical=copied_physical)
    G.need({path.relative_to(output).as_posix() for path in output.rglob("*") if path.is_file()} == set(rows),
           "entire fresh isolated repository inventory before installing test-only dependencies")
    for relative, row in rows.items():
        original_raw, original_physical = G.C.read(Path(row["original_path"]))
        current_raw, current_physical = G.C.read(output / relative)
        G.need(original_raw == current_raw and G.identity(original_raw) == row["identity"]
               and original_physical == row["original_physical"]
               and current_physical == row["current_physical"],
               "all original and copied whole sources unchanged across the entire staging operation")
    G.dump(output / "stage-custody.json", dict(schema="heptatorch.current-f32-small-reduce.stage.v1",
        status="PASS_EXACT_INDEPENDENT_STAGE", baseline_commit=G.BASELINE, files=rows,
        original_inputs_unchanged=True, native_executed=False, Torch_executed=False))
    print(json.dumps(dict(status="PASS_EXACT_INDEPENDENT_STAGE", complete_files=len(rows))), flush=True)


if __name__ == "__main__":
    main()
