"""Actual fixed-Torch calls and weak lifetime observations; no native model."""
import collections
import gc
import itertools
import struct
import weakref


class Backing(bytearray):
    pass


def scalar(dtype, word):
    if dtype == "torch.bool":
        return bool(word)
    if dtype == "torch.int64":
        return word - (1 << 64) if word >= 1 << 63 else word
    if dtype == "torch.bfloat16":
        return struct.unpack("<f", struct.pack("<I", word << 16))[0]
    width, fmt = {"torch.float32": (4, "<f"), "torch.float64": (8, "<d"),
                  "torch.float16": (2, "<e")}[dtype]
    return struct.unpack(fmt, word.to_bytes(width, "little"))[0]


def snapshot(value, need):
    physical, width = bytes(value.untyped_storage()), value.element_size()
    shape, strides, offset, count = list(value.shape), list(value.stride()), value.storage_offset(), value.numel()
    logical = bytearray()
    for point in itertools.product(*(range(size) for size in shape)):
        at = width * (offset + sum(i * step for i, step in zip(point, strides)))
        need(0 <= at <= len(physical) - width, "actual Tensor address within complete Storage")
        logical.extend(physical[at:at + width])
    need(len(logical) == count * width, "whole logical read census")
    return dict(dtype=str(value.dtype), shape=shape, strides=strides, offset=offset, numel=count,
                width=width, storage_bytes=len(physical), physical_hex=physical.hex(),
                logical_hex=logical.hex(), version=value._version, is_view=value._is_view())


def identity(value):
    storage = value.untyped_storage()
    return dict(tensor_impl=int(value._cdata), python_object_id=id(value), storage_impl=int(storage._cdata),
                storage_data_ptr=storage.data_ptr(), tensor_data_ptr=value.data_ptr(), version=value._version,
                dtype=str(value.dtype), device=str(value.device), layout=str(value.layout),
                requires_grad=value.requires_grad, grad_fn=None if value.grad_fn is None else type(value.grad_fn).__name__,
                is_leaf=value.is_leaf, is_view=value._is_view(), is_conj=value.is_conj(), is_neg=value.is_neg())


def collect_case(torch, common, fixtures, sample, progress):
    tensors, refs, collected, identities, phases = {}, {}, [], {}, []
    model = fixtures.stages(sample)

    def watch(name, value):
        common.need(name not in refs, "one actual weak reference per constructed object")
        refs[name] = weakref.ref(value, lambda unused, name=name: collected.append(name))

    def create(name, recipe):
        buffer = Backing.fromhex(recipe["physical_hex"])
        watch(name + "_backing", buffer)
        base = torch.frombuffer(buffer, dtype=getattr(torch, fixtures.DTYPES[recipe["dtype"]]))
        return torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach()

    def mutate(name, word):
        value = tensors[name]
        before = identity(value)
        returned = value.fill_(scalar(str(value.dtype), word))
        common.need(returned is value and value._version == before["version"] + 1,
                    "fill_ preserves object identity and increments shared Version once")
        return dict(target=name, scalar_word=word, before=before, after=identity(value), returned_self=True)

    def phase(stage, mutation):
        observed = {}
        for name in stage["owned"]:
            value = refs[name]()
            common.need(value is not None, ("actual retained node", sample["id"], stage["name"], name))
            snap, actual = snapshot(value, common.need), identity(value)
            meta = stage["metadata"][name]
            base = value._base
            root = meta["root"]
            record = dict(snapshot=snap, identity=actual,
                          base_identity=None if base is None else identity(base),
                          base_snapshot=None if base is None else snapshot(base, common.need),
                          base_is_original_object=base is not None and base is refs[root]())
            common.need(snap == stage["snapshots"][name],
                        (sample["id"], stage["name"], name, "actual Torch full snapshot differs", snap, stage["snapshots"][name]))
            common.need(actual["tensor_impl"] == identities[name]["tensor_impl"]
                        and actual["python_object_id"] == identities[name]["python_object_id"],
                        "each Tensor remains its original exact object")
            common.need(actual["device"] == "cpu" and actual["layout"] == "torch.strided"
                        and not actual["requires_grad"] and actual["grad_fn"] is None and actual["is_leaf"]
                        and not actual["is_conj"] and not actual["is_neg"], "CPU strided ordinary sharing semantics")
            if root is None:
                common.need(base is None and not actual["is_view"], "nonview root/output has no base")
            else:
                common.need(base is refs[root]() and record["base_is_original_object"]
                            and record["base_snapshot"] == stage["snapshots"][root]
                            and base._version == value._version, "exact flattened retained real root and shared Version")
            group = meta["group"]
            common.need(actual["storage_impl"] == identities[group]["storage_impl"]
                        and actual["storage_data_ptr"] == identities[group]["storage_data_ptr"],
                        "whole Storage identity persists across views and mutations")
            if group in stage["input_groups"]:
                common.need(bytes(refs[group + "_backing"]()).hex() == snap["physical_hex"],
                            "actual input writes affect original backing")
            observed[name] = record
        groups = {stage["metadata"][name]["group"] for name in stage["owned"]}
        common.need(len({identities[group]["storage_impl"] for group in groups}) == len(groups),
                    "all independent live input/output Storage objects distinct")
        alive = {key: value() is not None for key, value in refs.items()}
        common.need(alive == stage["weak_alive"], ("all actual weak lifetimes", stage["name"], alive, stage["weak_alive"]))
        common.need(collections.Counter(collected) == collections.Counter(key for key, value in alive.items() if not value),
                    "each destroyed Tensor/backing callback occurs once")
        return dict(name=stage["name"], public=stage["public"], owned=stage["owned"], tensors=observed,
                    weak_alive=alive, collected_callbacks=list(collected), mutation=mutation)

    for stage in model:
        event = stage["event"]
        op, name = event["op"], event["name"]
        progress.update(case=sample["id"], event=stage["name"])
        mutation = None
        if op == "create":
            tensors[name] = create(name, event["recipe"])
        elif op == "view":
            operation = event["operation"]
            if operation["opcode"] == 159:
                tensors[name] = tensors[event["parent"]].transpose(*operation["dims"])
            elif operation["opcode"] == 160:
                common.need(operation["action"] == 2, "ordinary narrow")
                tensors[name] = tensors[event["parent"]].narrow(*operation["dims"])
            else:
                common.need(operation["opcode"] == 161 and operation["action"] == 3, "ordinary squeeze.dim")
                tensors[name] = tensors[event["parent"]].squeeze(*operation["dims"])
        elif op == "gather":
            tensors[name] = torch.gather(tensors["source"], event["dim"], tensors["indices"])
        elif op == "fill":
            mutation = mutate(name, event["word"])
        else:
            common.need(op == "release", "explicit lifetime event")
            del tensors[name]
            if any(refs[key]() is not None and not alive for key, alive in stage["weak_alive"].items()):
                gc.collect()
        if op in ("create", "view", "gather"):
            watch(name, tensors[name])
            identities[name] = identity(tensors[name])
            common.need(len({int(value._cdata) for value in tensors.values()}) == len(tensors),
                        "distinct live actual Tensor implementations")
        phases.append(phase(stage, mutation))
    common.need(not tensors and not any(reference() is not None for reference in refs.values()), "all input/output objects collected")
    return dict(id=sample["id"], input_sha256=fixtures.digest(sample), phases=phases,
                actual_gather_calls=4, actual_fill_calls=6,
                actual_view_calls=sum(event["op"] == "view" for event in sample["events"]),
                complete_lifetime=True, shared_input_root=sample["shared_root"])
