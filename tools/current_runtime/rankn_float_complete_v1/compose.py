#!/usr/bin/env python3
"""Compose all floating kernels with the complete empty-geometry repair."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, raw, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def compose(parent_path=None):
    assert __debug__, "assertions enabled"
    captured, inherited = {}, {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        assert path.is_file(), str(path)
        raw = path.read_bytes()
        identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        assert identity(before) == identity(path.stat()) and len(raw) == before.st_size, str(path)
        assert expected is None or sha(raw) == expected, str(path)
        captured[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
        return raw
    contract = json.loads(read(HERE / "parents.json"))
    assert contract["schema"] == "heptatorch.rankn-float-complete.parents.v1"
    parent_script = HERE.parent / "rankn_float_classify_v1/compose.py"
    parent_code = read(parent_script, contract["parent_composer_sha256"])
    if parent_path is None:
        parent, prior = load(parent_script, parent_code, "complete_float_parent").compose()
        assert prior["complete_parent_inverse"] is True
        inherited.update(prior["inputs"])
        inherited.update(prior["parent_inputs"])
    else:
        parent = read(parent_path, contract["parent_source_sha256"])
    assert sha(parent) == contract["parent_source_sha256"]
    patch_dir = HERE.parent / "rankn_empty_tensor_v1"
    for relative, digest in contract["patch_sources"].items():
        read(patch_dir / relative, digest)
    path = patch_dir / "compose.py"
    patch = load(path, read(path, contract["patch_sources"]["compose.py"]), "fixed_empty_repair")
    source, report = patch.apply(parent)
    assert report["complete_parent_inverse"] is True
    assert report["parent_source_sha256"] == contract["parent_source_sha256"]
    assert report["functions"] == report["parent_functions"] == contract["functions"]
    assert report["changed_parent_functions"] == contract["changed_functions"]
    assert report["added_functions"] == [] and report["public_dispatchers_unchanged"] is True
    for spelling, identity in report["inputs"].items():
        assert spelling not in captured or captured[spelling] == identity, spelling
        captured[spelling] = identity
    for spelling, identity in list({**inherited, **captured}.items()):
        assert len(read(Path(spelling), identity["sha256"])) == identity["bytes"]
    report.update(schema="heptatorch.rankn-float-complete.source-admission.v1",
                  status="PASS_COMPLETE_FLOAT_AND_EMPTY_SOURCE_INVERSE",
                  inputs=captured, parent_inputs=inherited,
                  floating_opcodes=[164, 165, 166, 167, 169, 170, 171, 172, 173, 174],
                  numeric_bodies_unchanged=True, canonical_promoted=False,
                  parent_mode="entire fixed aggregate" if parent_path else "complete ancestry")
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("inputs", "parent_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
