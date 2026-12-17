#!/usr/bin/env python3
"""Compose four bounded InferenceMode scalar exports after the complete original Boolean source."""
import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PINS = {
  "tools/current_runtime/autograd_boolean_state_v1/exports.hepta": {
    "bytes": 4107,
    "sha256": "3d7bfdbcc484c9c8fe3217d393107bcc9926032cf1e27c5f803c4ceee9a89e7e"
  },
  "tools/current_runtime/autograd_boolean_state_v1/heptatorch_autograd_boolean_state.h": {
    "bytes": 1112,
    "sha256": "b50eee2d0059ca52967224839f2cf2353f1c707a0af4e01e1a1a71650a7ad372"
  },
  "tools/current_runtime/autograd_boolean_state_v1/source-contract.json": {
    "bytes": 1795,
    "sha256": "07c6abba1288ff0c595dc893a908bf78ff4b7a83f48fba9e4efd14e8d3e9f75c"
  },
  "tools/current_runtime/autograd_boolean_state_v1/upstream-source.json": {
    "bytes": 102171,
    "sha256": "87486e51d28b53139ffaf32a251b28ec3ec6c1aa28b32e8e9ba061e2ce5bf834"
  },
  "tools/current_runtime/inference_mode_state_v1/kernels.hepta": {
    "bytes": 5708,
    "sha256": "a7e8374b9409efc0c54174bae4550e7b2151f845fafb3447e0becb50e767ad30"
  },
  "tools/current_runtime/inference_mode_state_v1/heptatorch_inference_mode_state.h": {
    "bytes": 2281,
    "sha256": "200d41fe50c2569d3d0f043c49bb91722d8a9c5d82c523eeae41decebbfe5bcc"
  },
  "tools/current_runtime/inference_mode_state_v1/upstream-source.json": {
    "bytes": 193981,
    "sha256": "eae62ae69367a821230b4bb34df39b7c32c41f5264d5625ec549dcfa668e180d"
  }
}
ORIGINAL = ROOT / "tools/current_runtime/autograd_boolean_state_v1/exports.hepta"
OLD_PREFIX = "hia-asm.v1 hepta.hia.program.v8 heptatorch_autograd_boolean_state\nexports(heptatorch_autograd_state_default,heptatorch_autograd_state_get,heptatorch_autograd_state_set,heptatorch_autograd_guard_open,heptatorch_autograd_guard_close)\n"
NEW_PREFIX = "hia-asm.v1 hepta.hia.program.v8 heptatorch_inference_mode_state\nexports(heptatorch_autograd_state_default,heptatorch_autograd_state_get,heptatorch_autograd_state_set,heptatorch_autograd_guard_open,heptatorch_autograd_guard_close,heptatorch_inference_mode_validate,heptatorch_inference_mode_word,heptatorch_inference_mode_restore,heptatorch_inference_mode_constant)\n"
OLD_NAMES = ["heptatorch_autograd_state_default","heptatorch_autograd_state_get","heptatorch_autograd_state_set","heptatorch_autograd_guard_open","heptatorch_autograd_guard_close"]
ADDED_NAMES = ["heptatorch_inference_mode_validate","heptatorch_inference_mode_word","heptatorch_inference_mode_restore","heptatorch_inference_mode_constant"]
SOURCE_IDENTITY = {"bytes":9948,"sha256":"8826a18b190be3f7908ea1f8dc630687196c6dbdc3e63d81c3fdc086957c424d"}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path, expected):
    path = Path(path).resolve(strict=True)
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(path.is_file() and len(raw) == before.st_size
         and all(getattr(before, key) == getattr(after, key) for key in fields)
         and identity(raw) == expected, "whole exact unchanged source: " + str(path))
    return raw


