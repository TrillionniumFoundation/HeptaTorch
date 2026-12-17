"""All84 words and all8 tables, with independent graph, Saved and detach ownership."""
import itertools
import math
import struct
import binding as b

_PATH = b.ROOT / "tests/common2699_f64_factory_successor_v1/model.py"
b.read(_PATH, "d79fd3fe4fea78da37b314f3176a24ae3616f355f503f7c39e8c42bbc6dd076f")
_OLD = b.load(_PATH, "ad48_original_complete_table_primitives")
live_rows, indexed, page_rows = _OLD.live_rows, _OLD.indexed, _OLD.page_rows
DTYPE = {0: "torch.float32", 4: "torch.float64", 5: "torch.float16", 6: "torch.bfloat16"}
WIDTH = {0: 4, 4: 8, 5: 2, 6: 2}
SNAPSHOT = {"dtype", "element_bytes", "shape", "strides", "numel", "offset", "logical_words", "physical_hex", "version", "requires_grad", "grad_fn"}
IDENTITY = {"tensor_impl", "storage_impl", "data_pointer", "storage_pointer"}
PROPERTIES = {"is_leaf", "retains_grad", "requires_grad", "grad_fn"}
GRAPH = {0: None, 3: "MulBackward0", 6: "NegBackward0", 51: "PowBackward0"}


def value(snapshot, identity, properties=None):
    """Keep every actual field; gradient properties absent in the capture stay explicit."""
    actual_properties = properties is not None
    if properties is None:
        b.need(snapshot["grad_fn"] is None and snapshot["requires_grad"] is False,
               "original gradient snapshot has no autograd history")
        properties = dict(is_leaf=True, retains_grad=False, requires_grad=False, grad_fn=None)
    out = dict(snapshot=snapshot, identity=identity, properties=properties,
               properties_observed_by_original_capture=actual_properties)
    validate_value(out)
    return out


def validate_value(item):
    s, i, p = item["snapshot"], item["identity"], item["properties"]
    literal = item.get("literal_protocol_auxiliary") is True
    b.need(set(s) == SNAPSHOT and (i is None if literal else set(i) == IDENTITY) and set(p) == PROPERTIES, "all original observation fields")
    b.need(s["dtype"] in DTYPE.values() and s["element_bytes"] == WIDTH[next(k for k in DTYPE if DTYPE[k] == s["dtype"])], "actual full floating dtype")
    shape, strides, width = s["shape"], s["strides"], s["element_bytes"]
    b.need(len(shape) <= 4 and len(shape) == len(strides) and all(n >= 0 for n in shape + strides)
           and s["numel"] == math.prod(shape) <= 256 and s["offset"] >= 0, "whole bounded literal geometry")
    raw = bytes.fromhex(s["physical_hex"])
    b.need(len(raw) % width == 0 and s["offset"] * width <= len(raw), "whole actual backing and offset")
    words = []
    for coord in itertools.product(*(range(n) for n in shape)):
        offset = width * (s["offset"] + sum(c * step for c, step in zip(coord, strides, strict=True)))
        b.need(0 <= offset <= len(raw) - width, "every actual logical address")
        words.append(raw[offset:offset + width].hex())
    b.need(words == s["logical_words"] and p["requires_grad"] == s["requires_grad"]
           and p["grad_fn"] == s["grad_fn"] and p["is_leaf"] == (s["grad_fn"] is None), "all actual bits and graph flags")
    if literal:
        b.need(s["shape"] == s["strides"] == [] and s["numel"] == 1 and s["offset"] == s["version"] == 0
               and not s["requires_grad"] and s["grad_fn"] is None and len(raw) == width,
               "explicit protocol scalar literal, not an invented Torch Tensor identity")
    else:
        b.need(all(isinstance(i[k], int) and i[k] >= 0 for k in IDENTITY)
               and i["data_pointer"] == i["storage_pointer"] + width * s["offset"], "all four real identity fields")


