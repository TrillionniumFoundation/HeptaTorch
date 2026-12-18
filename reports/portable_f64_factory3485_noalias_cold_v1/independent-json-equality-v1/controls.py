"""Finite semantic controls and ordinary-Python timing; no binding/native imports."""
import ast
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import platform
import resource
import struct
import sys
import time

ROOT = Path(__file__).resolve().parent
BASIS = Path("/workspace/scratch/c10d27f434b9/heptatorch-noalias-pair-reader-c10d-v1/basis/custody.py")
TIMING_ROOT = BASIS.parent.parent
FILES = {
    ROOT / "equality.py": None,
    Path(__file__): None,
    BASIS: (10024, "de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45"),
    TIMING_ROOT / "timing6178-report.json": (713818, "408d80769a90b222fcb374ed8412c28517bd5096a983bdb34e5b2efb0784ee55"),
    TIMING_ROOT / "timing6178-all-call-timings.json": (14527428, "400bd4f7fe6714e2688bea642eedcf5c61f522417fb6bb4c5eabf3aae6f9f0ab"),
}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def snapshot():
    records = {}
    for path, expected in FILES.items():
        before = {key: getattr(path.stat(), key) for key in FIELDS}
        raw = path.read_bytes()
        after = {key: getattr(path.stat(), key) for key in FIELDS}
        assert before == after
        row = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "physical": before}
        if expected is not None:
            assert (row["bytes"], row["sha256"]) == expected
        records[str(path)] = row
    return records


def outcome(function, factory):
    args, log = factory()
    try:
        result = function(*args)
    except Exception as error:
        return {"raised": type(error).__module__ + "." + type(error).__name__, "message": str(error), "effects": log}
    return {"value": result, "return_type": type(result).__name__, "effects": log}


def plain(a, b):
    return lambda: ((a, b), [])


def cycle(kind):
    a = [] if kind == "list" else {}
    if kind == "list":
        a.append(a)
    else:
        a["cycle"] = a
    return ((a, a), [])


def nested(depth):
    a, b = 0, 0
    for _ in range(depth):
        a, b = [a], [b]
    return ((a, b), [])


def subclass_factory(kind):
    log = []
    if kind == "dict":
        class D(dict):
            def items(self):
                log.append("dict.items")
                return super().items()
        return ((D(a=1), {"a": 1}), log)
    if kind == "list":
        class L(list):
            def __iter__(self):
                log.append("list.iter")
                return super().__iter__()
        return ((L([1, 2]), [1, 2]), log)
    if kind == "str":
        class S(str):
            def __eq__(self, other):
                raise AssertionError("must not replace JSON string serialization with overloaded equality")
        return ((S("text"), "text"), log)
    if kind == "float":
        class F(float):
            def __repr__(self):
                raise AssertionError("must preserve base float encoder")
        return ((F(1.25), 1.25), log)
    raise AssertionError(kind)