def functions(raw):
    text = raw.decode("ascii")
    parts = list(re.finditer(r"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\) -> \(u64\) effects\(trap\) entry\([^\n]*\)\n[\s\S]*?^end\n", text, re.M))
    result = {}
    position = text.index("fn ") if "fn " in text else len(text)
    prefix = text[:position]
    for match in parts:
        need(match.start() == position and match.group(1) not in result,
             "complete function extent with no omitted or duplicate top-level bytes")
        result[match.group(1)] = match.group(0).encode("ascii")
        position = match.end()
    need(position == len(text), "all complete source bytes are parsed")
    return prefix.encode("ascii"), result


def cfg(body):
    text = body.decode("ascii")
    entry = re.search(r" entry\((\w+)\)\n", text).group(1)
    blocks = list(re.finditer(r"^block (\w+)\([^\n]*\)\n", text, re.M))
    labels = [item.group(1) for item in blocks]
    need(len(labels) == len(set(labels)) and entry in labels, "complete unique CFG block labels")
    edges = {}
    for index, match in enumerate(blocks):
        suffix = text[match.end():blocks[index+1].start() if index+1 < len(blocks) else text.index("end\n", match.end())]
        lines = [line for line in suffix.splitlines() if line]
        need(lines and all(line.startswith("  ") for line in lines), "complete indented HIA block")
        term = lines[-1].strip()
        targets = []
        if term.startswith("branch "):
            branch = re.fullmatch(r"branch \w+ (\w+)\([^)]*\) (\w+)\([^)]*\)", term)
            need(branch is not None, "complete two-successor conditional terminator")
            targets = list(branch.groups())
        elif term.startswith("jump "):
            jump = re.fullmatch(r"jump (\w+)\([^)]*\)", term)
            need(jump is not None, "complete jump terminator")
            targets = [jump.group(1)]
        else:
            need(re.fullmatch(r"ret\(\w+\)", term) is not None, "one scalar return terminator")
        need(all(target in labels for target in targets), "every target is a complete declared block")
        edges[match.group(1)] = targets
    reached, pending = set(), [entry]
    while pending:
        label = pending.pop()
        if label not in reached:
            reached.add(label)
            pending.extend(edges[label])
    need(reached == set(labels), "all declared blocks are reachable from the complete entry")
    return dict(entry=entry, blocks=labels, edges=edges,
                reachable=sorted(reached), block_count=len(labels),
                edge_count=sum(map(len, edges.values())))


