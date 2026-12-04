#!/usr/bin/env python3
"""Apply recovered count source to the explicitly pinned NEW command136 predecessor."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
NAME = rb"[A-Za-z_][A-Za-z_0-9]*"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def body(data, name):
    matches = list(re.finditer(rb"^fn " + re.escape(name) + rb"\(", data, re.M))
    if len(matches) != 1:
        raise ValueError(f"expected one {name!r} definition")
    start = matches[0].start()
    return data[start:data.index(b"\nend\n", start) + 5]


def contract():
    value = json.loads((HERE / "source-contract.recovery.json").read_text())
    for name, expected in value["files"].items():
        if sha((HERE / name).read_bytes()) != expected:
            raise ValueError("component source digest mismatch: " + name)
    return value


def transition(parser):
    delta = json.loads((HERE / "parser-transition.json").read_text())
    if sha(parser) != delta["parent_source_sha256"]:
        raise ValueError("unexpected axis payload parser predecessor")
    result = parser.decode("ascii")
    for change in delta["replacements"]:
        if result.count(change["before"]) != 1:
            raise ValueError("parser transition anchor mismatch: " + change["purpose"])
        result = result.replace(change["before"], change["after"], 1)
    if sha(result.encode()) != delta["result_source_sha256"]:
        raise ValueError("parser transition result digest mismatch")
    restored = result
    for change in reversed(delta["replacements"]):
        if restored.count(change["after"]) != 1:
            raise ValueError("parser inverse anchor mismatch: " + change["purpose"])
        restored = restored.replace(change["after"], change["before"], 1)
    if restored.encode() != parser:
        raise ValueError("parser transition is not exactly reversible")
    return result.encode()


def source_pin_report(parent, projected):
    pins = contract()
    prior = body(parent, b"predicate_command")
    if sha(prior) != pins["parent_command136_sha256"]:
        raise ValueError("expected the exact command136 predecessor")
    retained = prior.replace(b"fn predicate_command(", b"fn count_nonzero_previous_command(", 1)
    if body(projected, b"count_nonzero_previous_command") != retained:
        raise ValueError("command136 predecessor was not retained exactly")
    if body(projected, b"predicate_command") != (HERE / "command.hepta").read_bytes():
        raise ValueError("command138 source mismatch")
    if b"".join(body(projected, name) for name in (b"opt_in_count_nonzero", b"opt_in_count_nonzero_dispatch")) != (HERE / "count.hepta").read_bytes():
        raise ValueError("count composition source mismatch")
    parser_name = b"f64_previous_to_command"
    if body(projected, parser_name) != transition(body(parent, parser_name)):
        raise ValueError("axis payload parser transition mismatch")
    for name, expected in pins["unchanged_functions"].items():
        if sha(body(parent, name.encode())) != expected or body(parent, name.encode()) != body(projected, name.encode()):
            raise ValueError("reused native primitive changed: " + name)
    return {"schema": "heptatorch.native-count-nonzero-source-pins.v1",
            "status": "SOURCE_PINS_VERIFIED_NATIVE_NOT_RUN", "native_executed": False,
            "canonical_credit": False, "exact_parser_inverse": True,
            "contract_sha256": sha((HERE / "source-contract.recovery.json").read_bytes()),
            "parent_source_sha256": sha(parent), "projected_source_sha256": sha(projected),
            "parser_before_sha256": sha(body(parent, parser_name)),
            "parser_after_sha256": sha(body(projected, parser_name)),
            "files": pins["files"], "commands": pins["commands"],
            "unchanged_functions": pins["unchanged_functions"]}


def project(parent):
    contract()
    if re.search(rb"^fn opt_in_count_nonzero\(", parent, re.M):
        raise ValueError("command138 was already installed")
    entry = body(parent, b"entry")
    selected = re.search(rb'  integral_scan_selected:bool = compare.eq\((' + NAME + rb'),integral_scan_code\)\n', entry)
    if selected is None:
        raise ValueError("explicit command136 entry selector is required")
    route = re.compile(rb'  (' + NAME + rb'):bool = bool.or\(integral_scan_prior,integral_scan_selected\)\n')
    if len(list(route.finditer(entry))) != 1:
        raise ValueError("unexpected command136 route structure")
    replacement = (b'  count_nonzero_prior:bool = bool.or(integral_scan_prior,integral_scan_selected)\n'
                   b'  count_nonzero_code:u64 = const() {"value":138}\n'
                   b'  count_nonzero_selected:bool = compare.eq(' + selected[1] + b',count_nonzero_code)\n')
    entry_next = route.sub(lambda m: replacement + b'  ' + m[1] + b':bool = bool.or(count_nonzero_prior,count_nonzero_selected)\n', entry, count=1)
    prior = body(parent, b"predicate_command")
    parser = body(parent, b"f64_previous_to_command")
    result = parent.replace(entry, entry_next, 1).replace(prior, prior.replace(
        b"fn predicate_command(", b"fn count_nonzero_previous_command(", 1), 1)
    result = result.replace(parser, transition(parser), 1)
    result += (HERE / "count.hepta").read_bytes() + (HERE / "command.hepta").read_bytes()
    source_pin_report(parent, result)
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
    if sha(parent) != a.parent_sha256:
        raise ValueError("parent source digest mismatch")
    projected = project(parent)
    with tempfile.TemporaryDirectory(prefix="heptatorch-count-nonzero-") as temp:
        source = Path(temp) / "runtime.hepta"
        source.write_bytes(projected)
        command = [sys.executable, "-I", "-B", str(a.runtime_tools / "partition.py"),
                   "--runtime", str(source), "--name", "native-count-nonzero",
                   "--prefix", "countnonzero", "--output", str(a.output)]
        if a.expected_build:
            command += ["--expected-build", str(a.expected_build)]
        subprocess.run(command, check=True)
    (a.output / "source-pins.json").write_text(json.dumps(source_pin_report(parent, projected), indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
