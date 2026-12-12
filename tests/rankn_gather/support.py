"""Ordinary gather validation helpers; runtime tensors execute only in HIA."""
import hashlib
import importlib.util
import itertools
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
POPULATION_SHA = "de566cb5b3a02c32c43d5246a9b2480ec01fe5c2e08737d8d46e6be821189a64"
LITERAL_SHA = "d4a8338c93da9130665ac44beb71ad1683508245368f538ee8300f50ae0fc4df"
OWNED = ("native.py", "replay.py", "support.py", "cases.py", "build_binding.py")


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(relative, name):
    path = ROOT / relative
    if relative in PINS:
        need(sha(path.read_bytes()) == PINS[relative], "fixed helper " + relative)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


PINS = {
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
    "tests/differentiable_view_native_review/owner_client.py": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/rankn_tensor/cases.py": "9b816817a214ec2f9af90d106e213bdffa03f608578282cdab49aaa3206fd432",
    "tests/rankn_views/cases.py": "3b904c98c92fbc28c2849d8df8836b2e11ea3e42f67f6a8e365df37f441d3ea1",
    "tests/rankn_gather/cases.py": "1d89f8dcdf185a6557f991379d5550127e2f17a72234e8bc95ce395dd264f96f",
    "tests/rankn_views/support.py": "e4f99af41555710b991521a1eb0134eae4018d3a62774cab87ce0c2d70da094f",
    "tests/rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "tests/rankn_views/owner_cas.py": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
    "tests/rankn_views/native_replay.py": "8bb92ac25883b3fe7733cfc18d69a4ec935a9f9697aecce8ecd554132dbdf189"
}

base = load("tests/rankn_views/support.py", "gather_frozen_transport")
cases = load("tests/rankn_gather/cases.py", "gather_fixed_recipes")
Run, create, save = base.Run, base.create, base.save


def inputs():
    rows = cases.population()
    need(len(rows) == 4710 and cases.digest(rows) == POPULATION_SHA, "fixed ordinary gather population")
    need(cases.digest([cases.literal(row) for row in rows]) == LITERAL_SHA, "fixed independent coordinates")
    return rows


def input_snapshot(recipe):
    logical = b"".join(cases.word(recipe, point)
                       for point in itertools.product(*(range(size) for size in recipe["shape"])))
    return dict(dtype="torch." + recipe["dtype_name"], shape=recipe["shape"], strides=recipe["strides"],
                offset=recipe["offset"], numel=math.prod(recipe["shape"]), width=recipe["width"],
                storage_bytes=recipe["storage_elements"]*recipe["width"],
                physical_hex=recipe["physical_hex"], logical_hex=logical.hex())


def output_snapshot(row):
    result = dict(cases.literal(row))
    result["dtype"] = "torch." + result["dtype_name"]
    return result


def observe(memory, handle, expected, query, read):
    return base.observed_tensor(memory, handle, expected, query, read, is_view=False, base_handle=0)


def source_files():
    paths = sorted(set(PINS) | {"tests/rankn_gather/" + name for name in OWNED})
    return {name: sha((ROOT / name).read_bytes()) for name in paths}
