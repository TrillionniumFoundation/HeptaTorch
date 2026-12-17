"""All original physical Owner predicates with exact noncontiguous auxiliary geometry binding."""
import collections
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = HERE / "base_observer.py"
ORIGINAL_SHA = "012a92edd3a8ef9b3a0b020bbe468707235b724162101e769f0ff57d7a08ff17"
_raw = ORIGINAL.read_bytes()
if hashlib.sha256(_raw).hexdigest() != ORIGINAL_SHA:
    raise ValueError("complete original public-row, eight-table and arena reader")
_spec = importlib.util.spec_from_file_location("typed2440_full_original_owner_rows", ORIGINAL)
old = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(ORIGINAL), "exec", dont_inherit=True, optimize=0), old.__dict__)
if ORIGINAL.read_bytes() != _raw:
    raise ValueError("original entire Owner reader changed during import")
base, need, WIDTH = old.base, old.need, old.WIDTH
TAG, UNION_TAG, GEOMETRY_MAGIC = base.TAG, base.UNION_TAG, base.GEOMETRY_MAGIC
VALUES = ("dtype", "shape", "strides", "offset", "numel", "width",
          "storage_bytes", "physical_hex", "logical_hex", "version")
META221 = 5208766201260552753
META217 = 5208766201528987959


