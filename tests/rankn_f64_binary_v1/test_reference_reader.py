#!/usr/bin/env python3
"""Mutation checks for retained F64 output, ownership and input-after witnesses."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    path = HERE / "read_reference.py"
    spec = importlib.util.spec_from_file_location("f64_reference_reader_controls", path)
    reader = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), reader.__dict__)
    rows = reader.q.gzip_lines((args.reference / "observations.jsonl.gz").read_bytes())
    original = next(row for row in rows if row["input"]["id"] == "r04-contiguous")
    reader.check_case(original, original["input"])
    mutants = []

    def change(name, mutate):
        row = copy.deepcopy(original)
        mutate(row)
        mutants.append((name, row))

    def flip_hex(value):
        raw = bytearray.fromhex(value)
        raw[0] ^= 1
        return raw.hex()

    change("logical-bit", lambda row: row["calls"][0]["snapshot"].update(logical_hex=flip_hex(row["calls"][0]["snapshot"]["logical_hex"])))
    change("physical-bit", lambda row: row["calls"][0]["snapshot"].update(physical_hex=flip_hex(row["calls"][0]["snapshot"]["physical_hex"])))
    change("wrong-dtype", lambda row: row["calls"][0]["snapshot"].update(dtype="torch.float32"))
    change("wrong-stride", lambda row: row["calls"][0]["snapshot"]["strides"].__setitem__(-1, 0))
    change("wrong-version", lambda row: row["calls"][0]["snapshot"].update(version=1))
    change("input-storage-alias", lambda row: row["calls"][0]["identity"].update(storage_impl=row["initial"]["left"]["identity"]["storage_impl"]))
    change("output-storage-alias", lambda row: row["calls"][1]["identity"].update(storage_impl=row["calls"][0]["identity"]["storage_impl"]))
    change("non-cpu-output", lambda row: row["calls"][0]["identity"].update(device="cuda:0"))
    change("missing-input-after", lambda row: row["calls"][0].pop("inputs_after"))
    change("mutated-input-after", lambda row: row["calls"][0]["inputs_after"]["left"]["snapshot"].update(physical_hex=flip_hex(row["calls"][0]["inputs_after"]["left"]["snapshot"]["physical_hex"])))
    change("mutated-input-version", lambda row: row["calls"][0]["inputs_after"]["left"]["identity"].update(version=1))
    change("missing-output-survival", lambda row: row["after_inputs_released"].pop("out_add"))
    change("live-input-after-release", lambda row: row["weak_alive_after_inputs"].update(left=True))
    change("live-output-at-end", lambda row: row["final_weak_alive"].update(out_add=True))
    change("duplicate-lifetime-callback", lambda row: row["collected_callbacks"].append("out_add"))
    change("boolean-action", lambda row: row["calls"][0].update(action=True))
    rejected = []
    for name, row in mutants:
        try:
            reader.check_case(row, original["input"])
        except (AssertionError, ValueError, KeyError):
            rejected.append(name)
        else:
            raise AssertionError("independent reader admitted mutation: " + name)
    result = dict(status="PASS_F64_INDEPENDENT_READER_MUTATION_CONTROLS", cases=1,
                  rejected_mutations=rejected, controls=len(rejected), native_executed=False,
                  torch_executed=False, full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
