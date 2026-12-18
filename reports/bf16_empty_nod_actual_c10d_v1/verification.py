#!/usr/bin/env python3
"""Check every saved reference word and preserve its complete publication inputs."""
import ast
import difflib
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path

_HERE = Path(__file__).resolve().parent
ROOT = _HERE if (_HERE / "report.json").is_file() else _HERE / "nod120"
PREFIX = "reports/bf16_empty_nod_actual_c10d_v1/"
SOURCE_SHA = "e283e1ad1acb0f76d2fbc8402cc537a7769c4c09677ebd0982ec15bab03181e3"
REPORT_SHA = "a3f65a62a1c13db1ab55b349e93128d5a2c523a3c020f81bb0ee08ac8eda3a97"
REPORT_BLOB = "233266d650b2a404f1b7d2ce8f0f408bc96f4458"


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def save(name, data):
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        need(path.read_bytes() == data, "existing complete bytes: " + name)
    else:
        path.write_bytes(data)


def encoded(data):
    return (json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def canonical(shape):
    result = []
    stride = 1
    for size in reversed(shape):
        result.insert(0, stride)
        stride *= max(size, 1)
    return result


def main():
    source = (ROOT / "executed.py").read_bytes()
    raw = (ROOT / "report.json").read_bytes()
    packed = (ROOT / "report.json.gz").read_bytes()
    need(len(source) == 9021 and sha(source) == SOURCE_SHA, "whole actual source")
    need(len(raw) == 2720361 and sha(raw) == REPORT_SHA and blob(raw) == REPORT_BLOB,
         "complete original raw report")
    need(len(packed) == 29448 and
         sha(packed) == "05cb9dd040fd2cd85c103e02954dd445b6071d2ab8d26e7aece4e957855ced70"
         and gzip.decompress(packed) == raw, "whole gzip CRC/EOF and original bytes")
    ast.parse(source)
    report = json.loads(raw)
    need(report["status"] == "PASS_FIXED_TORCH_BF16_EMPTY_NOD_BOUNDARY_DIAGNOSTICS_ONLY"
         and report["cases_count"] == len(report["cases"]) == 120
         and report["casts_count"] == len(report["casts"]) == 0,
         "complete finite diagnostic population")
    need(not report["native_HIA_executed"] and not report["numerical_qualification_granted"]
         and not report["full_pytorch_rewrite_complete"] and
         all(report["equalities"].values()) and report["all_recorded_inputs_unchanged"],
         "actual reference-only status")
    ref = report["reference"]
    need(ref["version"] == "2.15.0+cpu" and
         ref["git_version"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and
         ref["cpu_capability"] == "AVX2" and ref["threads"] == ref["interop_threads"] == 1
         and ref["wheel"]["sha256"] ==
         "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3",
         "actual recorded reference")
    layouts = [dict(label="non_overlapping_dense_transpose", shape=[2, n],
                    stride=[1, 2], offset=1) for n in [16, 17, 32, 33]]
    layouts += [dict(label="non_overlapping_dense_outer_transpose", shape=[3, 2, n],
                     stride=[n, 3*n, 1], offset=1) for n in [31, 32, 33, 63, 64, 65]]
    empties = [dict(shape=[0], stride=[1], seed_stride=[2]),
               dict(shape=[2, 0, 3], stride=[7, 3, 1], seed_stride=[12, 3, 1])]
    patterns = {"positive_signaling": [0x7f81], "negative_signaling": [0xff81],
                "positive_quiet": [0x7fc0], "positive_quiet_payload": [0x7fc1],
                "negative_quiet": [0xffff],
                "mixed": [0x7f81, 0xff81, 0x7fc0, 0xffff, 0x7f80, 0xff80,
                          0, 0x8000, 0x3f80, 0xbf80]}
    expected_rows = list(itertools.product(layouts, empties, patterns.items()))
    finite_plus_zero = {0x7f80: 0x7f80, 0xff80: 0xff80, 0: 0, 0x8000: 0,
                        0x3f80: 0x3f80, 0xbf80: 0xbf80}
    summaries = []
    different_controls = 0
    checked_words = 0
    for index, (case, (layout, empty, (name, pattern))) in enumerate(zip(report["cases"], expected_rows)):
        shape, strides = layout["shape"], layout["stride"]
        count = math.prod(shape)
        seed = [pattern[i % len(pattern)] for i in range(count)]
        need(case["layout"] == layout and case["empty_layout"] == empty and
             case["pattern"] == name and case["size"] == count and case["seed_words"] == seed,
             "entire actual case definition: " + str(index))
        need(case["first_backward_words"] == seed and case["first_version"] == 1 and
             case["second_version"] == 2, "exact initial words and versions")
        need(case["first_grad_geometry"] == dict(shape=shape, stride=strides,
             storage_offset=0, storage_bytes=2*count, contiguous=False)
             and case["second_grad_strides"] == strides,
             "complete saved NOD gradient geometry")
        need(len(case["incoming"]) == 2 and case["incoming"][0]["words"] == seed,
             "both actual incoming hook observations")
        need(case["incoming"][1] == dict(shape=shape, stride=canonical(shape),
             storage_offset=0, storage_bytes=2*count, contiguous=True, words=[0]*count),
             "complete actual canonical zero contribution")
        extent = 1
        for size, stride in reversed(list(zip(shape, strides))):
            if size == 1:
                continue
            if stride != extent:
                break
            extent *= size
        positions = [sum(i*s for i, s in zip(coordinates, strides))
                     for coordinates in itertools.product(*(range(n) for n in shape))]
        need(sorted(positions) == list(range(count)), "complete non-overlapping dense mapping")
        def is_nan(word):
            return (word & 0x7f80) == 0x7f80 and (word & 127) != 0
        expected = [(0xffff if i % extent < (extent//32)*32 else 0x7fc0)
                    if is_nan(word) else finite_plus_zero[word] for i, word in enumerate(seed)]
        wrong_layout = [(0xffff if position < (count//32)*32 else 0x7fc0)
                        if is_nan(word) else finite_plus_zero[word]
                        for word, position in zip(seed, positions)]
        need(case["second_backward_words"] == expected == case["dense_control_words"],
             "every actual shared-inner-segment result word: " + str(index))
        need(case["materialized_rhs_strides"] == strides and
             case["materialized_control_words"] == wrong_layout,
             "every actual materialized-layout counterfactual word")
        different_controls += expected != wrong_layout
        checked_words += count
        if name == "positive_quiet_payload" and empty["shape"] == [0]:
            summaries.append(dict(shape=shape, strides=strides, incoming_strides=canonical(shape),
                count=count, common_canonical_inner_extent=extent,
                vector_nan_words=expected.count(0xffff),
                scalar_nan_positions=[i for i, value in enumerate(expected) if value == 0x7fc0],
                materialized_control_scalar_positions=[i for i, value in enumerate(wrong_layout) if value == 0x7fc0],
                materialized_control_matches_actual=expected == wrong_layout,
                first_version=1, second_version=2))
    need(len(expected_rows) == 120, "all complete rows")
    prior = (ROOT / "prior-empty228-source.py").read_bytes()
    need(len(prior) == 8669 and sha(prior) ==
         "ecf79d5e48484ec83344f520bf9030e61ca7d8cb6c17f676892161a0b80049c7", "complete prior source")
    edits = []
    for tag, a, b, c, d in difflib.SequenceMatcher(None, prior, source, autojunk=False).get_opcodes():
        if tag != "equal":
            edits.append(dict(original_start=a, original_end=b, successor_start=c,
                              successor_end=d, before=prior[a:b].decode(), after=source[c:d].decode()))
    restored = source
    for edit in reversed(edits):
        a, b = edit["successor_start"], edit["successor_end"]
        need(restored[a:b] == edit["after"].encode(), "exact successor source window")
        restored = restored[:a] + edit["before"].encode() + restored[b:]
    need(restored == prior, "entire prior source recovered exactly")
    save("source-edits.json", encoded(dict(prior_sha256=sha(prior), successor_sha256=sha(source),
                                          complete_inverse_verified=True, edits=edits)))
    save("source-diff.patch", "".join(difflib.unified_diff(prior.decode().splitlines(True),
         source.decode().splitlines(True), fromfile="prior-empty228-source.py", tofile="executed.py")).encode())
    exit_record = json.loads((ROOT / "original-job/exit.json").read_bytes())
    need(exit_record["exit_code"] == 0 and not exit_record["timed_out"] and
         not exit_record["cancelled"] and exit_record["job_id"] == "1a28681bba5-774e-39e7",
         "original durable terminal")
    need((ROOT / "original-job/stderr.log").read_bytes() == b"" and
         len((ROOT / "original-job/stdout.log").read_bytes()) == 314,
         "complete original streams")
    stdout = json.loads((ROOT / "original-job/stdout.log").read_bytes())
    need(stdout["cases_count"] == 120 and stdout["status"] == report["status"] and
         stdout["equalities"] == report["equalities"], "raw stdout agrees with original report")
    result = dict(status="PASS_ALL120_COMPLETE_RECORDED_REFERENCE_WORDS_AND_LAYOUTS_ONLY",
                  cases=120, logical_words_checked=checked_words, all_words_checked=True,
                  actual_materialized_controls_differing=different_controls,
                  raw_report_sha256=sha(raw), raw_report_git_blob=blob(raw),
                  source_sha256=sha(source), rows=summaries,
                  complete_source_inverse=True, new_Torch_executions=0,
                  native_HIA_executed=False, native_qualification_granted=False,
                  full_pytorch_rewrite_complete=False)
    save("observed-boundaries.json", encoded(result))
    print(json.dumps({k: result[k] for k in ("status", "cases", "logical_words_checked",
          "actual_materialized_controls_differing", "complete_source_inverse")}))


if __name__ == "__main__":
    main()
