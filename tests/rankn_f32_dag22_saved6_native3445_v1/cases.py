"""Declared22 nonretaining matmul public trajectories on the admitted native image.

The supplied run object transports requests and returns complete actual Owner
snapshots. This module never evaluates HIA or injects an expected Owner.
"""
import hashlib
import importlib.util
import json
import struct
import os
from pathlib import Path
import stat


_prefix_path = Path(__file__).resolve().with_name("prefix-policy.py")
_prefix_raw = _prefix_path.read_bytes()
assert hashlib.sha256(_prefix_raw).hexdigest() == "15edf918a2b1c462303c647d397b8989ca7f4b52c6ab877b6de539643949154f"
_prefix_spec = importlib.util.spec_from_file_location("saved6_fixed_prefix_policy", _prefix_path)
P = importlib.util.module_from_spec(_prefix_spec)
_prefix_spec.loader.exec_module(P)
assert _prefix_path.read_bytes() == _prefix_raw

FIXTURE = {"bytes":533834,"sha256":"8b18a8901c5bd80fe8ad1a0b634226bb4c079732bc8ba470669a69a5956172bc"}
CASE_COUNT = 22
LEGACY_CASE_NAME = "f32-three-matmul-all-rank2-legacy-inline-freed10-contract"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(raw):
    need(type(raw) is bytes, "whole immutable bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def load_bytes(raw):
    need(identity(raw) == FIXTURE, "entire fixed22 literal fixtures and independent references")
    value = json.loads(raw.decode("ascii"), object_pairs_hook=unique_pairs,
                       parse_constant=lambda token: (_ for _ in ()).throw(ValueError("nonfinite JSON token")))
    need(value["schema"] == "heptatorch.saved6-prefix-complete22.native-fixtures.v1"
         and value["qualification"] == "HOLD" and len(value["cases"]) == CASE_COUNT,
         "all twenty-two exact original cases")
    need(len({item["recipe"]["name"] for item in value["cases"]}) == CASE_COUNT, "all unique original case names")
    return value


def load():
    path = Path(__file__).resolve().with_name("fixtures.json")
    before = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    stamp = lambda value: tuple(getattr(value, key) for key in fields)
    need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path, "canonical ordinary fixture")
    with path.open("rb") as stream:
        need(stamp(os.fstat(stream.fileno())) == stamp(before), "same opened fixture file")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    need(stamp(before) == stamp(after) == stamp(path.lstat()) and len(raw) == before.st_size,
         "every fixture byte read from one stable physical file")
    return load_bytes(raw)


def projection(capture):
    return {key: capture[key] for key in ("dtype", "shape", "strides", "offset_bytes", "physical_hex", "logical_hex")} | {
        "storage": capture["complete_descriptor_words"][27],
        "version_handle": capture["complete_descriptor_words"][28],
        "version": capture["complete_Version_row"][2]}


def recognize_legacy_inline_work(raw, capture):
    """Read the exact original inline F32 matmul work family; never mutate Owner."""
    d = list(map(int, capture["complete_descriptor_words"]))
    if (capture["dtype"] != 0 or capture["rank"] < 0 or capture["rank"] > 4
            or capture["requires_grad"] != "1" or d[5] != 25 or d[20] == 0 or d[32] == 0):
        return None

    def require(ok, message):
        need(ok, "legacy inline F32 matmul protocol: " + message)

    def q(at):
        require(type(raw) is bytes and type(at) is int and 0 <= at <= len(raw) - 8,
                "whole u64 extent")
        return struct.unpack_from("<Q", raw, at)[0]

    tag, owner_base = 1 << 63, 139264
    require(len(d) == 84 and capture["rank"] == d[0] and d[4] == 1 and d[72] == 0
            and str(d[24]) == capture["handle"], "complete captured descriptor family")
    slots, pool = q(owner_base + 16), q(owner_base + 24)
    base = owner_base + 144 + 552 * slots
    require(4 <= slots <= 65536 and base + pool == len(raw), "whole original Owner layout")
    node = int(capture["node"])
    require(0 < node < q(8), "whole original live descriptor index")
    page = q(4096 + 8 * (node >> 8))
    require(page & tag != 0, "whole original tagged descriptor page")
    descriptor_offset = base + (page & (tag - 1)) + 672 * (node & 255)
    for index in range(84):
        require(q(descriptor_offset + 8 * index) == d[index], "captured descriptor equals actual memory")

    def row(kind, token):
        slot = token & 0xffffff
        require((token >> 24 & 255) == kind and 1 <= slot <= slots, "exact typed private token")
        at = owner_base + 128 + ((kind - 1) * slots + slot - 1) * 64
        words = [q(at + 8 * index) for index in range(8)]
        require(words[0] == token >> 32 and words[1] == 1, "whole live generation")
        return words

    hold = row(6, d[32])
    storage = row(2, hold[2])
    work_bytes = d[1] * 4
    require(hold[3] == 1 and storage[3] == work_bytes,
            "original private_hold unique count and exact length")
    require(storage[3] <= storage[4] and storage[2] % 4 == 0
            and base + storage[2] + storage[4] <= len(raw) and storage[5] > 0 and storage[7] == 0,
            "whole work Storage allocation")
    require(d[20] == tag + storage[2] and hold[2] != d[27],
            "exact separately owned F32 gradient-work pointer")
    return dict(family="legacy-inline-F32-matmul-private-work",
                handle=capture["handle"], node=capture["node"], rank=capture["rank"],
                work_pointer=str(d[20]), work_hold=str(d[32]),
                complete_work_Hold_row=list(map(str, hold)), work_storage=str(hold[2]),
                complete_work_Storage_row=list(map(str, storage)), work_bytes=str(work_bytes),
                query_opcode=147, read_opcode=147, release_opcode=147, release_action=5)


def created_leaf_json_identity(value):
    """Match the complete ASCII JSON representation used by the fixed source evidence."""
    return identity(json.dumps(value, separators=(",", ":"), ensure_ascii=True,
                               allow_nan=False).encode("ascii"))


def created_leaf_capture_with_address(raw, capture):
    """Add the dptr-derived physical offset omitted by the unchanged Memory API."""
    def q(at):
        need(type(raw) is bytes and type(at) is int and 0 <= at <= len(raw) - 8,
             "created-leaf original dptr byte extent")
        return struct.unpack_from("<Q", raw, at)[0]

    owner_base, tag = 139264, 1 << 63
    slots, pool = q(owner_base + 16), q(owner_base + 24)
    base = owner_base + 144 + 552 * slots
    need(q(64) == 3616483195992888392 and q(owner_base) == 3616476577615795272
         and q(owner_base + 8) == 2 and 4 <= slots <= 65536 and base + pool == len(raw),
         "unchanged original complete Owner layout for dptr")
    node = int(capture["node"])
    need(0 < node < q(8), "unchanged original live dptr node")
    page = q(4096 + 8 * (node >> 8))
    need(page & tag != 0, "unchanged original dptr tagged page")
    at = base + (page & (tag - 1)) + 672 * (node & 255)
    need(len(capture["complete_descriptor_words"]) == 84
         and [str(q(at + 8 * index)) for index in range(84)] == capture["complete_descriptor_words"],
         "all84 original captured descriptor words match the actual physical address")
    need("descriptor_offset" not in capture or capture["descriptor_offset"] == at,
         "any existing captured offset must equal original dptr")
    return dict(capture, descriptor_offset=at)


def created_leaf_native_history(phase, request, response, wire):
    """Record an actual successful original Runner result; never send another frame.

    The original strict wire.parse consumes every byte and makes a one-item,
    empty-payload successful response uniquely encodable. This canonical byte
    representation is checked again by the complete raw-transport replay.
    """
    need(type(request) is bytes and len(request) >= 96
         and type(response["payload"]) is bytes and response["payload"] == b""
         and response["opcode"] in (147, 202)
         and type(response["value"]) is int and 0 < response["value"] < 1 << 64,
         "complete actual original factory acknowledgement")
    reply = b"HTORSP03" + struct.pack("<7Q", 3, 1, 0, response["opcode"], 0,
                                       response["value"], 0)
    need(wire.parse(reply) == (0, [response])
         and phase["expected_status"] == 0 and phase["opcode"] == response["opcode"]
         and phase["request"] == identity(request)
         and phase["replies"] == [dict(opcode=response["opcode"], value=str(response["value"]),
                                      payload_hex="")],
         "same complete actual original parsed response and request")
    return dict(label=phase["label"],
                request_words=[list(map(str, struct.unpack_from("<8Q", request, 32)))],
                request=identity(request), request_hex=request.hex(),
                before=phase["before"], after=phase["after"], status="0",
                response=identity(reply), response_hex=reply.hex(), value=str(response["value"]),
                response_custody="unique canonical encoding of actual original strict-parser result; full raw transport retained")


