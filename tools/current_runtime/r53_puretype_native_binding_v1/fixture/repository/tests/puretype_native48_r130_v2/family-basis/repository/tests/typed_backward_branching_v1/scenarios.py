"""Small independent dyadic cases for two retained paths to one typed leaf."""
import copy
import itertools
import math
import struct


def need(value, message):
    if not value:
        raise AssertionError(message)


def strides(shape):
    result = [0] * len(shape)
    step = 1
    for i in range(len(shape) - 1, -1, -1):
        result[i] = step
        step *= shape[i]
    return result


def shape(rank, tail):
    return [1] * (rank - len(tail)) + list(tail)


def quarter_bytes(values, dtype):
    """Every selected value is an exactly representable integer multiple of 1/4."""
    result = bytearray()
    for value in values:
        need(type(value) is int and abs(value) <= 128, "bounded exact dyadic fixture")
        if dtype == 5:
            result += struct.pack("<e", value / 4)
        else:
            word = struct.unpack("<I", struct.pack("<f", value / 4))[0]
            need(word & 65535 == 0, "fixture is exactly representable as BFloat16")
            result += struct.pack("<H", word >> 16)
    return bytes(result)


def descriptor(dtype, dims, values, *, step=None, offset=0, parent=None):
    return dict(dtype=dtype, shape=dims, strides=strides(dims) if step is None else step,
                offset=offset, data=list(values), parent=parent)


def logical_values(desc):
    return [desc["data"][desc["offset"] + sum(i * s for i, s in zip(ix, desc["strides"]))]
            for ix in itertools.product(*(range(n) for n in desc["shape"]))]


def image(desc, *, version=0, requires_grad=False, is_view=False):
    return dict(dtype=desc["dtype"], shape=desc["shape"], strides=desc["strides"],
                numel=math.prod(desc["shape"]), storage_offset_elements=desc["offset"],
                storage_elements=len(desc["data"]), version=version,
                requires_grad=int(requires_grad), is_view=int(is_view), has_base=int(is_view),
                logical_hex=quarter_bytes(logical_values(desc), desc["dtype"]).hex())


def specs():
    result = []
    for dtype in (5, 6):
        for rank in (5, 17, 64):
            for shared in (False, True):
                base = descriptor(dtype, shape(rank, [24]), [4] * 24)
                views = {}
                if shared:
                    views["stem"] = descriptor(dtype, shape(rank, [22]), base["data"], offset=1, parent="base")
                parent = "stem" if shared else "base"
                views["left_parent"] = descriptor(dtype, shape(rank, [4, 4]), base["data"], offset=2, parent=parent)
                views["right_parent"] = descriptor(dtype, shape(rank, [4, 4]), base["data"], offset=5, parent=parent)
                views["left"] = descriptor(dtype, shape(rank, [2, 3]), base["data"], offset=3, parent="left_parent")
                views["right"] = descriptor(dtype, shape(rank, [2, 3]), base["data"], offset=7, parent="right_parent")
                left_data = [0] * 14
                left_data[1:13:2] = [4, -2, 8, -4, 1, 3]
                left_shape = shape(rank, [2, 3])
                left_step = [s * 2 for s in strides(left_shape)]
                right_step = strides(left_shape)
                right_step[-2:] = [1, 0]
                seeds = {
                    "seed_left": descriptor(dtype, left_shape, left_data, step=left_step, offset=1),
                    "seed_right": descriptor(dtype, left_shape, [0, -4, 2, 0], step=right_step, offset=1),
                    "seed_bad": descriptor(dtype, shape(rank, [3, 2]), [4] * 6),
                }
                result.append(dict(name=f"dtype{dtype}-rank{rank}-{'shared' if shared else 'siblings'}",
                                   dtype=dtype, rank=rank, shared=shared, base=base, views=views, seeds=seeds))
    return result


def steps(spec):
    plan = [("backward", "left", "seed_left"), ("reject_shape", "right", "seed_bad"),
            ("backward", "right", "seed_right"), ("backward", "left", "seed_left"),
            ("clear", "base"), ("backward", "right", "seed_right"), ("release", "base")]
    if spec["shared"]:
        plan.append(("release", "stem"))
    plan += [("release", "left_parent"), ("release", "right_parent"),
             ("backward", "left", "seed_left"), ("backward", "right", "seed_right"),
             ("release", "left"), ("release", "seed_left"),
             ("backward", "right", "seed_right"), ("release", "right"),
             ("release", "seed_right"), ("release", "seed_bad"),
             ("release", "grad0"), ("release", "grad1")]
    return plan


class Model:
    """Explicit interval scatter and exact quarter-unit addition; no HIA evaluation."""
    def __init__(self, spec):
        self.spec = spec
        self.descriptors = dict(base=spec["base"], **spec["views"], **spec["seeds"])
        self.public = dict.fromkeys(self.descriptors)
        self.gradients = {}
        self.versions = {}
        self.active = None

    def live_sources(self):
        live = set(self.public) & ({"base"} | set(self.spec["views"]))
        for name in list(live):
            while name != "base":
                name = self.descriptors[name]["parent"]
                live.add(name)
        return live

    def binding(self):
        return self.active if "base" in self.live_sources() else None

    def owned(self):
        return self.live_sources() | set(self.public) | ({self.binding()} if self.binding() else set())

    def apply(self, action):
        kind, name, *rest = action
        if kind == "backward":
            values = logical_values(self.descriptors[rest[0]])
            if self.active is None:
                self.active = "grad" + str(len(self.gradients))
                self.gradients[self.active] = [0] * 24
                self.versions[self.active] = 0
                self.public[self.active] = None
            start = self.descriptors[name]["offset"]
            target = self.gradients[self.active]
            for i, value in enumerate(values):
                target[start + i] += value
            self.versions[self.active] += 1
            self.descriptors[self.active] = descriptor(self.spec["dtype"], self.spec["base"]["shape"], target)
        elif kind == "clear":
            self.active = None
        elif kind == "release":
            del self.public[name]
        else:
            need(kind == "reject_shape", "known semantic action")

    def images(self):
        return {name: image(self.descriptors[name], version=self.versions.get(name, 0),
                            requires_grad=name == "base" or name in self.spec["views"],
                            is_view=name in self.spec["views"]) for name in self.public}

    def event(self, label):
        return dict(label=label, images=copy.deepcopy(self.images()), leaf_grad_role=self.binding())