def cases():
    values = [
        None, False, True, -2, -1, 0, 1, 2,
        -0.0, 0.0, -1.0, 1.0, 1.25, float.fromhex("0x0.0000000000001p-1022"),
        float.fromhex("0x1.fffffffffffffp+1023"),
        "", "a", "\x00\n\\\"", "\u00e9", "\u4e2d", "\U0001f600", "\u2028",
    ]
    for i, a in enumerate(values):
        for j, b in enumerate(values):
            yield f"scalar-{i}-{j}", plain(a, b)
    for i, value in enumerate(values):
        a = {"b": [value, None, True], "a": {"value": value}}
        b = {"a": {"value": value}, "b": [value, None, True]}
        yield f"dict-reordered-{i}", plain(a, b)
        yield f"nested-mismatch-{i}", plain(a, {"a": {"value": value}, "b": [value, None, False]})
    exceptional = [
        ("tuple-list-equal", (1, [2]), [1, [2]]),
        ("tuple-list-unequal", (1, [2]), [1, [3]]),
        ("surrogate-pair-equal", "\U0001f600", "\ud83d\ude00"),
        ("surrogate-key-equal", {"\U0001f600": 1}, {"\ud83d\ude00": 1}),
        ("surrogate-lone", "\ud800", "\ud800"),
        ("surrogate-pair-mismatch", "\U0001f600", "\ud83d\ude01"),
        ("int-key-coercion", {1: "x"}, {"1": "x"}),
        ("none-key-coercion", {None: "x"}, {"null": "x"}),
        ("bool-key-coercion", {True: "x"}, {"true": "x"}),
        ("mixed-key-error", {1: 0, "a": 0}, {}),
        ("unsupported-key-error", {object(): 0}, {}),
        ("int-float", {"a": 1}, {"a": 1.0}),
        ("bool-int", [True], [1]),
        ("signed-zero", {"a": -0.0}, {"a": 0.0}),
        ("late-nan-after-mismatch", [0, float("nan")], [1, 0]),
        ("late-inf-key-mismatch", {"a": 0}, {"b": float("inf")}),
        ("late-unsupported-after-mismatch", [0, object()], [1, 0]),
        ("left-error-before-right-error", float("nan"), object()),
        ("left-unsupported-before-right-nan", object(), float("nan")),
        ("negative-inf", float("-inf"), float("-inf")),
        ("nonfinite-overflow-json-number", json.loads("1e400"), 1),
        ("bytes", b"abc", "abc"),
        ("set", {1, 2}, [1, 2]),
        ("huge-int-fallback-equal", 1 << 1000, 1 << 1000),
        ("huge-int-fallback-mismatch", 1 << 1000, (1 << 1000) + 1),
        ("duplicate-encoded-keys", {"\U0001f600": 1, "\ud83d\ude00": 2}, {"\U0001f600": 1}),
    ]
    for name, a, b in exceptional:
        yield name, plain(a, b)
    yield "list-cycle", lambda: cycle("list")
    yield "dict-cycle", lambda: cycle("dict")
    for depth in (63, 64, 65, 128, 1100):
        yield "depth-" + str(depth), lambda depth=depth: nested(depth)
    for kind in ("dict", "list", "str", "float"):
        yield "subclass-" + kind, lambda kind=kind: subclass_factory(kind)
    shared = {"a": [None, 3, "x"]}
    yield "shared-dag", plain([shared, shared], [{"a": [None, 3, "x"]}, {"a": [None, 3, "x"]}])
    bits = 0xD13A4C778E922011
    for i in range(128):
        bits = (bits * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        value = struct.unpack(">d", bits.to_bytes(8, "big"))[0]
        yield "binary64-equal-" + str(i), plain({"float": value}, {"float": value})
        yield "binary64-sign-" + str(i), plain([value], [-value])


def time_pair(module, label, raw, rounds=3):
    left, right = json.loads(raw), json.loads(raw)
    assert left is not right
    reference = module.original_same(left, right)
    actual = module.same(left, right)
    assert reference is True and actual is True
    timings = []
    for i in range(rounds):
        order = (("original", module.original_same), ("candidate", module.same)) if i % 2 == 0 else (("candidate", module.same), ("original", module.original_same))
        for name, function in order:
            start = time.perf_counter()
            cpu = time.process_time()
            answer = function(left, right)
            timings.append({"round": i, "function": name, "wall_seconds": time.perf_counter() - start, "cpu_seconds": time.process_time() - cpu})
            assert answer is True
    return {"label": label, "source_bytes": len(raw), "independently_parsed_operands": True, "timings": timings}


def main():
    resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
    before = snapshot()
    source = (ROOT / "equality.py").read_text()
    base = BASIS.read_text()
    a = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == "original_same")
    b = next(n for n in ast.parse(base).body if isinstance(n, ast.FunctionDef) and n.name == "same")
    a.name = b.name
    assert ast.dump(a, include_attributes=False) == ast.dump(b, include_attributes=False)
    assert ast.get_source_segment(source, a.body[0]) == ast.get_source_segment(base, b.body[0])
    spec = importlib.util.spec_from_file_location("standalone_json_equality_candidate", ROOT / "equality.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    rows, mismatches = [], []
    fallback = 0
    for name, factory in cases():
        expected = outcome(module.original_same, factory)
        actual = outcome(module.same, factory)
        args, _ = factory()
        route = "original-fallback" if module._compare(*args) is None else "bounded-plain-json"
        fallback += route == "original-fallback"
        row = {"name": name, "route": route, "expected": expected, "actual": actual, "equal": expected == actual}
        rows.append(row)
        if not row["equal"]:
            mismatches.append(row)
    digit_limit = sys.get_int_max_str_digits()
    try:
        sys.set_int_max_str_digits(640)
        factory = plain([0, 1 << 3000], [1, 1])
        expected = outcome(module.original_same, factory)
        actual = outcome(module.same, factory)
        row = {"name": "late-integer-digit-limit-after-mismatch", "route": "original-fallback", "expected": expected, "actual": actual, "equal": expected == actual}
        rows.append(row)
        fallback += 1
        if not row["equal"]:
            mismatches.append(row)
    finally:
        sys.set_int_max_str_digits(digit_limit)
    benchmarks = []
    if not mismatches:
        for name in ("timing6178-report.json", "timing6178-all-call-timings.json"):
            benchmarks.append(time_pair(module, "actual-saved-" + name, (TIMING_ROOT / name).read_bytes()))
        body = "fn source(value:u64)->u64\nentry:\n return value\nend\n" * 4096
        raw = json.dumps({"bodies": {str(i): body for i in range(24)}, "version": 1, "accepted": True}).encode()
        benchmarks.append(time_pair(module, "synthetic-large-ascii-bodies-only", raw))
    after = snapshot()
    assert before == after
    report = {
        "schema": "heptatorch.independent-json-equality-candidate.controls.v1",
        "status": "PASS_FINITE_SEMANTIC_CONTROLS_ONLY" if not mismatches else "FAIL_FINITE_SEMANTIC_CONTROLS",
        "candidate_consumer_integration": False,
        "binding_profile_native_or_torch_executed": False,
        "exact_original_same_body_and_ast_preserved": True,
        "plain_value_normal_result_scope": True,
        "arbitrary_concurrent_mutation_or_resource_exhaustion_equivalence_claimed": False,
        "python": {"version": sys.version, "executable": sys.executable, "implementation": platform.python_implementation()},
        "count": len(rows), "fallback_count": fallback, "mismatches": mismatches,
        "cases": rows, "benchmarks": benchmarks,
        "inputs_before": before, "inputs_after": after,
    }
    out = ROOT / "actual-v1"
    out.mkdir()
    encoded = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    path = out / "report.json"
    path.write_bytes(encoded)
    assert path.read_bytes() == encoded
    print(json.dumps({"status": report["status"], "cases": len(rows), "fallback": fallback, "mismatches": len(mismatches), "report_bytes": len(encoded), "report_sha256": hashlib.sha256(encoded).hexdigest(), "benchmarks": benchmarks}, sort_keys=True), flush=True)
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
