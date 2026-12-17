#!/usr/bin/env python3
"""Freeze a complete current HIA-to-original800 relation without runtime qualification."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
import traceback
import types

BASELINE = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
HELPER = "744ce8479fd598af7f81dc44509799806afb1722d89123a6b3b69bf4960d491a"
ORIGINAL_DELTA = "7d16640389e47e70908e4e4a48d05a46b6191ba984211d85d10263071f17b1f1"
SCHEMA = "heptatorch.frontier.generator131.complete-source-delta.v1"

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def write(path, value):
    with Path(path).open("xb") as stream:
        stream.write(encoded(value))

class Inputs:
    def __init__(self):
        self.rows = {}
    def bind(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "whole ordinary single-link source input")
        raw = path.read_bytes()
        after = path.lstat()
        fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, key) == getattr(after, key) for key in fields) and len(raw) == before.st_size,
             "source input unchanged throughout complete read")
        row = dict(bytes=len(raw), sha256=sha(raw),
            identity={key: getattr(before, key) for key in fields})
        need(expected is None or row["sha256"] == expected, "whole fixed source input identity")
        previous = self.rows.setdefault(str(path), row)
        need(previous == row, "every complete source input remains physically and textually unchanged")
        return raw
    def finish(self):
        for path, row in tuple(self.rows.items()):
            self.bind(path, row["sha256"])
        return self.rows

def original_parser(repository, inputs):
    path = repository / "tests/common2019_sum_f32_v1/source_binding.py"
    raw = inputs.bind(path, HELPER)
    module = types.ModuleType("frontier_generator131_unchanged_original_function_parser")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(inputs.bind(path, HELPER) == raw, "whole original HIA source parser unchanged")
    return module

def relation(repository, source, functions, source_sha256, inputs=None):
    repository = Path(repository).resolve(strict=True)
    need(type(functions) is int and functions >= 800, "explicit complete current function population")
    need(re.fullmatch(r"[0-9a-f]{64}", source_sha256) is not None, "explicit frozen source digest")
    inputs = inputs or Inputs()
    inputs.bind(Path(__file__).resolve())
    parser = original_parser(repository, inputs)
    original_raw = inputs.bind(repository / "tools/current_runtime/source/runtime.hepta", BASELINE)
    old_delta = json.loads(inputs.bind(repository / "tests/common2019_sum_f32_v1/source-delta.json", ORIGINAL_DELTA))
    raw = inputs.bind(source, source_sha256)
    header, current = parser.functions(raw, functions)
    old_header, original = parser.functions(original_raw, 800)
    need(original.keys() <= current.keys(), "no original800 function removed or renamed")
    modified = {name: dict(before_sha256=sha(original[name]), after_sha256=sha(current[name]))
                for name in original if original[name] != current[name]}
    added = {name: sha(body) for name, body in current.items() if name not in original}
    unchanged = len(original) - len(modified)
    need(len(current) == len(original) + len(added) == functions
         and unchanged + len(modified) == 800, "complete disjoint function census")
    core = old_delta["unchanged_numerical_core"]
    need(len(core) == 68 and all(name in current and current[name] == original[name]
         and sha(current[name]) == pin for name, pin in core.items()),
         "all sixty-eight entire original numerical bodies remain unchanged")
    restored = old_header + b"".join(original[name] if name in modified else current[name] for name in original)
    forward = header + b"".join(current[name] if name in modified or name in added else original[name]
                               for name in current)
    need(restored == original_raw and sha(restored) == BASELINE and forward == raw,
         "whole current-to800 inverse and complete forward roundtrip")
    delta = dict(schema=SCHEMA, current_source_sha256=source_sha256,
        baseline_source_sha256=BASELINE, current_functions=functions, baseline_functions=800,
        current_header_hex=header.hex(), baseline_header_hex=old_header.hex(),
        current_order_sha256=sha(parser.encoded(list(current))),
        baseline_order_sha256=sha(parser.encoded(list(original))),
        modified=modified, added=added, removed=[], unchanged_count=unchanged,
        unchanged_numerical_core=core,
        source_inverse_is_textual_ancestry_not_automatic_behavior_equivalence=True)
    proof = dict(schema="heptatorch.frontier.generator131.complete-source-freeze.v1",
        status="PASS_COMPLETE_CURRENT_TO_ORIGINAL800_SOURCE_INVERSE_ONLY",
        source_sha256=source_sha256, source_bytes=len(raw), current_functions=functions,
        baseline_source_sha256=BASELINE, baseline_functions=800,
        modified_functions=len(modified), added_functions=len(added), unchanged_functions=unchanged,
        every_modified_and_added_complete_body_bound=True,
        complete_headers_and_function_orders_bound=True,
        whole_inverse_exact=True, whole_forward_roundtrip_exact=True,
        all_68_original_numerical_bodies_byte_identical=True,
        full_source_delta=dict(bytes=len(encoded(delta)), sha256=sha(encoded(delta))),
        complete_source_inputs=inputs.finish(),
        original_generator_module_resolved_dependency_closure_still_required=True,
        original_numerical_Owner_resource_refusal_and_private_custody_predicates_still_required=True,
        original_case_groups=dict(oracle24=24, native11=11, entry59=59, dispatch=37),
        original_persistent_sessions=37, original_total_frames=4035,
        original_minimum_output_free_bytes=20 * (1 << 30),
        native_or_Torch_executed=False, historical_runtime_qualification_transferred=False,
        full_Generator131_qualified=False, full_pytorch_rewrite_complete=False)
    return delta, proof

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--functions", type=int, required=True)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use isolated Python -I -S -B with original assertions enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        delta, proof = relation(args.repository, args.source, args.functions, args.source_sha256)
        write(args.output / "source-delta.json", delta)
        write(args.output / "source-proof.json", proof)
        print(json.dumps({key: proof[key] for key in ("status", "source_sha256", "current_functions",
            "modified_functions", "added_functions", "unchanged_functions",
            "all_68_original_numerical_bodies_byte_identical", "full_Generator131_qualified")}, sort_keys=True))
    except BaseException:
        write(args.output / "failure.json", dict(status="FAIL_COMPLETE_SOURCE_FREEZE",
            traceback=traceback.format_exc(), native_or_Torch_executed=False,
            full_Generator131_qualified=False))
        raise

if __name__ == "__main__":
    main()
