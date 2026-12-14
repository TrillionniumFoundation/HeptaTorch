#!/usr/bin/env python3
"""Separate strict-leaf Owner decoder. Memory.tensor remains the frozen noAD method."""
import itertools
import math
import struct
from observer import Memory as BaseMemory, need, WIDTH, TAG, UNION_TAG, GEOMETRY_MAGIC

LEAF_ZERO_WORDS = (3, 5, 6, 7, 9, 10, 11, 20, 21, 22, 23, 26, 31, 32, 33, 34, 35, 36, 37, 39, 41, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83)


class Memory(BaseMemory):
    def strict_leaf(self, token):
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
        need(dtype in (0, 4, 5, 6) and node[4] == 1 and node[8] == index,
             "strict floating leaf requires grad and owns its root descriptor")
        need(all(node[word] == 0 for word in LEAF_ZERO_WORDS),
             "all 61 frozen history, view and AD-edge fields are zero")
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
                    requires_grad=True, is_view=False)
