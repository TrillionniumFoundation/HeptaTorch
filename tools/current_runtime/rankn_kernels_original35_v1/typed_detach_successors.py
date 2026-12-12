"""Three exact old opcode19 requests with observed Torch and full Owner proofs.

The old refusal recipes and all old snapshot/frame validators remain intact.
Only the three named original requests receive an additional success contract.
"""
import ast
from contextlib import contextmanager
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import types

BASE, TAG, MASK = 139264, 1 << 63, (1 << 64) - 1
SOURCE = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
IMAGE = "aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0"
BODY_PINS = {
    "detach": "2eb1066aeb5d80662528c227afabb51e0de14ec65a65d27b44905bd128a58406",
    "bind_alias": "62394d53ec998d34e4241bea1ec282b1cb090c8c6ad1a8ea9d4d9616e89283e5",
    "data_alias": "e5df04cee4583a2d9d5344a83e472123efabfffd9c4d201351da22e26683bd0a",
}
LABELS = {"unsupported-F64-detach": (4, "f64"),
          "unsupported-half5-detach": (5, "F16"),
          "unsupported-half6-detach": (6, "BF16")}
CONTROLS = {"f64": "16daead20d5bf9934371a8283b18a94dc03a45d3390b346d7ef5d7019d8820d8",
            "half": "5ea842f9ffcde2bab021773d61e78ea33023b64ad37bbcd7a7a52b6f112bb25b"}
ENTRY = {"f64": "ba632c235c28f95fa7464673d4ca5b4f556d727712154f5d8a349e4cf7c7078b",
         "half": "7b1db2c47be5e94c23455ea49fd4a74fde9184516f1e4c400a9d46538222fc0a"}
# These pins are filled only after the pending actual collector and full reader.
REFERENCE_READER_SHA = "f527bf6df69a3be7d11cef4149555d046b608b0dbfd7c1d0c5d80402bd9ec2b1"
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


class Memory:
    """Small physical decoder; no native functions or numerical model."""
    def __init__(self, raw):
        self.raw = raw
        need(type(raw) is bytes and len(raw) >= BASE + 128, "complete physical Owner")
        self.slots = self.q(BASE + 16)
        self.pool = self.q(BASE + 24)
        self.start = BASE + 144 + 552 * self.slots
        need(0 < self.slots <= 4096 and self.start + self.pool == len(raw), "exact physical Owner extent")

    def q(self, offset):
        need(0 <= offset <= len(self.raw) - 8, "bounded physical word")
        return struct.unpack_from("<Q", self.raw, offset)[0]

    def row_at(self, kind, slot):
        need(1 <= kind <= 8 and 1 <= slot <= self.slots, "Owner table coordinates")
        return BASE + 128 + ((kind - 1) * self.slots + slot - 1) * 64

    def row(self, kind, token):
        need((token >> 24 & 255) == kind, "typed public Owner handle")
        at = self.row_at(kind, token & 0xffffff)
        row = struct.unpack_from("<8Q", self.raw, at)
        need(row[0] == token >> 32 and row[1] == 1, "exact live Owner generation")
        return row

    def node_at(self, index, *, allow_next=False):
        need(0 < index < self.q(8) + int(allow_next), "allocated or next descriptor")
        page = self.q(4096 + (index >> 8) * 8)
        need(page & TAG, "original recipe uses an already allocated descriptor page")
        at = self.start + (page & (TAG - 1)) + (index & 255) * 672
        need(at <= len(self.raw) - 672, "complete descriptor extent")
        return at

    def node(self, token):
        index = self.row(1, token)[6]
        return index, struct.unpack_from("<84Q", self.raw, self.node_at(index))

    def physical(self, storage):
        row = self.row(2, storage)
        at = self.start + row[2]
        need(at + row[3] <= len(self.raw), "full Storage extent")
        return self.raw[at:at + row[3]]


