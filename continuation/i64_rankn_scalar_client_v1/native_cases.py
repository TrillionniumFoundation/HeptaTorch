"""Fixed77 public I64 scalar rows from the complete original50-row operand source.

Only input selection, exact signed-word encoding, and wire construction live here.
No Torch, HIA process, arithmetic output, or native qualification is produced.
"""
import copy
import struct

ORIGINAL_CASES = {
    "path": "continuation/i64_signed_divrem_v1/cases.py",
    "blob_sha": "55e9856d9141e62dc149687e7022645538f0ccda",
    "bytes": 7563,
    "sha256": "0d1d5512f1272d47b076dcf521da01d77a1193a651b1860bbe2b650796be0e3a"
}
SOURCE_IDS = (
    "rank-00-dense", "rank-01-dense", "rank-02-dense", "rank-04-dense",
    "rank-05-dense", "rank-16-dense", "rank-32-dense", "rank-64-dense",
    "same-handle-rank-01", "same-handle-rank-05", "same-handle-rank-64",
)
SCALAR_WORDS = (
    "0000000000000080",
    "efffffffffffffff",
    "ffffffffffffffff",
    "0000000000000000",
    "0100000000000000",
    "1100000000000000",
    "ffffffffffffff7f",
)
ACTIONS = {1: "add", 2: "sub", 3: "mul"}
DIRECTIONS = ("tensor-scalar", "scalar-tensor")
FORWARD_METHODS = ("function", "method", "operator")
REFERENCE = 0xFE000001
CONTROL_CASE = "same-handle-rank-64-scalar-ffffffffffffff7f"
CONTROL_KINDS = ("bad-arithmetic-version", "bad-final-release")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def scalar(word):
    need(type(word) is str and len(word) == 16 and bytes.fromhex(word).hex() == word,
         "one complete canonical signed I64 little-endian word")
    return int.from_bytes(bytes.fromhex(word), "little", signed=True)


def cases(original_module):
    original = original_module.cases()
    need(len(original) == 50 and sum(len(row["actions"]) for row in original) == 183
         and len({row["id"] for row in original}) == 50, "complete original50/183 input source")
    indexed = {row["id"]: row for row in original}
    need([scalar(word) for word in SCALAR_WORDS] == [-(1 << 63), -17, -1, 0, 1, 17, (1 << 63) - 1],
         "complete explicit signed scalar boundary population")
    result = []
    for layout_number, name in enumerate(SOURCE_IDS):
        source = indexed[name]
        need(source["expected_error"] is None and source["actions"] == [1, 2, 3, 4, 5, 6],
             "unchanged original selected operand source row")
        tensor = source["left"]
        need(tensor["dtype"] == 2 and tensor["width"] == 8 and len(tensor["shape"]) <= 64
             and len(bytes.fromhex(tensor["physical_hex"])) == 8 * tensor["storage_elements"],
             "complete original physical I64 input")
        for scalar_number, word in enumerate(SCALAR_WORDS):
            result.append(dict(id=name + "-scalar-" + word, source_input=copy.deepcopy(source),
                               tensor=copy.deepcopy(tensor), scalar_hex=word,
                               actions=[1, 2, 3], directions=list(DIRECTIONS),
                               forward_method=FORWARD_METHODS[(layout_number + scalar_number) % 3],
                               native_opcode=150 if len(tensor["shape"]) > 4 else 103))
    need(len(result) == 77 and len({row["id"] for row in result}) == 77
         and sum(row["native_opcode"] == 103 for row in result) == 35
         and sum(row["native_opcode"] == 150 for row in result) == 42,
         "exact77 rows,35 legacy and42 successor layouts")
    return result


def routes(row):
    return [dict(case_id=row["id"], action=action, name=name, direction=direction,
                 method=row["forward_method"] if direction == "tensor-scalar" else "reflected",
                 opcode=row["native_opcode"])
            for action, name in ACTIONS.items() for direction in DIRECTIONS]


def packet(action, scalar_hex, reverse, rankn, handle, *, control=None):
    need(type(action) is int and action in ACTIONS and type(reverse) is bool and type(rankn) is bool
         and type(handle) is int and 0 < handle < (1 << 64), "typed complete scalar packet input")
    word = bytes.fromhex(scalar_hex)
    scalar(scalar_hex)
    left, right = (REFERENCE, handle) if reverse else (handle, REFERENCE)
    operation = ([150, 1, action, left, right, 0, 0, 0] if rankn else
                 [103, action, left, right, 0, 0, 0, 0])
    release = [41, REFERENCE, 0, 0, 0, 0, 0, 0]
    if control is not None:
        need(control in CONTROL_KINDS and rankn and action == 1 and reverse is False,
             "only two explicit original-transaction malformed controls")
        if control == "bad-arithmetic-version":
            operation[1] = 2
        else:
            release[1] = 0
    body = (b"HTORCH03" + struct.pack("<3Q", 3, 296, 0)
            + struct.pack("<8Q", 97, 2, 224, 0, 0, 0, 0, 0)
            + struct.pack("<8Q", *operation)
            + struct.pack("<8Q", *release)
            + struct.pack("<8Q", 0, 0, 0, 0, 0, 0, 288, 8) + word)
    need(len(body) == 296, "complete exact three-command scalar packet")
    return body
