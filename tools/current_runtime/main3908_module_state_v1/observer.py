"""Whole-Owner observation and the unchanged existing mutation-only predicate."""
import itertools
import math
import struct
import hashlib
from pathlib import Path
import types
HERE = Path(__file__).resolve().parent
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "745044ba302f6ca8e5666eb851eb5412b3a1e75db1291b2972aece992a90372a":
    raise ValueError("complete state-copy common source")
C = types.ModuleType("state_copy_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


base = None
s = C


def initialize(inputs, spec):
    global base
    pin = spec["dependencies"]["memory_observer"]
    base = inputs.module(C.relative(C.ROOT, pin["path"]), pin, "state_copy_original_memory")
    return base


class Memory:
    """Use original bounded row/node/storage readers for tracked or noAD tensors.

    The original noAD-only Memory.tensor method is not weakened or invoked.
    Every descriptor and all other Owner bytes are covered by mutation_only.
    """
    def __init__(self, raw):
        C.need(base is not None, "original Memory reader initialized")
        self.original = base.Memory(raw)
        self.raw, self.slots, self.start = raw, self.original.slots, self.original.start

    def q(self, at):
        return self.original.q(at)

    def row(self, kind, token):
        return self.original.row(kind, token)

    def node(self, index):
        return self.original.node(index)

    def storage(self, token):
        return self.original.storage(token)

    def tensor(self, token):
        public = self.row(1, token)
        index = public[6]
        node = self.node(index)
        C.need(node[24] == token and node[25] > 0 and node[30] == node[38] == 1,
               "real public Tensor and live complete descriptor")
        rank, count, dtype = node[0], node[1], node[72]
        C.need(rank <= 4 and dtype in base.WIDTH, "explicit bounded state-copy rank and dtype")
        shape, strides = list(node[12:12+rank]), list(node[16:16+rank])
        C.need(math.prod(shape) == count and node[4] in (0, 1),
               "complete shape count and public requires-grad bit")
        storage, physical = self.storage(node[27])
        version = self.row(3, node[28])
        width = base.WIDTH[dtype]
        C.need(node[29] % width == 0 and node[29] <= len(physical),
               "aligned complete Storage offset")
        offset = node[29] // width
        logical = bytearray()
        for coordinates in itertools.product(*(range(size) for size in shape)):
            at = width * (offset + sum(i * stride for i, stride in zip(coordinates, strides)))
            C.need(0 <= at <= len(physical) - width, "each logical word lies in actual Storage")
            logical.extend(physical[at:at + width])
        return {"token": token, "node": index, "descriptor_words": list(node),
                "public_row": list(public), "storage_row": list(storage),
                "version_row": list(version), "dtype": dtype, "rank": rank,
                "shape": shape, "strides": strides, "numel": count, "offset": offset,
                "width": width, "logical_hex": logical.hex(), "physical_hex": physical.hex(),
                "storage": node[27], "version_handle": node[28], "version": version[2],
                "requires_grad": bool(node[4]), "operation_kind": node[3],
                "history_word": node[5], "storage_bytes": len(physical),
                "is_view": bool(node[51])}

    def empty_public_and_graph(self):
        C.need(self.original.live_tensor_count() == 0, "no remaining live public Tensor")
        live = []
        for index in range(1, self.q(8)):
            node = self.node(index)
            if node[30]:
                live.append(index)
        C.need(not live, "all ordinary and AD descriptor lifetimes closed")
        return {"live_tensor_slots": 0, "live_descriptors": live}


def mutation_only(observer, before, after, handle, physical, version):
    tensor = before.tensor(handle)
    expected = bytearray(before.raw)
    storage, old = before.storage(tensor["storage"])
    s.need(len(old) == len(physical) == storage[3], "same entire physical Storage extent")
    start = before.start + storage[2]
    expected[start:start + len(physical)] = physical
    at = observer.base.BASE + 128 + (2 * before.slots + (tensor["version_handle"] & 0xffffff) - 1) * 64 + 16
    struct.pack_into("<Q", expected, at, version)
    s.need(bytes(expected) == after.raw, "whole fill Owner changes only destination data and one shared Version word")

