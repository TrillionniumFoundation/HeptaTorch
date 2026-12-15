"""Independent raw Owner observations for same-shape triangular writes.

The unchanged original decoder checks every descriptor word, Storage/Version
row, geometry allocation and all eight live Owner tables. This file only
presents those physical observations and compares them with actual Torch
records; it never calculates a triangular result.
"""
import hashlib
import importlib.util
import itertools
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_views/observer.py"
ORIGINAL_SHA = "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881"
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
    raise ValueError("complete frozen noAD whole-Owner decoder")
spec = importlib.util.spec_from_file_location("triangle_write_physical_owner", ORIGINAL)
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
if ORIGINAL.read_bytes() != raw:
    raise ValueError("complete original decoder remains unchanged")
need = original.need
VALUES = ("dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes",
          "physical_hex", "logical_hex", "version")
FLAGS = ("is_view", "base_is_input", "requires_grad", "grad_fn", "is_leaf")
DTYPES = {0: "torch.float32", 1: "torch.bool", 2: "torch.int64",
          4: "torch.float64", 5: "torch.float16", 6: "torch.bfloat16"}


class Memory(original.Memory):
    def snapshot(self, handle, source, require_public=True):
        value = self.tensor(handle, require_public=require_public)
        source_value = self.tensor(source)
        storage_row, _ = self.storage(value["storage"])
        pointer = original.base.TAG + storage_row[2]
        result = {key:value[key] for key in VALUES}
        result.update(torch_dtype=DTYPES[value["dtype"]],
            shares_storage=value["storage"] == source_value["storage"],
            identity=dict(tensor_impl=value["node"], storage_impl=value["storage"],
                storage_data_ptr=pointer, tensor_data_ptr=pointer + value["offset"] * value["width"],
                version=value["version"], is_view=value["is_view"],
                base_is_input=value["base_handle"] == source, requires_grad=False,
                grad_fn=None, is_leaf=True, python_object=handle,
                base_tensor_impl=value["base_node"] if value["is_view"] else None),
            native_identity=dict(handle=handle, incarnation=value["incarnation"],
                version_handle=value["version_handle"], public_count=value["public_count"],
                internal_references=value["internal_references"], view_children=value["view_children"],
                geometry_hold=value["geometry_hold"], geometry_storage=value["geometry_storage"],
                geometry_bytes=value["geometry_bytes"], base_handle=value["base_handle"],
                version_snapshot=value["version_snapshot"]))
        return result

    def state(self, source, destination, owned, public):
        self.population(owned, public)
        def bases(handle):
            value = self.tensor(handle)
            return [] if not value["is_view"] else [self.snapshot(value["base_handle"], source, False)]
        a, b = self.snapshot(source, source), self.snapshot(destination, source)
        return dict(source=a, destination=b, source_bases=bases(source), destination_bases=bases(destination),
            relationships=dict(source_is_destination=source == destination,
                shared_storage=a["identity"]["storage_impl"] == b["identity"]["storage_impl"],
                source_base_is_destination=a["identity"]["base_tensor_impl"] == b["identity"]["tensor_impl"],
                destination_base_is_source=b["identity"]["base_tensor_impl"] == a["identity"]["tensor_impl"],
                equal_observed_version=a["version"] == b["version"]))


def compare_state(actual, expected, prefix):
    differences = []
    def compare(path, left, right):
        if left != right:
            differences.append(dict(path=prefix + "." + path, native=left, torch=right))
    def tensor(path, left, right):
        for key in (*VALUES, "torch_dtype", "shares_storage"):
            compare(path + "." + key, left[key], right[key])
        for key in FLAGS:
            compare(path + ".identity." + key, left["identity"][key], right["identity"][key])
    for label in ("source", "destination"):
        tensor(label, actual[label], expected[label])
        left, right = actual[label + "_bases"], expected[label + "_bases"]
        compare(label + "_bases.length", len(left), len(right))
        for index, (a, b) in enumerate(zip(left, right)):
            tensor(label + "_bases." + str(index), a, b)
        # Native storage is owned by the runtime. Compare its complete bytes to
        # the actual retained Torch backing, without claiming host-buffer aliasing.
        compare(label + ".actual_external_storage_bytes", actual[label]["physical_hex"],
                expected["external_" + label + "_hex"])
    for key, value in actual["relationships"].items():
        compare("relationships." + key, value, expected["relationships"][key])
    return differences


def unchanged_metadata(before, after, owned, target, success):
    target_value = before.tensor(target)
    target_storage = target_value["storage"]
    target_version = target_value["version_handle"]
    for handle in owned:
        left = original.source_witness(before, handle)
        right = original.source_witness(after, handle)
        for key in ("row", "node", "storage", "geometry"):
            need(left[key] == right[key], ("all complete existing metadata and allocation identities unchanged", handle, key))
        expected_version = list(left["version"])
        if success and before.tensor(handle, require_public=False)["version_handle"] == target_version:
            expected_version[2] += 1
        need(tuple(expected_version) == right["version"], "the exact shared Version row changes once, even for empty")
        if before.tensor(handle, require_public=False)["storage"] != target_storage or not success:
            need(left["physical"] == right["physical"], "all unaffected physical Storage bytes unchanged")
    physical_before = before.tensor(target)["physical_hex"]
    physical_after = after.tensor(target)["physical_hex"]
    raw_before, raw_after = bytes.fromhex(physical_before), bytes.fromhex(physical_after)
    need(len(raw_before) == len(raw_after), "no destination Storage resizing")
    addressed = set()
    if target_value["numel"]:
        for coordinates in itertools.product(*(range(size) for size in target_value["shape"])):
            at = target_value["width"] * (target_value["offset"] + sum(i * step for i, step in zip(coordinates, target_value["strides"])))
            addressed.update(range(at, at + target_value["width"]))
    need(all(a == b for index,(a,b) in enumerate(zip(raw_before,raw_after)) if index not in addressed),
         "every unaddressed prefix, gap and suffix byte remains unchanged")
