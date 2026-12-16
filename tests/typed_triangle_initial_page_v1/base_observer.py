"""Independent whole-Owner reader for CPU noAD Tensor views of rank 0..64.

The byte decoder never calls a HIA function or imports Torch. Public permission
and internal ownership are separate: a retained root has a real Tensor row but
its descriptor's public count is zero after the user's handle was released.
"""
import collections
import hashlib
import importlib.util
import itertools
import math
from pathlib import Path
import struct

BASE_READER = Path(__file__).resolve().parents[1] / "rankn_tensor/observer.py"
BASE_SHA = "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"
if hashlib.sha256(BASE_READER.read_bytes()).hexdigest() != BASE_SHA:
    raise AssertionError("original physical row/arena decoder changed")
spec = importlib.util.spec_from_file_location("views_frozen_owner_rows", BASE_READER)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
need, WIDTH = base.need, base.WIDTH


class Memory(base.Memory):
    def tensor(self, token, *, require_public=True, inspect_base=True):
        row = self.row(1, token)
        index = row[6]
        node = self.node(index)
        need(node[24] == token and node[30] == node[38] == 1 and node[40] > 0,
             "Tensor row binds live descriptor and incarnation")
        need(node[25] in (0, 1), "matrix uses one or zero public references")
        if require_public:
            need(node[25] == 1, "released public Tensor handle is inaccessible")
        need(row[2:5] == (node[27], node[28], node[29]),
             "public row names the descriptor's real Storage, Version and offset")
        rank, count, dtype = node[0], node[1], node[72]
        need(rank <= 64 and dtype in WIDTH, "six declared CPU dtypes and rank bound")
        need(node[3] == node[4] == node[5] == node[77] == 0,
             "noAD operation/history and cleared reference-audit scratch")
        geometry_hold = geometry_bytes = geometry_storage = 0
        if rank <= 4:
            shape = list(node[12:12 + rank])
            strides = list(node[16:16 + rank])
        else:
            need(node[12] == base.UNION_TAG and node[15:20] == (index, node[40], rank, 0, 0),
                 "private geometry union binds descriptor, incarnation and rank")
            geometry_hold, geometry_bytes = node[13:15]
            need(geometry_bytes == 64 + 16 * rank, "exact private geometry extent")
            hold = self.row(6, geometry_hold)
            need(hold[3:] == (1, 4, index, node[40], geometry_bytes), "geometry hold reverse owner")
            geometry_storage = hold[2]
            storage, raw_geometry = self.storage(geometry_storage)
            need(storage[3] == geometry_bytes and storage[5] == storage[6] == 1 and storage[7] == 0,
                 "exclusive unexpired geometry Storage")
            words = struct.unpack("<" + "Q" * (geometry_bytes // 8), raw_geometry)
            need(words[:8] == (base.GEOMETRY_MAGIC, 1, rank, index, node[40], count, geometry_bytes, 0),
                 "complete geometry header binds its live descriptor")
            shape, strides = list(words[8:8 + rank]), list(words[8 + rank:])
        need(math.prod(shape) == count, "independent logical element count")
        storage, physical = self.storage(node[27])
        version = self.row(3, node[28])
        width = WIDTH[dtype]
        need(row[5] == max(len(physical) - node[29], 0) and row[7] == 0,
             "exact Tensor row span and absent retained-gradient/temporary-root flags")
        need(storage[4] >= storage[3] and self.start + storage[2] + storage[4] <= len(self.raw)
             and storage[6:] == (1, 0), "complete data Storage capacity, implicit weak reference and unexpired state")
        need(version[3] > 0 and version[4:] == (0, 0, 0, 0),
             "live Version owns references and has no unrelated state")
        need(node[29] % width == 0 and len(physical) % width == 0, "element-aligned Storage and offset")
        offset = node[29] // width
        logical = bytearray()
        if count:
            for coordinates in itertools.product(*(range(size) for size in shape)):
                at = width * (offset + sum(i * step for i, step in zip(coordinates, strides)))
                need(0 <= at <= len(physical) - width, "every logical address is inside actual Storage")
                logical.extend(physical[at:at + width])
        is_view = node[51] == 1
        need(node[51] in (0, 1), "literal is_view flag")
        base_handle = base_node = base_incarnation = 0
        if is_view:
            need(node[83] == 1 and node[75] == node[26] == 0,
                 "true view owns one flattened root edge and has no children")
            base_node, base_incarnation = node[80:82]
            root = self.node(base_node)
            need(root[40] == base_incarnation < node[40] and root[30] == root[38] == 1,
                 "base edge binds older live root incarnation")
            need(root[51] == 0 and root[80:84] == (0, 0, 0, 0), "base chain is flattened to nonview root")
            need(root[72] == dtype and root[27:29] == node[27:29],
                 "view and root share exact dtype, Storage and Version identities")
            need(root[75] > 0 and root[26] >= root[75] and root[77] == 0,
                 "root retains its child edges with cleared audit scratch")
            need(node[82] <= version[2], "view's Version snapshot is not from the future")
            base_handle = root[24]
            if inspect_base:
                decoded_root = self.tensor(base_handle, require_public=False, inspect_base=False)
                need(decoded_root["node"] == base_node and not decoded_root["is_view"],
                     "diagnostic base handle binds the actual physical root")
        else:
            need(node[80:84] == (0, 0, 0, 0), "nonview has no base edge or snapshot")
        # rankn_make_descriptor constructs self-addressed noAD descriptors;
        # the retained true-root edge lives separately in words 80..83.
        # Derive every remaining word, including cleared temporary roots (39),
        # gradients, saved operands, unused inline axes, and audit scratch.
        expected = [0] * 84
        expected[0:3] = (rank, count, base.TAG + storage[2] + node[29])
        expected[8] = index
        if rank <= 4:
            expected[12:12 + rank] = shape
            expected[16:16 + rank] = strides
        else:
            expected[12:20] = (base.UNION_TAG, geometry_hold, geometry_bytes, index, node[40], rank, 0, 0)
        expected[24:31] = (token, node[25], node[26], node[27], node[28], node[29], 1)
        expected[38], expected[40], expected[51], expected[72], expected[75] = 1, node[40], int(is_view), dtype, node[75]
        expected[80:84] = (base_node, base_incarnation, node[82], int(is_view))
        need(tuple(expected) == node, "all 84 exact rank-N noAD descriptor words")
        return dict(token=token, node=index, incarnation=node[40], dtype=dtype, rank=rank,
                    shape=shape, strides=strides, numel=count, offset=offset, width=width,
                    logical_hex=logical.hex(), physical_hex=physical.hex(), storage_bytes=len(physical),
                    storage=node[27], version_handle=node[28], version=version[2],
                    storage_references=storage[5], version_references=version[3],
                    geometry_hold=geometry_hold, geometry_bytes=geometry_bytes, geometry_storage=geometry_storage,
                    requires_grad=False, is_view=is_view, base_handle=base_handle, base_node=base_node,
                    base_incarnation=base_incarnation, public_count=node[25], internal_references=node[26],
                    view_children=node[75], version_snapshot=node[82])

    def owned_tokens(self):
        return list(self.live_rows(1))

    def live_rows(self, kind):
        need(type(kind) is int and 1 <= kind <= 8, "declared Owner table kind")
        rows = {}
        for slot in range(self.slots):
            at = base.BASE + 128 + ((kind - 1) * self.slots + slot) * 64
            row = struct.unpack_from("<8Q", self.raw, at)
            need(row[1] in (0, 1), "complete Owner row state domain")
            if row[1]:
                need(0 < row[0] <= 0xffffffff, "live Owner generation domain")
                rows[(row[0] << 32) | (kind << 24) | (slot + 1)] = row
        return rows

    def descriptor_pages(self):
        """The exact permanent page pairs allowed after all tensors die."""
        next_node = self.q(8)
        need(0 <= next_node <= 65536, "descriptor directory capacity")
        storages, buffers = set(), set()
        for page_index in range((next_node + 255) // 256):
            page = self.q(4096 + page_index * 8)
            buffer = self.q(6144 + page_index * 8)
            if next_node == 1 and page_index == 0 and page == 0 and buffer == 0:
                continue
            need(page & base.TAG, "live descriptor page is an Owner-relative address")
            buffer_row = self.row(6, buffer)
            storage = buffer_row[2]
            storage_row, physical = self.storage(storage)
            need(buffer_row[3:] == (1, 0, 0, 0, 0)
                 and storage_row[2:] == (page & (base.TAG - 1), 172032, 172032, 1, 1, 0)
                 and len(physical) == 172032, "exact permanent descriptor-page Buffer/Storage pair")
            need(storage not in storages and buffer not in buffers, "unique descriptor-page ownership")
            storages.add(storage)
            buffers.add(buffer)
        return storages, buffers

    def population(self, owned, public):
        """Exact matrix population, including roots retained without permission."""
        need(set(self.owned_tokens()) == set(owned) and len(owned) == len(set(owned))
             and len(public) == len(set(public)),
             "complete live Tensor row population")
        tensors = {token: self.tensor(token, require_public=False) for token in owned}
        need({h for h, value in tensors.items() if value["public_count"]} == set(public),
             "exact public access population")
        storage_counts = collections.Counter(t["storage"] for t in tensors.values())
        version_counts = collections.Counter(t["version_handle"] for t in tensors.values())
        children = collections.Counter(t["base_handle"] for t in tensors.values() if t["is_view"])
        for token, tensor in tensors.items():
            need(tensor["storage_references"] == storage_counts[tensor["storage"]]
                 and tensor["version_references"] == version_counts[tensor["version_handle"]],
                 "exact data Storage and Version ownership, including privately retained root")
            need(tensor["internal_references"] == tensor["view_children"] == children[token],
                 "exact noAD flattened root-edge census")
        expected_holds = {t["geometry_hold"]: t["node"] for t in tensors.values() if t["rank"] > 4}
        need(self.geometry_holds() == expected_holds, "exact private geometry population")
        geometry_storages = [t["geometry_storage"] for t in tensors.values() if t["rank"] > 4]
        need(len(set(geometry_storages)) == len(geometry_storages)
             and not set(geometry_storages).intersection(storage_counts), "private geometry never aliases data or another geometry")
        page_storages, page_buffers = self.descriptor_pages()
        tensor_storages = set(storage_counts) | set(geometry_storages)
        need(not page_storages.intersection(tensor_storages) and not page_buffers.intersection(expected_holds),
             "descriptor page pairs do not alias Tensor resources")
        need(set(self.live_rows(2)) == tensor_storages | page_storages,
             "all live Storage rows have exact data, geometry or permanent page owners")
        need(set(self.live_rows(3)) == set(version_counts), "no orphan Version rows")
        need(set(self.live_rows(6)) == set(expected_holds) | page_buffers, "no orphan Buffer/geometry holds")
        for kind in (4, 5, 7, 8):
            need(not self.live_rows(kind), "no undeclared weak, saved, Generator or event rows")
        if not owned:
            for index in range(1, self.q(8)):
                node = self.node(index)
                need(node[25] == node[26] == node[30] == node[38] == node[39] == node[75] == node[83] == 0,
                     "all released descriptors, public references and root edges are reclaimed")
        return tensors


def source_witness(memory, token):
    """All source-owned bytes, including counts; callers apply explicit deltas."""
    row = memory.row(1, token)
    node = memory.node(row[6])
    storage, physical = memory.storage(node[27])
    geometry = None
    if node[0] > 4:
        hold = memory.row(6, node[13])
        geometry = hold, memory.storage(hold[2])
    return dict(row=row, node=node, storage=storage, physical=physical,
                version=memory.row(3, node[28]), geometry=geometry)


def unchanged_source(before, after, added_views):
    need(type(added_views) is int and added_views >= 0, "nonnegative exact newly retained view count")
    expected = dict(before)
    node, storage, version = list(before["node"]), list(before["storage"]), list(before["version"])
    node[26] += added_views
    node[75] += added_views
    storage[5] += added_views
    version[3] += added_views
    expected.update(node=tuple(node), storage=tuple(storage), version=tuple(version))
    need(expected == after, "every source-owned byte unchanged except exact view ownership increments")
