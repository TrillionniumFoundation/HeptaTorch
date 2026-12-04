"""Replay unchanged PR117 native assertions with explicit receipt relocation."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import sys

QUALIFIER = "d276d451f2778ed0aca5661a878a2ea08841cec62630098729741acd7c57e44c"
OLD_INSTALL = "7f21f097a758b7c3be10ede0a33ec1c58437dd5fccffc7bbb45b6a24d6c9a6dc"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def differences(left, right, path=()):
    if type(left) is not type(right):
        return [list(path)]
    if isinstance(left, dict):
        if left.keys() != right.keys():
            return [list(path)]
        return [p for key in left for p in differences(left[key], right[key], (*path, key))]
    if isinstance(left, list):
        if len(left) != len(right):
            return [list(path)]
        return [p for i, (a, b) in enumerate(zip(left, right))
                for p in differences(a, b, (*path, i))]
    return [] if left == right else [list(path)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("repo", "binary", "source", "spatial-base", "slow-base", "baseline", "wheel", "install", "output"):
        p.add_argument("--" + key, type=Path, required=True)
    p.add_argument("--mode", type=int, choices=(0, 1), required=True)
    a = p.parse_args()
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    os.environ.pop("DNNL_MAX_CPU_ISA", None)
    if a.mode:
        os.environ["ONEDNN_MAX_CPU_ISA"] = "AVX2"
    else:
        os.environ.pop("ONEDNN_MAX_CPU_ISA", None)
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    reference_environment = {key: os.environ.get(key) for key in (
        "ATEN_CPU_CAPABILITY", "ONEDNN_MAX_CPU_ISA", "DNNL_MAX_CPU_ISA", "MKL_CBWR",
        "MKL_ENABLE_INSTRUCTIONS", "MKL_VERBOSE", "OMP_NUM_THREADS")}
    qualifier = a.repo / "tools/current_runtime/opt_in_conv2d_spatial_fma/qualify.py"
    raw = qualifier.read_bytes()
    if sha(raw) != QUALIFIER:
        raise ValueError("original PR117 qualifier changed")
    original = raw.decode()
    edits = (
        ('wire.need(actual==json.loads(promised),"complete FMA replay changed beyond candidate identity")',
         'receipt_equal(actual,json.loads(promised),"reference","fma")'),
        ('wire.need(actual==expected,"spatial replay changed beyond exact candidate identity")',
         'receipt_equal(actual,expected,"oracle","spatial")'),
    )
    adapted = original
    for before, after in edits:
        if adapted.count(before) != 1:
            raise ValueError("comparison site changed")
        adapted = adapted.replace(before, after)
    (out / "original-qualify.py").write_bytes(raw)
    (out / "relocated-qualify.py").write_text(adapted)
    bound = {str(x.resolve()): sha(x.read_bytes()) for x in (
        qualifier, a.binary, a.source, a.spatial_base, a.slow_base, a.baseline, a.wheel, a.install,
        Path(__file__),
    )}
    receipt = bound[str(a.install.resolve())]
    binary_pin, source_pin = bound[str(a.binary.resolve())], bound[str(a.source.resolve())]
    relocations = []

    def receipt_equal(actual, expected, key, label):
        changes = differences(actual, expected)
        raw_report = copy.deepcopy(actual)
        native_key = "candidate_elf_sha256" if label == "spatial" else "native_sha256"
        raw_report[native_key], raw_report["source_sha256"] = binary_pin, source_pin
        write(out / (label + "-actual.json"), raw_report)
        write(out / (label + "-historical-differences.json"), changes)
        if changes != [[key, "install_report_sha256"]]:
            raise ValueError(label + " unexpected historical differences: " + repr(changes))
        if actual[key]["install_report_sha256"] != receipt:
            raise ValueError(label + " actual installation receipt binding changed")
        if expected[key]["install_report_sha256"] != OLD_INSTALL:
            raise ValueError(label + " historical installation receipt binding changed")
        compared = copy.deepcopy(actual)
        compared[key]["install_report_sha256"] = OLD_INSTALL
        if compared != expected:
            raise ValueError(label + " changed beyond explicitly relocated receipt identity")
        relocations.append(dict(report=label, field=[key, "install_report_sha256"],
                                historical_sha256=OLD_INSTALL, actual_sha256=receipt,
                                all_other_fields_equal=True))

    ns = {"__name__": "explicit_pr117_relocation", "__file__": str(qualifier),
          "receipt_equal": receipt_equal}
    exec(compile(adapted, str(qualifier), "exec"), ns)
    ns["ELF"], ns["SOURCE"] = binary_pin, source_pin
    try:
        report = ns["run"](a.binary, a.source, a.spatial_base, a.slow_base, a.baseline,
                           a.wheel, a.install, a.repo, a.mode)
        if len(relocations) != 2:
            raise ValueError("both exact historical comparisons must execute")
        for path, pin in bound.items():
            if sha(Path(path).read_bytes()) != pin:
                raise ValueError("input changed during replay: " + path)
        write(out / "qualification.json", report)
        record = dict(schema="heptatorch.explicit-pr117-receipt-relocation.v1",
                      status="PASS_SCOPED", mode=a.mode, qualifier_sha256=QUALIFIER,
                      candidate_elf_sha256=binary_pin, candidate_source_sha256=source_pin,
                      comparison_edits=[dict(original=x, replacement=y) for x, y in edits],
                      install_receipt_relocations=relocations, all_inputs_unchanged=True,
                      original_native_assertions_preserved=True,
                      reference_environment=reference_environment,
                      full_pytorch_qualification=False, input_sha256=bound,
                      report_sha256=sha((out / "qualification.json").read_bytes()))
        write(out / "replay.json", record)
        print(json.dumps(record, indent=2, sort_keys=True))
    except Exception as error:
        write(out / "replay.json", dict(status="FAIL", error_type=type(error).__name__,
              error=str(error), mode=a.mode, input_sha256=bound,
              reference_environment=reference_environment,
              install_receipt_relocations=relocations, full_pytorch_qualification=False))
        raise


if __name__ == "__main__":
    main()