def geometry(memory, node, operation):
    rank, count = node[:2]
    b.need(0 <= rank <= 4 and node[72] in WIDTH and node[4] in (0, 1), "all native dtype/rank/grad domains")
    dtype, width = node[72], WIDTH[node[72]]
    shape, strides = list(node[12:12 + rank]), list(node[16:16 + rank])
    b.need(count == math.prod(shape) <= 256 and node[29] % width == 0 and all(step >= 0 for step in strides), "native full geometry")
    b.need(list(node[12 + rank:16]) == [0] * (4 - rank) and list(node[16 + rank:20]) == [0] * (4 - rank), "all unused geometry words")
    storage, version = memory.row(2, node[27]), memory.row(3, node[28])
    b.need(storage[4] == (storage[3] + 15) & ~15 and storage[3] % width == 0 and node[29] <= storage[3], "whole logical bytes and capacity")
    start = memory.start + storage[2]
    b.need(0 <= start <= len(memory.raw) - storage[4], "whole allocator extent")
    raw = memory.raw[start:start + storage[3]]
    words = []
    for coord in itertools.product(*(range(n) for n in shape)):
        offset = node[29] + width * sum(c * step for c, step in zip(coord, strides, strict=True))
        b.need(0 <= offset <= len(raw) - width, "all native logical addresses")
        words.append(raw[offset:offset + width].hex())
    return dict(dtype=DTYPE[dtype], element_bytes=width, shape=shape, strides=strides, numel=count,
        offset=node[29] // width, logical_words=words, physical_hex=raw.hex(), version=version[2],
        requires_grad=bool(node[4]), grad_fn=GRAPH[operation])


