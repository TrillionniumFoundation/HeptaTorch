#!/usr/bin/env python3
"""Check the exact new HIA admission predicate over dtype and boundary inputs.

This component executes only the pure predicate. Native allocation, conversion,
graph validation and Owner behaviour are covered by separate original cases.
"""
import argparse
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import re
import time

ROOT = Path(__file__).resolve().parent
VM_PATH = ROOT.parent / "query96_fused_page_scan_r47_v2/SOURCE_MODEL.py"
VM_SHA = "cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3"
PARAMS = ["sd", "st", "sr", "sm", "real224_requires"]


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def predicate(body):
    region = body[body.index("block select("):body.index("block original_select(")]
    instructions = []
    definitions = {}
    for line in region.splitlines():
        match = re.fullmatch(r"  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?", line)
        if match:
            definitions[match[1]] = (line, match[3], match[4].split(",") if match[4] else [])
            instructions.append(match[1])
    needed = set()
    def visit(name):
        if name in PARAMS or name in needed:
            return
        line, op, operands = definitions[name]
        assert op == "const" or op.startswith("compare.") or op in ("bool.and", "bool.or")
        needed.add(name)
        for operand in operands:
            visit(operand)
    visit("cxi_selected")
    header = ",".join(name + ":u64" for name in PARAMS)
    return ("fn admission(" + header + ") -> (bool) effects(read,write,trap) entry(start)\n"
            + "block start(" + header + ")\n"
            + "\n".join(definitions[name][0] for name in instructions if name in needed)
            + "\n  ret(cxi_selected)\nend\n")


def expected(values):
    source, target, rank, mode, requires = values
    return source in {7, 8, 13} and target in {1, 2, 9, 10, 11, 12} and rank <= 4 and mode <= 1 and requires == 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    started = time.monotonic()
    patches = json.loads((ROOT / "PATCHES.json").read_bytes())
    for item in patches.values():
        assert pin(item["before_utf8"].encode()) == item["before"]
        assert pin(item["after_utf8"].encode()) == item["after"]
    public = patches["cast_public_to_copy_r48_v1"]
    before, after = public["before_utf8"].encode(), public["after_utf8"].encode()
    vm_raw = VM_PATH.read_bytes()
    assert pin(vm_raw)["sha256"] == VM_SHA
    spec = importlib.util.spec_from_file_location("pinned_hia_vm", VM_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    class VM(module.VM):
        def __init__(self, body):
            self.functions = {"admission": body}
            self.memory = bytearray()
            self.cache = {}
            self.steps = 0
            self.calls = {}
            self.reads = 0
    body = predicate(after.decode())
    vm = VM(body)
    maximum = 2 ** 64 - 1
    domains = [list(range(19)) + [maximum], list(range(19)) + [maximum],
               list(range(7)) + [maximum], list(range(4)) + [maximum], [0, 1, 2, maximum]]
    rows = list(itertools.product(*domains))
    digest = hashlib.sha256()
    selected = 0
    for values in rows:
        actual = vm.call("admission", list(values))
        assert actual is expected(values), (values, actual)
        selected += actual
        digest.update((json.dumps([*values, actual], separators=(",", ":")) + "\n").encode())
    assert not vm.memory and vm.reads == 0
    mutations = [
        ("wrong complex source", 'cx32_public_thirteen:u64 = const() {"value":13}', 'cx32_public_thirteen:u64 = const() {"value":7}'),
        ("missing tracked requirement", "bool.and(cxi_pair,real224_tracked)", "bool.or(cxi_pair,real224_tracked)"),
        ("missing rank requirement", "bool.and(cxi_tracked,lowrank)", "bool.or(cxi_tracked,lowrank)"),
        ("missing mode requirement", "bool.and(cxi_rank,mode_original)", "bool.or(cxi_rank,mode_original)"),
        ("wrong integer lower bound", 'cxi_nine:u64 = const() {"value":9}', 'cxi_nine:u64 = const() {"value":8}'),
        ("wrong integer upper bound", 'cxi_twelve:u64 = const() {"value":12}', 'cxi_twelve:u64 = const() {"value":13}'),
        ("bool omitted", "bool.or(cxi_bool,cxi_i64)", "bool.and(cxi_bool,cxi_i64)"),
        ("range conjunction inverted", "bool.and(cxi_low,cxi_high)", "bool.or(cxi_low,cxi_high)"),
    ]
    rejected = []
    for label, old, new in mutations:
        assert body.count(old) == 1
        mutated = VM(body.replace(old, new))
        witness = next((values for values in rows if mutated.call("admission", list(values)) is not expected(values)), None)
        assert witness is not None, label
        rejected.append({"mutation": label, "witness": witness})
    copy_source = patches["normalization_cast_copy_into_r46_v1"]["after_utf8"]
    copy_region = copy_source[copy_source.index("  cwi_one:u64"):copy_source.index("  v23:bool")]
    copy_body = ('fn admission(v8:u64,v11:u64,neg:u64) -> (bool) effects(read,write,trap) entry(start)\n'
                 'block start(v8:u64,v11:u64,neg:u64)\n'
                 '  v13:u64 = const() {"value":0}\n' + copy_region + '  ret(cwi_added)\nend\n')
    copy_rows = list(itertools.product(list(range(19)) + [maximum],
                                      list(range(19)) + [maximum], [0, 1, 2, maximum]))
    def copy_expected(values):
        source, target, neg = values
        return source in {7, 8} and target in {1, 2, 9, 10, 11, 12} and neg == 0
    copy_vm = VM(copy_body)
    copy_digest = hashlib.sha256()
    copy_selected = 0
    for values in copy_rows:
        actual = copy_vm.call("admission", list(values))
        assert actual is copy_expected(values), (values, actual)
        copy_selected += actual
        copy_digest.update((json.dumps([*values, actual], separators=(",", ":")) + "\n").encode())
    assert not copy_vm.memory and copy_vm.reads == 0
    copy_mutants = [
        ("negation guard removed", "bool.and(cwi_complex,cwi_unsigned)", "bool.or(cwi_complex,cwi_unsigned)"),
        ("complex source union restricted", "bool.or(cwi_c64,cwi_c128)", "bool.and(cwi_c64,cwi_c128)"),
        ("target guard removed", "bool.and(cwi_source,cwi_integer)", "bool.or(cwi_source,cwi_integer)"),
    ]
    copy_rejected = []
    for label, old, new in copy_mutants:
        assert copy_body.count(old) == 1
        mutated = VM(copy_body.replace(old, new))
        witness = next((values for values in copy_rows if mutated.call("admission", list(values)) is not copy_expected(values)), None)
        assert witness is not None, label
        copy_rejected.append({"mutation": label, "witness": witness})
    result = {"status": "PASS_EXACT_WIDE_INTEGER_ADMISSION_COMPONENT", "scope": "exact new scalar admission predicate only",
              "cases": len(rows), "admitted": selected, "domains": domains, "ordered_results_sha256": digest.hexdigest(),
              "before": pin(before), "after": pin(after), "complete_patch_pairs_pinned": True, "pure_hia": body,
              "copy_guard_cases": len(copy_rows), "copy_guard_admitted": copy_selected,
              "copy_guard_results_sha256": copy_digest.hexdigest(), "copy_guard_hia": copy_body,
              "copy_guard_rejected_mutations": copy_rejected,
              "original_vm": pin(vm_raw), "rejected_mutations": rejected, "elapsed_seconds": time.monotonic() - started,
              "complete_SOURCE_admission": None, "native_executed": False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "cases", "admitted", "elapsed_seconds")}))


if __name__ == "__main__":
    main()
