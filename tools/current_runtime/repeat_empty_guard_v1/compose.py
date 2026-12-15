#!/usr/bin/env python3
"""Correct repeat/tile empty-dimension SymInt admission on the exact unified2191 source."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')
PARENT = dict(bytes=6837095, sha256="8e7e82e4afb7c3b7ad501ea654b72fb1a203ea7a5a157f8db3262912f1b1b4cf")
NAME = "rankn_repeat226_shape"
OLD = dict(bytes=4645, sha256="537a37fd03ef27e6eed84cb7f92bb263e3a17141327057387730dafd2c63141d")
NEW = dict(bytes=5043, sha256="643b0aef3f21a1950fc53dbed02b73a5d030b2f2fbe13abc8152837dea86ec14")
UPSTREAM_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
UPSTREAM = {"SymInt.h": "ad004a5b4035223dd80aaa9bd1e2382f393dd355",
            "SymIntArrayRef.h": "9956a0381f2c6a89dbc59a952cc6f9e83cbff1de"}
LICENSE_SHA = "bd018feef8825e88181c84eb7e3aa4eafb8f08a20d9fd6ef948569610c4a3e43"
BEFORE = b"  jump dimension(rf_s,rf_r,rf_sshape,rf_rank,rf_payload,rf_oshape,rf_slead,rf_rlead,rf_axis,rf_size,repetition)\n"
AFTER = b'''  symint_heap_begin:u64 = const() {"value":9223372036854775808}
  symint_inline_negative_begin:u64 = const() {"value":13835058055282163712}
  symint_negative:bool = compare.ge(repetition,symint_heap_begin)
  symint_below_inline:bool = compare.lt(repetition,symint_inline_negative_begin)
  symint_heap_concrete:bool = bool.and(symint_negative,symint_below_inline)
  branch symint_heap_concrete error(rf_s) dimension(rf_s,rf_r,rf_sshape,rf_rank,rf_payload,rf_oshape,rf_slead,rf_rlead,rf_axis,rf_size,repetition)
'''


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete input")
    raw = path.read_bytes()
    key = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(path.lstat()) and len(raw) == before.st_size, "stable complete input")
    return raw


def functions(raw, header=True):
    found = list(FUNCTION.finditer(raw))
    bodies = {match[1].decode(): match[0] for match in found}
    need(len(bodies) == len(found), "unique complete function population")
    need((HEADER if header else b"") + b"".join(bodies.values()) == raw, "complete HIA extent")
    return bodies


def external(bodies):
    return {match[1].decode() for body in bodies.values() for match in CALL.finditer(body)} - set(bodies)


def compose(parent):
    paths = [Path(parent).resolve(strict=True), HERE / "shape.hepta", Path(__file__).resolve(),
             HERE / "upstream/SymInt.h", HERE / "upstream/SymIntArrayRef.h", HERE / "upstream/LICENSE"]
    inputs = {str(path): read(path) for path in paths}
    raw, authored = inputs[str(paths[0])], inputs[str(paths[1])]
    need(pin(raw) == PARENT, "exact complete unified2191 parent")
    before = functions(raw)
    need(len(before) == 2191 and pin(before[NAME]) == OLD, "whole original repeat shape helper")
    need(pin(authored) == NEW and functions(authored, False) == {NAME: authored},
         "whole authored repeat shape helper")
    for name, digest in UPSTREAM.items():
        need(git_blob(inputs[str(HERE / "upstream" / name)]) == digest, "exact upstream SymInt source")
    need(pin(inputs[str(HERE / "upstream/LICENSE")])["sha256"] == LICENSE_SHA, "complete upstream license")
    old = before[NAME]
    need(old.count(BEFORE) == 1 and old.replace(BEFORE, AFTER, 1) == authored,
         "sole declared guard insertion, with every original branch retained")
    need(authored.count(AFTER) == 1 and authored.replace(AFTER, BEFORE, 1) == old, "whole helper inverse")
    need(raw.count(old) == 1, "single complete original helper")
    source = raw.replace(old, authored, 1)
    after = functions(source)
    need(list(after) == list(before) and len(after) == 2191, "same complete function order and population")
    need([name for name in before if after[name] != before[name]] == [NAME], "only repeat shape helper changed")
    need(source.count(authored) == 1 and source.replace(authored, old, 1) == raw, "complete parent byte inverse")
    need(external(after) == external(before), "unchanged external runtime dependencies")
    definitions = re.findall(rb"^  (\w+):\w+ =", authored, re.M)
    parameters = [part.split(b":")[0] for row in re.findall(rb"^block \w+\(([^\n]*)\)$", authored, re.M)
                  for part in row.split(b",") if part]
    need(len(definitions + parameters) == len(set(definitions + parameters)), "unique whole-helper SSA")
    blocks = {m[1]: len(m[2].split(b",")) if m[2] else 0
              for m in re.finditer(rb"^block (\w+)\(([^\n]*)\)$", authored, re.M)}
    need(all(count <= 16 for count in blocks.values()), "native block argument limit")
    for line in authored.splitlines():
        if line.startswith((b"  jump ", b"  branch ")):
            for match in re.finditer(rb"(\w+)\(([^)]*)\)", line):
                need(match[1] in blocks and blocks[match[1]] == (len(match[2].split(b",")) if match[2] else 0),
                     "complete native branch arity")
    for path in paths:
        need(read(path) == inputs[str(path)], "all complete source inputs unchanged")
    report = dict(schema="heptatorch.repeat-empty-guard.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
                  parent=PARENT, source=pin(source), source_sha256=pin(source)["sha256"],
                  source_bytes=len(source), functions=2191, parent_functions=2191,
                  changed_parent_functions=[NAME], unchanged_parent_functions=2190, added_functions=[],
                  complete_parent_inverse=True, complete_helper_inverse=True,
                  old_helper=OLD, authored_helper=NEW, sole_edit=dict(before=BEFORE.decode(), after=AFTER.decode()),
                  upstream_commit=UPSTREAM_COMMIT, upstream_blobs=UPSTREAM,
                  rejected_signed_factor_interval=[-(1 << 63), -(1 << 62) - 1],
                  preserved_empty_inline_negative_examples=[-1, -2, -17, -(1 << 62)],
                  opcodes=[226], actions=[1, 2], refusal_status=2,
                  predicates_widened=False, original2038_and2096_constructors_modified=False,
                  input_files={name: pin(body) for name, body in inputs.items()},
                  native_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "run without optimization")
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "complete output readback")
    print(json.dumps({key: report[key] for key in ("status", "functions", "source", "complete_parent_inverse")}, sort_keys=True))

if __name__ == "__main__":
    main()