def historical_fe13_recognize_original147_created_leaf(raw, capture, birth):
    """Select only a live input minted by this case's actual original147 factory."""
    if birth is None:
        return None

    def require(ok, message):
        need(ok, "legacy known-created inline leaf protocol: " + message)

    source = dict(bytes=11231760, sha256="fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e")
    fixture = dict(bytes=1480, sha256="f73e066304b2c0a1452cede1ad0d7efb754403ac76f3d978f3be31576a25ff2f")
    literal_pins = {
        "a": dict(bytes=205, sha256="a9dee4ac20e5a8f20a22bb544b268f172cee232f3cc22acabb9b65cace99eab9"),
        "b": dict(bytes=205, sha256="8c770e49446d4c6505a2f07f32ab8d417599c97564c4841415442d256f460621"),
        "c": dict(bytes=175, sha256="bec59150f5a684e9b1edcf115fd996172e55a2c0dfd3d2964545603bb5773d7c")}
    request_pins = {
        "a": dict(bytes=184, sha256="ab09cfafcd4f55affd1309dd35d07d704bf9d05625efff2030d78f78d24645e7"),
        "b": dict(bytes=184, sha256="534ef0c42cd2ea691722cf47c6bbc40462526abbf5a104f748bfbe7f47e1e40e"),
        "c": dict(bytes=176, sha256="41ddbe80598307020385f5cde6b8a3ae0a5fc6552ba4b8626e154c5f28d1ce53")}
    require(birth["schema"] == "heptatorch.current3424.original147-created-inline-leaf.v1"
            and birth["source"] == source and birth["case_identity"] == fixture,
            "exact whole source and separately named fixed fixture")
    require(birth["name"] in literal_pins
            and created_leaf_json_identity(birth["literal"]) == literal_pins[birth["name"]],
            "one of three complete original input literals")

    def unhex(text):
        require(type(text) is str and len(text) % 2 == 0
                and all(c in "0123456789abcdef" for c in text), "canonical complete history bytes")
        return bytes.fromhex(text)

    def get(data, at):
        require(type(data) is bytes and type(at) is int and 0 <= at <= len(data) - 8,
                "complete u64 extent")
        return struct.unpack_from("<Q", data, at)[0]

    def check_history(history, kind):
        request, reply = unhex(history["request_hex"]), unhex(history["response_hex"])
        require(history["status"] == "0" and history["value"] == birth["handle"]
                and identity(request) == history["request"] and identity(reply) == history["response"],
                "entire successful original " + kind + " request and response")
        require(len(request) >= 96 and get(request, 8) == 1
                and get(request, 16) == len(request) and get(request, 24) == 0,
                "one complete original command envelope")
        require(request.startswith(b"HTORCH03") and reply.startswith(b"HTORSP03")
                and get(reply, 8) == 3 and get(reply, 16) == 1,
                "original request/reply magic, version and one success item")
        words = list(map(str, struct.unpack_from("<8Q", request, 32)))
        require(history["request_words"] == [words] and len(reply) == 64
                and get(reply, 24) == 0 and get(reply, 48) == int(birth["handle"]),
                "complete original history and actual full-generation result")
        if kind == "create":
            require(history["label"] == "create:" + birth["name"]
                    and history["request"] == request_pins[birth["name"]]
                    and words[:3] == ["147", "1", "1"] and get(reply, 32) == 147,
                    "entire fixed147 factory payload")
        else:
            require(history["label"] == "enable-required:" + birth["name"]
                    and words == ["202", "1", "1", birth["handle"], "0", "0", "0", "0"]
                    and get(reply, 32) == 202, "unchanged202 enabling path")

    check_history(birth["create_history"], "create")
    check_history(birth["enable_history"], "enable")
    require(birth["create_history"]["after"] == birth["enable_history"]["before"]
            and birth["handle"] == capture["handle"] and birth["node"] == capture["node"],
            "actual create-enable chain and full-generation captured handle")
    original = birth["complete_creation_capture"]
    require(created_leaf_json_identity(original) == birth["creation_capture_identity"]
            and original["handle"] == birth["handle"] and original["node"] == birth["node"],
            "entire captured enabled original leaf")
    capture = created_leaf_capture_with_address(raw, capture)
    d, old = list(map(int, capture["complete_descriptor_words"])), list(map(int, original["complete_descriptor_words"]))
    literal = birth["literal"]
    require(len(d) == len(old) == 84 and capture["dtype"] == 0 and capture["width"] == 4
            and capture["rank"] == 2 and capture["requires_grad"] == "1"
            and literal["requires"] == 1 and literal["dtype"] == 0,
            "exact original F32 inline required leaf family")
    require(d[5] == 0 and d[8] == int(capture["node"]) and d[20] == d[32] == d[50] == 0
            and d[24] == int(capture["handle"]) and d[4] == 1 and d[72] == 0,
            "own-root op0 and no matmul work/private gradient binding")
    require(old[11] == old[21] == old[26] == 0, "minted before graph traversal or incoming references")
    for index in range(84):
        if index not in (11, 21, 26):
            require(d[index] == old[index], "all81 immutable original leaf descriptor words " + str(index))
    for key in ("handle", "node", "descriptor_offset", "complete_tensor_row", "complete_storage_row",
                "complete_Version_row", "rank", "dtype", "width", "numel", "shape", "strides",
                "offset_bytes", "requires_grad", "physical_hex", "logical_hex", "geometry",
                "complete_expected_public_query"):
        require(capture[key] == original[key], "complete original leaf data and geometry " + key)
    require(capture["shape"] == literal["shape"] and capture["strides"] == literal["strides"]
            and capture["offset_bytes"] == str(literal["offset"] * 4)
            and capture["physical_hex"] == literal["physical_hex"],
            "complete literal physical input and layout")
    owner_base, tag = 139264, 1 << 63
    q = lambda at: get(raw, at)
    slots, pool = q(owner_base + 16), q(owner_base + 24)
    base = owner_base + 144 + 552 * slots
    require(q(0) == 0 and q(4088) & 255 == 0 and q(64) == 3616483195992888392
            and q(owner_base) == 3616476577615795272 and q(owner_base + 8) == 2,
            "entire original error-free family0 Owner header")
    require(4 <= slots <= 65536 and base + pool == len(raw), "entire original Owner extent")

    def row(kind, token):
        slot = token & 0xffffff
        require(token >> 24 & 255 == kind and 1 <= slot <= slots, "full typed public token")
        at = owner_base + 128 + ((kind - 1) * slots + slot - 1) * 64
        result = [q(at + 8 * index) for index in range(8)]
        require(result[0] == token >> 32 and result[1] == 1, "entire live generation")
        return result

    tensor, storage, version = row(1, int(capture["handle"])), row(2, d[27]), row(3, d[28])
    node = int(capture["node"])
    page = q(4096 + 8 * (node >> 8))
    require(0 < node < q(8) and page & tag != 0
            and capture["descriptor_offset"] == base + (page & (tag - 1)) + 672 * (node & 255),
            "original descriptor page and exact node binding")
    for index in range(84):
        require(q(capture["descriptor_offset"] + 8 * index) == d[index], "all84 words read from actual Owner")
    require(list(map(str, tensor)) == capture["complete_tensor_row"]
            and list(map(str, storage)) == capture["complete_storage_row"]
            and list(map(str, version)) == capture["complete_Version_row"],
            "all24 live object words read from actual Owner")
    physical_at, physical_length = base + storage[2], storage[3]
    require(storage[3] <= storage[4] and storage[2] % 4 == 0 and physical_at >= base
            and physical_at + storage[4] <= len(raw) and storage[5] > 0 and storage[7] == 0
            and version[3] > 0, "entire Storage/Version ownership and allocation")
    require(raw[physical_at:physical_at + physical_length].hex() == capture["physical_hex"]
            and d[2] == tag + storage[2] + d[29], "all physical input bytes and data pointer")
    return dict(family="original147-created-F32-inline-required-leaf", name=birth["name"],
                handle=birth["handle"], node=birth["node"], source=source, case_identity=fixture,
                original_literal=literal_pins[birth["name"]],
                original_creation_request=birth["create_history"]["request"],
                original_enable_request=birth["enable_history"]["request"],
                original_creation_capture=birth["creation_capture_identity"],
                actual_descriptor_words_unchanged_except=[88, 168, 208],
                descriptor88=str(d[11]), descriptor168=str(d[21]), descriptor208=str(d[26]),
                query_opcode=147, read_opcode=147, release_opcode=147, release_action=5,
                does_not_assert_202_interoperability=True)


