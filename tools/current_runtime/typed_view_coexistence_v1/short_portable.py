#!/usr/bin/env python3
"""Link a separately declared short-output diagnostic caller through the unchanged full image16 build gate."""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
IMAGE = ROOT / "tools/current_runtime/linker_image16_v1/portable.py"
IMAGE_SHA = "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load_image():
    raw = IMAGE.read_bytes()
    need(identity(raw)["sha256"] == IMAGE_SHA, "complete original image16 wrapper")
    spec = importlib.util.spec_from_file_location("coexist_short_original_image16", IMAGE)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(IMAGE), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(IMAGE.read_bytes() == raw, "whole image16 wrapper unchanged on import")
    return module


def derive(capacity):
    need(type(capacity) is int and capacity in (32, 63), "two explicit actual caller output extents")
    image = load_image()
    original_module, original, image_proof = image.module()
    entry = ("coexist60028_short" + str(capacity) + "_step").encode("ascii")
    before = b'            request = b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"\n'
    after = b'            request = b"HIACGS01" + struct.pack("<3Q", len(objects), ' + str(len(entry)).encode() + b', 0) + ' + repr(entry).encode() + b'\n'
    bind_before = b'        bind(Path(__file__).resolve())\n'
    bind_after = bind_before + b'        bind(_SHORT_WRAPPER, _SHORT_WRAPPER_SHA)\n'
    report_before = b'    report["linker_image16_derivation"] = _IMAGE16_DERIVATION\n'
    report_after = report_before + b'    report["short_output_companion_derivation"] = _SHORT_DERIVATION\n'
    edits = []
    derived = original
    for label, old, new in (("explicit actual link entry", before, after),
                            ("complete physical wrapper input", bind_before, bind_after),
                            ("complete companion source derivation", report_before, report_after)):
        need(derived.count(old) == 1, label + ": one complete original context")
        position = derived.index(old)
        prior = derived
        derived = derived[:position] + new + derived[position + len(old):]
        need(derived.count(new) == 1, label + ": one complete inverse context")
        edits.append(dict(name=label, before=old.decode(), after=new.decode(), count=1,
            positions=[position], inverse_positions=[position], input=identity(prior), output=identity(derived)))
    inverse = derived
    for row in reversed(edits):
        old, new = row["before"].encode(), row["after"].encode()
        at, = row["inverse_positions"]
        need(identity(inverse) == row["output"] and inverse[at:at + len(new)] == new
             and inverse.count(new) == 1, "complete companion stage inverse")
        inverse = inverse[:at] + old + inverse[at + len(new):]
        need(identity(inverse) == row["input"], "complete restored stage identity")
    need(inverse == original, "whole image16 implementation restored byte-for-byte")
    proof = dict(schema="heptatorch.typed-view-coexistence.short-caller-build-derivation.v1",
        original=identity(original), current=identity(derived), edits=edits,
        complete_original_image16_derivation=image_proof,
        capacity=capacity, actual_link_entry=entry.decode(),
        original_entry="step", original_link_limits_unchanged=True,
        original_stack_path_limit=8384512, original_stack_reserve_bytes=4096,
        source_only=True, production_qualification_transferred=False)
    return original_module, derived, proof


def module(capacity):
    original, derived, proof = derive(capacity)
    result = types.ModuleType("explicit_coexistence_short_output_portable")
    result.__file__ = original.__file__
    for key in ("_IMAGE16_WRAPPER", "_IMAGE16_WRAPPER_SHA", "_IMAGE16_LOCK",
                "_IMAGE16_LOCK_SHA", "_IMAGE16_DERIVATION"):
        result.__dict__[key] = original.__dict__[key]
    result.__dict__.update(_SHORT_WRAPPER=Path(__file__).resolve(),
        _SHORT_WRAPPER_SHA=identity(Path(__file__).read_bytes())["sha256"], _SHORT_DERIVATION=proof)
    exec(compile(derived, str(original.__file__) + ":explicit-short-output-" + str(capacity),
                 "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(result.LIMITS == original.LIMITS, "every complete original compiler/module/object/stack/link limit")
    return result, derived, proof


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal -I -S -B with assertions")
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--short-capacity", type=int, choices=(32, 63), required=True)
    args, remaining = parser.parse_known_args()
    implementation, _, _ = module(args.short_capacity)
    return implementation.main(remaining)


if __name__ == "__main__":
    raise SystemExit(main())
