"""Reconstruct the exact F32 opcode69 ownership bridge from fixed whole3392 source."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = {"bytes":11120421,"sha256":"6de5aee85232dcce0c897e092f9e3a1143e74466201894a283e2b6a3292a901f"}
CANDIDATE = {"bytes":11123221,"sha256":"d2227485e76ed2a8077490b33231f996a6254da4c4ed603674e28636841c7c94"}
PARTS = [{"bytes":2778736,"sha256":"a2f17390abc5f3cec9d1c034e93f6a10095fa60ef35c812ac124e230854fb7c9"},{"bytes":2778763,"sha256":"334b0ceada829b1f6a07ced7230b7f9911756e7402a4e893233cddbe0882705f"},{"bytes":2778736,"sha256":"23a57008b5a39947397d10a651d292874a27c473e8db30e508ad25386c6d0178"},{"bytes":2784186,"sha256":"a922c17ccb79a02efcd07e5d90fdcb320121e8ff178dd7ca8ef7cbeb78665e47"}]
HELPER = {"bytes":2792,"sha256":"198ae5254cd0991e52eed3467bf05c711893c47b777e3fa2b92f5073b34f3bfb"}
REPLACEMENT = {"bytes":25166,"sha256":"803cfad98a90d3b20e00896006bf14db8ce7065588a00d138fea448fb9c1fcc1"}
ORIGINAL_COMMAND = {"bytes":25158,"sha256":"d99d606eadf6472643f49968319131dd488d9a687493033bfea5f6e6b78bfdaa"}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(info):
    return tuple(getattr(info, field) for field in FIELDS)


def receive(path, expected):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path,
         "canonical ordinary complete source required: " + str(path))
    with path.open("rb") as stream:
        need(physical(os.fstat(stream.fileno())) == physical(before), "same opened source")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    need(physical(before) == physical(after) == physical(path.lstat())
         and len(raw) == before.st_size and identity(raw) == expected,
         "unchanged whole source and fixed identity: " + str(path))
    need(path.read_bytes() == raw and physical(path.lstat()) == physical(before),
         "complete independent source reread")
    return raw, physical(before)


def compose(root):
    inputs = {}
    parts = []
    for index, expected in enumerate(PARTS):
        path = root / "reports/rankn_graph147_query_v1/source-v1" / ("aggregate.part-%d.hepta" % index)
        raw, facts = receive(path, expected)
        inputs[str(path)] = (raw, facts, expected)
        parts.append(raw)
    parent = b"".join(parts)
    need(identity(parent) == PARENT, "complete fixed3392 parent")
    helper_path, replacement_path = HERE / "helper.hepta", HERE / "rng_command.hepta"
    helper, hf = receive(helper_path, HELPER)
    replacement, rf = receive(replacement_path, REPLACEMENT)
    inputs[str(helper_path)] = (helper, hf, HELPER)
    inputs[str(replacement_path)] = (replacement, rf, REPLACEMENT)
    matches = list(re.finditer(rb"(?m)^fn rng_command\([^\n]*\n[\s\S]*?^end\n", parent))
    need(len(matches) == 1, "unique complete original rng_command")
    original = matches[0].group()
    need(identity(original) == ORIGINAL_COMMAND and parent.count(original) == 1,
         "entire original command body")
    need(replacement.startswith(b"fn rng_command(")
         and helper.startswith(b"fn owner69_f32_strided_view(")
         and b"fn owner69_f32_strided_view(" not in parent,
         "fixed complete replacement and fresh helper")
    candidate = parent.replace(original, replacement, 1) + helper
    need(identity(candidate) == CANDIDATE, "entire exact3393 HIA candidate")
    head = candidate[:-len(helper)]
    need(head.count(replacement) == 1 and head.replace(replacement, original, 1) == parent,
         "whole original source inverse")
    start = matches[0].start()
    need(head[start:start + len(replacement)] == replacement
         and head[:start] + original + head[start + len(replacement):] == parent,
         "whole coordinate inverse")
    headers = re.findall(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", candidate)
    need(len(headers) == len(set(headers)) == 3393, "complete unique function population")
    for name, (original_raw, facts, expected) in inputs.items():
        raw, after_facts = receive(name, expected)
        need(raw == original_raw and facts == after_facts, "all complete inputs unchanged")
    return candidate, dict(
        schema="heptatorch.current3393.opcode69.literal-composition.v1",
        status="PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY",
        parent=PARENT, candidate=CANDIDATE, original_functions=3392, functions=3393,
        changed=["rng_command"], added=["owner69_f32_strided_view"],
        whole_global_and_coordinate_inverses=True,
        complete_input_identities={name: row[2] for name, row in inputs.items()},
        all_inputs_unchanged=True, HIA_executed=False, native_executed=False,
        Torch_executed=False, full_pytorch_rewrite_complete=False, qualification="HOLD")


def main():
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.version_info[:2] == (3, 12),
         "CPython3.12 -I -S -B with assertions required")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    candidate, report = compose(args.root.absolute())
    need(not args.output.exists() and not args.report.exists()
         and args.output.absolute() != args.report.absolute(), "fresh distinct output paths")
    for path in (args.output, args.report):
        path.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as stream:
        stream.write(candidate)
    with args.report.open("xb") as stream:
        stream.write((json.dumps(report, sort_keys=True, indent=2) + "\n").encode())
    need(args.output.read_bytes() == candidate, "complete written HIA output")
    print(json.dumps(dict(status=report["status"], candidate=CANDIDATE), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