def recognize_original147_created_leaf(raw, capture, birth):
    """Select only a live input minted by this case's actual original147 factory."""
    if birth is None:
        return None

    def require(ok, message):
        need(ok, "legacy known-created inline leaf protocol: " + message)

    source = dict(bytes=11342766, sha256="79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932")
    fixture = dict(bytes=1480, sha256="f73e066304b2c0a1452cede1ad0d7efb754403ac76f3d978f3be31576a25ff2f")
    literal_pins = {
        "a": dict(bytes=205, sha256="a9dee4ac20e5a8f20a22bb544b268f172cee232f3cc22acabb9b65cace99eab9"),
        "b": dict(bytes=205, sha256="8c770e49446d4c6505a2f07f32ab8d417599c97564c4841415442d256f460621"),
        "c": dict(bytes=175, sha256="bec59150f5a684e9b1edcf115fd996172e55a2c0dfd3d2964545603bb5773d7c")}
    request_pins = {
        "a": dict(bytes=184, sha256="ab09cfafcd4f55affd1309dd35d07d704bf9d05625efff2030d78f78d24645e7"),
        "b": dict(bytes=184, sha256="534ef0c42cd2ea691722cf47c6bbc40462526abbf5a104f748bfbe7f47e1e40e"),
        "c": dict(bytes=176, sha256="41ddbe80598307020385f5cde6b8a3ae0a5fc6552ba4b8626e154c5f28d1ce53")}
    require(birth["schema"] == "heptatorch.current3424.original147-created-inline-leaf.v1"
            and birth["source"] == source and birth["case_identity"] == fixture,
            "exact whole source and separately named fixed fixture")
    require(birth["name"] in literal_pins
            and created_leaf_json_identity(birth["literal"]) == literal_pins[birth["name"]],
            "one of three complete original input literals")

    def unhex(text):
        require(type(text) is str and len(text) % 2 == 0
                and all(c in "0123456789abcdef" for c in text), "canonical complete history bytes")
        return bytes.fromhex(text)

    def get(data, at):
        require(type(data) is bytes and type(at) is int and 0 <= at <= len(data) - 8,
                "complete u64 extent")
        return struct.unpack_from("<Q", data, at)[0]

    def check_history(history, kind):
        request, reply = unhex(history["request_hex"]), unhex(history["response_hex"])
        require(history["status"] == "0" and history["value"] == birth["handle"]
                and identity(request) == history["request"] and identity(reply) == history["response"],
                "entire successful original " + kind + " request and response")
        require(len(request) >= 96 and get(request, 8) == 1
                and get(request, 16) == len(request) and get(request, 24) == 0,
                "one complete original command envelope")
        require(request.startswith(b"HTORCH03") and reply.startswith(b"HTORSP03")
                and get(reply, 8) == 3 and get(reply, 16) == 1,
                "original request/reply magic, version and one success item")
        words = list(map(str, struct.unpack_from("<8Q", request, 32)))
        require(history["request_words"] == [words] and len(reply) == 64
                and get(reply, 24) == 0 and get(reply, 48) == int(birth["handle"]),
                "complete original history and actual full-generation result")
        if kind == "create":
            require(history["label"] == "create:" + birth["name"]
                    and history["request"] == request_pins[birth["name"]]
                    and words[:3] == ["147", "1", "1"] and get(reply, 32) == 147,
                    "entire fixed147 factory payload")
        else:
            require(history["label"] == "enable-required:" + birth["name"]
                    and words == ["202", "1", "1", birth["handle"], "0", "0", "0", "0"]
                    and get(reply, 32) == 202, "unchanged202 enabling path")

    check_history(birth["create_history"], "create")
    check_history(birth["enable_history"], "enable")
    require(birth["create_history"]["after"] == birth["enable_history"]["before"]
            and birth["handle"] == capture["handle"] and birth["node"] == capture["node"],
            "actual create-enable chain and full-generation captured handle")
    original = birth["complete_creation_capture"]
    require(created_leaf_json_identity(original) == birth["creation_capture_identity"]
            and original["handle"] == birth["handle"] and original["node"] == birth["node"],
            "entire captured enabled original leaf")
    capture = created_leaf_capture_with_address(raw, capture)
    d, old = list(map(int, capture["complete_descriptor_words"])), list(map(int, original["complete_descriptor_words"]))
    literal = birth["literal"]
    require(len(d) == len(old) == 84 and capture["dtype"] == 0 and capture["width"] == 4
            and capture["rank"] == 2 and capture["requires_grad"] == "1"
            and literal["requires"] == 1 and literal["dtype"] == 0,
            "exact original F32 inline required leaf family")
    require(d[5] == 0 and d[8] == int(capture["node"]) and d[20] == d[32] == d[50] == 0
            and d[24] == int(capture["handle"]) and d[4] == 1 and d[72] == 0,
            "own-root op0 and no matmul work/private gradient binding")
    require(old[11] == old[21] == old[26] == 0, "minted before graph traversal or incoming references")
    for index in range(84):
        if index not in (11, 21, 26):
            require(d[index] == old[index], "all81 immutable original leaf descriptor words " + str(index))
    for key in ("handle", "node", "descriptor_offset", "complete_tensor_row", "complete_storage_row",
                "complete_Version_row", "rank", "dtype", "width", "numel", "shape", "strides",
                "offset_bytes", "requires_grad", "physical_hex", "logical_hex", "geometry",
                "complete_expected_public_query"):
        require(capture[key] == original[key], "complete original leaf data and geometry " + key)
    require(capture["shape"] == literal["shape"] and capture["strides"] == literal["strides"]
            and capture["offset_bytes"] == str(literal["offset"] * 4)
            and capture["physical_hex"] == literal["physical_hex"],
            "complete literal physical input and layout")
    owner_base, tag = 139264, 1 << 63
    q = lambda at: get(raw, at)
    slots, pool = q(owner_base + 16), q(owner_base + 24)
    base = owner_base + 144 + 552 * slots
    require(q(0) == 0 and q(4088) & 255 == 0 and q(64) == 3616483195992888392
            and q(owner_base) == 3616476577615795272 and q(owner_base + 8) == 2,
            "entire original error-free family0 Owner header")
    require(4 <= slots <= 65536 and base + pool == len(raw), "entire original Owner extent")

    def row(kind, token):
        slot = token & 0xffffff
        require(token >> 24 & 255 == kind and 1 <= slot <= slots, "full typed public token")
        at = owner_base + 128 + ((kind - 1) * slots + slot - 1) * 64
        result = [q(at + 8 * index) for index in range(8)]
        require(result[0] == token >> 32 and result[1] == 1, "entire live generation")
        return result

    tensor, storage, version = row(1, int(capture["handle"])), row(2, d[27]), row(3, d[28])
    node = int(capture["node"])
    page = q(4096 + 8 * (node >> 8))
    require(0 < node < q(8) and page & tag != 0
            and capture["descriptor_offset"] == base + (page & (tag - 1)) + 672 * (node & 255),
            "original descriptor page and exact node binding")
    for index in range(84):
        require(q(capture["descriptor_offset"] + 8 * index) == d[index], "all84 words read from actual Owner")
    require(list(map(str, tensor)) == capture["complete_tensor_row"]
            and list(map(str, storage)) == capture["complete_storage_row"]
            and list(map(str, version)) == capture["complete_Version_row"],
            "all24 live object words read from actual Owner")
    physical_at, physical_length = base + storage[2], storage[3]
    require(storage[3] <= storage[4] and storage[2] % 4 == 0 and physical_at >= base
            and physical_at + storage[4] <= len(raw) and storage[5] > 0 and storage[7] == 0
            and version[3] > 0, "entire Storage/Version ownership and allocation")
    require(raw[physical_at:physical_at + physical_length].hex() == capture["physical_hex"]
            and d[2] == tag + storage[2] + d[29], "all physical input bytes and data pointer")
    return dict(family="original147-created-F32-inline-required-leaf", name=birth["name"],
                handle=birth["handle"], node=birth["node"], source=source, case_identity=fixture,
                original_literal=literal_pins[birth["name"]],
                original_creation_request=birth["create_history"]["request"],
                original_enable_request=birth["enable_history"]["request"],
                original_creation_capture=birth["creation_capture_identity"],
                actual_descriptor_words_unchanged_except=[88, 168, 208],
                descriptor88=str(d[11]), descriptor168=str(d[21]), descriptor208=str(d[26]),
                query_opcode=147, read_opcode=147, release_opcode=147, release_action=5,
                does_not_assert_202_interoperability=True)


