#!/usr/bin/env python3
"""Combine the complete 1407 reduction and 1396 empty-layout HIA sources."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat


HERE = Path(__file__).resolve().parent
COMMON = "1721b78b0d367c385bd8bcc3a95921eb8b71622d8c3e34f128be10be6f8acb90"
MULTI = "3982f4113f63d8cec14c528a7de49788885bb3a0fbf02824e02aa2034c6b405a"
EMPTY = "ace80b9cf3a390d0486a6092cbb149a6e8c9b946cca00eb163e13e2ccc08ddf8"
MULTI_COMPOSER = "32b8349cdaa1c269aeb6a65700cd60e727c51fbbdc5ce327fe5e467b16208e21"
EMPTY_COMPOSER = "1a2206d12b8462260e26fdd457da9affd2a444a888a91b3254e02b84ca2359f6"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular source required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_mode)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "source changed while reading: " + str(path))
    need(expected is None or sha(raw) == expected, "source identity: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    bodies = {m[1].decode("ascii"): m[0] for m in matches}
    need(len(bodies) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
         "unique complete parsed HIA functions")
    return bodies


def compose():
    captured = {}

    def capture(path, expected=None):
        path = path.resolve()
        raw = read(path, expected)
        captured[path] = raw
        return raw

    def load(name, pin):
        path = HERE.parent / name / "compose.py"
        capture(path, pin)
        spec = importlib.util.spec_from_file_location("integrated_" + name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    multi_module = load("rankn_i64_multi_reduce_v1", MULTI_COMPOSER)
    empty_module = load("rankn_i64_empty_layout_v1", EMPTY_COMPOSER)
    multi, multi_report = multi_module.compose()
    empty, empty_report = empty_module.compose()
    need(sha(multi) == MULTI and multi_report["functions"] == 1407,
         "exact complete multi-axis source")
    need(sha(empty) == EMPTY and empty_report["functions"] == 1396,
         "exact complete empty-layout source")
    need(multi_report["complete_parent_inverse"] and empty_report["complete_parent_inverse"],
         "both original components prove their complete parent inverse")
    need(multi_report["parent_source_sha256"] == empty_report["parent_source_sha256"] == COMMON,
         "components have the exact same complete 1394 parent")
    multi_bodies, empty_bodies = functions(multi), functions(empty)
    multi_tail = b"".join(multi_bodies[name] for name in multi_module.ADDED)
    empty_tail = b"".join(empty_bodies[name] for name in empty_module.ADDED)
    need(multi.endswith(multi_tail) and empty.endswith(empty_tail),
         "each complete added tail is present in its declared order")
    old_command = capture(HERE.parent / "rankn_i64_multi_reduce_v1/before/command.hepta")
    new_command = multi_bodies["command"]
    changed_stride = empty_module.CHANGED
    old_stride = capture(HERE.parent / "rankn_i64_empty_layout_v1/before" / (changed_stride + ".hepta"))
    new_stride = empty_bodies[changed_stride]
    need(multi.count(new_command) == empty.count(new_stride) == 1,
         "one complete changed component body")
    recovered_multi = multi[:-len(multi_tail)].replace(new_command, old_command, 1)
    recovered_empty = empty[:-len(empty_tail)].replace(new_stride, old_stride, 1)
    need(recovered_multi == recovered_empty and sha(recovered_multi) == COMMON,
         "independent whole-byte inverses recover the identical common source")
    common_bodies = functions(recovered_multi)
    need(len(common_bodies) == 1394, "complete common population")
    need(multi_bodies[changed_stride] == old_stride and empty_bodies["command"] == old_command,
         "the two changes affect disjoint complete parent functions")
    need(set(multi_module.ADDED).isdisjoint(empty_module.ADDED), "disjoint new function names")
    need(multi.count(old_stride) == 1, "one exact unchanged stride body in multi-axis source")
    candidate = multi.replace(old_stride, new_stride, 1) + empty_tail
    current = functions(candidate)
    need(len(current) == 1409, "complete integrated function population")
    added = set(multi_module.ADDED) | set(empty_module.ADDED)
    need(set(current) - set(common_bodies) == added, "exact union of all added bodies")
    changed = [name for name in common_bodies if current[name] != common_bodies[name]]
    need(set(changed) == {"command", changed_stride}, "exactly the two reviewed changes")
    need(candidate[:-len(empty_tail)].replace(new_stride, old_stride, 1) == multi,
         "whole integrated-to-1407 inverse")
    need(candidate.count(multi_tail) == 1 and
         candidate.replace(multi_tail, b"", 1).replace(new_command, old_command, 1) == empty,
         "whole integrated-to-1396 inverse")
    for name in multi_module.ADDED:
        need(current[name] == multi_bodies[name], "unchanged complete multi-axis body: " + name)
    for name in empty_module.ADDED:
        need(current[name] == empty_bodies[name], "unchanged complete empty-layout body: " + name)
    inherited = {}
    for report in (multi_report, empty_report):
        for group in ("parent_inputs", "inputs"):
            for path, metadata in report[group].items():
                if path in inherited:
                    need(inherited[path] == metadata, "same inherited input has one identity")
                inherited[path] = metadata
    for path, metadata in inherited.items():
        raw = read(Path(path), metadata["sha256"])
        need(len(raw) == metadata["bytes"], "complete inherited input length")
    for path, raw in captured.items():
        need(read(path, sha(raw)) == raw, "complete direct inputs unchanged")
    report = dict(
        schema="heptatorch.rankn-i64-integrated1409.source-admission.v1",
        status="PASS_COMPLETE_COMPONENT_INVERSES", source_sha256=sha(candidate),
        source_bytes=len(candidate), functions=1409, common_parent_source_sha256=COMMON,
        component_sources={"multi_axis_1407": MULTI, "empty_layout_1396": EMPTY},
        component_composers={"multi_axis": MULTI_COMPOSER, "empty_layout": EMPTY_COMPOSER},
        changed_common_functions=changed, unchanged_common_functions=1392,
        added_functions=sorted(added), complete_1407_inverse=True,
        complete_1396_inverse=True, complete_1394_inverse=True,
        all_component_added_bodies_byte_identical=True,
        component_runtime_qualification_transferred=False, native_executed=False,
        full_pytorch_rewrite_complete=False,
        components={"multi_axis": {k: v for k, v in multi_report.items() if k not in ("inputs", "parent_inputs")},
                    "empty_layout": {k: v for k, v in empty_report.items() if k not in ("inputs", "parent_inputs")}},
        inputs={str(p): dict(bytes=len(raw), sha256=sha(raw)) for p, raw in captured.items()},
        parent_inputs=inherited)
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--candidate", type=Path)
    args = parser.parse_args()
    candidate, report = compose()
    if args.candidate:
        need(read(args.candidate, report["source_sha256"]) == candidate, "whole supplied candidate")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(candidate)
        (args.output / "source-admission.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("components", "inputs", "parent_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
