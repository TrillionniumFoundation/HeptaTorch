"""Independently decode archived F64 Owner observations without runtime execution.

Expected numeric bytes, Versions and layouts come from the fixed actual Torch
report. No numerical kernel or Torch code is imported. The public is_view
property is explicitly outside this physical decoder.
"""
import hashlib
import itertools
import math
import struct

BASE = 139264
PAGE_BYTES = 172032
MASK = (1 << 63) - 1
SNAPSHOT_FIELDS = frozenset((
    "dtype", "width", "shape", "strides", "offset", "numel", "storage_bytes",
    "physical_hex", "logical_hex", "version",
))


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class Owner:
    def __init__(self, raw):
        need(type(raw) is bytes and len(raw) >= BASE + 144, "complete nonempty Owner")
        self.raw = raw
        need(raw[64:72] == b"HTSINT02" and raw[BASE:BASE + 8] == b"HTOSIN02",
             "actual full Owner and object-state headers")
        need(self.word(BASE + 8) == 2 and self.word(BASE + 48) == 1,
             "actual object-state format and initialized state")
        self.slots, self.pool = self.word(BASE + 16), self.word(BASE + 24)
        need(4 <= self.slots <= 65536 and self.slots & (self.slots - 1) == 0,
             "whole typed-table slot extent")
        need(16 <= self.pool <= 1 << 30 and self.pool % 16 == 0,
             "whole aligned backing-pool extent")
        self.start = BASE + 144 + 552 * self.slots
        need(self.start + self.pool == len(raw), "exact complete Owner byte extent")
        self.next_index = self.word(8)
        need(1 <= self.next_index <= 65536, "bounded complete descriptor census")
        self._tables = None

    def word(self, offset):
        need(type(offset) is int and 0 <= offset <= len(self.raw) - 8,
             "whole physical word extent")
        return struct.unpack_from("<Q", self.raw, offset)[0]

    def descriptor(self, index):
        need(type(index) is int and 0 < index < self.next_index,
             "whole actual descriptor index")
        page_word = 4096 + (index >> 8) * 8
        need(page_word < 6144, "descriptor page-table extent")
        page = self.word(page_word)
        need(page >> 63 == 1, "relative descriptor page pointer")
        offset = self.start + (page & MASK) + (index & 255) * 672
        need(self.start <= offset <= len(self.raw) - 672,
             "whole physical eighty-four-word descriptor")
        return list(struct.unpack_from("<84Q", self.raw, offset))

    def tables(self):
        if self._tables is not None:
            return self._tables
        tables = {}
        for kind in range(1, 9):
            rows = {}
            for slot in range(self.slots):
                offset = BASE + 128 + ((kind - 1) * self.slots + slot) * 64
                need(offset + 64 <= self.start, "whole table row before backing pool")
                row = list(struct.unpack_from("<8Q", self.raw, offset))
                need(row[1] in (0, 1), "complete live-row state domain")
                if row[1]:
                    need(0 < row[0] < 1 << 32, "whole live capability generation")
                    token = (row[0] << 32) | (kind << 24) | (slot + 1)
                    rows[str(token)] = row
            tables[str(kind)] = rows
        self._tables = tables
        return tables

    def row(self, kind, token):
        need(type(token) is int and 0 < token < 1 << 64,
             "exact integer typed capability")
        need(token >> 24 & 255 == kind and 0 < token & 0xffffff <= self.slots,
             "typed capability kind and slot")
        rows = self.tables()[str(kind)]
        need(str(token) in rows, "actual live capability row")
        row = rows[str(token)]
        need(row[0] == token >> 32, "actual live capability incarnation")
        return row

    def snapshot(self, node):
        need(len(node) == 84 and node[30] == node[38] == 1 and node[72] == 4,
             "complete active F64 descriptor")
        rank = node[0]
        need(0 <= rank <= 4, "fixed bounded F64 rank")
        shape, strides = node[12:12 + rank], node[16:16 + rank]
        count = math.prod(shape)
        need(count == node[1] <= 256 and node[29] % 8 == 0,
             "whole bounded shape and byte offset")
        need(node[12 + rank:16] == [0] * (4 - rank)
             and node[16 + rank:20] == [0] * (4 - rank),
             "all unused inline shape and stride words")
        tensor = self.row(1, node[24])
        storage, version = self.row(2, node[27]), self.row(3, node[28])
        need(tensor[2:4] == [node[27], node[28]] and tensor[6] == node[8],
             "complete live Tensor/Storage/Version binding")
        need(storage[4] == (storage[3] + 15) & ~15 and storage[3] % 8 == 0
             and node[29] <= storage[3], "complete storage length and aligned extent")
        offset = self.start + storage[2]
        need(self.start <= offset <= len(self.raw) - storage[4],
             "whole owned physical storage extent")
        physical = self.raw[offset:offset + storage[3]]
        logical = []
        for coords in itertools.product(*(range(n) for n in shape)):
            address = node[29] + 8 * sum(i * s for i, s in zip(coords, strides))
            need(0 <= address <= len(physical) - 8, "complete logical F64 byte extent")
            logical.append(physical[address:address + 8])
        return dict(dtype="torch.float64", width=8, shape=shape, strides=strides,
                    offset=node[29] // 8, numel=count, storage_bytes=len(physical),
                    physical_hex=physical.hex(), logical_hex=b"".join(logical).hex(),
                    version=version[2])

    def verify_record(self, record):
        need(set(record) == {"label", "owner_sha256", "descriptors", "live_rows"},
             "complete original observation record schema")
        need(sha(self.raw) == record["owner_sha256"], "whole observed Owner identity")
        tables = self.tables()
        need(tables == record["live_rows"], "all complete eight live tables")
        descriptors = {}
        for name, words in record["descriptors"].items():
            need(type(name) is str and len(words) == 84
                 and all(type(x) is int and 0 <= x < 1 << 64 for x in words),
                 "all exact sixty-four-bit descriptor words")
            actual = self.descriptor(words[8])
            need(actual == words, "all eighty-four physical words: " + name)
            need(actual[38] == actual[30] == 1, "actual live descriptor: " + name)
            descriptors[name] = actual
        need({str(v[24]) for v in descriptors.values()} == set(tables["1"]),
             "no live Tensor row omitted from the complete observation")
        return descriptors

    def verify_reclaimed(self, known_indexes):
        tables = self.tables()
        need(all(tables[str(k)] == {} for k in (1, 3, 4, 5, 7, 8)),
             "all Tensor/Version/View/Saved/Generator/Optimizer rows reclaimed")
        storage_rows, buffer_rows = {}, {}
        for page_index in range((self.next_index + 255) // 256):
            pointer = self.word(4096 + page_index * 8)
            token = self.word(6144 + page_index * 8)
            need(pointer >> 63 == 1, "remaining descriptor page is relative")
            row = self.row(6, token)
            storage = row[2]
            need(str(storage) not in storage_rows and str(token) not in buffer_rows,
                 "distinct remaining descriptor support objects")
            storage_rows[str(storage)] = [storage >> 32, 1, pointer & MASK,
                                         PAGE_BYTES, PAGE_BYTES, 1, 1, 0]
            buffer_rows[str(token)] = [token >> 32, 1, storage, 1, 0, 0, 0, 0]
        need(tables["2"] == storage_rows and tables["6"] == buffer_rows,
             "only the complete exact descriptor-page support remains")
        for index in known_indexes:
            need(self.descriptor(index)[38] == 0, "complete known descriptor reclaimed")
        return dict(known_descriptors=len(known_indexes), remaining_pages=len(buffer_rows))


def physical_expected(value):
    need(type(value) is dict and set(value["snapshot"]) == SNAPSHOT_FIELDS | {"is_view"},
         "entire fixed reference snapshot schema")
    need(value["raw_version_before_snapshot"] == value["raw_version_after_snapshot"]
         == value["identity"]["version"] == value["snapshot"]["version"],
         "all complete actual reference Version observations agree")
    need(value["snapshot"]["is_view"] is False,
         "fixed population has no public view snapshot; not rederived here")
    return {k: v for k, v in value["snapshot"].items() if k != "is_view"}


def join_reference_events(sample, reference, observations, owners, actual_result):
    """Join every complete post-event snapshot to the original actual reference."""
    need(reference["id"] == sample["id"], "exact original case identity")
    need(sample["operation_selector"] in (3,)
         and sample["operation"] == {3: "mul"}[sample["operation_selector"]],
         "closed actual multiplication80 operation population")
    need(reference["held_seeds_before"] == reference["held_seeds_after"],
         "actual recorded seed identities and values remain unchanged")
    role_names = {"left": "left", "right": "left" if sample["shared_parent"] else "right",
                  "target": "target"}
    by_identity, expected = {}, {}
    for role, name in role_names.items():
        value = reference["initial"][role]
        if name in expected:
            need(expected[name] == value, "whole actual duplicate-parent observation")
        expected[name] = value
        identity = value["identity"]["tensor_impl"]
        need(identity not in by_identity or by_identity[identity] == name,
             "actual initial TensorImpl identity mapping")
        by_identity[identity] = name
    for index, value in enumerate(reference["held_seeds_before"]):
        name = "seed%d" % index
        identity = value["identity"]["tensor_impl"]
        need(identity not in by_identity, "independent original seed TensorImpl")
        expected[name] = value
        by_identity[identity] = name
    owner_roles = [("left", "left_gradient")]
    if not sample["shared_parent"]:
        owner_roles.append(("right", "right_gradient"))
    owner_roles.append(("target", "target_gradient"))
    need(sample["shared_parent"] is False and len(sample["requires_grad"]) == 2
         and all(type(v) is bool for v in sample["requires_grad"])
         and sum(sample["requires_grad"]) == 1, "entire one-gradient reference population")
    need(actual_result["new_private_reference_observations_for_released_constants_claimed"] is False,
         "no absent public observation relabelled as a private reference observation")
    constant_rows = actual_result["released_constant_internal_invariance_observations"]
    constant_records = [(i, r) for i, r in enumerate(observations)
                        if r["label"] == "all complete internal constant fields equal the last actual reference snapshot"]
    need(len(constant_rows) == len(constant_records), "all original internal constant observations")
    constant_at = 0
    results = []
    previous_post_position = -1
    for index, event in enumerate(reference["results"]):
        need(event["action"] == sample["actions"][index], "entire original event order")
        expected_error = event["action"] in ("backward_saved_error", "backward_freed_error")
        need(event["status"] == ("error" if expected_error else "success"),
             "closed complete fixed success and genuine Saved-error event domain")
        if expected_error:
            need(event["exception_type"] == "RuntimeError"
                 and event["before"] == event["after"],
                 "entire actual fixed error state is unchanged")
        constant_checks = []
        absent_after = set()
        post_positions = [i for i, r in enumerate(observations)
                          if r["label"] == "complete actual event%d" % index]
        need(len(post_positions) == 1, "one exact current event observation position")
        for phase in ("before", "after"):
            for side, role in enumerate(("left", "right")):
                value = event[phase][role]
                name = role_names[role]
                if value is not None:
                    continue
                last = expected[name]
                need(sample["requires_grad"][side] is False
                     and event["public_variables_" + phase][side] is False
                     and last["identity"]["requires_grad"] is False
                     and event[phase][role + "_gradient"] is None,
                     "actual released constant, absent public reference and no requested gradient")
                physical_expected(last)
                wanted = dict(event=index, phase=phase, owner=name,
                    last_actual_reference_snapshot={k: last[k] for k in ("snapshot", "identity")},
                    actual_public_reference_observation=None, reference_private_snapshot_observed=False,
                    native_internal_invariance_checked=True, public_republish_claimed=False)
                need(constant_at < len(constant_rows) and constant_rows[constant_at] == wanted,
                     "complete original invariance metadata and last actual reference snapshot")
                position, constant_record = constant_records[constant_at]
                need(previous_post_position < position < post_positions[0],
                     "constant observation belongs to this exact event interval")
                constant_memory = owners(constant_record["owner_sha256"])
                constant_nodes = constant_memory.verify_record(constant_record)
                need(name in constant_nodes, "released constant still present in complete physical Owner")
                node = constant_nodes[name]
                actual_constant = constant_memory.snapshot(node)
                need(actual_constant == physical_expected(last),
                     "every physical numeric/layout/version field equals the last actual reference value")
                need(node[4] == 0 and node[25] == 0 and [node[45], node[48], node[49]] == [0, 0, 0]
                     and constant_memory.row(1, node[24])[7] == 0,
                     "physical constant is unpublished, requires no gradient and has no private gradient binding")
                constant_checks.append(dict(event=index, phase=phase, owner=name,
                    owner_sha256=constant_record["owner_sha256"], observation_position=position,
                    complete_physical_snapshot=actual_constant,
                    actual_public_reference_observation=None, reference_private_snapshot_observed=False,
                    native_internal_invariance_checked=True, public_republish_claimed=False))
                constant_at += 1
                if phase == "after":
                    absent_after.add(name)
        previous_post_position = post_positions[0]
        for role, name in role_names.items():
            if event["after"][role] is not None:
                expected[name] = event["after"][role]
            else:
                need(name in absent_after, "only the fully checked actual absent constant retains its last snapshot")
        # A released no-gradient reference object has ended its public lifetime.
        # Keep its complete physical expected snapshot; retire only that old
        # reference address-to-role association before decoding new gradients.
        for role in ("left", "right"):
            name = role_names[role]
            if event["after"][role] is None:
                need(name in absent_after, "only the complete checked released constant loses its old reference mapping")
                identity = expected[name]["identity"]["tensor_impl"]
                if by_identity.get(identity) == name:
                    del by_identity[identity]
        gradients = {}
        for name, role in owner_roles:
            value = event["after"][role]
            if value is None:
                gradients[name] = None
                continue
            identity = value["identity"]["tensor_impl"]
            if identity not in by_identity:
                by_identity[identity] = name + "-gradient-event%d" % index
            gradient_name = by_identity[identity]
            expected[gradient_name] = value
            gradients[name] = gradient_name
        matches = [r for r in observations if r["label"] == "complete actual event%d" % index]
        need(len(matches) == 1, "one complete post-event Owner observation")
        record = matches[0]
        memory = owners(record["owner_sha256"])
        nodes = memory.verify_record(record)
        need(set(nodes) == set(expected), "all expected post-event objects, without projection")
        snapshots = {}
        for name, value in expected.items():
            actual = memory.snapshot(nodes[name])
            want = physical_expected(value)
            need(actual == want, "all actual numeric/layout/version fields: case%d/event%d/%s" %
                 (sample["id"], index, name))
            need(nodes[name][4] == int(value["identity"]["requires_grad"]),
                 "complete actual requires-grad field")
            need(memory.row(1, nodes[name][24])[7] == int(value["identity"]["retains_grad"]),
                 "complete actual retains-grad field")
            snapshots[name] = actual
        target = nodes["target"]
        need(target[5] == sample["operation_selector"] and target[6] == nodes[role_names["left"]][8]
             and target[7] == nodes[role_names["right"]][8],
             "physical declared multiplication kind and both complete parent edges")
        for name, gradient in gradients.items():
            owner = nodes[name]
            want = [0, 0, 0] if gradient is None else [1, nodes[gradient][8], nodes[gradient][40]]
            need([owner[45], owner[48], owner[49]] == want,
                 "physical private-gradient binding and incarnation")
        for name in dict.fromkeys(role_names[r] for r in ("left", "right")):
            public = any(event["public_variables_after"][i]
                         and role_names[r] == name for i, r in enumerate(("left", "right")))
            need(nodes[name][25] == int(public), "actual public parent lifetime")
        results.append(dict(index=index, action=event["action"], owner_sha256=record["owner_sha256"],
                            complete_physical_snapshots={k: v for k, v in snapshots.items() if k not in absent_after},
                            complete_internal_constant_snapshots={k: snapshots[k] for k in sorted(absent_after)},
                            released_constant_internal_invariance_checks=constant_checks,
                            actual_public_reference_observations_absent=sorted(absent_after),
                            reference_private_snapshots_invented=False,
                            public_is_view_not_rederived=True))
    need(constant_at == len(constant_rows), "no unconsumed or extra original constant invariance observations")
    need(len(results) == len(sample["actions"]), "every original actual event joined")
    return results
