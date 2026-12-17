"""Read complete native F32 direct-leaf AD ownership; no Tensor arithmetic model."""
import collections
import hashlib
import importlib.util
import itertools
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_views/observer.py"
ORIGINAL_SHA = "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881"
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
    raise ValueError("complete frozen geometry/Owner primitive decoder")
spec = importlib.util.spec_from_file_location("strided60015_owner_primitives", ORIGINAL)
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
if ORIGINAL.read_bytes() != raw:
    raise ValueError("complete primitive decoder unchanged during loading")
base, need = original.base, original.need
VALUES = ("dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes",
          "physical_hex", "logical_hex", "version")
FLAGS = ("is_view", "base_is_input", "requires_grad", "grad_fn", "is_leaf", "retains_grad")


def public_count(raw):
    if raw in (0, 1):
        return raw
    need(raw >> 32 == 1 and 2 <= (raw & 0xffffffff) <= 0xffffffff,
         "literal encoded public reference count without a surviving temporary root")
    return raw & 0xffffffff


class Memory(original.Memory):
    def tensor(self, token, *, require_public=True, inspect_base=True):
        row = self.row(1, token)
        index = row[6]
        node = self.node(index)
        need(node[24] == token and node[30] == node[38] == 1 and node[40] > 0,
             "actual live Tensor row binds its descriptor and incarnation")
        permission = public_count(node[25])
        need(not require_public or permission > 0, "released public handle is inaccessible")
        need(row[2:5] == (node[27], node[28], node[29]), "exact Tensor Storage/Version/offset binding")
        rank, count, dtype = node[0], node[1], node[72]
        need(5 <= rank <= 64 and dtype == 0, "explicit F32 high-rank decoder contract")
        need(node[12] == base.UNION_TAG and node[15:20] == (index, node[40], rank, 0, 0),
             "complete private geometry union binds descriptor, incarnation and rank")
        geometry_hold, geometry_bytes = node[13:15]
        need(geometry_bytes == 64 + 16 * rank, "exact private geometry byte extent")
        hold = self.row(6, geometry_hold)
        need(hold[3:] == (1, 4, index, node[40], geometry_bytes), "geometry hold reverse owner")
        geometry_storage = hold[2]
        geometry_row, geometry_raw = self.storage(geometry_storage)
        need(geometry_row[3] == geometry_bytes and geometry_row[5:] == (1, 1, 0),
             "exclusive and unexpired geometry Storage")
        words = struct.unpack("<" + "Q" * (geometry_bytes // 8), geometry_raw)
        need(words[:8] == (base.GEOMETRY_MAGIC, 1, rank, index, node[40], count, geometry_bytes, 0),
             "every geometry header word matches its actual owner")
        shape, strides = list(words[8:8 + rank]), list(words[8 + rank:])
        need(math.prod(shape) == count and all(0 <= step <= (1 << 63) - 1 for step in strides),
             "independently decoded complete nonnegative-stride geometry")
        storage, physical = self.storage(node[27])
        version = self.row(3, node[28])
        need(row[5] == max(len(physical) - node[29], 0) and row[7] in (0, 1),
             "entire Tensor span and exact original retained-row bit")
        need(row[7] == 0 or (node[4] == 1 and node[5] in (17, 44) and node[51] == int(node[5] == 44)),
             "only an exact live differentiable AsStrided view or clone carries the retained bit")
        need(storage[4] >= storage[3] and self.start + storage[2] + storage[4] <= len(self.raw)
             and storage[6:] == (1, 0), "entire data Storage capacity and unexpired state")
        need(version[3] > 0 and version[4:] == (0, 0, 0, 0), "exact live shared Version row")
        need(node[29] % 4 == len(physical) % 4 == 0, "F32-aligned offset and backing Storage")
        offset = node[29] // 4
        logical = bytearray()
        if count:
            for coordinates in itertools.product(*(range(size) for size in shape)):
                at = 4 * (offset + sum(i * step for i, step in zip(coordinates, strides)))
                need(0 <= at <= len(physical) - 4, "every observed logical address in complete physical Storage")
                logical.extend(physical[at:at + 4])
        need(node[4] in (0, 1) and node[51] in (0, 1), "literal autograd and view flags")
        requires, is_view = bool(node[4]), bool(node[51])
        is_clone = node[5] == 17
        parent = base_node = base_incarnation = base_handle = 0
        if is_view:
            parent = node[6]
            base_node, base_incarnation = node[80:82]
            root = self.node(base_node)
            need(requires and node[5] == 44 and parent != index and parent > 0 and node[7] == 0 and node[9] == 1,
                 "actual AsStrided graph operation and sole immediate parent edge")
            immediate = self.node(parent)
            need(immediate[40] < node[40] and immediate[30] == immediate[38] == immediate[4] == 1
                 and immediate[72] == dtype and immediate[27:29] == node[27:29],
                 "immediate graph parent is an older live AD Tensor with the same Storage/Version")
            need(parent == base_node or (immediate[51] == 1 and immediate[80:82] == node[80:82]),
                 "immediate graph parent has the same complete root incarnation")
            need(root[40] == base_incarnation < node[40] and root[30] == root[38] == root[4] == 1
                 and root[5] == root[51] == 0 and root[80:84] == (0, 0, 0, 0),
                 "view owns the actual older differentiable leaf incarnation")
            need(root[72] == dtype and root[27:29] == node[27:29] and node[82] <= version[2],
                 "native direct view shares exact Storage/Version with a nonfuture snapshot")
            need(node[83] == 1 and node[75] == node[11] == node[50] == 0 and node[26] <= 0xffffffff,
                 "view owns one root edge, no leaf gradient references, and bounded internal incoming edges")
            base_handle = root[24]
            if inspect_base:
                decoded = self.tensor(base_handle, require_public=False, inspect_base=False)
                need(decoded["node"] == base_node and decoded["requires_grad"] and not decoded["is_view"],
                     "base handle independently decodes to the original leaf")
        elif is_clone:
            parent = node[6]
            need(requires and 0 < parent < index and node[7] == 0 and node[9] == 1,
                 "clone has exactly one earlier differentiable graph parent")
            immediate = self.node(parent)
            need(immediate[30] == immediate[38] == immediate[4] == 1
                 and immediate[40] < node[40] and immediate[72] == dtype
                 and immediate[5] in (0, 17, 44) and immediate[51] == int(immediate[5] == 44),
                 "clone parent is an older live F32 leaf, clone, or AsStrided view")
            need(immediate[27] != node[27] and immediate[28] != node[28]
                 and node[80:84] == (0, 0, 0, 0) and node[11] == node[50] == node[75] == 0
                 and 0 <= node[26] <= 0xffffffff,
                 "clone has independent owners and its bounded incoming refs are exactly censused below")
            dense, span = True, 1
            if count > 1:
                for step, size in sorted((step, size) for size, step in zip(shape, strides) if size > 1):
                    dense = dense and step == span
                    span *= size
                dense = dense and span == count
            need(dense and offset == 0 and len(physical) == count * 4
                 and storage[5] == version[3] == 1 and count <= 4096,
                 "entire bounded dense clone backing and exact exclusive owners")
        else:
            need(node[5:8] == (0, 0, 0) and node[9] == 0 and node[80:84] == (0, 0, 0, 0),
                 "nonview descriptor has no graph operation or base edge")
        need(node[45] in (0, 1) and node[50] in (0, 1), "literal leaf-gradient binding and owned reference flags")
        if node[48]:
            need(requires and (node[5] == 0 or row[7] == 1) and node[45] == 1 and node[50] == 0,
                 "only a differentiable leaf or enabled retained nonleaf owns its first-order gradient")
            gradient = self.node(node[48])
            need(gradient[40] == node[49] and gradient[30] == gradient[38] == 1
                 and gradient[4] == gradient[5] == gradient[51] == 0 and gradient[50] == 1,
                 "leaf gradient edge binds the actual live gradient incarnation")
        else:
            need(node[45] == node[49] == 0, "absent gradient has no surviving binding flag or generation")
        need(((is_view or is_clone) and node[11] == node[50] == node[75] == 0)
             or (not (is_view or is_clone) and node[26] == node[11] + node[50] + node[75]),
             "nonleaf internal graph references are fully counted by population; leaf references retain their original equation")
        expected = [0] * 84
        expected[0:3] = (rank, count, base.TAG + storage[2] + node[29])
        expected[4:10] = (int(requires), 44 if is_view else 17 if is_clone else 0, parent, 0, index, int(is_view or is_clone))
        expected[11] = node[11]
        expected[12:20] = (base.UNION_TAG, geometry_hold, geometry_bytes, index, node[40], rank, 0, 0)
        expected[24:31] = (token, node[25], node[26], node[27], node[28], node[29], 1)
        expected[38], expected[40], expected[45] = 1, node[40], int(bool(node[48]))
        expected[48:52] = (node[48], node[49], node[50], int(is_view))
        expected[72], expected[75] = dtype, node[75]
        expected[80:84] = (base_node, base_incarnation, node[82], int(is_view))
        need(tuple(expected) == node, "every one of the 84 direct-leaf AD descriptor words")
        return dict(token=token, node=index, incarnation=node[40], dtype=dtype, rank=rank,
            shape=shape, strides=strides, numel=count, offset=offset, width=4,
            physical_hex=physical.hex(), logical_hex=logical.hex(), storage_bytes=len(physical),
            storage=node[27], version_handle=node[28], version=version[2],
            storage_references=storage[5], version_references=version[3],
            geometry_hold=geometry_hold, geometry_storage=geometry_storage, geometry_bytes=geometry_bytes,
            requires_grad=requires, is_view=is_view, is_clone=is_clone, retains_grad=bool(row[7]), base_handle=base_handle, base_node=base_node,
            base_incarnation=base_incarnation, public_count=permission, internal_references=node[26],
            graph_references=node[11], gradient_references=node[50], view_children=node[75],
            graph_parent_node=parent,
            version_snapshot=node[82], bound_gradient_node=node[48], bound_gradient_incarnation=node[49],
            descriptor_words=list(node), tensor_row_words=list(row), storage_row_words=list(storage),
            version_row_words=list(version), geometry_header_words=list(words[:8]))

    def population(self, owned, public, *, include_gradients=False):
        need(len(owned) == len(set(owned)) and len(public) == len(set(public)), "unique requested ownership population")
        owned = list(owned)
        if include_gradients:
            for token in list(owned):
                node = self.node(self.row(1, token)[6])
                if node[48]:
                    gradient = self.node(node[48])
                    need(gradient[40] == node[49], "full bound-gradient generation before population expansion")
                    if gradient[24] not in owned:
                        owned.append(gradient[24])
        need(set(self.owned_tokens()) == set(owned), "entire live Tensor row population, including private gradients")
        tensors = {token: self.tensor(token, require_public=False) for token in owned}
        need({token for token, value in tensors.items() if value["public_count"]} == set(public),
             "complete public permission population independent of private root and gradient retention")
        storages = collections.Counter(value["storage"] for value in tensors.values())
        versions = collections.Counter(value["version_handle"] for value in tensors.values())
        children = collections.Counter(value["base_node"] for value in tensors.values() if value["is_view"])
        graph = collections.Counter(value["graph_parent_node"] for value in tensors.values() if value["is_view"] or value["is_clone"])
        leaf_nodes = {value["node"] for value in tensors.values() if not value["is_view"] and not value["is_clone"]}
        leaf_graph = collections.Counter(value["graph_parent_node"] for value in tensors.values()
            if (value["is_view"] or value["is_clone"]) and value["graph_parent_node"] in leaf_nodes)
        gradients = collections.Counter(value["bound_gradient_node"] for value in tensors.values() if value["bound_gradient_node"])
        by_node = {value["node"]: value for value in tensors.values()}
        for value in tensors.values():
            node = value["node"]
            if value["is_view"]:
                need(value["graph_parent_node"] in by_node, "every immediate graph edge belongs to a complete live Tensor row")
                parent = by_node[value["graph_parent_node"]]
                need(parent["incarnation"] < value["incarnation"] and parent["requires_grad"]
                     and parent["storage"] == value["storage"] and parent["version_handle"] == value["version_handle"],
                     "complete independent graph edge and generation census")
            if value["is_clone"]:
                need(value["graph_parent_node"] in by_node, "clone parent owns a complete live Tensor row")
                parent = by_node[value["graph_parent_node"]]
                need(parent["incarnation"] < value["incarnation"] and parent["requires_grad"]
                     and parent["descriptor_words"][5] in (0, 17, 44)
                     and parent["shape"] == value["shape"] and parent["dtype"] == value["dtype"]
                     and parent["storage"] != value["storage"] and parent["version_handle"] != value["version_handle"],
                     "clone edge independently binds the complete parent geometry and independent owners")
            need(value["storage_references"] == storages[value["storage"]]
                 and value["version_references"] == versions[value["version_handle"]],
                 "every data Storage and Version reference counted from actual Tensor rows")
            need(value["view_children"] == children[node] and value["graph_references"] == leaf_graph[node]
                 and value["gradient_references"] == gradients[node]
                 and value["internal_references"] == children[node] + graph[node] + gradients[node],
                 "exact and independent root, graph and bound-gradient edge census")
            if value["bound_gradient_node"]:
                target = by_node[value["bound_gradient_node"]]
                need(target["incarnation"] == value["bound_gradient_incarnation"]
                     and target["shape"] == value["shape"] and target["dtype"] == value["dtype"],
                     "complete bound-gradient dtype, shape and live generation")
        holds = {value["geometry_hold"]: value["node"] for value in tensors.values()}
        need(self.geometry_holds() == holds, "entire private geometry owner population")
        geometry_storages = [value["geometry_storage"] for value in tensors.values()]
        need(len(set(geometry_storages)) == len(geometry_storages) and not set(geometry_storages) & set(storages),
             "each geometry Storage is exclusive and separate from every data Storage")
        page_storages, page_buffers = self.descriptor_pages()
        data_storages = set(storages) | set(geometry_storages)
        need(not page_storages & data_storages and not page_buffers & set(holds), "permanent descriptor pages do not alias Tensor resources")
        need(set(self.live_rows(2)) == data_storages | page_storages, "all Storage rows have declared complete owners")
        need(set(self.live_rows(3)) == set(versions), "no orphan Version rows")
        need(set(self.live_rows(6)) == set(holds) | page_buffers, "no surviving reduction scratch or orphan geometry holds")
        for kind in (4, 5, 7, 8):
            need(not self.live_rows(kind), "no unsupported weak, saved-tensor, Generator or event rows")
        if not owned:
            for index in range(1, self.q(8)):
                node = self.node(index)
                need(all(node[word] == 0 for word in (11, 25, 26, 30, 38, 39, 45, 48, 49, 50, 75, 83)),
                     "every public/private descriptor, graph edge, gradient and view edge reclaimed")
        return tensors

    def snapshot(self, token, leaf, *, require_public=True):
        value = self.tensor(token, require_public=require_public)
        root = self.tensor(leaf, require_public=False)
        row, _ = self.storage(value["storage"])
        pointer = base.TAG + row[2]
        result = {key: value[key] for key in VALUES}
        result.update(torch_dtype="torch.float32", shares_storage=value["storage"] == root["storage"],
            identity=dict(tensor_impl=value["node"], storage_impl=value["storage"], storage_data_ptr=pointer,
                tensor_data_ptr=pointer + value["offset"] * 4, version=value["version"],
                is_view=value["is_view"], base_is_input=value["base_node"] == root["node"],
                requires_grad=value["requires_grad"], grad_fn="AsStridedBackward0" if value["is_view"] else "CloneBackward0" if value["is_clone"] else None,
                is_leaf=not value["requires_grad"] or not (value["is_view"] or value["is_clone"]), retains_grad=value["retains_grad"],
                base_tensor_impl=value["base_node"] if value["is_view"] else None),
            native_identity={key: value[key] for key in ("token", "node", "incarnation", "version_handle",
                "public_count", "internal_references", "graph_references", "gradient_references",
                "view_children", "graph_parent_node", "base_handle", "base_incarnation", "version_snapshot", "geometry_hold",
                "geometry_bytes", "geometry_storage", "bound_gradient_node", "bound_gradient_incarnation")},
            native_complete_rows={key: value[key] for key in ("descriptor_words", "tensor_row_words", "storage_row_words",
                "version_row_words", "geometry_header_words")})
        return result

    def state(self, leaf, view, seed, owned, public):
        self.population(owned, public, include_gradients=True)
        leaf_value = self.snapshot(leaf, leaf, require_public=leaf in public)
        leaf_node = self.node(leaf_value["native_identity"]["node"])
        gradient = None if not leaf_node[48] else self.snapshot(self.node(leaf_node[48])[24], leaf, require_public=False)
        view_value = None if view is None else self.snapshot(view, leaf, require_public=view in public)
        seed_value = None if seed is None else self.snapshot(seed, leaf, require_public=seed in public)
        return dict(leaf=leaf_value, view=view_value, leaf_gradient=gradient, view_gradient=None, seed=seed_value,
            relationships=dict(view_base_is_leaf=False if view is None else view_value["identity"]["base_tensor_impl"] == leaf_value["identity"]["tensor_impl"],
                view_shares_storage=False if view is None else view_value["identity"]["storage_impl"] == leaf_value["identity"]["storage_impl"],
                view_and_leaf_version_equal=False if view is None else view_value["version"] == leaf_value["version"]))


def compare_state(actual, expected, prefix):
    """Compare observed bytes/geometry/Version/AD relationships with actual Torch."""
    differences = []
    def compare(path, left, right):
        if left != right:
            differences.append(dict(path=prefix + "." + path, native=left, torch=right))
    for name in ("leaf", "alias", "clone", "leaf_gradient", "clone_gradient", "seed"):
        left, right = actual[name], expected[name]
        compare(name + ".present", left is not None, right is not None)
        if left is None or right is None:
            continue
        for key in (*VALUES, "torch_dtype", "shares_storage"):
            compare(name + "." + key, left[key], right[key])
        for key in FLAGS:
            compare(name + ".identity." + key, left["identity"][key], right["identity"][key])
    for key, value in actual["relationships"].items():
        compare("relationships." + key, value, expected["relationships"][key])
    compare("complete_external_leaf_bytes", actual["leaf"]["physical_hex"], expected["external_leaf_hex"])
    if actual["seed"] is not None:
        compare("complete_external_seed_bytes", actual["seed"]["physical_hex"], expected["external_seed_hex"])
    return differences
