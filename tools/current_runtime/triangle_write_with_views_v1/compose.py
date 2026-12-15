#!/usr/bin/env python3
"""Compose frozen overlap writes and true views over the complete fixed2330 source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile

HERE = Path(__file__).resolve().parent
OVERLAP = HERE.parent / "rankn_triangle_write_overlap_v1/compose.py"
OVERLAP_BLOB = "0907d2ac2686982d09ec8a2d134c424b0357ce05"
STRIDED = HERE.parent / "rankn_strided_view_v1/compose.py"
STRIDED_SHA = "647fd70641bcbe12fab7b987005dec96f699af6c4bc6fb80c88c877c42f346a5"
STRIDED_KERNEL = HERE.parent / "rankn_strided_view_v1/kernels.hepta"
STRIDED_KERNEL_SHA = "43e2236e07ec579a331986a984fa41739dbff62315d773823f15c9a323404ed6"
PARENT_SHA = "b7115fe28db4ded7c49e9af18fd78dfde6f8aed69c6598d6fa968528bcbe21dc"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def load_overlap():
    raw = OVERLAP.read_bytes()
    need(git_blob(raw) == OVERLAP_BLOB, "complete frozen overlap composer Git object")
    spec = importlib.util.spec_from_file_location("complete_write_with_views_overlap", OVERLAP)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(OVERLAP.read_bytes() == raw, "whole overlap composer unchanged through import")
    return module, raw


def compose(parent):
    parent = Path(parent).resolve(strict=True)
    inner, inner_raw = load_overlap()
    h = inner.load(inner.HELPER, "complete_write_with_views_source_helpers", inner.HELPER_SHA)
    original = h.read(parent)
    need(identity(original) == dict(bytes=7251515, sha256=PARENT_SHA),
         "exact complete2330 source admitted")
    before = h.functions(original)
    need(len(before) == 2330, "complete fixed2330 function population")
    middle, inner_report = inner.compose(parent)
    need(inner_report["status"] == "PASS_COMPLETE_SOURCE_INVERSE"
         and inner_report["complete_parent_inverse"] is True
         and inner_report["parent"] == identity(original)
         and inner_report["source"] == identity(middle)
         and inner_report["functions"] == 2345,
         "complete frozen overlap composition and whole2330 inverse")

    strided_original = STRIDED.read_bytes()
    strided_kernel = STRIDED_KERNEL.read_bytes()
    need(identity(strided_original) == dict(bytes=7796, sha256=STRIDED_SHA)
         and identity(strided_kernel) == dict(bytes=5610, sha256=STRIDED_KERNEL_SHA),
         "whole frozen true-view composer and all three original HIA functions")
    edits = (
        ('PARENT_SHA256 = "c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e"',
         'PARENT_SHA256 = "' + sha(middle) + '"'),
        ("PARENT_BYTES = 7224098", "PARENT_BYTES = " + str(len(middle))),
        ("PARENT_FUNCTIONS = 2322", "PARENT_FUNCTIONS = 2345"),
        ("and len(after) == 2326", "and len(after) == 2349"),
        ('"complete common2322 function census"', '"complete overlap2345 function census"'),
    )
    derived = strided_original
    for old, new in edits:
        old, new = old.encode(), new.encode()
        need(derived.count(old) == 1 and new not in derived,
             "one complete declared true-view composition identity edit")
        derived = derived.replace(old, new)
    inverse = derived
    for old, new in reversed(edits):
        old, new = old.encode(), new.encode()
        need(inverse.count(new) == 1, "exact true-view composer edit inverse")
        inverse = inverse.replace(new, old)
    need(inverse == strided_original, "every original true-view composer byte recovered")
    namespace = {"__name__": "complete_write_with_views_strided", "__file__": str(STRIDED)}
    exec(compile(derived, str(HERE / "derived-strided-compose.py"), "exec"), namespace)
    # The intermediate is generated from the full original parent during each
    # readback. It is a value, never an external original input or reused binary.
    with tempfile.TemporaryDirectory(prefix="heptatorch-write-views-") as directory:
        generated = Path(directory) / "overlap2345.hepta"
        generated.write_bytes(middle)
        source, outer_report = namespace["compose"](generated)
        temporary_key = str(generated.resolve(strict=True))
        need(outer_report["inputs"][temporary_key] == identity(middle)
             and generated.read_bytes() == middle,
             "complete generated intermediate unchanged through composition")
        outer_report["inputs"].pop(temporary_key)
        outer_report["generated_parent_value"] = dict(
            bytes=len(middle), sha256=sha(middle), producer="complete frozen overlap composer")

    need(outer_report["status"] == "PASS_COMPLETE_SOURCE_INVERSE"
         and outer_report["complete_parent_inverse"] is True
         and outer_report["parent"] == identity(middle)
         and outer_report["source"] == identity(source)
         and outer_report["functions"] == 2349,
         "complete frozen true-view composition and whole2345 inverse")
    after = h.functions(source)
    middle_functions = h.functions(middle)
    added = [*inner_report["added_functions"], *outer_report["added_functions"]]
    need(len(added) == len(set(added)) == 19
         and set(after) == set(before) | set(added) and len(after) == 2349,
         "complete final2349 population and exact19 function addition")
    need([name for name in before if before[name] != after[name]] == ["command"],
         "every inherited non-router2330 function byte-identical")
    view_functions = h.functions(strided_kernel)
    need(all(after[name] == body for name, body in view_functions.items()),
         "every complete frozen60014 HIA function preserved")
    need(all(after[name] == middle_functions[name] for name in inner_report["added_functions"]),
         "all fourteen overlap functions and retained original router unchanged")
    outer_suffix = strided_kernel + after[namespace["FALLBACK"]]
    need(source.endswith(outer_suffix), "exact outer source suffix")
    recovered_middle = h.once(source[:-len(outer_suffix)], namespace["DISPATCH"],
                              middle_functions["command"])
    inner_suffix = (OVERLAP.parent / "kernels.hepta").read_bytes() + middle_functions[inner.FALLBACK]
    need(recovered_middle == middle and recovered_middle.endswith(inner_suffix),
         "every complete intermediate source byte recovered")
    recovered_parent = h.once(recovered_middle[:-len(inner_suffix)], inner.DISPATCH, before["command"])
    need(recovered_parent == original, "whole composed source directly inverts to exact2330")
    need(h.external(after) == h.external(before), "no added external native dependency")

    inputs = {}
    def bind(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = h.read(path)
        observed = identity(raw)
        if expected is not None:
            need(observed == expected, "complete final composition input: " + str(path))
        need(inputs.setdefault(str(path), observed) == observed, "consistent whole input identity")
        return raw
    for child in (inner_report, outer_report):
        for path, expected in child["inputs"].items():
            bind(path, expected)
    bind(parent, identity(original))
    bind(OVERLAP, identity(inner_raw))
    bind(STRIDED, identity(strided_original))
    bind(STRIDED_KERNEL, identity(strided_kernel))
    bind(__file__)
    for path, expected in inputs.items():
        need(identity(h.read(path)) == expected, "all complete source composition inputs unchanged")
    report = dict(
        schema="heptatorch.triangle-write-with-views.source.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", parent=identity(original), source=identity(source),
        parent_functions=2330, functions=2349, complete_parent_inverse=True,
        changed_parent_functions=["command"], unchanged_parent_functions=2329,
        added_functions=added, new_external_dependencies=[], inputs=inputs,
        intermediate=identity(middle), intermediate_functions=2345,
        intermediate_is_regenerated_value=True, intermediate_native_build_reused=False,
        overlap_source_admission=inner_report, true_view_source_admission=outer_report,
        true_view_composer_derivation=dict(
            original=identity(strided_original), derived=identity(derived),
            edits=[dict(before=old, after=new, count=1) for old, new in edits],
            complete_original_inverse=True, all_original_assertions_retained=True,
            original_hia_kernels_unchanged=True),
        opcodes=[60013, 60014], dtype_ids=[0, 1, 2, 4, 5, 6],
        overlap_write_ranks=[2, 64], true_view_ranks=[0, 64],
        autograd=False, resize=False, dtype_conversion=False,
        native_executed=False, torch_executed=False, runtime_qualified=False,
        parent_runtime_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in
        ("status", "functions", "parent", "source", "complete_parent_inverse")}, sort_keys=True))


if __name__ == "__main__":
    main()
