#!/usr/bin/env python3
"""Join the exact captured2299 training source with the frozen native triangle layer."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
FROZEN = HERE.parent / "rankn_triangle_v1"
PARENT = (2299, 7169806, "ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3")
TRIANGLE_PARENT = (2269, 7087677, "184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839")
FROZEN_COMPOSER_SHA = "db4c729d9cfd9056f189e9a136797ad77358d73c611b6246c5fa27f8acbe0325"
FROZEN_KERNELS_SHA = "29fa8513795710ce3c2b01157a861e3bfff40a53b923b280c1feafd4099735a0"
FROZEN_TRIANGLE_SOURCE_SHA = "b7e8290af670f764eadc12eb4359f164e88edb7b1e4eedce4bd90d1809e3f611"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
EXPECTED_DEPENDENCIES = 202
EXPECTED_SOURCE = (2305, 7184627, "9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return {"bytes": len(raw), "sha256": digest(raw)}


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, field) == getattr(after, field) for field in fields)
         and len(raw) == before.st_size, "stable whole input: " + str(path))
    return raw


def compose(parent, triangle_parent):
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).absolute()
        raw = read(path)
        actual = identity(raw)
        if expected is not None:
            need(actual["sha256"] == expected, "fixed complete input: " + str(path))
        need(str(path) not in inputs or inputs[str(path)] == actual,
             "previously bound complete input unchanged: " + str(path))
        inputs[str(path)] = actual
        return raw

    producer_path = FROZEN / "compose.py"
    producer_raw = capture(producer_path, FROZEN_COMPOSER_SHA)
    scope = {"__file__": str(producer_path), "__name__": "frozen_triangle_composer"}
    exec(compile(producer_raw, str(producer_path), "exec", dont_inherit=True, optimize=0), scope)
    functions, external, once = scope["functions"], scope["external"], scope["once"]
    call = scope["CALL"]
    names, fallback, dispatch = scope["NAMES"], scope["FALLBACK"], scope["DISPATCH"]
    parent_raw = capture(parent, PARENT[2])
    triangle_raw = capture(triangle_parent, TRIANGLE_PARENT[2])
    parent_functions, original_functions = functions(parent_raw), functions(triangle_raw)
    for raw, bodies, expected in ((parent_raw, parent_functions, PARENT),
                                  (triangle_raw, original_functions, TRIANGLE_PARENT)):
        need((len(bodies), len(raw), digest(raw)) == expected, "complete exact source inventory")
        need(HEADER + b"".join(bodies.values()) == raw, "complete source extent without hidden bytes")

    kernels = capture(FROZEN / "kernels.hepta", FROZEN_KERNELS_SHA)
    authored = functions(kernels)
    need(tuple(authored) == names and b"".join(authored.values()) == kernels,
         "complete frozen native kernel inventory")

    frozen_source, frozen_report = scope["compose"](Path(triangle_parent))
    need(digest(frozen_source) == FROZEN_TRIANGLE_SOURCE_SHA
         and frozen_report["complete_parent_inverse"] and frozen_report["functions"] == 2275,
         "regenerated complete frozen triangle source and its original parent inverse")
    for path, expected in frozen_report["inputs"].items():
        raw = capture(path)
        need(identity(raw) == expected, "complete original triangle composition input")

    pending = set(external(authored))
    dependencies = {}
    while pending:
        name = pending.pop()
        if name in dependencies:
            continue
        need(name in original_functions and name in parent_functions,
             "triangle transitive call resolves in both complete parents: " + name)
        original = original_functions[name]
        need(parent_functions[name] == original,
             "complete triangle transitive dependency remains byte-identical: " + name)
        dependencies[name] = identity(original)
        pending.update(match[1].decode() for match in call.finditer(original))
    need(len(dependencies) == EXPECTED_DEPENDENCIES, "complete fixed transitive dependency census")
    need(parent_functions["rankn_views_emit_response"] == original_functions["rankn_views_emit_response"],
         "unchanged complete response convention")
    need(not (set(names) | {fallback}) & set(parent_functions), "new triangle names unassigned")
    need(not any(re.search(rb'"value"\s*:\s*60010\b', body)
                 for name, body in parent_functions.items()
                 if "command" in name or "dispatch" in name),
         "opcode 60010 unassigned in complete captured parent router set")

    old_command = parent_functions["command"]
    previous = once(old_command, b"fn command(", ("fn " + fallback + "(").encode())
    need(once(previous, ("fn " + fallback + "(").encode(), b"fn command(") == old_command,
         "complete captured dispatcher alias inverse")
    suffix = kernels + previous
    source = once(parent_raw, old_command, dispatch) + suffix
    after = functions(source)
    need((len(after), len(source), digest(source)) == EXPECTED_SOURCE,
         "fixed complete joined source identity")
    need(HEADER + b"".join(after.values()) == source, "complete joined HIA source extent")
    need(set(after) == set(parent_functions) | set(names) | {fallback} and len(after) == 2305,
         "exact complete joined function inventory")
    need([name for name in parent_functions if parent_functions[name] != after[name]] == ["command"],
         "all inherited captured training functions unchanged except outer dispatcher")
    need(source.endswith(suffix) and once(source[:-len(suffix)], dispatch, old_command) == parent_raw,
         "whole captured2299 source inverse")
    need(external(after) == external(parent_functions), "no new external native dependency")
    for name, body in {"command": dispatch, **authored, fallback: previous}.items():
        scope["check_function"](name, body)
        need(all(match[1].decode() in after for match in call.finditer(body)),
             "complete new direct call resolution: " + name)
    for name in dependencies:
        need(after[name] == original_functions[name], "unchanged dependency after composition: " + name)

    capture(__file__)
    for path, expected in inputs.items():
        need(identity(read(path)) == expected, "complete source input unchanged after composition: " + path)
    report = {
        "schema": "heptatorch.triangle-captured-training.source.v1",
        "status": "PASS_COMPLETE_SOURCE_INVERSE",
        "parent": identity(parent_raw),
        "source": identity(source),
        "triangle_parent": identity(triangle_raw),
        "parent_functions": len(parent_functions),
        "functions": len(after),
        "source_sha256": digest(source),
        "source_bytes": len(source),
        "changed_parent_functions": ["command"],
        "unchanged_parent_functions": len(parent_functions) - 1,
        "added_functions": [*names, fallback],
        "complete_parent_inverse": True,
        "complete_original_triangle_inverse": True,
        "frozen_triangle_source": identity(frozen_source),
        "frozen_kernels": identity(kernels),
        "triangle_transitive_dependencies": dict(sorted(dependencies.items())),
        "triangle_transitive_dependencies_count": len(dependencies),
        "triangle_transitive_dependencies_byte_identical": True,
        "triangle_external_dependencies": [],
        "inherited_captured_training_nonrouter_functions_byte_identical": True,
        "opcode": 60010,
        "protocol_version": 1,
        "autograd": False,
        "native_executed": False,
        "runtime_qualified": False,
        "parent_native_acceptance_inherited": False,
        "triangle_native_acceptance_inherited": False,
        "default_runtime_changed": False,
        "full_pytorch_rewrite_complete": False,
        "inputs": inputs,
    }
    return source, report


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use python3 -I -S -B with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True, help="Exact complete captured2299 source.")
    parser.add_argument("--triangle-parent", type=Path, required=True, help="Exact complete owned2269 source.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.triangle_parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in
          ("status", "functions", "source_sha256", "complete_parent_inverse",
           "triangle_transitive_dependencies_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
