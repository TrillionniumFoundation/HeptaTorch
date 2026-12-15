#!/usr/bin/env python3
"""Fresh frozen30 observations with exact wheel-byte custody and an explicit finite scope."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIXTURE = ROOT / "tests/unified_autograd_recorded_v1/recorded_reference"
PINS = {
    "collect.py": "f64b534ba70dec577fa4b0c2838e5367d26850f27ceb4bc0bf12c7917290625e",
    "fixed-inputs.json": "393166a31479c686efc34588c5feb28b90de2db39f71501a931ee183b07544c6",
    "reference-observer.py": "c8d457d1624faef25a29ee499ab9aef86b482ca3dd14cba845fa3054e239ce94",
    "reference.py": "49faca151959747a4c67adef1cb43f44385951bc883c7c09f761eab9a2771565",
    "reference_support.py": "5278cf84c614073a551f52a9dd4210a1f774bf3bf061e3801965f526c199723f",
}
HELPER_SHA = "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd"


def identity(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return dict(bytes=Path(path).stat().st_size, sha256=h.hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def normalize(row):
    """Keep every observed field; replace addresses by their within-checkpoint alias classes."""
    value = json.loads(json.dumps(row))
    for checkpoint in value["timeline"]:
        identities = checkpoint["identities"]
        classes = {kind: {} for kind in ("python_id", "tensor_impl", "storage_impl")}
        for role in sorted(identities):
            for kind, physical in identities[role].items():
                assert type(physical) is int and physical > 0
                mapping = classes[kind]
                identities[role][kind] = mapping.setdefault(physical, len(mapping))
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--wheel", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
    assert not sys.flags.no_site and sys.version_info[:2] == (3, 12)
    assert os.environ.get("ATEN_CPU_CAPABILITY") == "avx2"
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.fresh-frozen30.finite-reference.v1", status="RUNNING",
                  actual_torch_executed=False, native_executed=False,
                  complete_private_reference_custody=False,
                  original_private_collector_executed=False,
                  whole_pytorch_contract_qualified=False)
    try:
        helper_path = ROOT / "tests/rankn_expand_v1/reference.py"
        assert identity(helper_path)["sha256"] == HELPER_SHA
        helper = load(helper_path, "fresh30_immutable_wheel_reader")
        report["helper"] = identity(helper_path)
        report["producer"] = identity(__file__)
        report["wheel_before"] = identity(args.wheel)
        assert report["wheel_before"] == helper.WHEEL
        anchor_path = ROOT / "compatibility/pytorch-official-wheel-members.json"
        assert identity(anchor_path)["sha256"] == helper.ANCHOR
        anchor = json.loads(anchor_path.read_bytes())
        report["anchor"] = identity(anchor_path)
        staged = output / "producer"
        staged.mkdir()
        sources = {}
        for name, pin in PINS.items():
            source = FIXTURE / "producer" / name
            sources[name] = identity(source)
            assert sources[name]["sha256"] == pin
            (staged / name).write_bytes(source.read_bytes())
            assert identity(staged / name) == sources[name]
        report["frozen_sources"] = sources
        observer = load(staged / "reference-observer.py", "fresh30_frozen_actual_observer")
        recipes = observer.recipes()
        import torch
        assert str(torch.__version__) == helper.VERSION and torch.version.git_version == helper.GIT
        assert all(getattr(torch.version, name, None) is None for name in ("cuda", "hip", "xpu"))
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        assert torch.backends.cpu.get_cpu_capability() == "AVX2"
        before = helper.installed_members(torch, anchor)
        dump(output / "installed-before.json", before)
        mapped = str(Path(before["root"]) / "torch/lib/libtorch_cpu.so")
        maps_before = Path("/proc/self/maps").read_text()
        assert mapped in maps_before
        (output / "maps-before.txt").write_text(maps_before)
        report["runtime"] = dict(python=sys.executable, prefix=sys.prefix, base_prefix=sys.base_prefix,
                                  sys_path=sys.path, python_version=sys.version, pid=os.getpid(),
                                  torch_version=str(torch.__version__), torch_git=torch.version.git_version,
                                  torch_file=torch.__file__, cpu_capability="AVX2", argv=sys.orig_argv)
        report["actual_torch_executed"] = True
        observed = observer.observe_all(torch, output / "reference")
        after = helper.installed_members(torch, anchor)
        dump(output / "installed-after.json", after)
        assert before == after and len(before["members"]) == 12567
        maps_after = Path("/proc/self/maps").read_text()
        assert mapped in maps_after
        (output / "maps-after.txt").write_text(maps_after)
        raw = (output / "reference/observations.jsonl").read_bytes()
        rows = [json.loads(line) for line in raw.splitlines()]
        historical = [json.loads(line) for line in (FIXTURE / "reference/observations.jsonl").read_bytes().splitlines()]
        assert len(rows) == len(recipes) == len(historical) == 30
        for row, old, recipe, ledger in zip(rows, historical, recipes, observed["rows"]):
            assert row["recipe"] == recipe and row["case_id"] == ledger["case_id"]
            assert normalize(row) == normalize(old), (row["case_id"], "fresh/historical observed fields differ")
        assert {name: identity(FIXTURE / "producer" / name) for name in PINS} == sources
        assert {name: identity(staged / name) for name in PINS} == sources
        assert identity(args.wheel) == report["wheel_before"]
        assert identity(helper_path) == report["helper"] and identity(__file__) == report["producer"]
        report.update(status="PASS_ACTUAL_TORCH_FROZEN30_FINITE_REFERENCE", cases=30,
                      supported_inputs=26, domain_observations=4,
                      actual_counts=observed["actual_counts"], immutable_installed_members=12567,
                      immutable_wheel_members_verified_before_and_after=True,
                      historical_observed_fields_equal=True,
                      address_comparison="within-checkpoint alias classes; all other fields are exact",
                      custody_scope="exact wheel, all immutable installed Torch bytes, process maps; shared support environment",
                      artifacts={name: identity(output / name) for name in (
                          "reference/observations.jsonl", "reference/observer-report.json",
                          "installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt")})
    except BaseException as error:
        report.update(status="FAIL_FRESH_FROZEN30_REFERENCE", error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases", "actual_counts", "historical_observed_fields_equal")}, sort_keys=True))


if __name__ == "__main__":
    main()