class Memory(old.Memory):
    def layout(self, token):
        public = self.row(1, token)
        index = public[6]
        node = self.node(index)
        need(node[24] == token and node[25] in (0, 1) and node[30] == node[38] == 1,
             "real public Tensor owns a live descriptor")
        rank, count, dtype = node[0], node[1], node[72]
        need(rank <= 64 and dtype in WIDTH, "declared rank and dtype")
        geometry_hold = 0
        geometry_bytes = 0
        if rank <= 4:
            shape = list(node[12:12+rank])
            strides = list(node[16:16+rank])
        else:
            need(node[12] == UNION_TAG and node[15:20] == (index, node[40], rank, 0, 0),
                 "complete descriptor geometry union identity")
            geometry_hold, geometry_bytes = node[13:15]
            need(geometry_bytes == 64+16*rank, "exact geometry allocation length")
            hold = self.row(6, geometry_hold)
            need(hold[3:] == (1, 4, index, node[40], geometry_bytes), "private geometry hold record")
            storage, raw_geometry = self.storage(hold[2])
            # Storage's weak count includes its one implicit weak reference
            # while a strong owner exists; field7 marks expired Storage.
            need(storage[3] == geometry_bytes and storage[5] == storage[6] == 1 and storage[7] == 0,
                 "geometry Storage has one strong owner, one implicit weak reference and is unexpired")
            words = struct.unpack("<" + "Q" * (geometry_bytes // 8), raw_geometry)
            need(words[:8] == (GEOMETRY_MAGIC, 1, rank, index, node[40], count, geometry_bytes, 0),
                 "complete geometry header binds owner and incarnation")
            shape = list(words[8:8+rank])
            strides = list(words[8+rank:])
        need(math.prod(shape) == count, "independent logical size product")
        storage, physical = self.storage(node[27])
        version = self.row(3, node[28])
        width = WIDTH[dtype]
        need(node[29] % width == 0, "aligned element offset")
        offset = node[29] // width
        logical = bytearray()
        for coordinates in itertools.product(*(range(size) for size in shape)):
            at = width*(offset + sum(i*s for i, s in zip(coordinates, strides)))
            need(0 <= at <= len(physical)-width, "every observed logical address fits physical Storage")
            logical.extend(physical[at:at+width])
        need(node[3] == 0 and node[4] in (0, 1) and node[51] in (0, 1) and node[83] in (0, 1),
             "exact typed AD flags; every operation, edge and remaining word is checked by full descriptor validation")
        return dict(token=token, node=index, incarnation=node[40], dtype=dtype, rank=rank,
                    shape=shape, strides=strides, numel=count, offset=offset,
                    width=width, logical_hex=logical.hex(), physical_hex=physical.hex(),
                    storage=node[27], version_handle=node[28], version=version[2],
                    storage_bytes=len(physical), storage_references=storage[5],
                    geometry_hold=geometry_hold, geometry_bytes=geometry_bytes,
                    requires_grad=bool(node[4]), is_view=bool(node[51]),
                    descriptor=list(node), public_row=list(public))

    def validate_descriptor(self, name, record, seen, all_seen, public, edges, viewinfos, bindings):
        node = tuple(seen["descriptor"])
        index, token = seen["node"], seen["token"]
        row = self.row(1, token)
        storage, physical = self.storage(seen["storage"])
        version = self.row(3, seen["version_handle"])
        need(5 <= seen["rank"] <= 64 and seen["dtype"] in (5, 6) and seen["width"] == 2
             and seen["numel"] > 0, "entire supported raw16 rank-N physical Tensor")
        need(row[2:5] == (node[27], node[28], node[29])
             and row[5] == max(len(physical) - node[29], 0) and row[7] == 0,
             "entire real Tensor row points at this Storage, Version and exact byte span")
        need(storage[4] >= storage[3] and self.start + storage[2] + storage[4] <= len(self.raw)
             and storage[6:] == (1, 0) and version[3] > 0 and version[4:] == (0, 0, 0, 0),
             "full live data allocation capacity, implicit weak owner and Version row")
        need(node[25] == int(name in public), "exact binary native public permission")
        expected = [0] * 84
        expected[0:3] = (seen["rank"], seen["numel"], TAG + storage[2] + node[29])
        expected[8] = index
        expected[12:20] = (UNION_TAG, seen["geometry_hold"], seen["geometry_bytes"],
                           index, seen["incarnation"], seen["rank"], 0, 0)
        expected[24:31] = (token, int(name in public), edges[name] + viewinfos[name] + bindings[name],
                           node[27], node[28], node[29], 1)
        expected[38], expected[40], expected[72] = 1, seen["incarnation"], seen["dtype"]
        kind = record["kind"]
        metadata = None
        if kind == "leaf":
            expected[4], expected[11], expected[75] = 1, edges[name], viewinfos[name]
            gradient = record.get("bound_gradient")
            if gradient is not None:
                value = all_seen[gradient]
                expected[45], expected[48], expected[49] = 1, value["node"], value["incarnation"]
                need(value["dtype"] == seen["dtype"] and value["shape"] == seen["shape"]
                     and value["storage"] != seen["storage"]
                     and value["version_handle"] != seen["version_handle"],
                     "entire independent actual leaf-gradient binding geometry and identities")
            need(seen["offset"] == 0 and seen["storage_bytes"] == 2 * seen["numel"],
                 "complete exact bounded direct-leaf storage")
        elif kind in ("view", "bridge"):
            parent, leaf = all_seen[record["parent"]], all_seen[record["leaf"]]
            expected[4:7] = (1, 44, parent["node"])
            expected[9], expected[51] = 1, 1
            expected[80:84] = (leaf["node"], leaf["incarnation"], record["saved_version"], 1)
            need(leaf["incarnation"] <= parent["incarnation"] < seen["incarnation"]
                 and (seen["dtype"], seen["storage"], seen["version_handle"]) ==
                     (leaf["dtype"], leaf["storage"], leaf["version_handle"])
                 and 0 <= record["saved_version"] <= seen["version"],
                 "every exact real view shares one older ultimate leaf and its complete Version")
            need(0 <= seen["offset"] - parent["offset"] <= parent["numel"] - seen["numel"],
                 "full child interval is contained in its actual immediate parent")
            if record["metadata_magic"] is not None:
                hold = self.row(6, node[34])
                metadata_storage, raw = self.storage(hold[2])
                words = struct.unpack("<8Q", raw)
                need(hold[3:] == (1, 0, 0, 0, 0)
                     and metadata_storage[3:] == (64, 64, 1, 1, 0)
                     and words == (record["metadata_magic"], 1, index, seen["incarnation"],
                                   parent["node"], parent["incarnation"], record["depth"], leaf["node"]),
                     "all8 real provenance words and exact private64-byte metadata ownership")
                expected[34] = node[34]
                metadata = dict(hold=node[34], storage=hold[2], words=list(words), raw_hex=raw.hex())
            else:
                need(record["depth"] <= 8 and node[34] == 0, "original untagged218 bounded chain")
            if kind == "bridge":
                need(name not in public and record["parent"] == record["leaf"]
                     and record["depth"] == 1 and record["metadata_magic"] == META221
                     and seen["shape"] == leaf["shape"] and seen["strides"] == leaf["strides"]
                     and seen["offset"] == leaf["offset"] == 0 and edges[name] == 1,
                     "entire actual private native identity bridge without a public Torch graph rewrite")
        elif kind == "triangle":
            parent = all_seen[record["parent"]]
            expected[4:7] = (1, 60011, parent["node"])
            expected[9] = 1
            expected[22] = record["action"] + (256 if record["direct_bridge"] else 0)
            expected[23] = int(record["diagonal"]) & ((1 << 64) - 1)
            need(parent["incarnation"] < seen["incarnation"]
                 and seen["shape"] == parent["shape"] and seen["dtype"] == parent["dtype"]
                 and seen["storage"] != parent["storage"]
                 and seen["version_handle"] != parent["version_handle"]
                 and seen["offset"] == 0 and seen["storage_bytes"] == 2 * seen["numel"],
                 "entire real raw16 triangular graph edge and independent allocation")
            stride = 1
            for size, step in zip(reversed(seen["shape"]), reversed(seen["strides"])):
                need(step == stride, "complete actual canonical triangle stride vector")
                stride *= size
            need((all_seen[record["parent"]]["role"] == "bridge") == record["direct_bridge"],
                 "per-node direct provenance tag matches its entire private bridge")
        elif kind == "gradient":
            expected[50] = bindings[name]
            need(bindings[name] in (0, 1) and 0 < seen["numel"] <= 262144
                 and seen["offset"] == 0 and seen["storage_bytes"] == 2 * seen["numel"],
                 "complete bounded first-order independently owned raw16 gradient")
        else:
            need(kind == "seed" and not edges[name] and not viewinfos[name] and not bindings[name],
                 "only declared noAD seeds occupy remaining Tensor roles")
        if kind in ("leaf", "bridge", "gradient") and "domain_geometry" in record:
            declared = record["domain_geometry"]
            fields = ("dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes")
            need(set(declared) == set(fields) and all(seen[key] == declared[key] for key in fields),
                 "every auxiliary geometry field equals its complete input or independent actual gradient")
            need(seen["rank"] in (5, 64) and seen["shape"] == [1] * (seen["rank"] - 2) + [2, 3]
                 and seen["offset"] == 0 and seen["numel"] == 6 and seen["storage_bytes"] == 12
                 and all(type(step) is int and 0 < step < (1 << 63) for step in seen["strides"]),
                 "only the complete positive-stride raw16 original and companion geometries")
            positions = [sum(i * step for i, step in zip(coordinate, seen["strides"]))
                         for coordinate in itertools.product(*(range(size) for size in seen["shape"]))]
            need(sorted(positions) == list(range(6)),
                 "all six physical elements have exactly one logical owner in the complete dense permutation")
            if kind in ("leaf", "bridge"):
                need(seen["strides"] == [6] * (seen["rank"] - 2) + [1, 2],
                     "entire original noncontiguous leaf and private identity stride vector")
        elif kind in ("leaf", "view", "bridge", "gradient"):
            stride = 1
            for size, step in zip(reversed(seen["shape"]), reversed(seen["strides"])):
                need((step == stride if size != 1 else 0 < step < (1 << 63)),
                     "all positive contiguous dimensions and exact accepted singleton domain")
                stride *= size
        need(tuple(expected) == node, (name, "all84 exact physical descriptor words"))
        need(name in public or expected[26] > 0,
             "every live private descriptor has an actual graph, ViewInfo or gradient-binding owner")
        seen.update(role=kind, metadata=metadata, public_count=node[25],
                    graph_parent=record.get("parent"), total_incoming=node[26],
                    gradient_references=node[50], viewinfo_incoming=node[75],
                    graph_incoming=node[11])
        return seen

    def inspect_state(self, state):
        records, public = state["records"], state["public"]
        owned = owned_roles(state)
        seen = {name: self.layout(records[name]["token"]) for name in sorted(owned)}
        for name, value in seen.items():
            value["role"] = records[name]["kind"]
        edges = collections.Counter(records[name]["parent"] for name in owned
                                    if records[name]["kind"] in ("view", "bridge", "triangle"))
        viewinfos = collections.Counter(records[name]["leaf"] for name in owned
                                        if records[name]["kind"] in ("view", "bridge"))
        bindings = collections.Counter()
        if "root" in owned and state["binding"] is not None:
            bindings[state["binding"]] += 1
        for name, value in seen.items():
            record = dict(records[name])
            if name == "root":
                record["bound_gradient"] = state["binding"]
            self.validate_descriptor(name, record, value, seen, public, edges, viewinfos, bindings)
        need(len({value["token"] for value in seen.values()}) == len(seen)
             and len({value["node"] for value in seen.values()}) == len(seen),
             "distinct complete actual owned Tensor and descriptor roles")
        all_tables = {kind: self.live_rows(kind) for kind in range(1, 9)}
        live_nodes = {index for index in range(1, self.q(8)) if self.node(index)[38] != 0}
        need(live_nodes == {value["node"] for value in seen.values()},
             "all and only expected public or privately owned live descriptors")
        data = collections.Counter(value["storage"] for value in seen.values())
        versions = collections.Counter(value["version_handle"] for value in seen.values())
        geometry = {value["geometry_hold"]: value["node"] for value in seen.values()}
        need(len(geometry) == len(seen) and self.geometry_holds() == geometry,
             "one unique reverse-bound complete geometry Hold per real rank-N Tensor")
        geomstores = {self.row(6, hold)[2] for hold in geometry}
        metadata = {value["metadata"]["hold"]: value["metadata"]["storage"]
                    for value in seen.values() if value["metadata"] is not None}
        need(len(geomstores) == len(geometry)
             and len(metadata) == sum(value["metadata"] is not None for value in seen.values())
             and len(set(metadata.values())) == len(metadata),
             "all private geometry and graph allocations have unique reverse owners")
        pages, page_holds = self.descriptor_pages()
        groups = (set(data), geomstores, set(metadata.values()), pages)
        need(all(not left.intersection(right) for left, right in itertools.combinations(groups, 2)),
             "all data, geometry, provenance and permanent-page Storage domains are disjoint")
        expected = {1: {value["token"] for value in seen.values()}, 2: set().union(*groups),
                    3: set(versions), 4: set(), 5: set(),
                    6: set(geometry) | set(metadata) | page_holds, 7: set(), 8: set()}
        need(all(set(all_tables[kind]) == tokens for kind, tokens in expected.items()),
             "every row in all eight Owner tables has exactly its declared real owner")
        for name, value in seen.items():
            storage, raw = self.storage(value["storage"])
            version = self.row(3, value["version_handle"])
            need(storage[5:8] == (data[value["storage"]], 1, 0)
                 and version[3] == versions[value["version_handle"]],
                 (name, "every exact data Storage and shared Version strong owner"))
            geometry_hold = self.row(6, value["geometry_hold"])
            geometry_storage, geometry_raw = self.storage(geometry_hold[2])
            need(geometry_storage[3:] == (value["geometry_bytes"], value["geometry_bytes"], 1, 1, 0),
                 "exact complete exclusive aligned geometry allocation")
            value["witness"] = dict(descriptor=list(self.node(value["node"])),
                tensor_row=list(self.row(1, value["token"])),
                data_row=list(storage), data_hex=raw.hex(),
                version_row=list(version), geometry_hold=list(geometry_hold),
                geometry_storage=list(geometry_storage), geometry_hex=geometry_raw.hex(),
                metadata_hold=None, metadata_storage=None, metadata_hex=None)
            if value["metadata"] is not None:
                hold = self.row(6, value["metadata"]["hold"])
                allocation, raw = self.storage(hold[2])
                value["witness"].update(metadata_hold=list(hold),
                    metadata_storage=list(allocation), metadata_hex=raw.hex())
        if not owned:
            for index in range(1, self.q(8)):
                node = self.node(index)
                need(all(node[field] == 0 for field in (11, 25, 26, 30, 38, 39, 45, 48, 49, 50, 75, 83)),
                     "every retired descriptor has no public, graph, gradient or root ownership")
        audit = dict(owned_roles=sorted(owned),
            exact_all_eight_tables={str(kind): {str(token): list(row) for token, row in table.items()}
                                    for kind, table in all_tables.items()},
            complete_live_descriptor_indices=sorted(live_nodes),
            data_Storage_reference_counts={str(token): count for token, count in data.items()},
            Version_reference_counts={str(token): count for token, count in versions.items()},
            private_geometry_holds={str(token): node for token, node in geometry.items()},
            private_provenance_holds={str(token): storage for token, storage in metadata.items()},
            permanent_page_Storages=sorted(pages), permanent_page_Buffers=sorted(page_holds),
            all84_descriptor_words_checked=True, complete_reverse_ownership=True)
        return seen, audit


def owned_roles(state):
    """Use declared live caller permissions and actual operation semantics to predict the complete owned closure."""
    records, public = state["records"], state["public"]
    need(set(public) <= set(records)
         and all(public[name] == records[name]["token"] for name in public),
         "all exact native caller permissions refer to the declared real Tensor")
    live, visiting = set(), set()

    def visit(name):
        if name in live:
            return
        need(name in records and name not in visiting, "acyclic complete declared graph ownership")
        visiting.add(name)
        record = records[name]
        if record["kind"] in ("view", "bridge", "triangle"):
            visit(record["parent"])
        if record["kind"] in ("view", "bridge"):
            visit(record["leaf"])
        visiting.remove(name)
        live.add(name)

    for name in public:
        visit(name)
    if "root" in live and state["binding"] is not None:
        visit(state["binding"])
    return live


def snapshot(value):
    answer = {key: value[key] for key in VALUES}
    answer["identity"] = dict(requires_grad=value["requires_grad"],
        is_leaf=value["descriptor"][5] == 0, is_view=value["is_view"],
        tensor_handle=value["token"], descriptor=value["node"], incarnation=value["incarnation"],
        storage_handle=value["storage"], version_handle=value["version_handle"],
        public_count=value["public_count"])
    return answer


def compare(actual, expected, reason):
    for name in VALUES:
        need(actual[name] == expected[name], (reason, "complete actual Torch Tensor field", name))
    for name in ("requires_grad", "is_leaf", "is_view"):
        need(actual["identity"][name] == expected["identity"][name],
             (reason, "actual public graph identity", name))


def raw_slot(memory, kind, token):
    slot = token & 0xffffff
    need(1 <= kind <= 8 and 0 < slot <= memory.slots and (token >> 24 & 255) == kind,
         "declared exact original physical slot")
    at = base.BASE + 128 + ((kind - 1) * memory.slots + slot - 1) * 64
    return list(struct.unpack_from("<8Q", memory.raw, at))


def corruption_controls(raw, state):
    """Mutate copies of actual retained bytes; never change the running native Owner or evidence."""
    before = hashlib.sha256(raw).hexdigest()
    memory = Memory(raw)
    seen, audit = memory.inspect_state(state)
    need("root" in seen and any(record["kind"] == "bridge" for record in state["records"].values()),
         "controls use the actual complete direct-leaf graph with a real private bridge")
    root = seen["root"]
    triangle = next(value for name,value in seen.items() if state["records"][name]["kind"] == "triangle")
    bridge = next(value for name,value in seen.items() if state["records"][name]["kind"] == "bridge")
    tests = []

    def descriptor_at(value):
        page = memory.q(4096 + (value["node"] >> 8) * 8)
        need(page & TAG, "actual descriptor-page pointer")
        return memory.start + (page & (TAG - 1)) + (value["node"] & 255) * 672

    def row_at(kind, token):
        return base.BASE + 128 + ((kind - 1) * memory.slots + (token & 0xffffff) - 1) * 64

    for name, value, fields in (
        ("leaf", root, (11, 25, 26, 27, 28, 40, 45, 48, 49, 72, 75)),
        ("triangle", triangle, (5, 6, 9, 22, 23, 26, 51, 80, 81, 82, 83)),
        ("bridge", bridge, (25, 34, 80, 81, 82, 83))):
        tests.extend((name + "-word" + str(field), descriptor_at(value) + 8 * field)
                     for field in fields)
    gradient = seen.get(state["binding"]) if state["binding"] is not None else None
    if gradient is not None:
        tests.extend(("gradient-word" + str(field), descriptor_at(gradient) + 8 * field)
                     for field in (25, 26, 50))
    tests.extend(("data-Storage-word" + str(field), row_at(2, root["storage"]) + 8 * field)
                 for field in (5, 6, 7))
    tests.append(("Version-exact-references", row_at(3, root["version_handle"]) + 24))
    hold = memory.row(6, root["geometry_hold"])
    geometry_storage = memory.row(2, hold[2])
    tests.extend(("geometry-header" + str(field), memory.start + geometry_storage[2] + 8 * field)
                 for field in range(8))
    metadata_storage = memory.row(2, bridge["metadata"]["storage"])
    tests.extend(("provenance-word" + str(field), memory.start + metadata_storage[2] + 8 * field)
                 for field in range(8))
    need(len(tests) == 48 + (3 if gradient is not None else 0),
         "complete fixed actual structural corruption population")
    rejected = []
    for name, offset in tests:
        changed = bytearray(raw)
        changed[offset] ^= 1
        try:
            Memory(bytes(changed)).inspect_state(state)
        except (AssertionError, ValueError, KeyError, IndexError, struct.error):
            rejected.append(name)
        else:
            raise ValueError("actual structural byte corruption was accepted: " + name)
    value_rejected = []
    values = [("root", root)]
    if gradient is not None:
        values.append(("gradient", gradient))
    for name, value in values:
        changed = bytearray(raw)
        storage = memory.row(2, value["storage"])
        changed[memory.start + storage[2]] ^= 1
        changed_seen, _ = Memory(bytes(changed)).inspect_state(state)
        role = "root" if name == "root" else state["binding"]
        try:
            compare(snapshot(changed_seen[role]), snapshot(value), name + ":actual-byte-control")
        except (AssertionError, ValueError):
            value_rejected.append(name)
        else:
            raise ValueError("complete actual physical/logical bit change was accepted")
    need(hashlib.sha256(raw).hexdigest() == before
         and Memory(raw).inspect_state(state)[1] == audit,
         "every actual native Owner byte and full ownership census remain unchanged by copy controls")
    return dict(status="PASS_ACTUAL_TYPED_OWNER_BYTE_CORRUPTION_CONTROLS",
        original_owner=dict(bytes=len(raw), sha256=before),
        structural_rejected=rejected, complete_value_rejected=value_rejected,
        rejected=len(rejected) + len(value_rejected),
        native_Owner_mutated=False, original_evidence_mutated=False)