def compose(parent):
    inputs = {path: read(ROOT / path, pin) for path, pin in PINS.items()}
    need(parent == inputs[ORIGINAL.relative_to(ROOT).as_posix()],
         "the full exact original five-export parent is independently reread")
    prefix, before = functions(parent)
    need(prefix == OLD_PREFIX.encode("ascii") and list(before) == OLD_NAMES,
         "exact original program prefix and all five complete function bodies")
    kernels = inputs["tools/current_runtime/inference_mode_state_v1/kernels.hepta"]
    kernel_prefix, additions = functions(kernels)
    need(kernel_prefix == b"" and list(additions) == ADDED_NAMES,
         "all four complete private scalar implementations have no extra source")
    current = NEW_PREFIX.encode("ascii") + parent[len(prefix):] + kernels
    new_prefix, after = functions(current)
    need(new_prefix == NEW_PREFIX.encode("ascii") and list(after) == OLD_NAMES + ADDED_NAMES
         and all(after[name] == before[name] for name in OLD_NAMES)
         and all(after[name] == additions[name] for name in ADDED_NAMES)
         and identity(current) == SOURCE_IDENTITY,
         "nine complete scalar functions preserve every byte of every old Boolean implementation")
    restored = OLD_PREFIX.encode("ascii") + current[len(new_prefix):-len(kernels)]
    need(restored == parent, "the complete source inverse restores all original bytes")
    global_restored = current
    need(global_restored.count(NEW_PREFIX.encode("ascii")) == 1
         and global_restored.count(kernels) == 1, "unique complete inverse operands")
    global_restored = global_restored.replace(kernels, b"").replace(
        NEW_PREFIX.encode("ascii"), OLD_PREFIX.encode("ascii"))
    need(global_restored == parent, "the whole independent global inverse restores the parent")
    old_header = inputs["tools/current_runtime/autograd_boolean_state_v1/heptatorch_autograd_boolean_state.h"]
    new_header = inputs["tools/current_runtime/inference_mode_state_v1/heptatorch_inference_mode_state.h"]
    need(new_header.startswith(old_header), "the complete original five-export C header remains an exact prefix")
    declarations = re.findall(rb"^uint64_t (\w+)\(([^)]*)\);$", new_header, re.M)
    names = [name.decode("ascii") for name, _ in declarations]
    arities = [0 if args == b"void" else len(args.split(b",")) for _, args in declarations]
    need(names == OLD_NAMES + ADDED_NAMES and arities == [0,2,3,3,2,3,3,2,1],
         "all nine scalar C declarations have their exact complete arities")
    upstream = json.loads(inputs["tools/current_runtime/inference_mode_state_v1/upstream-source.json"])
    old_upstream = json.loads(inputs["tools/current_runtime/autograd_boolean_state_v1/upstream-source.json"])
    need(upstream["files"][:8] == old_upstream["files"] and len(upstream["files"]) == 14
         and upstream["complete_original_boolean_packet"] ==
             identity(inputs["tools/current_runtime/autograd_boolean_state_v1/upstream-source.json"]),
         "the complete original eight upstream bodies precede all six actual InferenceMode/dispatch bodies")
    for row in upstream["files"]:
        need(identity(row["text"].encode("utf-8")) == {key:row[key] for key in ("bytes","sha256")},
             "every complete upstream file body matches its exact identity")
    flow = {name: cfg(body) for name, body in after.items()}
    need(sum(row["block_count"] for row in flow.values()) == 44
         and sum(row["edge_count"] for row in flow.values()) == 38,
         "the entire actual nine-function CFG has no unreachable or unparsed blocks")
    for path, raw in inputs.items():
        need(read(ROOT / path, PINS[path]) == raw, "every whole source remains unchanged after composition")
    proof = dict(schema="heptatorch.inference-mode-state.source-admission.v1",
        status="PASS_COMPLETE_ORIGINAL_BOOLEAN_AND_INFERENCE_MODE_SOURCE_INVERSES_ONLY",
        source=identity(current), parent=identity(parent), functions=9, exports=names,
        external_arities=arities, original_functions_preserved=5, added_functions=4,
        complete_original_boolean_contract=json.loads(inputs["tools/current_runtime/autograd_boolean_state_v1/source-contract.json"]),
        complete_original_function_identities={name:identity(body) for name,body in before.items()},
        complete_new_function_identities={name:identity(body) for name,body in additions.items()},
        complete_CFG=flow, complete_parent_inverse=identity(restored),
        complete_parent_forward_equal=True, complete_parent_positioned_inverse_equal=True,
        complete_parent_global_inverse_equal=True, complete_original_C_header=identity(old_header),
        complete_current_C_header=identity(new_header), complete_inputs=PINS,
        old_boolean_source_or_predicates_modified=False,
        production_TLS_Tensor_dispatch_SafePyObject_qualified=False,
        Python_contexts_qualified=False, native_or_Torch_executed=False, public_acceptance="HOLD")
    return current, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    parent = read(args.parent, PINS[ORIGINAL.relative_to(ROOT).as_posix()])
    current, proof = compose(parent)
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh complete composed source directory")
    output.mkdir(parents=True)
    for name, raw in (("parent.hepta", parent), ("aggregate.hepta", current)):
        with (output / name).open("xb") as stream:
            stream.write(raw)
        need((output / name).read_bytes() == raw, "complete source output read back")
    with (output / "source-admission.json").open("x") as stream:
        stream.write(json.dumps(proof, sort_keys=True, indent=2)+"\n")
    print(json.dumps(dict(status=proof["status"], source=proof["source"], functions=9,
                         native_or_Torch_executed=False), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