def validate_created_leaf_declaration(evidence):
    """Verify the complete fixed contract material without executing HIA."""
    need(evidence["schema"] == "heptatorch.native22.original147-created-leaf-protocol-evidence.v1"
         and evidence["source"] == dict(bytes=11231517, sha256="a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94")
         and evidence["only_case_index"] == 20 and evidence["qualification"] == "HOLD"
         and evidence["historical_source"] == dict(bytes=11231760, sha256="fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"),
         "exact current source and separately selected case20")
    repair_raw = evidence["complete_single_owner_source_index_text"].encode("ascii")
    need(identity(repair_raw) == dict(bytes=33013, sha256="9a0c66affe483f9e3021899bd73327ec1c2d417a8d975a2a06508cdfc10c30b9"),
         "entire immutable root single-Owner source index")
    repair = json.loads(repair_raw, object_pairs_hook=unique_pairs)
    need(repair["source"] == evidence["source"] and repair["original"] == evidence["historical_source"]
         and repair["changed_functions"] == ["ranknf32dag_run", "ranknf32dag_execute"]
         and repair["function_count"] == 3424 and repair["original3394_ABI_changes"] == 0,
         "exact source repair lineage; no prior execution qualification transferred")
    records = evidence["complete_original_functions"]
    need(len(records) == 127 and created_leaf_json_identity(records) ==
         dict(bytes=460579, sha256="27a0ec209dbf9d0fcb84cd854bc5e940b69a6c48f20c204d7da1feb3e34990ae"),
         "all127 complete original HIA sources, offsets and identities")
    for name, row in records.items():
        raw = row["body"].encode("ascii")
        need(identity(raw) == row["identity"] and raw.startswith(("fn " + name + "(").encode("ascii"))
             and type(row["offset"]) is int and row["offset"] >= 0,
             "complete fixed original HIA contract body: " + name)
    documents = evidence["complete_original_protocol_documents"]
    need(len(documents) == 6, "all six complete original normative/source documents")
    for path, row in documents.items():
        need(identity(row["complete_source"].encode("utf-8")) == row["identity"]
             and len(row["ref"]) == len(row["blob"]) == 40,
             "entire original protocol document: " + path)
    need(identity(evidence["complete_source_JS_reader"].encode("ascii")) ==
         dict(bytes=7098, sha256="6cf564ea29d97ccfa37731dab9c7bfe4767fec3ef90b1371f73af7a071a146fa"),
         "complete independently executed source reader")
    return dict(source=evidence["source"], historical_data_source=evidence["historical_source"],
                complete_single_owner_source_index=identity(repair_raw),
                historical_execution_transferred=False, complete_original_HIA_functions=127,
                complete_original_function_basis=created_leaf_json_identity(records),
                complete_original_protocol_documents={path: row["identity"] for path, row in documents.items()},
                original202_actual_failure_preserved=True, original202_interoperability="OPEN",
                source_only_contract_review=True, native_execution_inferred=False)


def validate_created_leaf_protocol_source(raw, evidence):
    declaration = validate_created_leaf_declaration(evidence)
    need(identity(raw) == evidence["source"], "entire actual3424 source for created-leaf protocol")
    proof = {}
    for name, row in evidence["complete_original_functions"].items():
        body, at = row["body"].encode("ascii"), row["offset"]
        need(raw[at:at + len(body)] == body and raw.count(body) == 1
             and raw.count(b"\nfn " + name.encode("ascii") + b"(")
             + int(raw.startswith(b"fn " + name.encode("ascii") + b"(")) == 1,
             "whole original147/202/mark/release body remains unchanged: " + name)
        proof[name] = dict(identity=row["identity"], offset=at)
    return dict(source=identity(raw), declaration=declaration, complete_original_contract_functions=proof,
                actual_protocol_execution_inferred=False)


def created_leaf_reader_controls(evidence, memory_type):
    """Replay the existing3 positive/1 unselected/7 rejected pure data cases once."""
    declaration = validate_created_leaf_declaration(evidence)
    diagnostic = evidence["complete_original_failure_diagnostic"]
    need(created_leaf_json_identity(diagnostic) ==
         dict(bytes=696591, sha256="c64f38272cda09a9ddb8ce0b9947f658226eb139dc59b3cd239fcbe14c41afea"),
         "entire original failure diagnostic and original202 failure")

    def unhex(text):
        need(type(text) is str and len(text) % 2 == 0
             and all(c in "0123456789abcdef" for c in text), "canonical complete Owner delta hex")
        return bytes.fromhex(text)

    initial = unhex(diagnostic["complete_original_initial_state_hex"])
    row = diagnostic["complete_state_delta"]
    delta = row["complete_delta_from_initial"]
    length = delta["result_length"]
    need(type(length) is int and 0 <= length <= 64 << 20
         and identity(initial) == delta["base"]
         and delta["result"] == row["identity"] == diagnostic["state_identity"]
         and length == row["identity"]["bytes"] and delta["full_bytes_compared"] == length
         and delta["base_normalization"] ==
         "truncate or extend with zero bytes to result_length before applying every recorded difference"
         and unhex(delta["truncated_base_tail_hex"]) == initial[length:],
         "complete actual checkpoint fixed-base extent")
    state = bytearray(initial[:length])
    state.extend(b"\0" * (length - len(state)))
    end = 0
    for edit in delta["complete_byte_differences"]:
        before, after, at = unhex(edit["before_hex"]), unhex(edit["after_hex"]), edit["offset"]
        need(type(at) is int and end <= at and 0 < len(before) == len(after)
             and at + len(after) <= length and bytes(state[at:at + len(before)]) == before,
             "all complete ordered original checkpoint intervals")
        state[at:at + len(after)] = after
        end = at + len(after)
    state = bytes(state)
    need(identity(state) == row["identity"], "all699024 actual original checkpoint bytes")
    births, expected = evidence["complete_original_factory_births"], evidence["complete_original_JS_controls"]
    positives, rejected, unselected = [], [], []
    for name in ("a", "b", "c"):
        birth = births[name]
        captured = created_leaf_capture_with_address(
            state, memory_type(state).capture(int(birth["handle"]))["complete"])
        result = historical_fe13_recognize_original147_created_leaf(state, captured, birth)
        need(result is not None and identity(state) == row["identity"], "original pure selected input and no writes")
        positives.append(dict(name=name, result=result, whole_Owner_unchanged=True))
    a = births["a"]
    captured = created_leaf_capture_with_address(state, memory_type(state).capture(int(a["handle"]))["complete"])
    need(historical_fe13_recognize_original147_created_leaf(state, captured, None) is None,
         "without actual factory provenance the original path is retained")
    unselected.append(dict(name="no-actual147-creation-record", result=None))
    labels = ["wrong-whole-source", "wrong-complete-literal", "wrong-full-generation-handle",
              "altered-complete-creation-payload", "stale-Tensor-generation-in-actual-Owner",
              "nonzero-original-leaf-work-pointer", "changed-original-immutable-zero-word"]
    clone = lambda value: json.loads(json.dumps(value, ensure_ascii=True, allow_nan=False))
    for index, label in enumerate(labels):
        birth, actual, capture = clone(a), bytearray(state), clone(captured)
        if index == 0:
            birth["source"]["sha256"] = "0" * 64
        elif index == 1:
            birth["literal"]["shape"] = [3, 2]
        elif index == 2:
            birth["handle"] = str(int(birth["handle"]) + (1 << 32))
        elif index == 3:
            birth["create_history"]["request_hex"] = birth["create_history"]["request_hex"][:-2] + "ff"
        elif index == 4:
            at = 139264 + 128
            actual[at] = (actual[at] + 1) & 255
        elif index == 5:
            actual[capture["descriptor_offset"] + 160] = 1
            capture["complete_descriptor_words"][20] = "1"
        else:
            actual[capture["descriptor_offset"] + 176] = 1
            capture["complete_descriptor_words"][22] = "1"
        actual = bytes(actual)
        before, error = identity(actual), None
        try:
            historical_fe13_recognize_original147_created_leaf(actual, capture, birth)
        except AssertionError as caught:
            error = str(caught)
        need(error is not None and identity(actual) == before, "exact rejected input with no writes: " + label)
        rejected.append(dict(name=label, error=error, whole_Owner_unchanged=True))
    need(positives == expected["complete_positives"]
         and unselected == expected["complete_unselected"] and rejected == expected["complete_refusals"]
         and (len(positives), len(unselected), len(rejected)) == (3, 1, 7)
         and identity(state) == row["identity"],
         "every original complete JS reader result reproduced by the Python data decoder")
    return dict(schema="heptatorch.native22.created-leaf-python-reader-controls.v1",
                status="PASS_EXISTING_CREATED_LEAF_DATA_CONTROLS",
                declaration=declaration, historical_data_source=evidence["historical_source"],
                current_production_source=evidence["source"], current_HIA_execution_inferred=False,
                historical_fe13_reader_used=True, complete_actual_checkpoint=identity(state),
                complete_positives=positives, complete_unselected=unselected, complete_refusals=rejected,
                positives=3, unselected=1, refusals=7, actual_HIA_reexecuted=False,
                native_executed=False, Torch_executed=False, qualification="HOLD")


