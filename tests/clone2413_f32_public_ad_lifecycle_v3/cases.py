"""Fixed720 real F32 v2 view/clear/public-gradient and private-graph lifetimes."""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_ORIGINAL = ROOT / "tests/rankn_triangle_autograd_v1/cases.py"
_ORIGINAL_SHA = "07946baf32345e4b7cc0099eda118a406dae92863d98390cee44da5330d16e80"
_original_bytes = _ORIGINAL.read_bytes()
assert hashlib.sha256(_original_bytes).hexdigest() == _ORIGINAL_SHA
_spec = importlib.util.spec_from_file_location("f32_v2_lifecycle_unchanged_raw_recipes", _ORIGINAL)
_original = importlib.util.module_from_spec(_spec)
exec(compile(_original_bytes, str(_ORIGINAL), "exec", dont_inherit=True, optimize=0), _original.__dict__)
assert _ORIGINAL.read_bytes() == _original_bytes

POPULATION = "c79abf651b88edb92b3e933a306d248c951d768000d0894db57fcdc69c048d8b"
ENTRIES = (57, 217, 221)
SCHEDULES = tuple(itertools.permutations(ENTRIES))
LAYOUTS = ("contiguous", "transposed", "gapped", "zero", "empty")
PATTERNS = ("view_triangle", "triangle_view_triangle", "nested_view_triangle", "shared_leaf")
LIFETIMES = ("public_grad_first", "graph_first")
KEEPS = (True, True, True, True, True, False)


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def cases():
    result = []
    for rank in (2, 3, 4):
        for layout in LAYOUTS:
            for pattern in PATTERNS:
                for index, schedule in enumerate(SCHEDULES):
                    for lifetime in LIFETIMES:
                        base_shape = [2] * (rank - 2) + ([7, 11] if layout == "gapped" else [4, 6])
                        view_shape = [2] * (rank - 2) + [3, 4]
                        strides = _original.contiguous(base_shape)
                        offset = base_shape[-1] + 1
                        if layout == "transposed":
                            view_shape[-2], view_shape[-1] = view_shape[-1], view_shape[-2]
                            strides[-2], strides[-1] = strides[-1], strides[-2]
                        elif layout == "gapped":
                            strides[-2] *= 2
                            strides[-1] *= 2
                        elif layout == "zero":
                            strides = [0] * rank
                        elif layout == "empty":
                            view_shape[-2] = 0
                            offset = 1
                        seed_layout = "contiguous" if layout == "empty" else layout
                        result.append(dict(
                            id=f"f32-v2-life-r{rank}-{layout}-{pattern}-" +
                                "-".join(str(entry) for entry in schedule) + "-" + lifetime,
                            rank=rank, layout=layout, pattern=pattern,
                            entry_order=list(schedule), lifetime=lifetime,
                            input=_original.recipe(base_shape, "contiguous", rank, finite=True),
                            view=dict(shape=view_shape, strides=strides, offset=offset),
                            seed=_original.recipe(view_shape, seed_layout, rank + index, finite=True),
                            keeps=list(KEEPS)))
    assert len(result) == len({row["id"] for row in result}) == 720
    assert digest(result) == POPULATION
    return result


def graph_names(row):
    if row["pattern"] == "view_triangle":
        return ("root", "view_a", "result")
    if row["pattern"] == "triangle_view_triangle":
        return ("root", "pre", "view_a", "result")
    if row["pattern"] == "nested_view_triangle":
        return ("root", "view_outer", "view_a", "result")
    assert row["pattern"] == "shared_leaf"
    return ("root", "view_a", "a", "view_b", "b", "result")


def phase_names(row):
    names = ["constructed", "backward-0", "backward-1", "backward-2",
             "cleared-root", "backward-3"]
    names += [f"old-public-release-{i}" for i in range(3)]
    names += ["root-public-release", "backward-4", "intermediate-public-release", "backward-5"]
    releases = [f"new-public-release-{i}" for i in range(3)]
    names += releases + ["graph-public-release"] if row["lifetime"] == "public_grad_first" else \
             ["graph-public-release"] + releases
    names += ["seed-release"]
    assert len(names) == len(set(names)) == 18
    return names


def coverage(rows):
    assert len(rows) == 720 and digest(rows) == POPULATION
    return dict(cases=720, population_sha256=POPULATION, dtype_ids=[0], ranks=[2, 3, 4],
        layouts={name: sum(row["layout"] == name for row in rows) for name in LAYOUTS},
        patterns={name: sum(row["pattern"] == name for row in rows) for name in PATTERNS},
        public_release_orders={name: sum(row["lifetime"] == name for row in rows) for name in LIFETIMES},
        entry_orders=[list(row) for row in SCHEDULES],
        successful_backward_commits=4320, native_rolled_back_backward_requests=2160,
        total_native_backward_requests=6480, actual_reference_backwards=4320,
        successful_backwards_per_entry={str(entry): 1440 for entry in ENTRIES},
        rolled_back_backwards_per_entry={str(entry): 720 for entry in ENTRIES},
        full_native_lifetime_phases=12960,
        reference_requires_actual_tensor_operations=True,
        source_input_and_seed_bytes_are_finite_dyadic=True,
        private_root_and_private_intermediate_backward_required=True,
        raw_reference_physical_and_logical_bytes_required=True,
        empty_view_success_is_required_not_remapped_to_refusal=True,
        native_graph_or_gradient_simulator_used=False)
