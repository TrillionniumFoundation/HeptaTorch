#!/usr/bin/env python3
"""Apply a pinned native axis extension with an exact reversible kernel edit."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

NAME = rb"[A-Za-z_][A-Za-z_0-9]*"
SCHEMA = "heptatorch.recovered-axis-extension.v1"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def body(data, name):
    name = name.encode() if isinstance(name, str) else name
    matches = list(re.finditer(rb"^fn " + re.escape(name) + rb"\(", data, re.M))
    if len(matches) != 1:
        raise ValueError("expected one native function: " + name.decode())
    start = matches[0].start()
    return data[start:data.index(b"\nend\n", start) + 5]


def names(data):
    result = re.findall(rb"^fn (" + NAME + rb")\(", data, re.M)
    if len(set(result)) != len(result):
        raise ValueError("duplicate native function")
    return set(result)


class Component:
    def __init__(self, directory):
        self.directory = Path(directory).resolve()

    def source_contract(self):
        path = self.directory / "source-contract.json"
        contract = json.loads(path.read_text())
        if contract["schema"] != SCHEMA:
            raise ValueError("unexpected axis extension contract schema")
        if sha(Path(__file__).read_bytes()) != contract["projection_driver_sha256"]:
            raise ValueError("common axis projection driver digest mismatch")
        if set(contract["files"]) != {"command.hepta", "kernel-transition.json"}:
            raise ValueError("unexpected component file set")
        for name, expected in contract["files"].items():
            if sha((self.directory / name).read_bytes()) != expected:
                raise ValueError("component source digest mismatch: " + name)
        transition = json.loads((self.directory / "kernel-transition.json").read_text())
        if transition["functions"] != ["opt_in_integral_reduce_axis", "opt_in_integral_axis_extrema_word"]:
            raise ValueError("unexpected shared native function set")
        if transition["old_sha256"] != contract["parent_shared_kernel_sha256"]:
            raise ValueError("parent shared kernel digest mismatch")
        if transition["new_sha256"] != contract["shared_kernel_sha256"]:
            raise ValueError("result shared kernel digest mismatch")
        opcode = contract["opcode"]
        if opcode not in (132, 136):
            raise ValueError("unsupported extension opcode")
        command = (self.directory / "command.hepta").read_bytes()
        exact_code = f'  axis_command:u64 = const() {{"value":{opcode}}}\n'.encode()
        if command.count(exact_code) != 1 or command.count(b"  selected:bool = compare.eq(opcode,axis_command)\n") != 1:
            raise ValueError("extension command must select exactly its opcode")
        target = ('{"function":"' + contract["previous_dispatch"] + '"}').encode()
        if command.count(target) != 1:
            raise ValueError("extension previous dispatcher mismatch")
        return contract

    def kernel(self, source, transition):
        return b"".join(body(source, name) for name in transition["functions"])

    def transformed_kernel(self, parent, contract):
        transition = json.loads((self.directory / "kernel-transition.json").read_text())
        before = self.kernel(parent, transition)
        if sha(before) != transition["old_sha256"]:
            raise ValueError("unexpected shared axis kernel predecessor")
        after = before
        for change in transition["replacements"]:
            old, new = change["before"].encode(), change["after"].encode()
            if not old or after.count(old) != 1:
                raise ValueError("kernel transition anchor mismatch: " + change["purpose"])
            after = after.replace(old, new, 1)
        if sha(after) != transition["new_sha256"]:
            raise ValueError("kernel transition result digest mismatch")
        inverse = after
        for change in reversed(transition["replacements"]):
            old, new = change["before"].encode(), change["after"].encode()
            if not new or inverse.count(new) != 1:
                raise ValueError("kernel inverse anchor mismatch: " + change["purpose"])
            inverse = inverse.replace(new, old, 1)
        if inverse != before:
            raise ValueError("kernel inverse does not reproduce parent bytes")
        return before, after, transition

    def entry_projection(self, entry, contract):
        prior = contract["parent_route_prefix"].encode()
        current = contract["route_prefix"].encode()
        code = str(contract["opcode"]).encode()
        parent_code = str(contract["parent_opcode"]).encode()
        literal = b'  ' + prior + b'_code:u64 = const() {"value":' + parent_code + b'}\n'
        if entry.count(literal) != 1:
            raise ValueError("parent entry opcode constant mismatch")
        selector = re.compile(b"  " + prior + rb"_selected:bool = compare.eq\((" + NAME + b")," + prior + rb"_code\)\n")
        matches = list(selector.finditer(entry))
        if len(matches) != 1:
            raise ValueError("expected one exact parent opcode entry selector")
        opcode = matches[0][1]
        route = re.compile(b"  (" + NAME + b"):bool = bool.or\\(" + prior + b"_prior," + prior + rb"_selected\)\n")
        if len(list(route.finditer(entry))) != 1:
            raise ValueError("expected one exact parent entry route")
        if re.search(rb"\b" + current + rb"_(?:prior|code|selected)\b", entry):
            raise ValueError("extension entry route already exists")
        inserted = (b"  " + current + b"_prior:bool = bool.or(" + prior + b"_prior," + prior + b"_selected)\n"
                    b"  " + current + b'_code:u64 = const() {"value":' + code + b"}\n"
                    b"  " + current + b"_selected:bool = compare.eq(" + opcode + b"," + current + b"_code)\n")
        return route.sub(lambda m: inserted + b"  " + m[1] + b":bool = bool.or(" + current + b"_prior," + current + b"_selected)\n", entry, count=1)

    def source_pin_report(self, parent, projected):
        contract = self.source_contract()
        before, after, transition = self.transformed_kernel(parent, contract)
        dispatch = body(parent, "predicate_command")
        if sha(dispatch) != contract["parent_dispatch_sha256"]:
            raise ValueError("unexpected parent public dispatcher")
        previous_name = contract["previous_dispatch"]
        previous = dispatch.replace(b"fn predicate_command(", ("fn " + previous_name + "(").encode(), 1)
        if body(projected, previous_name) != previous:
            raise ValueError("parent dispatcher was not retained exactly")
        if body(projected, "predicate_command") != (self.directory / "command.hepta").read_bytes():
            raise ValueError("new dispatcher differs from pinned component")
        if body(projected, "entry") != self.entry_projection(body(parent, "entry"), contract):
            raise ValueError("entry projection differs from the exact selector edit")
        if self.kernel(projected, transition) != after:
            raise ValueError("projected shared kernel mismatch")
        old_names = names(parent)
        new_names = names(projected)
        if new_names != old_names | {previous_name.encode()}:
            raise ValueError("unexpected function additions or removals")
        changed = {b"entry", b"predicate_command"} | {name.encode() for name in transition["functions"]}
        for name in old_names - changed:
            if body(parent, name) != body(projected, name):
                raise ValueError("unrelated function changed: " + name.decode())
        pinned = ["entry", "predicate_command", previous_name] + transition["functions"]
        return {
            "schema": "heptatorch.recovered-axis-source-pins.v1",
            "status": "SOURCE_PINS_VERIFIED_NATIVE_NOT_RUN",
            "native_executed": False,
            "canonical_credit": False,
            "reconstruction": contract["reconstruction"],
            "contract_sha256": sha((self.directory / "source-contract.json").read_bytes()),
            "projection_driver_sha256": contract["projection_driver_sha256"],
            "component_projector_sha256": sha((self.directory / "project.py").read_bytes()),
            "parent_source_sha256": sha(parent),
            "projected_source_sha256": sha(projected),
            "files": contract["files"],
            "opcode": contract["opcode"],
            "commands": contract["commands"],
            "shared_kernel_before_sha256": sha(before),
            "shared_kernel_after_sha256": sha(after),
            "transition_exact_inverse_verified": True,
            "unrelated_function_bodies_unchanged": True,
            "new_function_count": len(new_names) - len(old_names),
            "projected_function_sha256": {name: sha(body(projected, name)) for name in pinned},
        }

    def project(self, parent):
        contract = self.source_contract()
        if contract["previous_dispatch"].encode() in names(parent):
            raise ValueError("extension dispatcher already installed")
        before, after, transition = self.transformed_kernel(parent, contract)
        dispatch = body(parent, "predicate_command")
        if sha(dispatch) != contract["parent_dispatch_sha256"]:
            raise ValueError("unexpected parent dispatcher")
        entry = body(parent, "entry")
        result = parent.replace(entry, self.entry_projection(entry, contract), 1)
        previous = dispatch.replace(b"fn predicate_command(", ("fn " + contract["previous_dispatch"] + "(").encode(), 1)
        result = result.replace(dispatch, previous, 1)
        for name in transition["functions"]:
            result = result.replace(body(before, name), body(after, name), 1)
        result += (self.directory / "command.hepta").read_bytes()
        self.source_pin_report(parent, result)
        return result

    def main(self):
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument("--parent-source", type=Path, required=True)
        parser.add_argument("--parent-sha256", required=True)
        parser.add_argument("--runtime-tools", type=Path, default=self.directory.parent)
        parser.add_argument("--output", type=Path, required=True)
        parser.add_argument("--expected-build", type=Path)
        args = parser.parse_args()
        parent = args.parent_source.read_bytes()
        if sha(parent) != args.parent_sha256:
            raise ValueError("parent source digest mismatch")
        contract = self.source_contract()
        projected = self.project(parent)
        with tempfile.TemporaryDirectory(prefix="heptatorch-recovered-axis-") as directory:
            source = Path(directory) / "runtime.hepta"
            source.write_bytes(projected)
            command = [sys.executable, "-I", "-B", str(args.runtime_tools / "partition.py"),
                       "--runtime", str(source), "--name", "native-integral-axis-" + str(contract["opcode"]),
                       "--prefix", "integralaxis" + str(contract["opcode"]), "--output", str(args.output)]
            if args.expected_build:
                command += ["--expected-build", str(args.expected_build)]
            subprocess.run(command, check=True)
        (args.output / "source-pins.json").write_text(json.dumps(self.source_pin_report(parent, projected), indent=2, sort_keys=True) + "\n")