class Model:
    def __init__(self, raw, Memory):
        self.Memory = Memory
        m = Memory(raw)
        self.initial = raw
        self.support = {kind: live_rows(m, kind) for kind in range(1, 9)}
        b.need(all(not self.support[k] for k in (1, 3, 4, 5, 8)) and len(self.support[7]) == 1,
               "complete original initial support with one generator")
        self.known, self.bindings, self.edges, self.saved = {}, {}, {}, {}
        self.workspaces = {}
        self.backward_epoch = 0
        self.observations = []

    def active(self):
        active = {name for name, item in self.known.items() if item["public"]}
        while True:
            more = active | {p for child, parents in self.edges.items() if child in active for p in parents}
            more |= {g for owner, g in self.bindings.items() if owner in active and g is not None}
            if more == active:
                return active
            active = more

    def register(self, raw, name, expected, *, token=None, index=None, operation=0, parents=(), save_parent=None, detached_from=None):
        validate_value(expected)
        b.need(name not in self.known and all(p in self.known for p in parents), "new explicit complete graph object")
        m = self.Memory(raw)
        index = m.row(1, token)[6] if token is not None else index
        b.need(index is not None, "actual independent private/public descriptor identity")
        node = indexed(m, index)
        b.need(node[38] == node[30] == 1 and node[40] > 0 and all(index != x["index"] and node[40] != x["incarnation"] for x in self.known.values()), "new managed owned descriptor and incarnation")
        b.need(node[25] == int(token is not None) and node[24] > 0 and (token is None or token == node[24])
               and m.row(1, node[24])[6] == index, "entire actual public/private Tensor row")
        b.need(operation in GRAPH and expected["snapshot"]["grad_fn"] == GRAPH[operation], "explicit graph opcode correspondence")
        b.need(geometry(m, node, operation) == expected["snapshot"], "all actual snapshot fields before metadata refresh")
        active = self.active()
        identity = expected["identity"]
        for old_name in active:
            item = self.known[old_name]
            other = item["expected"]["identity"]
            if identity is None or other is None:
                b.need(node[27] != item["storage"] and node[28] != item["version"], "independent protocol scalar backing")
                continue
            b.need(identity["tensor_impl"] != other["tensor_impl"], "distinct current real TensorImpls")
            shares = identity["storage_impl"] == other["storage_impl"]
            b.need((node[27] == item["storage"]) == shares and (node[28] == item["version"]) == shares,
                   "exact actual shared Storage and Version topology")
            b.need((identity["storage_pointer"] == other["storage_pointer"]) == shares, "all actual storage-address equality relationships")
        origin = index
        if detached_from is not None:
            b.need(operation == 0 and not parents and save_parent is None and not expected["snapshot"]["requires_grad"], "detach is a history-free alias")
            parent = self.known[detached_from]
            b.need((node[27], node[28]) == (parent["storage"], parent["version"]), "detach shares exact source resources")
            origin = parent["origin"]
        else:
            b.need(all(node[27] != self.known[n]["storage"] and node[28] != self.known[n]["version"] for n in active), "independent non-alias allocation")
        self.known[name] = dict(index=index, incarnation=node[40], origin=origin, storage=node[27], version=node[28],
            storage_offset=m.row(2, node[27])[2], token=node[24], public=token is not None, expected=expected, operation=operation)
        if parents:
            self.edges[name] = tuple(parents)
        if save_parent is not None:
            b.need((operation == 51 and parents == (save_parent,)) or (operation == 3 and parents[1] == save_parent), "exact Saved operand")
            field = 35 if operation == 51 else 36
            saved_token = node[field]
            parent = self.known[save_parent]
            snap = parent["expected"]["snapshot"]
            b.need(saved_token > 0 and saved_token >> 24 & 255 == 5 and all(saved_token != row["token"] for row in self.saved.values()), "actual independent Saved row")
            self.saved[name] = dict(token=saved_token, field=field, parent=save_parent, captured_version=snap["version"],
                offset=snap["offset"] * snap["element_bytes"], available=len(bytes.fromhex(snap["physical_hex"])) - snap["offset"] * snap["element_bytes"])
        if operation == 3 and node[72] == 0:
            # The complete original F32 record calls binary_saved_bind. Its
            # additional32-byte Buffer preserves the Saved-right descriptor
            # incarnation, in addition to the independent Saved resource row.
            buffer = node[73]
            row = m.row(6, buffer)
            storage = row[2]
            sr = m.row(2, storage)
            b.need(node[74] == (1 << 63) + sr[2] and sr[3:5] == (32, 32), "entire F32 Saved operand support allocation")
            self.known[name]["binary_saved"] = dict(buffer=buffer, storage=storage, offset=sr[2], pointer=node[74], parent=save_parent)
        self.register_workspace(m, name, node)
        return self.known[name]


    def register_workspace(self, memory, name, node):
        item = self.known[name]
        snapshot = item["expected"]["snapshot"]
        eager = (node[72] == 0 and snapshot["requires_grad"]
                 and item["operation"] in (3, 6, 51))
        if not eager:
            b.need(node[20] == node[32] == 0,
                   "these exact factory/enable, detach and private-gradient routes have no eager F32 work")
            return
        size = 4 * snapshot["numel"]
        token = node[32]
        b.need(token > 0 and token >> 24 & 255 == 6,
               "actual independently owned original work Buffer")
        buffer = memory.row(6, token)
        storage = buffer[2]
        row = memory.row(2, storage)
        b.need(buffer == (token >> 32, 1, storage, 1, 0, 0, 0, 0),
               "all eight original eager work Buffer words")
        b.need(row == (storage >> 32, 1, row[2], size, (size + 15) & ~15, 1, 1, 0),
               "all eight original eager work Storage words")
        b.need(node[20] == (1 << 63) + row[2],
               "work pointer derived from independent Storage row, never data projection")
        b.need(all(storage != self.known[n]["storage"] for n in self.active()),
               "eager workspace is independent of every current Tensor data Storage")
        b.need(all(token != w["buffer"] and storage != w["storage"]
                   for w in self.workspaces.values()),
               "distinct original eager work allocations")
        start = memory.start + row[2]
        b.need(0 <= start <= len(memory.raw) - row[4]
               and memory.raw[start:start + size] == bytes(size),
               "entire original alloc zero fill and bounded aligned extent")
        self.workspaces[name] = dict(buffer=token, storage=storage, offset=row[2],
            size=size, capacity=(size + 15) & ~15, pointer=node[20], live=True)

    def after_backward(self, target):
        # F32 legacy partial_mark/history_push marks only differentiable edges.
        # Its success epilogue clears incoming/cache state, but retains epoch21.
        if self.known[target]["expected"]["snapshot"]["dtype"] != "torch.float32":
            return
        self.backward_epoch += 1
        visited = set()
        pending = [target]
        while pending:
            name = pending.pop()
            if name in visited:
                continue
            item = self.known[name]
            b.need(item["expected"]["snapshot"]["requires_grad"],
                   "every original visited gradient edge is differentiable")
            visited.add(name)
            pending.extend(parent for parent in self.edges.get(name, ())
                           if self.known[parent]["expected"]["snapshot"]["requires_grad"])
        for name in visited:
            self.known[name]["backward_epoch"] = self.backward_epoch
            if name in self.workspaces:
                self.workspaces[name]["live"] = False
        # A released Buffer's Storage may still be the actual private gradient's
        # independently checked data Storage. The full final table census decides
        # its reference count; no unconditional Storage deletion is assumed.

    def workspace_rows(self, n, raw, memory, active, expected, label):
        n.check("complete original F32 successful-backward epoch " + label,
                memory.q(24), self.backward_epoch)
        for name, work in self.workspaces.items():
            if name not in active or not work["live"]:
                b.need(work["buffer"] not in live_rows(memory, 6),
                       "released work Buffer capability is absent")
                continue
            token, storage = work["buffer"], work["storage"]
            b.need(token not in expected[6] and storage not in expected[2]
                   and all(storage != self.known[k]["storage"] for k in active),
                   "one independent current eager work allocation")
            expected[6][token] = (token >> 32, 1, storage, 1, 0, 0, 0, 0)
            expected[2][storage] = (storage >> 32, 1, work["offset"],
                work["size"], work["capacity"], 1, 1, 0)
            start = memory.start + work["offset"]
            n.check("all unvisited original eager workspace bytes " + label + "/" + name,
                    raw[start:start + work["size"]], bytes(work["size"]))

    def bind(self, owner, gradient):
        b.need(owner in self.known and (gradient is None or gradient in self.known), "complete independent gradient relation")
        self.bindings[owner] = gradient

    def update(self, name, expected):
        validate_value(expected)
        b.need(self.known[name]["expected"]["identity"] == expected["identity"], "all four actual identity fields of same object")
        self.known[name]["expected"] = expected

    def publish(self, name, token):
        item = self.known[name]
        b.need(not item["public"] and token > 0 and token != item["token"], "fresh publication of an actual private gradient")
        item["token"], item["public"] = token, True

    def drop(self, name):
        b.need(self.known[name]["public"], "one actual public capability release")
        self.known[name]["public"] = False

    def observe(self, n, label):
        raw = n.s.owner()["bytes"]
        m = self.Memory(raw)
        active = self.active()
        expected = {k: dict(rows) for k, rows in self.support.items()}
        if not self.known and m.q(8) == 1 and m.q(4096) == 0:
            b.need(raw == self.initial and all(m.q(4096 + i * 8) == m.q(6144 + i * 8) == 0 for i in range(256)), "complete initial Owner and every page pointer unchanged")
            pages = set()
        else:
            pages, _ = page_rows(m, expected)
        self.workspace_rows(n, raw, m, active, expected, label)
        incoming = {name: 0 for name in self.known}
        gradients = dict(incoming)
        binary_incoming = dict(incoming)
        storage_refs, version_refs = {}, {}
        for child, parents in self.edges.items():
            if child in active:
                for parent in parents:
                    incoming[parent] += 1
        for owner, gradient in self.bindings.items():
            if owner in active and gradient is not None:
                gradients[gradient] += 1
        for child in active:
            extra = self.known[child].get("binary_saved")
            if extra is not None:
                parent = self.known[extra["parent"]]
                binary_incoming[extra["parent"]] += 1
                token, storage = extra["buffer"], extra["storage"]
                expected[6][token] = (token >> 32, 1, storage, 1, 0, 0, 0, 0)
                expected[2][storage] = (storage >> 32, 1, extra["offset"], 32, 32, 1, 1, 0)
                actual = struct.unpack_from("<4Q", raw, m.start + extra["offset"])
                n.check("all four original F32 Saved descriptor words " + label + "/" + child,
                        actual, (0, 0, parent["index"], parent["incarnation"]))
        for name in active:
            item = self.known[name]
            storage_refs[item["storage"]] = storage_refs.get(item["storage"], 0) + 1
            version_refs[item["version"]] = version_refs.get(item["version"], 0) + 1
        for child, row in self.saved.items():
            if child in active:
                parent = self.known[row["parent"]]
                token = row["token"]
                expected[5][token] = (token >> 32, 1, parent["storage"], parent["version"], row["captured_version"], row["offset"], row["available"], 0)
                storage_refs[parent["storage"]] = storage_refs.get(parent["storage"], 0) + 1
                version_refs[parent["version"]] = version_refs.get(parent["version"], 0) + 1
        descriptors = {}
        for name, item in self.known.items():
            node = indexed(m, item["index"])
            if name not in active:
                n.check("complete inactive descriptor " + label + "/" + name, node[38], 0)
                if item["storage"] not in storage_refs:
                    b.need(item["storage"] not in live_rows(m, 2), "complete unreferenced Storage reclaimed")
                if item["version"] not in version_refs:
                    b.need(item["version"] not in live_rows(m, 3), "complete unreferenced Version reclaimed")
                continue
            item_value = item["expected"]
            s, p = item_value["snapshot"], item_value["properties"]
            rank, width = len(s["shape"]), s["element_bytes"]
            offset, size = s["offset"] * width, len(bytes.fromhex(s["physical_hex"]))
            n.check("entire actual snapshot " + label + "/" + name, geometry(m, node, item["operation"]), s)
            b.need(item["storage"] not in pages, "data not descriptor-page Storage")
            words = [0] * 84
            words[:3] = [rank, s["numel"], (1 << 63) + item["storage_offset"] + offset]
            words[4], words[5], words[8] = int(s["requires_grad"]), item["operation"], item["origin"]
            if name in self.edges:
                parents = self.edges[name]
                words[6] = self.known[parents[0]]["index"]
                words[9] = int(self.known[parents[0]]["expected"]["snapshot"]["requires_grad"])
                if len(parents) == 2:
                    words[7] = self.known[parents[1]]["index"]
                    words[10] = int(self.known[parents[1]]["expected"]["snapshot"]["requires_grad"])
            words[11] = incoming[name] if item["operation"] == 0 and s["requires_grad"] else 0
            words[12:16], words[16:20] = s["shape"] + [0] * (4 - rank), s["strides"] + [0] * (4 - rank)
            words[24:31] = [item["token"], int(item["public"]), incoming[name] + gradients[name] + binary_incoming[name], item["storage"], item["version"], offset, 1]
            words[38], words[40], words[50], words[72] = 1, item["incarnation"], gradients[name], next(k for k in DTYPE if DTYPE[k] == s["dtype"])
            words[21] = item.get("backward_epoch", 0)
            work = self.workspaces.get(name)
            if work is not None and work["live"]:
                words[20], words[32] = work["pointer"], work["buffer"]
            words[75] = binary_incoming[name]
            if "binary_saved" in item:
                words[73], words[74] = item["binary_saved"]["buffer"], item["binary_saved"]["pointer"]
            if name in self.saved:
                row = self.saved[name]
                words[row["field"]] = row["token"]
            gradient = self.bindings.get(name)
            if gradient is not None:
                target = self.known[gradient]
                words[45], words[48], words[49] = 1, target["index"], target["incarnation"]
            n.check("all84 independent descriptor words " + label + "/" + name, list(node), words)
            storage = (item["storage"] >> 32, 1, item["storage_offset"], size, (size + 15) & ~15, storage_refs[item["storage"]], 1, 0)
            version = (item["version"] >> 32, 1, s["version"], version_refs[item["version"]], 0, 0, 0, 0)
            for kind, token, row in ((2, item["storage"], storage), (3, item["version"], version)):
                b.need(token not in expected[kind] or expected[kind][token] == row, "all shared resource fields agree")
                expected[kind][token] = row
            token = item["token"]
            expected[1][token] = (token >> 32, 1, item["storage"], item["version"], offset, size - offset, item["index"], int(p["retains_grad"]))
            descriptors[name] = words
        for kind in range(1, 9):
            n.check("complete table%d inventory " % kind + label, live_rows(m, kind), expected[kind])
        n.check("audit after all independent Owner predicates " + label, n.one(53)["value"], 1)
        record = dict(label=label, owner_sha256=b.sha(raw), descriptors=descriptors,
            complete_live_rows={str(k): {str(t): list(row) for t, row in rows.items()} for k, rows in expected.items()})
        self.observations.append(record)
        return record

    def finish(self, n):
        m = self.Memory(n.s.owner()["bytes"])
        expected = {k: {} for k in range(1, 9)}
        page_rows(m, expected)
        for kind in range(1, 9):
            n.check("all objects reclaimed except exact descriptor support%d" % kind, live_rows(m, kind), expected[kind])
        for name, item in self.known.items():
            n.check("all declared descriptor lifetimes closed " + name, indexed(m, item["index"])[38], 0)
        return dict(all84_words_and_all8_tables_checked=True, all_actual_shared_and_Saved_references_checked=True,
            all_objects_reclaimed=True, observations=self.observations)
