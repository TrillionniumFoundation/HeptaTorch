#!/usr/bin/env python3
"""Run the unchanged 4710-case gather producer and reader on exact1660."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS_SHA256 = "358b9c95143c42d9d16ba3cc201bdb8759078fae7f7b99c5d85c03827dc70e87"
SOURCE = "6734abfe57f487bcb6df5cdfdfea1df794d1a9c647fe0d4c20745c40c4d30904"
IMAGE = "a8c0a92dd6e472e925248fbfb247ede389af9886fc74dccd586bb27cc2403a3b"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path); before = path.lstat()
    need(stat.S_ISREG(before.st_mode), ("regular complete input", str(path)))
    raw = path.read_bytes(); after = path.lstat()
    keys = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in keys)
         and len(raw) == before.st_size, ("stable full input", str(path)))
    return raw


def config():
    raw = read(HERE / "pins.json")
    need(sha(raw) == PINS_SHA256, "whole fixed adapter configuration")
    return json.loads(raw)


def inventory():
    result = {}
    for relative, digest in config()["sources"].items():
        raw = read(ROOT / relative)
        need(sha(raw) == digest, ("unchanged original source", relative))
        result[relative] = dict(bytes=len(raw), sha256=digest)
    for p in (Path(__file__), HERE / "pins.json"):
        raw = read(p); result[str(p.relative_to(ROOT))] = dict(bytes=len(raw), sha256=sha(raw))
    return result


def reference_inventory(path):
    wanted = config()["reference_files"]
    need({p.name for p in path.iterdir()} == set(wanted), "all seven exact original reference members")
    for name, expected in wanted.items():
        raw = read(path / name)
        need(dict(bytes=len(raw), sha256=sha(raw)) == expected, ("original reference bytes", name))
    return wanted


def module(relative, name):
    raw = read(ROOT / relative)
    need(sha(raw) == config()["sources"][relative], ("whole source pin", relative))
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(ROOT / relative), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def bind(report, binary):
    binder = module("tests/rankn_half_unary_v1/check_build.py", "gather1660_original_complete_binder")
    bound = binder.bind_build(report, binary)
    need(bound["source_sha256"] == SOURCE and bound["native_sha256"] == IMAGE,
         "exact full1660 source and native image")
    return bound


def selected(phase):
    relative = "tests/rankn_gather/" + ("native.py" if phase == "native" else "replay.py")
    original = module(relative, "unchanged_gather_" + phase)
    owner, name = (original.s, "load") if phase == "native" else (original, "module")
    loader = getattr(owner, name)
    def delegated(relative, label):
        if relative == "tests/rankn_gather/build_binding.py":
            return SimpleNamespace(bind_build=bind)
        return loader(relative, label)
    setattr(owner, name, delegated)
    return original


def save(path, value):
    need(not path.exists(), ("fresh output", str(path)))
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase", choices=("native", "replay"))
    for name in ("build-report", "reference", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--binary", type=Path)
    p.add_argument("--execution", type=Path)
    args = p.parse_args()
    need(__debug__ and sys.flags.dont_write_bytecode, "assertions and -B")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    before = inventory()
    reference = reference_inventory(args.reference)
    bound = bind(args.build_report, args.binary or args.build_report.parent / "heptatorch")
    audit = module("tests/rankn_gather/verify_reference.py", "unchanged_actual_gather_reader").verify(args.reference)
    target = selected(args.phase)
    if args.phase == "native":
        need(args.binary is not None and not args.output.exists(), "fresh actual native run")
        aux = args.output.parent / (args.output.name + "-adapter")
        aux.mkdir(exist_ok=False)
        for relative, item in before.items():
            path = aux / "producer" / relative; path.parent.mkdir(parents=True, exist_ok=True)
            raw = read(ROOT / relative); need(sha(raw) == item["sha256"], "whole producer retention")
            path.write_bytes(raw)
        save(aux / "inputs.json", dict(sources=before, reference_files=reference, build=bound))
        sys.argv = [str(ROOT / "tests/rankn_gather/native.py"), "--binary", str(args.binary),
                    "--build-report", str(args.build_report), "--output", str(args.output)]
        target.main()
        result = json.loads(read(args.output / "report.json"))
        need(result["cases"] == result["gather_calls"] == 4710 and result["native_children"] == 74
             and result["frames"] == 23624 and result["owner_observations"] == 28260,
             "entire original native matrix")
        need(result["build"] == bound, "original numeric producer selected full1660")
        save(aux / "report.json", dict(status="PASS_COMPLETE1660_ORIGINAL_GATHER_NATIVE",
             source_sha256=SOURCE, native_sha256=IMAGE, build=bound, sources=before, reference_audit=audit,
             original_report_sha256=sha(read(args.output / "report.json")),
             parent_native_qualification_inherited=False, original_numerical_predicates_unchanged=True))
    else:
        need(args.execution is not None and args.binary is None and not args.output.exists(), "full actual prior execution")
        aux = args.execution.parent / (args.execution.name + "-adapter")
        inputs = json.loads(read(aux / "inputs.json"))
        need(inputs == dict(sources=before, reference_files=reference, build=bound), "same full inputs as native run")
        for relative, identity in before.items():
            need(dict(bytes=len(read(aux / "producer" / relative)), sha256=sha(read(aux / "producer" / relative))) == identity,
                 ("entire retained adapter producer", relative))
        result = target.verify(args.execution, args.build_report)
        need(result["cases"] == result["gather_calls"] == 4710 and result["native_children"] == 74
             and result["frames"] == 23624 and result["owner_observations"] == 28260
             and result["source_sha256"] == SOURCE and result["native_sha256"] == IMAGE,
             "whole physical replay on exact1660")
        for key in ("physical_output_population_sha256", "population_sha256", "literal_sha256"):
            need(result[key] == audit[key], ("all actual Torch/native output snapshots", key))
        save(args.output, result)
        save(args.output.with_suffix(".adapter.json"), dict(status="PASS_COMPLETE1660_ORIGINAL_GATHER_AND_ACTUAL_TORCH",
             source_sha256=SOURCE, native_sha256=IMAGE, build=bound, sources=before, reference_audit=audit,
             replay_sha256=sha(read(args.output)), original_numerical_predicates_unchanged=True,
             parent_native_qualification_inherited=False, full_pytorch_rewrite_complete=False))
        print(json.dumps(dict(status=result["status"], cases=4710, frames=23624, owners=28260,
                   actual_torch_outputs_joined=True, report_sha256=sha(read(args.output))), sort_keys=True), flush=True)
    need(before == inventory() and reference == reference_inventory(args.reference), "all sources and original reference unchanged")


if __name__ == "__main__":
    main()