def verify_creation(before_raw, after_raw, source, alias, case):
    """Derive every changed byte from the unchanged native constructor bodies."""
    before, after = Memory(before_raw), Memory(after_raw)
    need(before.slots == after.slots and before.pool == after.pool, "original finite scope has no Owner growth")
    index, original = before.node(source)
    storage, version = original[27:29]
    width, dtype = case["width"], case["dtype"]
    need(original[0:2] == (1, 2) and original[12:16] == (2, 0, 0, 0)
         and original[16:20] == (1, 0, 0, 0) and original[29] == 0 and original[72] == dtype
         and original[25] == original[30] == original[38] == 1
         and original[3] == original[4] == original[5] == original[26] == original[51] == original[75] == 0
         and original[80:84] == (0, 0, 0, 0), "exact original dense-two noAD root")
    need(before.physical(storage).hex() == case["physical_hex"], "original raw input bytes")
    srow, vrow = before.row(2, storage), before.row(3, version)
    need(srow[3] == 2 * width and srow[5:] == (1, 1, 0)
         and vrow[2:] == (0, 1, 0, 0, 0, 0), "single original Storage/Version ownership")
    free = [slot for slot in range(1, before.slots + 1)
            if before.q(before.row_at(1, slot) + 8) == 0 and before.q(before.row_at(1, slot)) < 0xffffffff]
    need(free, "actual available Tensor slot")
    slot = free[0]
    generation = before.q(before.row_at(1, slot)) + 1
    token = generation << 32 | 1 << 24 | slot
    need(alias == token, "actual fresh Tensor follows first-free slot and exact generation")
    new_index, incarnation = before.q(8), before.q(120) + 1
    need(incarnation <= MASK and new_index < 65536, "constructor counters stay in domain")
    expected = bytearray(before_raw)
    struct.pack_into("<Q", expected, 8, new_index + 1)
    struct.pack_into("<Q", expected, 120, incarnation)
    struct.pack_into("<8Q", expected, before.row_at(1, slot), generation, 1, storage, version, 0, 2 * width, new_index, 0)
    struct.pack_into("<Q", expected, before.row_at(2, storage & 0xffffff) + 40, srow[5] + 1)
    struct.pack_into("<Q", expected, before.row_at(3, version & 0xffffff) + 24, vrow[3] + 1)
    node = [0] * 84
    node[0:3], node[8], node[12], node[16] = [1, 2, original[2]], original[8], 2, 1
    node[24:31] = [token, 1, 0, storage, version, 0, 1]
    node[38], node[40], node[72] = 1, incarnation, dtype
    struct.pack_into("<84Q", expected, before.node_at(new_index, allow_next=True), *node)
    need(bytes(expected) == after_raw, "every actual committed Owner byte equals complete constructor derivation")
    need(after.node(source) == (index, original), "all84 original source descriptor words unchanged")
    return dict(new_tensor=token, source_node=index, alias_node=new_index, storage=storage, version=version,
                before_sha256=sha(before_raw), after_sha256=sha(after_raw), whole_owner_bytes=len(after_raw),
                exact_all84_alias_words=True, all8_tables_and_all_pool_bytes_checked=True,
                source_input_unchanged=True, root_reference_retained=False, fresh_Storage_allocated=False,
                fresh_Version_allocated=False, expected_numerical_values_computed=False)


def verify_fill(before_raw, after_raw, token, literal_hex):
    before = Memory(before_raw)
    index, node = before.node(token)
    storage, version = node[27:29]
    srow, vrow = before.row(2, storage), before.row(3, version)
    raw = bytes.fromhex(literal_hex)
    need(node[0:2] == (1, 2) and node[12:20] == (2, 0, 0, 0, 1, 0, 0, 0)
         and node[29] == 0 and len(raw) == srow[3], "exact dense-two fill domain")
    expected = bytearray(before_raw)
    start = before.start + srow[2]
    expected[start:start + len(raw)] = raw
    need(vrow[2] < MASK, "shared Version can advance once")
    struct.pack_into("<Q", expected, before.row_at(3, version & 0xffffff) + 16, vrow[2] + 1)
    need(bytes(expected) == after_raw, "fill changes only actual reference bytes and one shared Version word")
    return dict(whole_owner_bytes=len(after_raw), shared_version_increment=1,
                before_sha256=sha(before_raw), after_sha256=sha(after_raw))


