#!/usr/bin/env python3
"""Add native command 130 to an explicit current-runtime source candidate."""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
NAME = rb"[A-Za-z_][A-Za-z_0-9]*"


def body(data, name):
    marker = b"fn " + name + b"("
    locations = list(re.finditer(rb"^" + re.escape(marker), data, re.M))
    if len(locations) != 1:
        raise ValueError(f"expected one function {name!r}")
    start = locations[0].start()
    end = data.index(b"\nend\n", start) + 5
    return data[start:end]


def project(parent):
    """Preserve every existing function except the explicit entry dispatcher.

    The old predicate dispatcher is retained verbatim under a new local name.
    Callers must bind the parent SHA before invoking this composable projection.
    """
    for name in (b"opt_in_integral_prod_axis", b"integral_axis_previous_command"):
        if re.search(rb"^fn " + name + rb"\(", parent, re.M):
            raise ValueError("axis product was already projected")
    entry = body(parent, b"entry")
    route = re.compile(
        rb'(  (' + NAME + rb'):u64 = const\(\) \{"value":12[4-9]\}\n'
        rb'  (' + NAME + rb'):bool = compare.le\((' + NAME + rb'),\2\)\n)'
        rb'  (' + NAME + rb'):bool = bool.and\((' + NAME + rb'),\3\)\n')
    sites = list(route.finditer(entry))
    if len(sites) != 1:
        raise ValueError("expected one bounded 108..124/129 command route")
    def add_selected_command(match):
        return (match[1]
                + b'  integral_axis_prior:bool = bool.and(' + match[6] + b',' + match[3] + b')\n'
                + b'  integral_axis_code:u64 = const() {"value":130}\n'
                + b'  integral_axis_selected:bool = compare.eq(' + match[4] + b',integral_axis_code)\n'
                + b'  ' + match[5] + b':bool = bool.or(integral_axis_prior,integral_axis_selected)\n')
    enlarged = route.sub(add_selected_command, entry, count=1)
    predicate = body(parent, b"predicate_command")
    previous = predicate.replace(b"fn predicate_command(", b"fn integral_axis_previous_command(", 1)
    command = (HERE / "command.hepta").read_bytes()
    kernel = (HERE / "prod_axis.hepta").read_bytes()
    result = parent.replace(entry, enlarged, 1).replace(predicate, previous, 1) + kernel + command
    if result.count(b'"function":"opt_in_integral_prod_axis"') != 1:
        raise ValueError("unexpected command/kernel call structure")
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--parent-sha256", required=True)
    p.add_argument("--runtime-tools", type=Path, default=HERE.parent)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expected-build", type=Path)
    a = p.parse_args()
    parent = a.parent_source.read_bytes()
    if hashlib.sha256(parent).hexdigest() != a.parent_sha256:
        raise ValueError("parent source digest mismatch")
    candidate = project(parent)
    with tempfile.TemporaryDirectory(prefix="heptatorch-integral-axis-") as temporary:
        source = Path(temporary) / "runtime.hepta"
        source.write_bytes(candidate)
        command = [sys.executable, "-I", "-B", str(a.runtime_tools / "partition.py"),
                   "--runtime", str(source), "--name", "native-integral-axis-product",
                   "--prefix", "integralaxis", "--output", str(a.output)]
        if a.expected_build:
            command += ["--expected-build", str(a.expected_build)]
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