def validate_legacy_error_declaration(evidence):
    """Bind the prior contract and the separately named fixture; no HIA execution."""
    raw = evidence["complete_original_legacy_contract_packet_text"].encode("utf-8")
    need(identity(raw) == {"bytes": 272236, "sha256": "af6ba57ed55f53c4136b19476b57c91d0db6e5d717a1c8ebe1b7a0b16d941a3c"},
         "entire fixed original legacy contract packet")
    packet = json.loads(raw, object_pairs_hook=unique_pairs)
    need(packet["fixed_original_ref"] == "137438748dd3aef7f19f4b908606554e713de928",
         "original protocol predates this new fixture")
    expected = packet["source_review"]["original_files"]
    need(len(expected) == 4 and set(packet["complete_original_files"]) == set(expected),
         "all four complete historical sources")
    for path, pin in expected.items():
        row = packet["complete_original_files"][path]
        need(row["ref"] == packet["fixed_original_ref"] and identity(row["content"].encode("utf-8")) == pin,
             "whole original historical source: " + path)
    protocol = packet["complete_original_files"]["tools/gradient_objects/PROTOCOL.md"]["content"]
    session = packet["complete_original_files"]["tools/current_runtime/softmin_f32_qualification_exact1247_v1/native_session.py"]["content"]
    need("| 10 | Backward attempts to read released Saved data |" in protocol
         and '"freed-SavedTensor-refusal":10' in session
         and 'result=self.frame(label,(57,y,seed,int(retain)),expected)' in session,
         "independently pre-existing ordinary57 released-Saved10 specification")
    case_raw = evidence["complete_new_legacy_fixture_packet_text"].encode("ascii")
    need(identity(case_raw) == {"bytes": 20127, "sha256": "937801258d3c8eb302180c3d184ffe4c9f4e1c5ddd452b4297e5806544cfcf65"},
         "whole separately frozen legacy-contract fixture")
    fixture = json.loads(case_raw, object_pairs_hook=unique_pairs)
    old, new = fixture["complete_original_case"], fixture["complete_case"]
    changed = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
    need(changed == ["freed_backward_expected_error", "name"]
         and old["freed_backward_expected_error"] == 7 and new["freed_backward_expected_error"] == 10
         and new["name"] == LEGACY_CASE_NAME
         and fixture["complete_reference"] == fixture["complete_original_reference"],
         "only separately named legacy expectation changes; all numeric reference data remain identical")
    return dict(original_contract_packet=identity(raw), original_files=expected,
                separate_fixture_packet=identity(case_raw), old_expected=7, new_preexisting_legacy_expected=10,
                old_failure_remains_failure=True, old17_and_old22_unmodified=True,
                declaration_only=True, whole_case_execution_inferred=False)


def original3424_contract_offset_after_single_owner(at, size):
    """Map unchanged original body coordinates through the two exact source edits."""
    need(type(at) is int and type(size) is int and at >= 0 and size > 0,
         "complete original HIA body coordinate and extent")
    for start, before, after in ((11211484, 6418, 6181), (11219506, 8684, 8678)):
        if at + size <= start:
            continue
        need(at >= start + before,
             "original protocol body must not overlap either repaired worker body")
        at += after - before
    return at

def validate_legacy_protocol_source(raw, evidence):
    need(identity(raw) == dict(bytes=11231517, sha256="a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94")
         and evidence["source"] == dict(bytes=11231760, sha256="fe13b79194639806fbb6c2cb005ea4ce9ab0db8cbb1577215d4c718963f9d11e"),
         "whole repaired3424 source and separately fixed original protocol evidence")
    records = evidence["complete_original_HIA_contract_sources"]
    need(len(records) == 35, "all35 complete original inline/query/drop contract functions")
    proof = {}
    for name, record in records.items():
        body = record["body"].encode("ascii")
        at = original3424_contract_offset_after_single_owner(record["offset"], len(body))
        need(identity(body) == record["identity"] and body.startswith(("fn " + name + "(").encode("ascii"))
             and raw.count(body) == 1 and raw[at:at + len(body)] == body
             and raw.count(b"\nfn " + name.encode("ascii") + b"(")
             + int(raw.startswith(b"fn " + name.encode("ascii") + b"(")) == 1,
             "complete immutable original protocol body: " + name)
        proof[name] = dict(identity=identity(body), offset=at, original_offset=record["offset"])
    declaration = validate_legacy_error_declaration(evidence)
    original = json.loads(evidence["complete_original_legacy_contract_packet_text"],
                          object_pairs_hook=unique_pairs)
    need(len(original["complete_current_bodies"]) == 48, "all48 original ordinary57 contract bodies")
    error_proof = {}
    for row in original["complete_current_bodies"]:
        name, body, original_at = row["name"], row["body"].encode("ascii"), row["offset"]
        at = original3424_contract_offset_after_single_owner(original_at, len(body))
        need(name not in error_proof and identity(body) == row["identity"]
             and body.startswith(("fn " + name + "(").encode("ascii"))
             and raw.count(body) == 1 and raw[at:at + len(body)] == body,
             "complete unchanged original ordinary57 contract body: " + name)
        error_proof[name] = dict(identity=identity(body), offset=at, original_offset=original_at)
    return dict(source=identity(raw), original_contract_source=evidence["source"],
                historical_execution_transferred=False, complete_original_contract_functions=proof,
                complete_original_error_contract_functions=error_proof,
                complete_original_error_declaration=declaration,
                actual_protocol_execution_inferred=False)


def legacy_inline_reader_controls(evidence, memory_type):
    """The same nine original reader controls, using full actual saved Owner bytes."""
    raw_report = evidence["complete_original_failure_text"].encode("ascii")
    need(identity(raw_report) == evidence["original_failure_identity"], "entire fixed actual failure")
    failure = json.loads(raw_report, object_pairs_hook=unique_pairs)
    need(failure["source"] == evidence["source"]
         and failure["status"] == "FAIL_COMPLETE_FINITE_CURRENT3424_NONRETAINING_PUBLIC_SOURCE_MODEL"
         and failure["coverage_case_index"] == 3
         and failure["failed_stage"] == "forward-result:m:query", "original failure remains failure")

    def unhex(text):
        need(type(text) is str and len(text) % 2 == 0
             and all(c in "0123456789abcdef" for c in text), "complete canonical lower-case byte hex")
        return bytes.fromhex(text)

    initial = unhex(failure["complete_original_initial_state_hex"])
    need(identity(initial) == failure["original_initial"], "all original initial bytes")
    row = failure["complete_states"][failure["actual_committed"]["sha256"]]
    delta = row["complete_delta_from_initial"]
    length = delta["result_length"]
    need(type(length) is int and 0 <= length <= 64 << 20
         and delta["base"] == failure["original_initial"]
         and delta["result"] == row["identity"] == failure["actual_committed"]
         and delta["full_bytes_compared"] == length
         and delta["base_normalization"] ==
         "truncate or extend with zero bytes to result_length before applying every recorded difference"
         and unhex(delta["truncated_base_tail_hex"]) == initial[length:],
         "whole original fixed-base delta extent and all truncated tail bytes")
    current = bytearray(initial[:length])
    current.extend(b"\0" * (length - len(current)))
    end = 0
    for edit in delta["complete_byte_differences"]:
        before, after, at = unhex(edit["before_hex"]), unhex(edit["after_hex"]), edit["offset"]
        need(type(at) is int and end <= at and len(before) == len(after) and len(after) > 0
             and at + len(after) <= length and bytes(current[at:at + len(before)]) == before,
             "every full ordered nonoverlapping delta before and after")
        current[at:at + len(after)] = after
        end = at + len(after)
    state = bytes(current)
    need(identity(state) == row["identity"], "complete actual699024-byte committed Owner")
    controls = []
    for name, handle in [("actual-legacy-result", "4311744517")] + [
            ("original-input-or-seed:" + str(h), str(h)) for h in range(4311744513, 4311744517)]:
        value = memory_type(state).capture(int(handle))["complete"]
        result = recognize_legacy_inline_work(state, value)
        if handle == "4311744517":
            need(result == evidence["original_controls"][0]["result"], "complete actual legacy family record")
            need(value["complete_expected_public_query"] == evidence["full_147_query_words"]
                 and value["logical_hex"] == evidence["full_147_read_hex"],
                 "all independently captured query words and entire actual147 payload")
        else:
            need(result is None, "original nonlegacy input branch")
        need(identity(state) == row["identity"], "whole actual reader input unchanged")
        controls.append(dict(name=name, result=result, entire_actual_Owner_unchanged=True))
    for expected in evidence["original_controls"][5:]:
        need(expected["artificial_invalid_memory_control"] is True, "original synthetic control is labelled")
        mutation = expected["mutation"]
        mutant = bytearray(state)
        at, before, after = mutation["offset"], int(mutation["before"]), int(mutation["after"])
        need(type(at) is int and 0 <= at <= len(mutant) - 8
             and struct.unpack_from("<Q", mutant, at)[0] == before
             and 0 <= after < 1 << 64, "entire exact original mutation")
        struct.pack_into("<Q", mutant, at, after)
        mutant = bytes(mutant)
        need(identity(mutant) == expected["input"], "whole fixed original mutant identity")
        error = None
        try:
            recognize_legacy_inline_work(mutant, memory_type(mutant).capture(4311744517)["complete"])
        except AssertionError as caught:
            error = str(caught)
        need(error == expected["error"] and identity(mutant) == expected["input"],
             "exact original refusal and whole unchanged artificial input")
        controls.append(dict(name=expected["name"], artificial_invalid_memory_control=True,
                             mutation=mutation, input=identity(mutant), error=error, whole_input_unchanged=True))
    need(controls == evidence["original_controls"] and len(controls) == 9,
         "all five reader positives/fallbacks and four original refusals, no omitted control")
    return dict(schema="heptatorch.native22.original-legacy-inline-reader-controls.v1",
                status="PASS_ORIGINAL_NINE_READER_CONTROLS_ON_WHOLE_ACTUAL_SOURCE_OWNER",
                complete_original_failure=identity(raw_report), complete_actual_state=identity(state),
                controls=controls, positive_and_fallback=5, refusals=4,
                source_HIA_not_rerun=True, native_executed=False, Torch_executed=False)