def verify_shared_release(before_raw, after_raw, token):
    before = Memory(before_raw)
    index, node = before.node(token)
    storage, version = node[27:29]
    srow, vrow = before.row(2, storage), before.row(3, version)
    need(node[25] == node[30] == node[38] == 1 and node[26] == node[51] == node[75] == 0
         and node[80:84] == (0, 0, 0, 0) and srow[5] == vrow[3] == 2,
         "released detached Tensor has no retained roots and exactly one surviving Storage/Version owner")
    expected = bytearray(before_raw)
    struct.pack_into("<8Q", expected, before.row_at(1, token & 0xffffff), token >> 32, *([0] * 7))
    struct.pack_into("<Q", expected, before.row_at(2, storage & 0xffffff) + 40, 1)
    struct.pack_into("<Q", expected, before.row_at(3, version & 0xffffff) + 24, 1)
    dead = list(node)
    for field in (25, 30, 38):
        dead[field] = 0
    struct.pack_into("<84Q", expected, before.node_at(index), *dead)
    need(bytes(expected) == after_raw, "complete public release derives every dead-row/descriptor byte and shared decrement")
    return dict(released_tensor=token, source_node_retained=False, shared_Storage_Version_owners=1,
                whole_owner_bytes=len(after_raw), before_sha256=sha(before_raw), after_sha256=sha(after_raw))


def first_free(memory, kind):
    slots = [slot for slot in range(1, memory.slots + 1)
             if memory.q(memory.row_at(kind, slot) + 8) == 0 and memory.q(memory.row_at(kind, slot)) < 0xffffffff]
    need(slots, "original companion has an available Owner slot")
    slot = slots[0]
    generation = memory.q(memory.row_at(kind, slot)) + 1
    return generation << 32 | kind << 24 | slot


def verify_companion_final(before_raw, final_raw, root_live_raw, alias_live_raw, root, alias, final_hex):
    """The temporary dense-two family leaves only exact dead descriptors/generations."""
    before, root_memory, alias_memory = Memory(before_raw), Memory(root_live_raw), Memory(alias_live_raw)
    root_index, root_node = root_memory.node(root)
    alias_index, alias_node = alias_memory.node(alias)
    storage, version = root_node[27:29]
    need(root_index == before.q(8) and alias_index == root_index + 1
         and root_node[40] == before.q(120) + 1 and alias_node[40] == before.q(120) + 2,
         "exact two companion descriptor allocations")
    need(root == first_free(before, 1) and storage == first_free(before, 2) and version == first_free(before, 3),
         "factory uses exact original first-free Tensor/Storage/Version slots")
    need(root_memory.slots == alias_memory.slots == before.slots
         and root_memory.pool == alias_memory.pool == before.pool, "companion has no unproved Owner growth")
    before.node_at(root_index, allow_next=True)
    need(alias_index >> 8 == root_index >> 8, "both companion descriptors use one existing page")
    expected = bytearray(before_raw)
    struct.pack_into("<Q", expected, 8, root_index + 2)
    struct.pack_into("<Q", expected, 120, before.q(120) + 2)
    for kind, token in ((1, root), (1, alias), (2, storage), (3, version), (6, first_free(before, 6))):
        slot = token & 0xffffff
        need(token >> 32 == before.q(before.row_at(kind, slot)) + 1, "one exact generation advance per companion object")
        struct.pack_into("<8Q", expected, before.row_at(kind, slot), token >> 32, *([0] * 7))
    for index, node in ((root_index, root_node), (alias_index, alias_node)):
        dead = list(node)
        for field in (25, 30, 38):
            dead[field] = 0
        page = before.q(4096 + (index >> 8) * 8)
        at = before.start + (page & (TAG - 1)) + (index & 255) * 672
        struct.pack_into("<84Q", expected, at, *dead)
    physical = bytes.fromhex(final_hex)
    srow = root_memory.row(2, storage)
    need(len(physical) == srow[3], "literal final Torch Storage extent")
    at = before.start + srow[2]
    expected[at:at + len(physical)] = physical
    need(bytes(expected) == final_raw,
         "all eight complete Owner tables, free arena, unrelated bytes and exact companion tombstones")
    return dict(complete_Storage_Version_Tensor_Hold_reclamation=True, whole_owner_bytes=len(final_raw),
                root_released_before_alias=True, after_sha256=sha(final_raw), before_sha256=sha(before_raw))


