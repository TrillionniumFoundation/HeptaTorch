"""Load frozen original cast/autograd inputs without running their Torch producer."""
import ast
import base64
import hashlib
import json
import lzma
import math
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import warnings

HERE = Path(__file__).resolve().parent
PINS = {
    "PLAN.json": (4563016, "2df008a1a3b446bd001f854f7ac799825a1c7d6b516559b0b0beed9b97800069"),
    "REFERENCE_OBSERVATIONS.json": (93185648, "368c0c101d2cf1b056f5177c553cec87ffcc7a3ff94d0e6313f8768a435bb51f"),
    "REFERENCE_REPORT.json": (10905, "10bf72735330a0df5a92a8545a6962e4f5dd6b10720b8151d9570401a92f2472"),
    "MATCHING_OBSERVATIONS.json": (11822979, "e226e24af14dc242da48475167dac30aec1d4db701047e8dea6f1ee30efb455e"),
    "MATCHING_WORKER.py": (14982, "d1076e247ffad116f92c85d4acb513e7f8f95a8731bd80d7135c63485fbeb00d"),
    "MATCHING_REPORT.json": (9610286, "89c941fff3ffceb651a34f96e44220eed6315d00c9b6decbe2c3423d4ebabb64"),
    "STRICT_COMPARER.py": (1881, "e71ee956c56406a0de899a88205994fb5f4a3714ad4c95182e63d96218160976"),
}
OBSERVER_PINS = {
    "COMMON.py": (3846, "510deeaaa29d31d510824f4f22d7f09c4353b6f8e6a226b930a2d1332e004286"),
    "FIXED_REFERENCE_CONTROLLER.py": (11081, "debbc10fe8fa21bb3a2cdedb9408959fed0f787d03455145fb32e15d33a7c0c7"),
}
FUNCTION_NAMES = ("need", "atom", "scalar", "error", "warnrows", "observe")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def identity(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def fixed_identity(data, pin, label):
    require((len(data), hashlib.sha256(data).hexdigest()) == tuple(pin),
            "fixed original identity differs: " + label)
    return identity(data)


def read_regular(path, maximum=100_000_000):
    path = Path(path).absolute()
    require(not any(p.is_symlink() for p in (path, *path.parents)),
            "symbolic input path: " + str(path))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode) and before.st_size <= maximum,
                "bounded regular input required: " + str(path))
        data = stream.read(maximum + 1)
        after = os.fstat(stream.fileno())
    current = path.stat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    require(len(data) <= maximum and all(getattr(before, k) == getattr(after, k)
            == getattr(current, k) for k in fields), "changed input: " + str(path))
    return data


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def parse_json(data):
    return json.loads(data, object_pairs_hook=unique_object,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def member(root, name):
    relative = PurePosixPath(name)
    require(isinstance(name, str) and name and str(relative) == name
            and not relative.is_absolute() and ".." not in relative.parts
            and "\\" not in name, "normalized record member required")
    return root.joinpath(*relative.parts)


def archived_original(package, name):
    """The archive index cannot choose the independent original content pin."""
    require(name in PINS, "unregistered original member")
    index = parse_json(read_regular(package / "records/INDEX.json", 1 << 20))
    entry = index["members"][name]
    size, digest = PINS[name]
    require(entry["original"] == {"bytes": size, "sha256": digest},
            "archive changed the original pin: " + name)
    require(0 < len(entry["parts"]) <= 32, "bounded compressed part count")
    packed = b"".join(base64.b64decode(read_regular(member(package, path), 1 << 20), validate=True)
                      for path in entry["parts"])
    require(len(packed) <= 4 << 20 and identity(packed) == entry["xz"],
            "complete compressed record differs: " + name)
    decoder = lzma.LZMADecompressor()
    data = decoder.decompress(packed, max_length=size + 1)
    require(decoder.eof and not decoder.unused_data, "incomplete or trailing compressed member")
    fixed_identity(data, PINS[name], name)
    return data


def original_function(text, name):
    found = [n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == name]
    require(len(found) == 1, "one original function required: " + name)
    node = found[0]
    return "".join(text.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def load_population(package):
    plan_bytes = archived_original(package, "PLAN.json")
    reference_bytes = archived_original(package, "REFERENCE_OBSERVATIONS.json")
    report = parse_json(archived_original(package, "REFERENCE_REPORT.json"))
    plan, expected = parse_json(plan_bytes), parse_json(reference_bytes)
    require(len(plan["cases"]) == len(expected) == 3043
            and [c["id"] for c in plan["cases"]] == list(range(3043))
            and [r["case_id"] for r in expected] == list(range(3043)),
            "complete ordered original3043 population required")
    require(report["status"] == "PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"
            and len(report["eleven_checks"]) == 11 and all(report["eleven_checks"].values()),
            "fixed reference provenance")
    require(identity(plan_bytes) == {k: report["plan"][k] for k in ("bytes", "sha256")}
            and identity(reference_bytes) == {k: report["observations"][k]
                                              for k in ("bytes", "sha256")},
            "fixed reference/plan binding")
    return plan, expected


def load_observer(package):
    common = read_regular(HERE / "original/COMMON.py")
    reference = read_regular(HERE / "original/FIXED_REFERENCE_CONTROLLER.py")
    fixed_identity(common, OBSERVER_PINS["COMMON.py"], "COMMON.py")
    fixed_identity(reference, OBSERVER_PINS["FIXED_REFERENCE_CONTROLLER.py"], "FIXED_REFERENCE_CONTROLLER.py")
    comparer = archived_original(package, "STRICT_COMPARER.py")
    original_worker = archived_original(package, "MATCHING_WORKER.py")
    functions = {name: original_function(reference.decode(), name) for name in FUNCTION_NAMES}
    diff = original_function(comparer.decode(), "diff")
    env = {"math": math, "struct": struct, "warnings": warnings}
    for name, body in functions.items():
        exec(compile(body, "frozen_reference/" + name, "exec"), env)
    exec(compile(diff, "frozen_strict_comparer", "exec"), env)
    exec(compile(common, "frozen_cast_autograd_common", "exec"), env)
    custody = {"common": identity(common), "fixed_reference_controller": identity(reference),
               "strict_comparer": identity(comparer), "functions": functions,
               "whole_original_diff": diff, "whole_common": common.decode(),
               "original_matching_worker": identity(original_worker)}
    return env, custody


def select_cases(plan, population, case_ids=None):
    cases = plan["cases"]
    if population in ("half318", "highrank196"):
        cases = [c for c in cases if c["source"] in ("float16", "bfloat16")
                 and c["requires_grad"] and ((c["rank"] <= 4) == (population == "half318"))]
        require(len(cases) == (318 if population == "half318" else 196), "complete original selection")
    else:
        require(population == "all3043", "unknown population")
    if case_ids is not None:
        require(case_ids and len(case_ids) == len(set(case_ids)), "distinct diagnostic case IDs required")
        require(set(case_ids) <= {c["id"] for c in cases}, "diagnostic case outside population")
        cases = [c for c in cases if c["id"] in set(case_ids)]
    return cases


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def write_new(path, value):
    data = value if isinstance(value, bytes) else encoded(value)
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    return {"path": str(path), **identity(data)}
