"""Reconstruct the exact shared-F32 public147 HIA repair from the fixed3390 source."""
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
PARENT = {"bytes":11114946,"sha256":"f4539917249bb2449ceeda894c4b279ffd68af88a96025bac85f30e4a72022d0"}
CANDIDATE = {"bytes":11117245,"sha256":"78c473c0f8fc83999300e5925130d80d4b9c9c5393bb17838b7edad0568c7373"}
PARTS = [{"bytes":2778736,"sha256":"a2f17390abc5f3cec9d1c034e93f6a10095fa60ef35c812ac124e230854fb7c9"},{"bytes":2778737,"sha256":"0cba93ec5848565622c945de6e22d27887d06d6c9811f9d833b2fb5199e1fbac"},{"bytes":2778736,"sha256":"23a57008b5a39947397d10a651d292874a27c473e8db30e508ad25386c6d0178"},{"bytes":2778737,"sha256":"abb70bafc5d8bbaae4dcbbbb48ab1f9cf56b583378b782a48c1b8d76d7fd9576"}]
HELPER = {"bytes":2272,"sha256":"f1ab963fa9eeb11d67e5be61a4dd06b75ad096503e4c2aed0b57f4c333c4ca94"}
REPLACEMENT = {"bytes":14128,"sha256":"cdef77e80403258a77dd6e3bbb46b07c8e24a41f3f067e63bce8cd9590af5bdb"}
ORIGINAL_COMMAND = {"bytes":14101,"sha256":"267d31455f015e484d981d104ecac3b7c9240299312dac8de46fcf0a8da1d9be"}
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
        path = root / "reports/rankn_f32_retain3379_v1/current-source-v1" / ("aggregate.part-%d.hepta" % index)
        raw, facts = receive(path, expected)
        inputs[str(path)] = (raw, facts, expected)
        parts.append(raw)
    parent = b"".join(parts)
    need(identity(parent) == PARENT, "complete fixed3390 parent")
    helper_path, replacement_path = HERE / "helper.hepta", HERE / "rankn_command.hepta"
    helper, hf = receive(helper_path, HELPER)
    replacement, rf = receive(replacement_path, REPLACEMENT)
    inputs[str(helper_path)] = (helper, hf, HELPER)
    inputs[str(replacement_path)] = (replacement, rf, REPLACEMENT)
    matches = list(re.finditer(rb"(?m)^fn rankn_command\([^\n]*\n[\s\S]*?^end\n", parent))
    need(len(matches) == 1, "unique complete original rankn_command")
    original = matches[0].group()
    need(identity(original) == ORIGINAL_COMMAND and parent.count(original) == 1,
         "entire original command body")
    need(replacement.startswith(b"fn rankn_command(")
         and helper.startswith(b"fn ranknshared147_query_lookup(")
         and b"fn ranknshared147_query_lookup(" not in parent,
         "fixed complete replacement and fresh helper")
    candidate = parent.replace(original, replacement, 1) + helper
    need(identity(candidate) == CANDIDATE, "entire exact3391 HIA candidate")
    head = candidate[:-len(helper)]
    need(head.count(replacement) == 1 and head.replace(replacement, original, 1) == parent,
         "whole original source inverse")
    start = matches[0].start()
    need(head[start:start + len(replacement)] == replacement
         and head[:start] + original + head[start + len(replacement):] == parent,
         "whole coordinate inverse")
    headers = re.findall(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", candidate)
    need(len(headers) == len(set(headers)) == 3391, "complete unique function population")
    for name, (original_raw, facts, expected) in inputs.items():
        raw, after_facts = receive(name, expected)
        need(raw == original_raw and facts == after_facts, "all complete inputs unchanged")
    return candidate, dict(
        schema="heptatorch.rankn147.shared-f32-query.literal-composition.v1",
        status="PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY",
        parent=PARENT, candidate=CANDIDATE, original_functions=3390, functions=3391,
        changed=["rankn_command"], added=["ranknshared147_query_lookup"],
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
