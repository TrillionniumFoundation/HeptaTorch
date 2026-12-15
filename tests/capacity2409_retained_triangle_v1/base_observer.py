"""Read-only, independent decoding of actual native child Owner bytes.

No HIA functions are interpreted and no native result is used as an oracle.
The decoder checks the public protocol's descriptor, Storage and geometry
ownership relationships, then enumerates logical addresses with Python ints.
"""
import itertools
import math
import struct

BASE = 139264
TAG = 1 << 63
WIDTH = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2, 7: 4}
UNION_TAG = 5931051888428469041
GEOMETRY_MAGIC = 5931051888428470065


def need(condition, description):
    if not condition:
        raise AssertionError(description)


class Memory:
    def __init__(self, raw):
        self.raw = raw
        need(len(raw) >= BASE + 128, "whole Owner header present")
        self.slots = self.q(BASE + 16)
        self.pool = self.q(BASE + 24)
        self.start = BASE + 144 + 552 * self.slots
        need(0 < self.slots <= 4096 and self.start + self.pool == len(raw), "complete Owner extent")

    def q(self, offset):
        need(0 <= offset <= len(self.raw)-8, "observer word stays inside actual Owner")
        return struct.unpack_from("<Q", self.raw, offset)[0]

    def row(self, kind, token):
        slot = token & 0xffffff
        need((token >> 24 & 255) == kind and 0 < slot <= self.slots, "typed slot identity")
        offset = BASE + 128 + ((kind-1)*self.slots + slot-1)*64
        row = struct.unpack_from("<8Q", self.raw, offset)
        need(row[0] == token >> 32 and row[1] == 1, "live generation matches public handle")
        return row

    def node(self, index):
        need(0 < index < self.q(8), "allocated descriptor index")
        page = self.q(4096 + (index >> 8)*8)
        need(page & TAG, "descriptor belongs to Owner arena")
        offset = self.start + (page & (TAG-1)) + (index & 255)*672
        need(offset <= len(self.raw)-672, "complete descriptor physical extent")
        return struct.unpack_from("<84Q", self.raw, offset)

    def storage(self, token):
        row = self.row(2, token)
        offset = self.start + row[2]
        need(row[5] > 0 and offset <= len(self.raw) and row[3] <= len(self.raw)-offset,
             "live Storage physical extent and strong ownership")
        return row, self.raw[offset:offset+row[3]]

    def geometry_holds(self):
        found = {}
        for slot in range(1, self.slots+1):
            offset = BASE + 128 + (5*self.slots + slot-1)*64
            row = struct.unpack_from("<8Q", self.raw, offset)
            if row[1] == 1 and row[3:5] == (1, 4):
                token = row[0] << 32 | 6 << 24 | slot
                node = self.node(row[5])
                need(node[0] > 4 and node[30] == 1 and node[13] == token,
                     "every geometry hold has a reverse live descriptor association")
                need(node[40] == row[6] and node[14] == row[7], "geometry incarnation and length")
                found[token] = row[5]
        return found

    def live_tensor_count(self):
        return sum(self.q(BASE+128+(slot-1)*64+8) == 1 for slot in range(1, self.slots+1))

    def tensor(self, token):
        public = self.row(1, token)
        index = public[6]
        node = self.node(index)
        need(node[24] == token and node[25] != 0 and node[30] == node[38] == 1,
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
        need(node[3] == node[4] == node[5] == node[51] == node[83] == 0,
             "noAD Tensor has no operation, requires-grad, history, view or base edge")
        return dict(token=token, node=index, incarnation=node[40], dtype=dtype, rank=rank,
                    shape=shape, strides=strides, numel=count, offset=offset,
                    width=width, logical_hex=logical.hex(), physical_hex=physical.hex(),
                    storage=node[27], version_handle=node[28], version=version[2],
                    storage_bytes=len(physical), storage_references=storage[5],
                    geometry_hold=geometry_hold, geometry_bytes=geometry_bytes,
                    requires_grad=False, is_view=False)
