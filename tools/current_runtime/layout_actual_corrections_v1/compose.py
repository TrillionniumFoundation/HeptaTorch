#!/usr/bin/env python3
"""Reuse the published repeat empty-factor guard on two exact dual-engine parents."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PUBLISHED_COMMIT = "25fde0e9d2ecf5e2ed54114af847992157bcb81f"
PUBLISHED = ROOT / "tools/current_runtime/repeat_empty_guard_v1"
COMPOSER_SHA = "12efb5205f0466e7303b8f4c30feefe92303c1f624d97537d7ea2ae4501af377"
PROFILES = {
    "dual2154": dict(functions=2154, bytes=6752979,
        sha256="96b2c9b1eaf1ec93d686dda4ec409fafd99310e3d5372c5b5e455c3ea88f2fd9"),
    "dual_roll2174": dict(functions=2174, bytes=6819486,
        sha256="4594dce401a1428bed33ec6796b7ecf5b2df062a1cc15f8ee68dda60db4eccac"),
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary single-link complete input: " + str(path))
    key = lambda value: (value.st_dev, value.st_ino, value.st_size, value.st_mode,
                         value.st_mtime_ns, value.st_ctime_ns, value.st_nlink)
    raw = path.read_bytes()
    need(key(before) == key(path.lstat()) and len(raw) == before.st_size,
         "stable complete source input")
    return raw


def compose(parent):
    parent = Path(parent).resolve(strict=True)
    paths = [parent, Path(__file__).resolve(), HERE / "published-source.json",
             PUBLISHED / "compose.py", PUBLISHED / "shape.hepta",
             PUBLISHED / "upstream/SymInt.h", PUBLISHED / "upstream/SymIntArrayRef.h",
             PUBLISHED / "upstream/LICENSE"]
    inputs = {str(path): read(path) for path in paths}
    raw = inputs[str(parent)]
    selected = [(name, profile) for name, profile in PROFILES.items()
                if pin(raw) == {key: profile[key] for key in ("bytes", "sha256")}]
    need(len(selected) == 1, "one exact complete frozen dual-engine parent")
    profile_name, profile = selected[0]
    provenance = json.loads(inputs[str(HERE / "published-source.json")])
    need(provenance["commit"] == PUBLISHED_COMMIT
         and provenance["repository"] == "TrillionniumFoundation/HeptaTorch",
         "explicit published correction source provenance")
    for path in paths[3:]:
        need(pin(inputs[str(path)]) == {key: provenance["paths"][str(path.relative_to(ROOT))][key]
                                      for key in ("bytes", "sha256")},
             "complete published correction input")
    original = inputs[str(PUBLISHED / "compose.py")]
    need(pin(original)["sha256"] == COMPOSER_SHA, "whole unchanged published composer")
    published = types.ModuleType("published_repeat_empty_guard_exact")
    published.__file__ = str(PUBLISHED / "compose.py")
    exec(compile(original, published.__file__, "exec", dont_inherit=True, optimize=0), published.__dict__)
    before = published.functions(raw)
    authored = inputs[str(PUBLISHED / "shape.hepta")]
    name = published.NAME
    need(len(before) == profile["functions"] and published.pin(before[name]) == published.OLD,
         "whole identical original repeat shape helper in the selected parent")
    need(published.pin(authored) == published.NEW
         and published.functions(authored, False) == {name: authored},
         "byte-identical complete published HIA correction")
    for filename, blob in published.UPSTREAM.items():
        need(published.git_blob(inputs[str(PUBLISHED / "upstream" / filename)]) == blob,
             "complete fixed official SymInt source")
    need(pin(inputs[str(PUBLISHED / "upstream/LICENSE")])["sha256"] == published.LICENSE_SHA,
         "complete official source license")
    old = before[name]
    need(old.count(published.BEFORE) == 1
         and old.replace(published.BEFORE, published.AFTER, 1) == authored,
         "sole published guard insertion with all original branches retained")
    need(authored.count(published.AFTER) == 1
         and authored.replace(published.AFTER, published.BEFORE, 1) == old,
         "complete original helper byte inverse")
    need(old.splitlines()[0] == authored.splitlines()[0], "identical complete helper ABI")
    need(raw.count(old) == 1, "one complete original helper occurrence")
    source = raw.replace(old, authored, 1)
    after = published.functions(source)
    need(list(after) == list(before) and len(after) == profile["functions"],
         "complete unchanged function order and population")
    need([function for function in before if after[function] != before[function]] == [name],
         "only the published repeat shape correction changed")
    need(source.count(authored) == 1 and source.replace(authored, old, 1) == raw,
         "complete selected parent source byte inverse")
    need(published.external(after) == published.external(before), "unchanged external runtime dependencies")
    definitions = re.findall(rb"^  (\w+):\w+ =", authored, re.M)
    parameters = [part.split(b":")[0] for row in re.findall(rb"^block \w+\(([^\n]*)\)$", authored, re.M)
                  for part in row.split(b",") if part]
    need(len(definitions + parameters) == len(set(definitions + parameters)), "unique whole-helper SSA")
    blocks = {match[1]: len(match[2].split(b",")) if match[2] else 0
              for match in re.finditer(rb"^block (\w+)\(([^\n]*)\)$", authored, re.M)}
    need(all(count <= 16 for count in blocks.values()), "native block argument limit unchanged")
    for line in authored.splitlines():
        if line.startswith((b"  jump ", b"  branch ")):
            for match in re.finditer(rb"(\w+)\(([^)]*)\)", line):
                need(match[1] in blocks and blocks[match[1]] == (len(match[2].split(b",")) if match[2] else 0),
                     "all native branch arities retained")
    for path in paths:
        need(read(path) == inputs[str(path)], "every complete source input unchanged")
    report = dict(schema="heptatorch.layout-actual-corrections.source.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", profile=profile_name,
        parent={key: profile[key] for key in ("bytes", "sha256")}, source=pin(source),
        source_sha256=pin(source)["sha256"], source_bytes=len(source),
        functions=profile["functions"], parent_functions=profile["functions"],
        changed_parent_functions=[name], unchanged_parent_functions=profile["functions"] - 1,
        added_functions=[], complete_parent_inverse=True, complete_helper_inverse=True,
        published_helper_byte_identical=True, published_composer_unmodified=True,
        published_source_commit=PUBLISHED_COMMIT, published_composer=pin(original),
        old_helper=published.OLD, authored_helper=published.NEW,
        sole_edit=dict(before=published.BEFORE.decode(), after=published.AFTER.decode()),
        upstream_commit=published.UPSTREAM_COMMIT, upstream_blobs=published.UPSTREAM,
        rejected_signed_factor_interval=[-(1 << 63), -(1 << 62) - 1],
        preserved_empty_inline_negative_examples=[-1, -2, -17, -(1 << 62)],
        opcodes=[226], actions=[1, 2], refusal_status=2, predicates_widened=False,
        original_producer_files_modified=False, original_images_modified=False,
        input_files={path: pin(body) for path, body in inputs.items()},
        native_executed=False, inherited_unified2191_qualification=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "run without Python optimization")
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "complete composed source readback")
    print(json.dumps({key: report[key] for key in ("status", "profile", "functions", "source", "complete_parent_inverse")}, sort_keys=True))


if __name__ == "__main__":
    main()
