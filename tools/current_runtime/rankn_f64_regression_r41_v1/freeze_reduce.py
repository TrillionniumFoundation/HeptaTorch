"""Extract unchanged original input and Torch-reference bytes for six lifts."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile

BASE = "tests/f64_scalar_binary_vjp_v2/"
SOURCES = {
    "run.py": (14172, "198820008d36b71521289b43f9109e31a318f75fff0ed4d712645cd34dfab4b0"),
    "cases.py": (8169, "703de16979a4ffd2270ca9ebecb89796160483963738b8dac407a1f6f47e0be7"),
    "zero_axis_controls_v1/cases.json": (97691, "0f2c444293e2eff699ce257aa696e46ae632694010895be4271455f0b35218bf"),
    "zero_axis_controls_v1/freeze.json": (2793, "b5168eeae514ddaf1f060c7be56e50d92f9ca8aaf5f9ad2935e11733105331cc"),
    "evidence/archives.json": (5656, "e4f6595ed26588364f845d77a014db4d3aba06c6f0b7c20b9b69f11500a258f1"),
    "evidence/zero96-and-controls16.members.json.xz": (25764, "54ad359386524cf68b11163205c7550a6d4521b86ba5120eae3bf2f7e56a44f3"),
    "evidence/zero96-and-controls16.tar.xz.part000": (162056, "cfd9196639740ec9adc08ae50ec8d49a0a65260a6eb785b5b6c986ae44beccbd"),
}
ARCHIVE = "evidence/zero96-and-controls16.tar.xz.part000"
MEMBER = "zero-axis-controls-v1-results/reference/results.json"
REFERENCE = {"bytes": 835674, "sha256": "6c58eadf2d128f4d3461f18aec009a90c7751f19b62deda746c6f285a86a3b4e"}
SELECTED = (("gap", "zero-axis-control/add/axis1/4x64/gap"),
            ("contiguous", "zero-axis-control/add/axis1/16x16/dense"),
            ("cascade", "zero-axis-control/add/axis0/16x16/dense"))


def require(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def source(repository, name):
    path = repository / BASE / name
    if path.exists():
        require(path.is_file() and not path.is_symlink(), "regular original source")
        raw = path.read_bytes()
    else:
        process = subprocess.run(["git", "show", "HEAD:" + BASE + name], cwd=repository,
                                 capture_output=True, timeout=120)
        require(process.returncode == 0, "read the original committed blob: " + name)
        raw = process.stdout
    size, digest = SOURCES[name]
    require(pin(raw) == {"bytes": size, "sha256": digest}, "exact original source: " + name)
    return raw


def entries(raw, key):
    text = raw.decode("ascii")
    matches = list(re.finditer('"' + re.escape(key) + r'"\s*:\s*\[', text))
    require(len(matches) == 1, "one selected original array")
    cursor, rows, decoder = matches[0].end(), [], json.JSONDecoder()
    while True:
        while text[cursor] in " \t\r\n,":
            cursor += 1
        if text[cursor] == "]":
            break
        value, end = decoder.raw_decode(text, cursor)
        rows.append((value, {"offset": cursor, **pin(raw[cursor:end])}))
        cursor = end
    require([value for value, span in rows] == json.loads(raw)[key], "all original raw entry spans")
    return rows


def choose(rows, case_id):
    selected = [(value, span) for value, span in rows if value.get("id") == case_id]
    require(len(selected) == 1, "one original case " + case_id)
    return selected[0]


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "use unoptimized Python -I -S -B")
    require(args.repository.is_absolute() and args.output.is_absolute() and not args.output.exists(),
            "absolute repository and fresh output file")
    originals = {name: source(args.repository, name) for name in SOURCES}
    with tarfile.open(fileobj=io.BytesIO(originals[ARCHIVE]), mode="r:xz") as archive:
        member = archive.getmember(MEMBER)
        require(member.isfile(), "one original regular reference member")
        reference_raw = archive.extractfile(member).read()
    require(pin(reference_raw) == REFERENCE, "unchanged entire Torch reference member")
    matrix_raw = originals["zero_axis_controls_v1/cases.json"]
    reference = json.loads(reference_raw)
    require(reference["backend"] == "torch" and reference["case_sha256"] == pin(matrix_raw)["sha256"]
            and reference["torch_num_threads"] == 1 and reference["torch_version"] == "2.15.0+cpu",
            "fixed original Torch capture and matrix identity")
    matrix_rows, reference_rows = entries(matrix_raw, "cases"), entries(reference_raw, "results")
    cases = []
    for kind, case_id in SELECTED:
        case, case_span = choose(matrix_rows, case_id)
        expected, expected_span = choose(reference_rows, case_id)
        require(case["dtype"] == expected["dtype"] == "float64" and case["operation"] == expected["operation"] == "add"
                and case["scalar_side"] == "left" and case["left"]["shape"] == []
                and expected["status"] == "RETURNED" and len(expected["backward"]) == 3,
                "original scalar-add identity and three successful rounds")
        before = {key: expected["before"][key] for key in ("right_base", "right", "seed_base", "seed")}
        rounds = [{key: row[key] for key in ("right_base", "right")} for row in expected["backward"]]
        require(all(value is not None and isinstance(value["data_hex"], str)
                    for row in [before, *rounds] for value in row.values()), "complete original tensor words")
        cases.append({"kind": kind, "original_case": case, "expected_before": before,
                      "expected_rounds": rounds,
                      "source_case_span": {"path": BASE + "zero_axis_controls_v1/cases.json", **case_span},
                      "reference_case_span": {"member": MEMBER, **expected_span}})
    require(cases[0]["expected_rounds"][0]["right_base"]["data_hex"] == "e0b2f80f6de13240" * 4,
            "original non-contiguous reduction-order witness")
    result = {"schema": "heptatorch.rankn-f64-reduction-original-extraction.r41.v1",
              "relation": {"original_rank": 2, "target_ranks": [5, 64],
                           "shape_transform": "prepend singleton axes to every original tensor and view",
                           "stride_transform": "preserve original effective strides and offsets; singleton strides do not address data",
                           "backward_relation": "the right VJP of original scalar add is the seed; directly backward through the lifted view",
                           "rounds": "original three backwards; clear base and retained gradients before round three",
                           "original_full_field_oracle": False,
                           "native_results_used_to_generate_expectations": False},
              "sources": {BASE + name: pin(raw) for name, raw in originals.items()},
              "reference": {"archive": BASE + ARCHIVE, "archive_identity": pin(originals[ARCHIVE]),
                            "member": MEMBER, **REFERENCE,
                            "capture": {key: value for key, value in reference.items() if key != "results"}},
              "cases": cases, "native_executions": 0, "torch_executions": 0,
              "recovery": {"metadata_wrapper_reconstructed_after_workspace_loss": True,
                           "original_case_and_expected_tensor_records_unchanged": True,
                           "previous_wrapper": {"bytes": 114536, "sha256": "e513a675c5af2c87f9bace8a04f019c3815a40d918229118175a340dfade5c6b"}}}
    require(all(source(args.repository, name) == raw for name, raw in originals.items()), "all original input bytes unchanged")
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("ascii")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as stream:
        require(stream.write(raw) == len(raw), "complete extraction write")
    require(args.output.read_bytes() == raw, "complete extraction readback")
    print(json.dumps({"status": "PASS_ORIGINAL_REFERENCE_EXTRACTION_ONLY", "cases": 3, "lifts": 6,
                      "output": str(args.output), **pin(raw), "native_executions": 0, "torch_executions": 0}))


if __name__ == "__main__":
    main()
