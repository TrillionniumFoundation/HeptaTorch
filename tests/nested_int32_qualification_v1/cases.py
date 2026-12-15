"""Finite coupled SGD trajectories with both real AD engines and shared leaves."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / "tests/typed_owned_sgd_options_v1/cases.py"
ORIGINAL_SHA = "8572a049a85a86593cfc79a37a310556a106e3a2f8eb9d798caae059ffd2f662"
FROZEN_SHA256 = "75a643ffc126e51cae5c78d1085fc23e6b3c6e161096a7c2608e66318275429f"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


need(sha(ORIGINAL.read_bytes()) == ORIGINAL_SHA, "entire original options320 recipe helpers")
_spec = importlib.util.spec_from_file_location("dual_options_original_recipes", ORIGINAL)
original = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(original)
LABELS = original.LABELS
digest = original.digest
f32_value = original.f32_value

SHARED = {
    5: dict(total=[0x3c00, 0xbc00, 0x4000, 0xc000, 0x3800, 0xb800],
            A=[0x3400, 0xb400, 0x3800, 0xb800, 0x3000, 0xb000],
            B=[0x3a00, 0xba00, 0x3e00, 0xbe00, 0x3600, 0xb600]),
    6: dict(total=[0x3f80, 0xbf80, 0x4000, 0xc000, 0x3f00, 0xbf00],
            A=[0x3e80, 0xbe80, 0x3f00, 0xbf00, 0x3e00, 0xbe00],
            B=[0x3f40, 0xbf40, 0x3fc0, 0xbfc0, 0x3ec0, 0xbec0]),
}


def decorate(sample, order, shared=False):
    row = copy.deepcopy(sample)
    row["id"] = "dual-" + order + "-" + row["id"]
    row["engine_order"] = order
    row["shared_leaf"] = shared
    row["gradient_engines"] = {
        parameter["name"]: ([order[index % 2], order[1 - index % 2]] if shared
                            else [order[index % 2]])
        for index, parameter in enumerate(row["parameters"])}
    row["metadata"].update(same_owner=True, same_optimizer=True,
                           same_group=len(row["groups"]) == 1, dual_backend_gradient_sources=True)
    return row


def pair(dtype, rank, profile, config, shared=False):
    parameters = [original.parameter("left", dtype, rank, 33, phase=1),
                  original.parameter("right", dtype, rank, 33, phase=9)]
    if shared:
        for index, parameter in enumerate(parameters):
            parameter["gradient_raw16"] = [
                original.raw16(SHARED[dtype]["total"], 33, index + turn) for turn in range(4)]
            parameter["gradient_parts_raw16"] = [
                {engine: original.raw16(SHARED[dtype][engine], 33, index + turn)
                 for engine in ("A", "B")} for turn in range(4)]
    name = ("shared" if shared else "paired") + f"-d{dtype}-r{rank}-" + profile
    return original.trajectory(name, "normal", parameters,
        [dict(parameters=["left", "right"], config=dict(config))],
        [["left", "right"] for _ in range(4)], profile)


def cases():
    rows = []
    for dtype in (5, 6):
        for rank in (5, 64):
            for order in ("AB", "BA"):
                for profile, config in original.PROFILES:
                    rows.append(decorate(pair(dtype, rank, profile, config), order))
    frozen = original.cases()
    need(original.digest(frozen) == original.FROZEN_SHA256, "entire original independent options320 population")
    for sample in frozen:
        if sample["category"] == "mixed" and all(p["count"] == 33 for p in sample["parameters"]):
            for order in ("AB", "BA"):
                rows.append(decorate(sample, order))
    for dtype in (5, 6):
        for order in ("AB", "BA"):
            for index in (0, 6):
                profile, config = original.PROFILES[index]
                rows.append(decorate(pair(dtype, 64, profile, config, shared=True), order, shared=True))
    need(len(rows) == len({row["id"] for row in rows}) == 88 and digest(rows) == FROZEN_SHA256,
         "entire frozen coupled88 input population")
    need(coverage(rows) == dict(trajectories=88, paired_single_group=64, shared_leaf=8,
         captured_mixed_exception=16, engine_orders=["AB", "BA"], mixed_gradient_sgd_steps=432,
         backwards_by_engine=dict(A=444, B=444), events=1672, steps=704),
         "all coupled schedules and independently selected engine orders")
    return rows


def coverage(rows):
    mixed, backwards = 0, dict(A=0, B=0)
    for row in rows:
        both = [{engine for name in names for engine in row["gradient_engines"][name]} == {"A", "B"}
                for names in row["active_rounds"]]
        mixed += 2 * int(both[0]) + sum(both[1:])
        for names in row["active_rounds"]:
            for name in names:
                for engine in row["gradient_engines"][name]:
                    backwards[engine] += 1
    return dict(trajectories=len(rows),
        paired_single_group=sum(len(row["groups"]) == 1 and not row["shared_leaf"] for row in rows),
        shared_leaf=sum(row["shared_leaf"] for row in rows),
        captured_mixed_exception=sum(row["category"] == "mixed" for row in rows),
        engine_orders=sorted({row["engine_order"] for row in rows}),
        mixed_gradient_sgd_steps=mixed, backwards_by_engine=backwards,
        events=19 * len(rows), steps=8 * len(rows))
