"""Record real Torch calls; replay only captured bytes and integer tensor metadata.

There is no sqrt, reciprocal, square, sign, floating-point reference algorithm,
or Torch import in this module. Replay consumes one actual recorded result for
each matching input entity. Layout operations only copy existing element bytes.
"""
import math
import struct
from types import SimpleNamespace

from observation_common import need, sha


WIDTH = {"torch.float32": 4, "torch.float64": 8, "torch.uint64": 8}
OPERATIONS = ("sqrt", "square", "reciprocal", "sign")
ENTITY_KEYS = {"dtype", "shape", "strides", "offset", "version", "numel", "element_size",
               "requires_grad", "is_leaf", "is_view", "physical", "logical"}


def metadata(tensor):
    return dict(dtype=str(tensor.dtype), shape=list(tensor.shape), strides=list(tensor.stride()),
                offset=tensor.storage_offset(), version=tensor._version, numel=tensor.numel(),
                element_size=tensor.element_size(), requires_grad=bool(tensor.requires_grad),
                is_leaf=bool(tensor.is_leaf), is_view=bool(tensor._is_view()))


def actual_entity(tensor, torch, blobs):
    record = metadata(tensor)
    need(record["dtype"] in WIDTH and record["element_size"] == WIDTH[record["dtype"]],
         "captured F32/F64 scalar width")
    physical = bytes(tensor.untyped_storage())
    logical = bytes(tensor.clone(memory_format=torch.contiguous_format).untyped_storage())
    need(len(logical) == record["numel"] * record["element_size"], "complete actual logical Torch storage")
    record.update(physical=blobs.put(physical), logical=blobs.put(logical))
    return record


class TorchRecorder:
    def __init__(self, torch, blobs, publish=None):
        self.real = torch
        self.blobs = blobs
        self.calls = []
        self.publish = publish

    def __getattr__(self, name):
        if name not in OPERATIONS:
            return getattr(self.real, name)

        def actual_call(tensor):
            before = actual_entity(tensor, self.real, self.blobs)
            result = getattr(self.real, name)(tensor)
            after = actual_entity(result, self.real, self.blobs)
            need(actual_entity(tensor, self.real, self.blobs) == before,
                 "actual Torch input entity unchanged by " + name)
            self.calls.append(dict(index=len(self.calls), operation=name, input=before, output=after,
                                   actual_Torch_executed=True, native_output_used_as_reference=False))
            if self.publish is not None:
                self.publish(self.calls[-1])
            return result
        return actual_call

    def finish(self):
        counts = {name: sum(row["operation"] == name for row in self.calls) for name in OPERATIONS}
        need(counts == dict(sqrt=285, square=1, reciprocal=1, sign=1),
             "all original279 matrix and existing extra Torch calls captured")
        return dict(schema="heptatorch.current-f64-tensor.actual-Torch-calls.v1", calls=self.calls,
                    call_count=len(self.calls), operation_counts=counts,
                    actual_Torch_executed=True, native_output_used_as_reference=False,
                    host_reference_values_computed=False)


class Storage:
    def __init__(self, raw, version=0):
        self.raw = bytearray(raw)
        self.version = version

    def __bytes__(self):
        return bytes(self.raw)

    def __len__(self):
        return len(self.raw)


class Tensor:
    def __init__(self, storage, shape, strides, offset, dtype, *, requires_grad=False,
                 is_leaf=True, is_view=False):
        self.storage = storage
        self.shape = tuple(shape)
        self.strides = tuple(strides)
        self.offset = offset
        self.dtype = dtype
        self.requires_grad = requires_grad
        self.is_leaf = is_leaf
        self.view_flag = is_view
        need(dtype in WIDTH and len(self.shape) == len(self.strides)
             and all(type(n) is int and n >= 0 for n in self.shape + self.strides)
             and type(offset) is int and 0 <= offset < 1 << 63, "literal tensor layout domain")
        if self.numel():
            end = offset + sum((size - 1) * stride for size, stride in zip(self.shape, self.strides))
            need((end + 1) * WIDTH[dtype] <= len(storage), "logical addresses remain in recorded physical storage")

    @property
    def _version(self):
        return self.storage.version

    def _is_view(self):
        need(type(self.view_flag) is bool, "dtype-view metadata is outside the original observed API scope")
        return self.view_flag

    def stride(self):
        return self.strides

    def storage_offset(self):
        return self.offset

    def numel(self):
        return math.prod(self.shape)

    def element_size(self):
        return WIDTH[self.dtype]

    def untyped_storage(self):
        return self.storage

    def logical(self):
        width = self.element_size()
        raw = self.storage.raw
        result = bytearray()
        for ordinal in range(self.numel()):
            remainder, element = ordinal, self.offset
            for size, stride in reversed(tuple(zip(self.shape, self.strides))):
                element += (remainder % size) * stride
                remainder //= size
            at = element * width
            need(0 <= at <= len(raw) - width, "complete logical byte address")
            result.extend(raw[at:at + width])
        return bytes(result)

    def clone(self, *, memory_format):
        need(memory_format == "recorded-contiguous-format", "only original contiguous byte-copy operation")
        stride, strides = 1, []
        for size in reversed(self.shape):
            strides.append(stride)
            stride *= max(1, size)
        return Tensor(Storage(self.logical()), self.shape, reversed(strides), 0, self.dtype)

    def view(self, dtype):
        need(dtype == "torch.uint64" and self.dtype == "torch.float64"
             and self.element_size() == WIDTH[dtype], "original integer bit-pattern view only")
        # The original script only assigns through this temporary bit view.
        # Do not invent Torch's dtype-view _is_view metadata when it is unobserved.
        return Tensor(self.storage, self.shape, self.strides, self.offset, dtype,
                      requires_grad=False, is_leaf=True, is_view=None)

    def __setitem__(self, index, word):
        need(self.dtype == "torch.uint64" and len(self.shape) == 1
             and type(index) is int and 0 <= index < self.shape[0]
             and type(word) is int and 0 <= word < 1 << 64,
             "original bounded uint64 replacement only")
        at = (self.offset + index * self.strides[0]) * 8
        self.storage.raw[at:at + 8] = struct.pack("<Q", word)
        self.storage.version += 1