def execute(run, item):
    recipe, reference = item["recipe"], item["reference"]
    prefix_policy = P.selected(item)
    saved6_events, saved6_transition = [], None
    need(recipe["initial_slots"] == 64 and recipe["initial_pool"] == 131072
         and recipe["active_nonleaf_retains_grad_without_enable_expected"] == 0
         and recipe["backward_opcode"] == 57 and recipe["dtype"] in (0, 4),
         "entire original finite no-retain profile")
    need(run.memory.SOURCE == {"bytes": 11342766, "sha256": "79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"},
         "this new application targets exact Bool+ordinary57 3435 only")
    wire = run.wire
    tokens, live, phases, observations, forward_refusals = {}, [], [], [], []
    handles_by_role = {}
    legacy_enabled = item["plan"]["index"] == 20
    need(legacy_enabled == (recipe["name"] == LEGACY_CASE_NAME),
         "only the separately declared new case20 may select legacy inline protocol")
    legacy_routes = {}
    legacy_created_births = {}
    if legacy_enabled:
        need(created_leaf_json_identity(recipe) ==
             dict(bytes=1480, sha256="f73e066304b2c0a1452cede1ad0d7efb754403ac76f3d978f3be31576a25ff2f"),
             "the complete independently frozen case20 literal, not a generic rank-based exception")
    current = run.owner("initialize:committed")
    need(set(current) == {"pointer", "length", "bytes", "live"} and current["live"] == 1
         and current["length"] == len(current["bytes"]) and current["pointer"] > 0,
         "complete initial actual Owner record")
    initial = identity(current["bytes"])
    need(initial == run.memory.INITIAL, "actual original empty public initialization whole bytes")
    initial_layout = run.memory.Memory(current["bytes"])
    need(initial_layout.slots == 64 and initial_layout.pool == 131072, "original initial native capacities")
    initial_empty = initial_layout.empty()

    def call(words, label, expected=0, readonly=False):
        nonlocal current
        need(1 <= len(words) <= 8, "complete bounded original command width")
        before = current
        request = wire.packet([tuple(words)])
        replies = run.call([tuple(words)], label, expected)
        current = run.owner(label + ":committed")
        need(set(current) == {"pointer", "length", "bytes", "live"}
             and current["live"] == 1 and current["pointer"] > 0
             and current["length"] == len(current["bytes"]),
             "whole actual committed Owner after every public frame")
        if expected:
            need(current == before and not replies, "entire native refusal preserves Owner/pointer/live")
        if readonly:
            need(current["bytes"] == before["bytes"], "all committed Owner bytes unchanged by read-only public operation")
        row = dict(label=label, opcode=int(words[0]), expected_status=expected, request=identity(request),
                   before=identity(before["bytes"]), after=identity(current["bytes"]),
                   replies=[dict(opcode=r["opcode"], value=str(r["value"]), payload_hex=r["payload"].hex())
                            for r in replies], complete_Owner_unchanged=current["bytes"] == before["bytes"])
        phases.append(row)
        return replies


    def call_saved6(words, label):
        nonlocal current, saved6_transition
        need(prefix_policy is not None and label == "backward-first-retained"
             and words == [57, tokens[recipe["operations"][-1]["name"]], tokens["seed"], 1],
             "only the exact two first-retained Saved6 requests")
        before = current
        request = wire.packet([tuple(words)])
        before_boundary = P.snapshot(before["bytes"], dict(tokens), item, run.memory.Memory)
        replies = run.call_saved6([tuple(words)], label, prefix_policy)
        current = run.owner(label + ":committed")
        need(set(current) == {"pointer", "length", "bytes", "live"}
             and current["live"] == 1 and current["pointer"] > 0
             and current["length"] == len(current["bytes"]) and replies == [],
             "complete actual error6 Owner and no partial wire result")
        after_boundary = P.snapshot(current["bytes"], dict(tokens), item, run.memory.Memory)
        saved6_transition = P.transition(before_boundary, after_boundary, prefix_policy)
        row = dict(label=label, opcode=57, expected_status=6, request=identity(request),
                   before=identity(before["bytes"]), after=identity(current["bytes"]), replies=[],
                   complete_Owner_unchanged=False, error_prefix_policy=prefix_policy["policy"])
        phases.append(row)
        return replies


    def one(replies):
        need(len(replies) == 1, "one complete original successful public response")
        return replies[0]

    def create(name, row):
        rank = len(row["shape"])
        words = [row["dtype"], rank, row["offset"], row["storage_elements"], *row["shape"], *row["strides"]]
        geometry = struct.pack("<" + "Q" * len(words), *words)
        physical = bytes.fromhex(row["physical_hex"])
        create_words = [147, 1, 1, wire.Payload(geometry), len(geometry),
                        wire.Payload(physical), len(physical), 0]
        response = one(call(create_words, "create:" + name))
        mint = legacy_enabled and name in recipe["inputs"]
        if mint:
            need(name in ("a", "b", "c") and row == recipe["inputs"][name]
                 and row["dtype"] == 0 and rank == 2 and row["requires"] == 1,
                 "only actual original147-created required inline input literals")
            create_history = created_leaf_native_history(
                phases[-1], wire.packet([tuple(create_words)]), response, wire)
        token = response["value"]
        need(type(token) is int and 0 < token < 1 << 64, "actual created public token")
        tokens[name] = token
        handles_by_role[name] = token
        live.append(token)
        if row["requires"]:
            enable_words = [202, 1, 1, token]
            enabled = one(call(enable_words, "enable-required:" + name))
            need(enabled["value"] == token, "actual requires-grad enabling preserves public token")
        if mint:
            enable_history = created_leaf_native_history(
                phases[-1], wire.packet([tuple(enable_words)]), enabled, wire)
            captured = created_leaf_capture_with_address(
                current["bytes"], run.memory.Memory(current["bytes"]).capture(token)["complete"])
            birth = dict(schema="heptatorch.current3424.original147-created-inline-leaf.v1",
                         source=run.memory.SOURCE, case_identity=created_leaf_json_identity(recipe),
                         name=name, handle=str(token), node=captured["node"], literal=row,
                         create_history=create_history, enable_history=enable_history,
                         complete_creation_capture=captured,
                         creation_capture_identity=created_leaf_json_identity(captured),
                         evidence_kind="actual-native-original-public-factory-and-complete-Owner")
            need(str(token) not in legacy_created_births
                 and recognize_original147_created_leaf(current["bytes"], captured, birth) is not None,
                 "one strictly validated full-generation input birth before any graph action")
            legacy_created_births[str(token)] = birth
        return token

    def audit(label):
        need(one(call([53], label))["value"] == 1, "complete original public53 Owner audit")

    def tensor(token, label, expected=None):
        memory = run.memory.Memory(current["bytes"])
        captured = memory.capture(token)
        value = captured["complete"]
        private = int(value["complete_descriptor_words"][50])
        legacy = None
        created_birth = legacy_created_births.get(str(token)) if legacy_enabled else None
        if legacy_enabled:
            if created_birth is not None:
                legacy = recognize_original147_created_leaf(current["bytes"], value, created_birth)
            else:
                legacy = legacy_routes.get(str(token))
                if legacy is not None:
                    need(legacy["handle"] == str(token) == value["handle"] and legacy["node"] == value["node"],
                         "previously fully observed complete-generation public handle remains identical")
                else:
                    legacy = recognize_legacy_inline_work(current["bytes"], value)
        opcode = 147 if legacy else (202 if value["requires_grad"] == "1" or private > 1 or (value["dtype"] == 4 and private != 0) else 147)
        query = one(call([opcode, 1, 2, token], label + ":query", readonly=True))
        reading = one(call([opcode, 1, 3, token], label + ":read", readonly=True))
        expected_query = struct.pack("<" + "Q" * len(value["complete_expected_public_query"]),
                                     *map(int, value["complete_expected_public_query"]))
        need(query["payload"] == expected_query, "all public query words equal entire independent metadata decode")
        need(reading["payload"].hex() == value["logical_hex"], "entire public logical payload equals independent full gather")
        if expected is not None:
            need(value["dtype"] == recipe["dtype"] and value["shape"] == expected["shape"]
                 and value["logical_hex"] == expected["logical_hex"],
                 "all literal independent finite dtype/shape/value bits: " + label)
        if legacy is not None:
            legacy_routes[str(token)] = legacy
        observation = dict(label=label, state=identity(current["bytes"]),
                           tensor=value, comparison=captured["comparison"])
        if legacy_enabled:
            observation.update(public_protocol_opcode=opcode,
                               legacy_inline_work=legacy if created_birth is None else None,
                               original147_created_leaf=legacy if created_birth is not None else None)
        observations.append(observation)
        return value

    audit("initial-complete-Owner-audit")
    inputs = {}
    for name, row in recipe["inputs"].items():
        token = create(name, row)
        got = tensor(token, "input:" + name)
        need(got["requires_grad"] == str(row["requires"]) and got["shape"] == row["shape"]
             and got["strides"] == row["strides"] and got["offset_bytes"] == str(row["offset"] * got["width"])
             and got["physical_hex"] == row["physical_hex"], "all original literal input storage and geometry")
        inputs[name] = got
    seed = create("seed", recipe["seed"])
    seed_before = tensor(seed, "seed-before", reference["seed"])
    completed = True
    root = None
    for operation in recipe["operations"]:
        expected = recipe.get("forward_refusal", {}).get("error", 0) if recipe.get("forward_refusal", {}).get("name") == operation["name"] else 0
        answer = call([32, tokens[operation["a"]], tokens[operation["b"]]], "forward:" + operation["name"], expected)
        if expected:
            completed = False
            forward_refusals.append(dict(operation=operation["name"], status=str(expected),
                                         whole_committed_state_unchanged=phases[-1]["complete_Owner_unchanged"]))
            break
        root = one(answer)["value"]
        need(root != 0, "actual complete public matmul result")
        tokens[operation["name"]] = root
        handles_by_role[operation["name"]] = root
        live.append(root)
        got = tensor(root, "forward-result:" + operation["name"], reference["forward"][operation["name"]])
        need(got["requires_grad"] == "1", "all admitted original graph results require grad")
        audit("Owner-after-forward:" + operation["name"])

    cycles, mutated, wrong_seed, retention_default = [], None, None, None
    if completed:
        root = tokens[recipe["operations"][-1]["name"]]
        result = one(call([94, root], "current-nonleaf-retention-remains-disabled", readonly=True))
        need(result["value"] == 0, "original public94 no-retain result; no setter93")
        retention_default = dict(status="0", value="0", whole_Owner_unchanged=True, enabled=False, setter93_called=False)
        if "wrong_seed" in recipe:
            wrong = create("wrong-seed", recipe["wrong_seed"])
            call([57, root, wrong, 1], "wrong-seed-atomic-refusal", recipe["wrong_seed_expected_error"])
            wrong_seed = dict(status=str(recipe["wrong_seed_expected_error"]), whole_rollback=phases[-1]["complete_Owner_unchanged"])
        if "pre_backward_mutation" in recipe:
            mutation = recipe["pre_backward_mutation"]
            token = tokens[mutation["input"]]
            before = tensor(token, "before-Saved-Version-mutation")
            packed = struct.pack("<f" if recipe["dtype"] == 0 else "<d", mutation["value"])
            word = int.from_bytes(packed, "little")
            call([201, 1, 1, token, word, mutation["no_grad"], 0, 0], "public-inplace-no-grad-fill")
            after = tensor(token, "after-Saved-Version-mutation")
            need(int(after["complete_Version_row"][2]) == int(before["complete_Version_row"][2]) + 1,
                 "actual public in-place Version increment exactly once")
            need(after["complete_descriptor_words"][27:29] == before["complete_descriptor_words"][27:29],
                 "actual in-place Storage and Version object identities preserved")
            mutated = dict(input=mutation["input"], before=before, after=after, fill_status="0")

        expected = recipe.get("backward_expected_error", 0)
        first = (call_saved6([57, root, seed, 1], "backward-first-retained") if prefix_policy is not None
                 else call([57, root, seed, 1], "backward-first-retained", expected))
        if expected == 0:
            need(one(first)["value"] == 1, "original ordinary57 first success")
            held, first_grads = {}, {}
            for name, row in recipe["inputs"].items():
                if not row["requires"]:
                    continue
                token = one(call([91, tokens[name]], "first-get-gradient:" + name))["value"]
                need(token != 0, "actual required leaf gradient published")
                live.append(token)
                held[name] = token
                handles_by_role["first-gradient:" + name] = token
                first_grads[name] = tensor(token, "first-gradient:" + name, reference["leaf_gradients"][name])
                need(first_grads[name]["requires_grad"] == "0", "gradient has no autograd history")
            audit("Owner-first-backward-all-gradients")
            for name, row in recipe["inputs"].items():
                if row["requires"]:
                    need(one(call([92, tokens[name], 0], "clear-first-binding:" + name))["value"] == 1,
                         "original first binding cleared")
            audit("Owner-first-clear-with-held-public-gradients")
            held_after_clear = {}
            for name, token in held.items():
                got = tensor(token, "held-first-after-clear:" + name, reference["leaf_gradients"][name])
                need(projection(got) == projection(first_grads[name]), "every held first-gradient value/geometry/Version preserved")
                held_after_clear[name] = got
            cycles.append(dict(retain_graph=1, backward_status="0", leaf_gradients=first_grads,
                               held_after_clear=held_after_clear))

            need(one(call([57, root, seed, 0], "backward-second-freeing"))["value"] == 1,
                 "original second freeing backward succeeds")
            second_grads = {}
            for name, row in recipe["inputs"].items():
                if not row["requires"]:
                    continue
                token = one(call([91, tokens[name]], "second-get-gradient:" + name))["value"]
                need(token != 0 and token != held[name], "held first gradient object never recycled")
                live.append(token)
                handles_by_role["second-gradient:" + name] = token
                second_grads[name] = tensor(token, "second-gradient:" + name, reference["leaf_gradients"][name])
            held_after_second = {}
            for name, token in held.items():
                got = tensor(token, "held-first-after-second:" + name, reference["leaf_gradients"][name])
                need(projection(got) == projection(first_grads[name]), "second cycle preserves whole held first gradient")
                held_after_second[name] = got
            for name, row in recipe["inputs"].items():
                if row["requires"]:
                    need(one(call([92, tokens[name], 0], "clear-second-binding:" + name))["value"] == 1,
                         "original second binding cleared")
            audit("Owner-second-clear")
            call([57, root, seed, 0], "after-freed-ordinary57", recipe["freed_backward_expected_error"])
            cycles.append(dict(retain_graph=0, backward_status="0", leaf_gradients=second_grads,
                               first_held_after_second=held_after_second,
                               freed_graph_status=str(recipe["freed_backward_expected_error"]),
                               freed_graph_complete_Owner_unchanged=phases[-1]["complete_Owner_unchanged"]))
        elif prefix_policy is not None:
            need(expected == 6 and saved6_transition is not None,
                 "selected actual Version6 prefix transition exists")
            after_bindings = {}
            gradient_token = None
            gradient_capture = None
            for name, row in recipe["inputs"].items():
                if not row["requires"]:
                    continue
                token = one(call([91, tokens[name]], "saved6-get-gradient:" + name))["value"]
                if name != "c":
                    need(token == 0, "both original Saved ancestors remain without gradients")
                    after_bindings[name] = None
                    continue
                need(token != 0, "actual committed c gradient publicly acquired once")
                gradient_token = token
                live.append(token)
                handles_by_role["saved6-gradient:c"] = token
                expected_c = dict(shape=prefix_policy["expected_tensor"]["shape"],
                                  logical_hex=prefix_policy["independent_math"]["logical_hex"])
                gradient_capture = tensor(token, "saved6-prefix-gradient:c", expected_c)
                need(gradient_capture["node"] == saved6_transition["actual_partial_gradient_node"]
                     and gradient_capture["complete_descriptor_words"][25] == "1"
                     and gradient_capture["complete_descriptor_words"][26] ==
                     gradient_capture["complete_descriptor_words"][50] == "1",
                     "original91 publishes exactly the already committed private binding")
                P.gradient(observations[-1]["comparison"], prefix_policy)
                after_bindings[name] = observations[-1]["comparison"]
            need(list(after_bindings) == ["a", "b", "c"] and gradient_token is not None,
                 "all actual per-leaf after bindings captured")
            audit("Owner-after-Saved6-prefix-commit")
            need(one(call([92, tokens["c"], 0], "clear-Saved6-prefix-binding:c"))["value"] == 1,
                 "normal public92 clears the actual committed c binding")
            need(one(call([91, tokens["c"]], "get-cleared-Saved6-binding:c"))["value"] == 0,
                 "normal public91 reports the cleared binding")
            held = tensor(gradient_token, "saved6-held-after-clear:c", expected_c)
            P.gradient(observations[-1]["comparison"], prefix_policy)
            need(projection(held) == projection(gradient_capture)
                 and all(held[field] == gradient_capture[field] for field in
                         ("complete_tensor_row", "complete_storage_row", "complete_Version_row", "geometry")),
                 "held actual Tensor/Storage/Version and all bytes survive public clear")
            cleared = P.snapshot(current["bytes"], dict(tokens), item, run.memory.Memory)
            clear_proof = P.cleared(saved6_transition["before"], cleared, held, prefix_policy)
            audit("Owner-after-Saved6-prefix-clear")
            saved6_events.append(dict(label="backward-first-retained", expected_native_status=6,
                                      actual_leaf_gradients_before={"a": None, "b": None, "c": None},
                                      actual_leaf_gradients_after=after_bindings,
                                      actual_all_leaf_gradients_none=all(value is None for value in after_bindings.values()),
                                      transition=saved6_transition, after_public_clear=cleared,
                                      held_gradient_after_clear=held, complete_clear_proof=clear_proof))
            cycles.append(dict(expected_error=6, observed_status="6", whole_Owner_atomic_refusal=False,
                               audited_error_prefix_committed=True,
                               complete_per_leaf_before={"a": None, "b": None, "c": None},
                               complete_per_leaf_after=after_bindings))

        else:
            for name, row in recipe["inputs"].items():
                if row["requires"]:
                    need(one(call([91, tokens[name]], "refused-backward-zero-gradient:" + name))["value"] == 0,
                         "failed backward commits no leaf gradient")
            cycles.append(dict(expected_error=expected, observed_status=str(expected), whole_Owner_atomic_refusal=True))
    else:
        for name, row in recipe["inputs"].items():
            if row["requires"]:
                need(one(call([91, tokens[name]], "refused-forward-zero-gradient:" + name))["value"] == 0,
                     "refused forward commits no gradient")

    seed_after = tensor(seed, "seed-after-all-graph-actions", reference["seed"])
    need(projection(seed_before) == projection(seed_after), "entire seed values, geometry and Version unchanged")
    for name, before in inputs.items():
        after = tensor(tokens[name], "input-final-before-release:" + name)
        if recipe.get("pre_backward_mutation", {}).get("input") != name:
            need(projection(before) == projection(after), "every original input value/geometry/Version preserved")

    if legacy_enabled:
        operation_tokens = {str(tokens[row["name"]]) for row in recipe["operations"] if row["name"] in tokens}
        created_tokens = {str(tokens[name]) for name in recipe["inputs"]}
        need(set(legacy_created_births) == created_tokens and created_tokens <= set(legacy_routes)
             and set(legacy_routes) <= operation_tokens | created_tokens,
             "only fully observed original operation or actual-created input handles use original147 release")
    for token in list(reversed(live)):
        legacy = legacy_routes.get(str(token)) if legacy_enabled else None
        fresh_created = None
        if legacy_enabled and str(token) in legacy_created_births:
            need(legacy is not None and legacy["family"] == "original147-created-F32-inline-required-leaf",
                 "actual-created input was fully observed before selecting its release")
            fresh_created = recognize_original147_created_leaf(
                current["bytes"], run.memory.Memory(current["bytes"]).capture(token)["complete"],
                legacy_created_births[str(token)])
            need(fresh_created["handle"] == legacy["handle"] and fresh_created["node"] == legacy["node"],
                 "whole live original generation is revalidated immediately before original147/5")
        words = [147, 1, 5, token] if legacy is not None else [202, 1, 4, token]
        call(words, "release-public:" + str(token))
        if legacy_enabled:
            phases[-1]["legacy_inline_release"] = dict(
                complete_request_words=list(map(str, words)), recognized_work=legacy,
                original_created_leaf_at_release=fresh_created)
        live.pop(len(live) - 1 - live[::-1].index(token))
        call([147, 1, 2, token], "released-public-handle-refusal:" + str(token), 1)
    need(not live, "all actual public references released exactly")
    audit("final-complete-Owner-audit")
    final_empty = run.memory.Memory(current["bytes"]).empty()
    refusals = sum(row["expected_status"] != 0 for row in phases)
    plan = item["plan"]
    need(plan["name"] == recipe["name"] and len(phases) == plan["public_commands"]
         and 1 + len(phases) == plan["public_frames"] and refusals == plan["refusals"]
         and 1 + len(phases) + 2 * refusals == plan["owner_observations"],
         "complete frozen declared22 path census, including initializer and every refusal")
    need([row["label"] for row in observations] == plan["complete_tensor_observation_labels"],
         "all original tensor observations, with no omitted read or derivative")
    expected_events = plan["complete_noninitial_event_templates"]
    need(len(expected_events) == len(phases), "all exact planned public events")
    for expected_event, actual in zip(expected_events, phases):
        label = expected_event["label"]
        for role, token in handles_by_role.items():
            label = label.replace("${" + role + "}", str(token))
        need("${" not in label and actual["label"] == label
             and actual["expected_status"] == expected_event["expected_status"],
             "every full ordered original event and native error status")
        opcode = expected_event["opcode"]
        if opcode == "recognized-legacy-inline-op25-release147/5-or-original202/4":
            need(legacy_enabled and label.startswith("release-public:"), "exact declared legacy release event")
            token = int(label.split(":")[-1])
            route = legacy_routes.get(str(token))
            words = [147, 1, 5, token] if route is not None else [202, 1, 4, token]
            proof = actual["legacy_inline_release"]
            need(actual["opcode"] == words[0] and proof["recognized_work"] == route
                 and proof["complete_request_words"] == list(map(str, words))
                 and actual["request"] == identity(wire.packet([tuple(words)])),
                 "whole exact147/5 or202/4 release request, from already observed complete-generation route")
        elif opcode == "observed-original147-created-inline-leaf-release147/5":
            need(legacy_enabled and label.startswith("release-public:"), "exact original-created input release event")
            token = int(label.split(":")[-1])
            route = legacy_routes.get(str(token))
            proof = actual["legacy_inline_release"]
            words = [147, 1, 5, token]
            need(str(token) in legacy_created_births and route is not None
                 and route["family"] == "original147-created-F32-inline-required-leaf"
                 and proof["recognized_work"] == route
                 and proof["original_created_leaf_at_release"]["handle"] == str(token)
                 and proof["original_created_leaf_at_release"]["family"] == route["family"]
                 and proof["complete_request_words"] == list(map(str, words))
                 and actual["opcode"] == 147 and actual["request"] == identity(wire.packet([tuple(words)])),
                 "every original147/5 release is bound to its actual full-generation minted input")
        else:
            need(actual["opcode"] in (147, 202) if type(opcode) is str else actual["opcode"] == opcode,
                 "every exact public opcode or original fully checked query selector")
    need(len(saved6_events) == (1 if prefix_policy is not None else 0)
         and (plan.get("prefix_commits", 0) == len(saved6_events))
         and plan.get("atomic_refusals", refusals) == refusals - len(saved6_events),
         "complete planned atomic versus selected error-prefix census")
    result = dict(schema="heptatorch.rankn-f32-dag22-saved6.native-trajectory.v1",
                name=recipe["name"], recipe=recipe, reference=reference, source=run.memory.SOURCE,
                original_initial=initial, complete_initial_empty_Owner=initial_empty,
                complete_frames=phases, observations=observations,
                public_frames=1 + len(phases), nonempty_public_frames=len(phases),
                owner_observations=1 + len(phases) + 2 * refusals,
                rollback_frames=refusals - len(saved6_events), status_error_frames=refusals,
                saved6_prefix_commits=len(saved6_events), complete_saved6_negative_events=saved6_events,
                forward_completed=completed, actual_forward_refusals=forward_refusals,
                nonleaf_retention_default_query=retention_default, wrong_seed_refusal=wrong_seed,
                actual_Version_mutation=mutated, cycles=cycles,
                complete_final_empty_Owner=final_empty, final=identity(current["bytes"]),
                whole_actual_Owner_bytes_retained_by_original_CAS=True,
                expected_Owner_bytes_injected=False, source_growth_trials_sent_as_native_requests=False,
                numerical_target="all original finite independent logical bytes plus original14 actual Torch fields",
                actual_Torch_executed=False, runtime_qualified=False, qualification="HOLD")
    if legacy_enabled:
        result["complete_actual_original147_created_inputs"] = legacy_created_births
        result["created_input_protocol_only_case20"] = True
        result["original202_post_backward_interoperability"] = "OPEN_SEPARATE_PRESERVED_ACTUAL_FAILURE"
    return result
