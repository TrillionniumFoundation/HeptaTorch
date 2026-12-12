#!/usr/bin/env python3
"""Independent fixed-Torch TensorIterator output-layout planning for I64 pairs."""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

UPSTREAM_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
UPSTREAM_BLOB = "427a732b852ce00864bbfbf3bc5e3ac2233555fd"
UPSTREAM_SHA256 = "a71a7ec9ba0532bf1380aa8ebc92975e4acb31414cd4b8eeeba650afe9e4490c"
UPSTREAM_URL = "https://github.com/pytorch/pytorch/blob/" + UPSTREAM_COMMIT + "/aten/src/ATen/TensorIterator.cpp"


def contiguous_strides(shape):
    result, stride = [0] * len(shape), 1
    for axis in reversed(range(len(shape))):
        result[axis] = stride
        stride *= max(shape[axis], 1)
    return result


def contiguous(shape, strides):
    if math.prod(shape) == 0:
        return True
    expected = 1
    for extent, stride in reversed(list(zip(shape, strides))):
        if extent != 1:
            if stride != expected:
                return False
            expected *= extent
    return True


def channels_last(shape, strides):
    if len(shape) != 4:
        return False
    expected = 1
    for axis in (1, 3, 2, 0):
        if shape[axis] != 1:
            if strides[axis] != expected:
                return False
            expected *= shape[axis]
    return True


def dense(shape, strides):
    if math.prod(shape) <= 1:
        return True
    expected = 1
    for stride, extent in sorted((s, n) for n, s in zip(shape, strides) if n > 1):
        if stride != expected:
            return False
        expected *= extent
    return True


def broadcast_shape(left, right):
    rank = max(len(left), len(right))
    left = [1] * (rank - len(left)) + list(left)
    right = [1] * (rank - len(right)) + list(right)
    result = []
    for a, b in zip(left, right):
        if a == b or b == 1:
            result.append(a)
        elif a == 1:
            result.append(b)
        else:
            raise ValueError("incompatible broadcast shapes")
    return result


def signed_word(value):
    value &= (1 << 64) - 1
    return value - (1 << 64) if value >= (1 << 63) else value


def plan(left, right):
    """Return actual default output metadata without evaluating arithmetic."""
    shape = broadcast_shape(left["shape"], right["shape"])
    rank = len(shape)
    if left["shape"] == right["shape"]:
        if all(contiguous(x["shape"], x["strides"]) for x in (left, right)):
            return dict(shape=shape, strides=contiguous_strides(shape), path="fast_contiguous")
        if all(channels_last(x["shape"], x["strides"]) for x in (left, right)):
            n, c, h, w = shape
            return dict(shape=shape, strides=[c*h*w, 1, c*w, c], path="fast_channels_last")
        if (left["strides"] == right["strides"]
                and all(dense(x["shape"], x["strides"]) for x in (left, right))):
            return dict(shape=shape, strides=list(right["strides"]), path="fast_dense")
    operands = []
    for item in (left, right):
        shift = rank - len(item["shape"])
        strides = [0] * shift
        for axis, (extent, stride) in enumerate(zip(item["shape"], item["strides"])):
            # TensorIterator stores byte strides as int64_t. Huge singleton
            # element strides can wrap when converted to eight-byte strides.
            strides.append(0 if extent == 1 and shape[axis + shift] != 1 else signed_word(stride * 8))
        operands.append(strides)

    def compare(first, second):
        for strides in operands:
            a, b = strides[first], strides[second]
            if a == 0 or b == 0:
                continue
            if a < b:
                return -1
            if a > b or shape[first] > shape[second]:
                return 1
        return 0

    permutation = list(reversed(range(rank)))
    for position in range(1, rank):
        cursor = position
        for prior in reversed(range(position)):
            decision = compare(permutation[prior], permutation[cursor])
            if decision > 0:
                permutation[prior], permutation[cursor] = permutation[cursor], permutation[prior]
                cursor = prior
            elif decision < 0:
                break
    if permutation == list(reversed(range(rank))):
        strides = contiguous_strides(shape)
    else:
        strides, current = [0] * rank, 1
        for axis in permutation:
            strides[axis] = current
            current *= shape[axis]
    return dict(shape=shape, strides=strides, path="reordered", permutation=permutation)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    if sys.flags.optimize:
        raise ValueError("reference bindings require assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--upstream-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert sha(args.upstream_source.read_bytes()) == UPSTREAM_SHA256
    raw = (args.reference / "observations.jsonl").read_bytes()
    receipt = json.loads((args.reference / "report.json").read_bytes())
    assert sha(raw) == receipt["observations_sha256"] and receipt["torch_git"] == UPSTREAM_COMMIT
    args.output.mkdir(parents=True, exist_ok=False)
    paths, mismatches = {}, []
    checked = refused = 0
    with (args.output / "observations.jsonl").open("x") as stream:
        for line in raw.splitlines():
            row = json.loads(line)
            try:
                observed = plan(row["input"]["left"], row["input"]["right"])
            except ValueError:
                assert all(result["status"] == "error" for result in row["results"])
                refused += len(row["results"])
                continue
            paths[observed["path"]] = paths.get(observed["path"], 0) + 1
            for result in row["results"]:
                expected = result["default"]
                match = observed["shape"] == expected["shape"] and observed["strides"] == expected["strides"]
                record = dict(id=row["input"]["id"], action=result["action"],
                              actual_torch_strides=expected["strides"], planner=observed, matched=match)
                stream.write(json.dumps(record, sort_keys=True) + "\n")
                checked += 1
                if not match:
                    mismatches.append(record)
    report = dict(status="PASS_FIXED_TORCH_LAYOUT_PLANNER" if not mismatches else "FAIL_FIXED_TORCH_LAYOUT_PLANNER",
                  checked_results=checked, broadcast_refusals=refused, paths=paths,
                  mismatches=len(mismatches), first_mismatches=mismatches[:10],
                  planner_sha256=sha(Path(__file__).read_bytes()), reference_sha256=sha(raw),
                  upstream_url=UPSTREAM_URL, upstream_git_blob=UPSTREAM_BLOB,
                  upstream_source_sha256=UPSTREAM_SHA256, native_executed=False,
                  full_pytorch_rewrite_complete=False)
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