def definitions(raw):
    lines = raw.splitlines(keepends=True)
    return {node.name: b"".join(lines[node.lineno - 1:node.end_lineno]) for node in ast.parse(raw).body
            if isinstance(node, (ast.FunctionDef, ast.ClassDef))}


class Successor:
    """Explicit extension of three exact old requests, with no old predicate replaced."""
    def __init__(self, reference_directory, actual_build, inputs, source_path, binary_path, test_root=None):
        self.inputs = inputs
        inputs.bind(Path(__file__))
        source = inputs.bind(Path(source_path), SOURCE)
        inputs.bind(Path(binary_path), IMAGE)
        need(actual_build["source_sha256"] == SOURCE and actual_build["native_sha256"] == IMAGE
             and actual_build["all_inputs_unchanged"] is True and actual_build["objects_reused"] is False,
             "exact separately admitted actual1466 cold build")
        need(len(actual_build["manifest_sha256"]) == 64, "complete actual source-chain identity")
        for name, expected in BODY_PINS.items():
            start = source.index(("fn " + name + "(").encode())
            need(source.count(("fn " + name + "(").encode()) == 1, "unique native constructor")
            end = source.index(b"\nend\n", start) + 5
            need(sha(source[start:end]) == expected, "complete unchanged native constructor: " + name)
        tests = Path(test_root) if test_root else Path(__file__).resolve().parents[3] / "tests"
        reader_path = tests / "rankn_kernels_original35/typed_detach_readback.py"
        need(type(REFERENCE_READER_SHA) is str and len(REFERENCE_READER_SHA) == 64,
             "actual reference reader not yet frozen")
        inputs.bind(reader_path, REFERENCE_READER_SHA)
        spec = importlib.util.spec_from_file_location("actual_typed_detach_reference_reader", reader_path)
        reader = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(reader)
        self.rows, self.audit = reader.load_reference(reference_directory, tests)
        need(set(self.rows) == set(LABELS), "only the three exact old request labels")
        for path in sorted(Path(reference_directory).iterdir()):
            need(path.is_file() and not path.is_symlink(), "ordinary complete reference files")
            inputs.bind(path)
        for name, expected in reader.PRODUCERS.items():
            inputs.bind(tests / name, expected)
        self.proof = dict(schema="heptatorch.typed-detach.original3-successors.v1",
                          source_sha256=SOURCE, native_sha256=IMAGE, body_sha256=BODY_PINS,
                          manifest_sha256=actual_build["manifest_sha256"], reference=self.audit,
                          exact_labels=list(LABELS), old_opcodes=[19], data_alias55_retains_old_refusal=True,
                          old_recipe_code_modified=False, old_snapshot_frame_predicates_replaced=False,
                          full_pytorch_rewrite_complete=False, completed=[])

    def observe(self, driver, token, expected, label):
        _, before, before_raw = driver.n.capture(label + "/read-before")
        got = driver.n.tensor(token)
        _, after, after_raw = driver.n.capture(label + "/read-after")
        need(before_raw == after_raw and before["pointer"] == after["pointer"],
             "actual public metadata/raw reads leave every Owner byte unchanged")
        mapping = {"dtype": "dtype", "shape": "shape", "strides": "strides", "numel": "numel",
                   "element_size": "width", "storage_bytes": "storage_bytes", "version": "version",
                   "requires_grad": "requires_grad", "is_leaf": "is_leaf", "is_view": "is_view",
                   "device": "device", "storage_offset_elements": "offset", "grad_fn": "grad_fn"}
        for key, reference_key in mapping.items():
            driver.check(label + "/" + key, got[key], expected[reference_key])
        for key, value in (("storage_offset_bytes", expected["offset"] * expected["width"]),
                           ("base_tensor_identity", None), ("grad_is_none", True), ("retains_grad", False)):
            driver.check(label + "/" + key, got[key], value)
        driver.check(label + "/all-logical-bits", got["logical"], bytes.fromhex(expected["logical_hex"]))
        driver.check(label + "/all-storage-bits", got["storage"], bytes.fromhex(expected["physical_hex"]))
        return got

    def frame(self, driver, wire, command, label, expected=0):
        _, before, before_raw = driver.n.capture(label + "/proof-before")
        body = wire.packet([command])
        status, records = driver.n.exchange(body, label)
        _, after, after_raw = driver.n.capture(label + "/proof-after")
        driver.check(label + "/status", status, expected)
        if expected:
            driver.check(label + "/no-result", records, [])
            need(before_raw == after_raw and before["pointer"] == after["pointer"],
                 "stale Tensor refusal preserves the complete actual Owner")
        else:
            need(len(records) == 1 and records[0]["opcode"] == command[0]
                 and records[0]["payload"] == b"", "one exact result with no invented payload")
        return records, before_raw, after_raw

    def companion(self, driver, wire, row, label):
        case, stages = row["case"], row["stages"]
        _, _, before_raw = driver.n.capture(label + "/companion-initial")
        root = driver.n.create(case["dtype"], [2], bytes.fromhex(case["physical_hex"]))
        _, _, root_live_raw = driver.n.capture(label + "/companion-root")
        root_got = self.observe(driver, root, stages[0]["tensors"]["root"], label + "/companion-root-read")
        records, detach_before, alias_live_raw = self.frame(driver, wire, (19, root), label + "/companion-detach")
        alias = records[0]["value"]
        creation = verify_creation(detach_before, alias_live_raw, root, alias, case)
        alias_got = self.observe(driver, alias, stages[1]["tensors"]["alias"], label + "/companion-alias-read")
        need(root_got["tensor_identity"] != alias_got["tensor_identity"], "actual detached Tensor identity is fresh")
        for key in ("storage_identity", "native_version_identity"):
            need(root_got[key] == alias_got[key], "actual detached Storage and Version identities are shared")
        fill_words = {4: (0x3fe8000000000000, 0xbfe0000000000000), 5: (0x3a00, 0xb800), 6: (0x3f40, 0xbf00)}
        fills = []
        for stage, token, word in zip((2, 3), (alias, root), fill_words[case["dtype"]]):
            records, fill_before, fill_after = self.frame(driver, wire, (100, token, word, 0), label + "/companion-fill-" + str(stage))
            need(records[0]["value"] == 1, "unchanged typed_fill success result")
            literal = stages[stage]["tensors"]["alias"]["physical_hex"]
            fills.append(verify_fill(fill_before, fill_after, token, literal))
            for name, handle in (("root", root), ("alias", alias)):
                self.observe(driver, handle, stages[stage]["tensors"][name], label + "/companion-after-fill-" + str(stage) + "/" + name)
        records, release_before, release_after = self.frame(driver, wire, (41, root), label + "/companion-root-release")
        need(records[0]["value"] == 1, "public root release acknowledgement")
        released = verify_shared_release(release_before, release_after, root)
        for opcode in (13, 19):
            self.frame(driver, wire, (opcode, root), label + "/companion-stale-root-" + str(opcode), 1)
        self.observe(driver, alias, stages[4]["tensors"]["alias"], label + "/companion-surviving-alias")
        records, _, final_raw = self.frame(driver, wire, (41, alias), label + "/companion-last-release")
        need(records[0]["value"] == 1, "last detached alias release acknowledgement")
        final = verify_companion_final(before_raw, final_raw, root_live_raw, alias_live_raw, root, alias,
                                       stages[4]["tensors"]["alias"]["physical_hex"])
        for opcode in (13, 19):
            self.frame(driver, wire, (opcode, alias), label + "/companion-stale-alias-" + str(opcode), 1)
        return dict(creation=creation, fills=fills, root_release=released, final=final,
                    actual_detach_calls=1, actual_fill_calls=2, stale_capability_rollbacks=4)

    def success(self, driver, label, body, expected, wire):
        need(label in LABELS and expected == 7, "only one of three unchanged old refusals enters the successor")
        row = self.rows[label]
        case, stages = row["case"], row["stages"]
        dtype, live_name = LABELS[label]
        source = driver.live[live_name]
        need(case["dtype"] == dtype and body == wire.packet([(19, source)]),
             "exact entire original opcode19 packet, capability and unchanged input")
        original = self.observe(driver, source, stages[0]["tensors"]["root"], label + "/original-source")
        records, before_raw, after_raw = self.frame(driver, wire, (19, source), label)
        alias = records[0]["value"]
        creation = verify_creation(before_raw, after_raw, source, alias, case)
        source_now = self.observe(driver, source, stages[1]["tensors"]["root"], label + "/source-after-detach")
        alias_now = self.observe(driver, alias, stages[1]["tensors"]["alias"], label + "/detached-alias")
        need(alias_now["tensor_identity"] != source_now["tensor_identity"], "original successful detach produces a fresh Tensor")
        for key in ("storage_identity", "native_version_identity"):
            need(alias_now[key] == source_now[key], "original successful detach shares exact native ownership identity")
        records, release_before, release_after = self.frame(driver, wire, (41, alias), label + "/temporary-alias-release")
        need(records[0]["value"] == 1, "temporary alias release acknowledgement")
        release = verify_shared_release(release_before, release_after, alias)
        restored = self.observe(driver, source, stages[0]["tensors"]["root"], label + "/original-source-restored")
        for key in original:
            if key != "owner":
                driver.check(label + "/unchanged-original-source/" + key, restored[key], original[key])
        before, cleaned = Memory(before_raw), Memory(release_after)
        need(cleaned.node(source) == before.node(source), "all84 original root words restored exactly")
        root = before.node(source)[1]
        for kind, token in ((2, root[27]), (3, root[28])):
            need(before.row(kind, token) == cleaned.row(kind, token), "exact original shared Owner row restored")
        companion = self.companion(driver, wire, row, label)
        driver.rng_unchanged(label + "/complete-detached-lifetime")
        proof = dict(label=label, creation=creation, release=release, companion=companion,
                     original_request_sha256=sha(body), actual_reference=self.audit["observations_sha256"])
        self.proof["completed"].append(proof)
        driver.operations.append(dict(label=label, request_sha256=sha(body), actual_status=0, expected_status=0,
                                      record_count=1, predecessor_expected_status=7,
                                      successor_kind="typed-detached-Storage-Version-alias", successor_proof=proof))
        return 0

    def prepare_entry(self, original, wire):
        need(original.__name__ == "entry_controls", "unchanged original entry recipe")
        raw = self.inputs.bind(Path(original.__code__.co_filename))
        groups = [group for group, expected in CONTROLS.items() if sha(raw) == expected]
        need(len(groups) == 1, "complete original F64 or half controls file")
        group = groups[0]
        need(sha(definitions(raw)["entry_controls"]) == ENTRY[group], "entire unchanged original entry code")
        labels = [label for label in LABELS if self.rows[label]["case"]["group"] == group]
        prior, accepted = original.__globals__["reject"], []
        def reject(driver, label, body, expected, **kwargs):
            if label not in labels:
                return prior(driver, label, body, expected, **kwargs)
            need(not kwargs and len(accepted) < len(labels) and label == labels[len(accepted)],
                 "only the exact ordered original detach labels")
            result = self.success(driver, label, body, expected, wire)
            accepted.append(label)
            return result
        namespace = dict(original.__globals__)
        namespace["reject"] = reject
        changed = types.FunctionType(original.__code__, namespace, original.__name__, original.__defaults__, original.__closure__)
        changed.__kwdefaults__ = original.__kwdefaults__
        need(changed.__code__ is original.__code__, "all original entry request bytecode remains untouched")
        return changed, accepted