def recorded_tensor(entity, blobs):
    need(set(entity) == ENTITY_KEYS and entity["dtype"] in ("torch.float32", "torch.float64")
         and type(entity["version"]) is int and entity["version"] >= 0
         and all(type(entity[key]) is bool for key in ("requires_grad", "is_leaf", "is_view")),
         "complete original Torch entity fields")
    physical, logical = blobs.get(entity["physical"]), blobs.get(entity["logical"])
    value = Tensor(Storage(physical, entity["version"]), entity["shape"], entity["strides"],
                   entity["offset"], entity["dtype"], requires_grad=entity["requires_grad"],
                   is_leaf=entity["is_leaf"], is_view=entity["is_view"])
    need(metadata(value) == {key: entity[key] for key in ENTITY_KEYS - {"physical", "logical"}}
         and value.logical() == logical, "integer layout reconstructs complete actual Torch bytes")
    return value


class ReplayTorch:
    contiguous_format = "recorded-contiguous-format"
    float64 = "torch.float64"
    float32 = "torch.float32"
    uint64 = "torch.uint64"

    def __init__(self, recorded, blobs, backend):
        need(recorded["schema"] == "heptatorch.current-f64-tensor.actual-Torch-calls.v1"
             and recorded["actual_Torch_executed"] is True
             and recorded["native_output_used_as_reference"] is False
             and recorded["host_reference_values_computed"] is False
             and recorded["call_count"] == len(recorded["calls"]) == 288
             and recorded["operation_counts"] == dict(sqrt=285, square=1, reciprocal=1, sign=1),
             "complete independent original Torch call census")
        self.recorded, self.blobs, self.backend = recorded, blobs, backend
        self.at = 0
        self.threads = backend["threads"]
        self.__version__ = backend["version"]
        self.version = SimpleNamespace(git_version=backend["git_version"])
        self.backends = SimpleNamespace(cpu=SimpleNamespace(get_cpu_capability=lambda: backend["capability"]))
        self.__config__ = SimpleNamespace(show=lambda: backend["config"])

    def set_num_threads(self, count):
        need(count == self.backend["threads"] == 1, "original one-thread reference metadata")
        self.threads = count

    def get_num_threads(self):
        return self.threads

    def frombuffer(self, raw, *, dtype):
        # Every original call owns a new bytearray(raw); no later external
        # buffer mutation exists in the frozen qualifier being replayed.
        need(type(raw) is bytearray and dtype in (self.float32, self.float64) and len(raw) % WIDTH[dtype] == 0,
             "literal F32/F64 byte buffer")
        return Tensor(Storage(raw), (len(raw) // WIDTH[dtype],), (1,), 0, dtype)

    def as_strided(self, base, shape, strides, offset):
        need(isinstance(base, Tensor), "literal base tensor")
        return Tensor(base.storage, shape, strides, offset, base.dtype,
                      requires_grad=base.requires_grad, is_leaf=base.is_leaf, is_view=True)

    def __getattr__(self, name):
        need(name in OPERATIONS, "unsupported uncaptured Torch API: " + name)

        def consume(tensor):
            need(self.at < len(self.recorded["calls"]) and isinstance(tensor, Tensor),
                 "one recorded Torch operation remains")
            row = self.recorded["calls"][self.at]
            need(set(row) == {"index", "operation", "input", "output", "actual_Torch_executed",
                              "native_output_used_as_reference"}
                 and row["index"] == self.at and row["operation"] == name
                 and row["actual_Torch_executed"] is True
                 and row["native_output_used_as_reference"] is False,
                 "exact original actual Torch operation order")
            recorded = recorded_tensor(row["input"], self.blobs)
            need(metadata(tensor) == metadata(recorded)
                 and bytes(tensor.untyped_storage()) == bytes(recorded.untyped_storage())
                 and tensor.logical() == recorded.logical(), "complete actual Torch input entity matches literal replay")
            result = recorded_tensor(row["output"], self.blobs)
            self.at += 1
            return result
        return consume

    def finish(self):
        need(self.at == len(self.recorded["calls"]) == 288, "every actual Torch result consumed exactly once")
        return dict(recorded_calls_consumed=self.at, Torch_executed=False,
                    numerical_reference_values_computed=False)
