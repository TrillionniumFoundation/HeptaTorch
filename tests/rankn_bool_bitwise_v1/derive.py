"""Keep full original reference/native/control source with explicit inverses."""
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = HERE.parent / "rankn_minmax_v1"


def need(value, message):
    if not value: raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def derive(name):
    lock = json.loads((HERE / "inputs-lock.json").read_bytes())
    path = ORIGINAL / (name + ".py")
    raw = path.read_bytes()
    need(sha(raw) == lock["inherited_sources"][str(path.relative_to(ROOT))], "whole frozen original producer")
    edits = []
    if name == "native":
        edits = [("60022", "158", 2)]
    elif name == "reference":
        edits = [('heptatorch.rankn-minmax.', 'heptatorch.rankn-bool-bitwise.', 2),
                 ('len(rows) == fixed["cases"] == 1029', 'len(rows) == fixed["cases"] == 465', 1),
                 ('== fixed["calls"] == 2058', '== fixed["calls"] == 1395', 1)]
    elif name == "collect_reference":
        edits = []
    elif name == "controls":
        populations = '''        populations = [
            ("left-conversion", cases.custom(5, large, [0, 0], words=[0x3c00]), cases.custom(0, large, [0, 0], words=[0x3f800000])),
            ("right-conversion-after-left", cases.source(5, [1, 1]), cases.custom(6, large, [0, 0], words=[0x3f80])),
            ("output-after-both-conversions", cases.source(5, [4096, 1]), cases.source(6, [1, 4096])),
            ("same-dtype-output", cases.custom(0, large, [0, 0], words=[0x3f800000]), cases.custom(0, large, [0, 0], words=[0x40000000])),
        ]'''
        replacement = '''        populations = [
            ("left-Bool-to-I64-conversion", cases.custom(1, large, [0, 0], words=[255]), cases.custom(2, large, [0, 0], words=[0xffffffffffffffff])),
            ("right-Bool-to-I64-conversion", cases.source(2, [1, 1]), cases.custom(1, large, [0, 0], words=[2])),
            ("mixed-output-after-conversion", cases.source(1, [4096, 1]), cases.source(2, [1, 4096])),
            ("Bool-output", cases.custom(1, large, [0, 0], words=[2]), cases.custom(1, large, [0, 0], words=[255])),
            ("I64-output", cases.custom(2, large, [0, 0], words=[0x8000000000000000]), cases.custom(2, large, [0, 0], words=[0xffffffffffffffff])),
        ]'''
        edits = [('(2, (0, 3, s.MASK))', '(2, (0, 4, s.MASK))', 1),
                 ('for action in (1, 2):', 'for action in (1, 2, 3):', 3), (populations, replacement, 1)]
    else:
        raise ValueError("unknown original full-file specialization")
    value = raw.decode()
    for before, after, count in edits:
        need(value.count(before) == count and after not in value, "whole producer forward site: " + before)
        value = value.replace(before, after)
    inverse = value
    for before, after, count in reversed(edits):
        need(inverse.count(after) == count, "whole producer inverse site")
        inverse = inverse.replace(after, before)
    need(inverse.encode() == raw and path.read_bytes() == raw, "complete original producer restores")
    return value.encode(), dict(original_path=str(path.relative_to(ROOT)), original_sha256=sha(raw),
        effective_sha256=sha(value.encode()), complete_original_inverse=True,
        edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])


def load(name):
    body, proof = derive(name)
    module = types.ModuleType("bool_bitwise_full_original_" + name)
    module.__file__ = str(HERE / (name + ".py"))
    exec(compile(body, str(ORIGINAL / (name + ".py")) + ":bool-bitwise", "exec", dont_inherit=True), module.__dict__)
    module.DERIVATION = proof
    return module
