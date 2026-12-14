#!/usr/bin/env python3
"""Independent complete Owner decoder for exact1565 AD views and their private base.

The original noAD Memory.tensor and strict-leaf reader are inherited unchanged.
No HIA helper is interpreted and no native value supplies a numerical oracle.
"""
import itertools
import math
import struct
from observer import need, WIDTH, TAG, UNION_TAG, GEOMETRY_MAGIC
from leaf_observer import Memory as LeafMemory

BASE_ZERO_WORDS = (3, 5, 6, 7, 9, 10, 20, 21, 22, 23, 31, 32, 33, 34, 35, 36, 37, 39, 41, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 73, 74, 76, 78, 79, 80, 81, 82, 83,)
VIEW_ZERO_WORDS = (3, 7, 10, 11, 20, 21, 22, 23, 26, 31, 32, 33, 34, 35, 36, 37, 39, 41, 43, 44, 45, 46, 47, 48, 49, 50, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 73, 74, 75, 76, 77, 78, 79,)

class Memory(LeafMemory):
    def _ad_layout(self, token):
        public = self.row(1, token)
        index = public[6]
        node = self.node(index)
        need(node[24] == token and node[25] in (0, 1) and node[30] == node[38] == 1,
             "real public Tensor owns a live descriptor")
        rank, count, dtype = node[0], node[1], node[72]
        need(5 <= rank <= 64 and dtype in (0, 4, 5, 6), "declared rank and dtype")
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
        need(node[4] == 1 and node[8] == index and node[40] != 0,
             "AD role has its real requires-grad word, own descriptor root and incarnation")
        need(public[2:5] == (node[27], node[28], node[29]),
             "public Storage, Version and byte offset bind the complete descriptor")
        need(node[2] == (TAG | (storage[2] + node[29])) and storage[7] == 0,
             "actual data pointer binds unexpired physical Storage and byte offset")
        need(version[3] > 0,
             "strict leaf holds the complete live shared Version role")
        return dict(token=token, node=index, incarnation=node[40], dtype=dtype, rank=rank,
                    shape=shape, strides=strides, numel=count, offset=offset,
                    width=width, logical_hex=logical.hex(), physical_hex=physical.hex(),
                    storage=node[27], version_handle=node[28], version=version[2],
                    storage_bytes=len(physical), storage_references=storage[5],
                    geometry_hold=geometry_hold, geometry_bytes=geometry_bytes,
                    requires_grad=True, is_view=bool(node[83]),
                    public_count=node[25], operation=node[5], descriptor=list(node))

    def node_offset(self, index):
        self.node(index)
        page = self.q(4096 + (index >> 8)*8)
        return self.start + (page & (TAG-1)) + (index & 255)*672

    def base(self, token, *, public=None):
        seen = self._ad_layout(token)
        node = seen['descriptor']
        need(all(node[word] == 0 for word in BASE_ZERO_WORDS),
             "all exact base-only zero fields and no gradient/history/view payload")
        need(node[53] == node[54] == 0, "base steady-state traversal scratch is clear")
        need(node[11] == node[75] and node[26] == node[11] + node[75],
             "independent graph edge and ViewInfo base retains sum exactly")
        need(node[75] < self.q(8) and node[77] < self.q(8),
             "bounded real base retain/scratch counts")
        if public is not None:
            need(type(public) is bool and node[25] == int(public), "exact base public wrapper lifetime")
        need(node[25] != 0 or node[26] != 0,
             "a private base remains live only while real references own it")
        seen.update(role='AD-base', graph_incoming=node[11],
                    total_incoming=node[26], viewinfo_incoming=node[75])
        return seen

    def view(self, token, *, base_public=None):
        seen = self._ad_layout(token)
        node = seen['descriptor']
        need(node[25] == 1 and all(node[word] == 0 for word in VIEW_ZERO_WORDS),
             "one public view wrapper and all exact unsupported view/gradient/scratch fields zero")
        need(node[5] == 44 and node[9] == node[51] == node[83] == 1,
             "real AsStrided op44 edge, differentiable view flag and ViewInfo record")
        need(node[6] == node[80] and node[6] != seen['node'],
             "graph parent and independently owned ViewInfo identify the same distinct base")
        base_node = self.node(node[80])
        base = self.base(base_node[24], public=base_public)
        need(base['node'] == node[80] and node[81] == base['incarnation'] < seen['incarnation'],
             "complete original base UID binds the older real descriptor")
        need((seen['dtype'], seen['storage'], seen['version_handle']) ==
             (base['dtype'], base['storage'], base['version_handle']),
             "view shares actual physical Storage and Version with the strict base")
        need(base['viewinfo_incoming'] > 0 and 0 <= node[82] <= seen['version'],
             "live base ownership and refreshable non-future attribute Version")
        seen.update(role='AD-view', base_node=base['node'], base_token=base['token'],
                    base_incarnation=base['incarnation'], attr_version=node[82],
                    graph_parent=node[6], graph_edge_live=node[9], viewinfo_live=node[83])
        return seen
