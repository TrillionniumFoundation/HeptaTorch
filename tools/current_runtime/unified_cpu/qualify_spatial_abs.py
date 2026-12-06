#!/usr/bin/env python3
"""Rebind the original #118 differential to the exact matched spatial profiles."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_spatial_abs import project

QUALIFIER = "adf743cfb7f31e2ce1a2032e8f746fd24d7a3f31c06ff092feb8b2b1906929bb"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("repository", "source", "parent-build", "candidate-build", "output"):
        p.add_argument("--" + key, type=lambda x: Path(x).resolve(), required=True)
    p.add_argument("--f64-trunc-snan", choices=("quiet", "preserve"), required=True)
    a = p.parse_args()
    if not __debug__:
        p.error("assertions required")
    original = a.repository / "tools/current_runtime/opt_in_abs/qualify.py"
    raw = original.read_bytes()
    if sha(raw) != QUALIFIER:
        raise ValueError("original #118 qualifier changed")
    source = a.source.read_bytes()
    pins = {}
    for key, folder, have_abs in (("PARENT", a.parent_build, False), ("CANDIDATE", a.candidate_build, True)):
        expected = project(source, a.f64_trunc_snan, have_abs)
        receipt = json.loads((folder / "build.json").read_bytes())
        image = (folder / "heptatorch").read_bytes()
        assert (folder / "runtime.hepta").read_bytes() == expected
        assert receipt["source_sha256"] == sha(expected) and receipt["native_sha256"] == sha(image)
        pins[key] = sha(image)
    ns = {"__name__": "explicit_spatial_abs_replay", "__file__": str(original)}
    exec(compile(raw, str(original), "exec"), ns)
    ns.update(pins)
    sys.argv = [str(original), "--repository", str(a.repository), "--parent",
                str(a.parent_build / "heptatorch"), "--candidate", str(a.candidate_build / "heptatorch"),
                "--output", str(a.output)]
    ns["main"]()


if __name__ == "__main__":
    main()
