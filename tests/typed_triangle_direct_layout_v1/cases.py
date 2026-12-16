"""Independent direct-only96 graphs plus eight exact prior-refusal migration companions."""
import ast
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TOTAL = 104
DIRECT_TOTAL = 96
MIGRATION_TOTAL = 8
BACKWARDS = 8
NEW_BACKWARDS = 8
LEGACY_BACKWARDS = 0
CHUNK = 8
SESSIONS = 16
LAYOUTS = ("contiguous_exact", "contiguous_offset", "dense_permuted", "dense_permuted_offset",
           "positive_holes", "zero_row", "zero_all", "positive_overlap")
PINS = {
    "tests/typed_triangle60011_layout_probe_v1/observe.py": "5e6f6d14bfcfbec4ba90ae92110bd12a2901e4299804894ea34667f2d4726afc",
    "tests/typed_triangle60011_v2/cases.py": "85fc2beb1cd5210aeab412f9079d472498de5bf7e4b69f7692758153e8e9af3c",
    "tests/typed_triangle60011_native_v1/negative.py": "4cd96b30192861bc7f2e9a5c93abdc9a32db83cc2462d3d2091a69c78ea056ad",
}


def need(ok, reason):
    if not ok:
        raise ValueError("direct-layout actual recipes: " + reason)


def load(path, label):
    path = ROOT / path
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == PINS[path.relative_to(ROOT).as_posix()],
         "entire frozen original recipe producer")
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "whole source stable after import")
    return module


probe = load("tests/typed_triangle60011_layout_probe_v1/observe.py", "direct_layout_frozen192_probe")
original = load("tests/typed_triangle60011_v2/cases.py", "direct_layout_original3104_recipes")
canonical, digest, contiguous = original.canonical, original.digest, original.contiguous


def legacy_population():
    path = ROOT / "tests/typed_triangle60011_native_v1/negative.py"
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == PINS[path.relative_to(ROOT).as_posix()],
         "whole frozen original four-refusal producer")
    tree = ast.parse(raw)
    nodes = [node for node in tree.body if type(node) is ast.FunctionDef and node.name == "population"]
    need(len(nodes) == 1, "exactly one original full population definition")
    source = ast.get_source_segment(raw.decode(), nodes[0])
    namespace = dict(struct=struct)
    code = compile(source, str(path) + ":whole-frozen-population-only", "exec", dont_inherit=True, optimize=0)
    exec(code, namespace)
    result = namespace["population"]()
    need(len(result) == 4 and path.read_bytes() == raw, "all original four recipes unchanged")
    return result


def pack(words):
    return struct.pack("<" + "H" * len(words), *words).hex()


def exhaustive_input(dtype, layout):
    shape = [1] * 62 + [256, 256]
    strides = contiguous(shape)
    offset, extra = (0, 0) if layout in ("contiguous_exact", "dense_permuted") else (3, 5)
    if layout in ("dense_permuted", "dense_permuted_offset"):
        strides[-2:] = [1, 256]
    elif layout == "positive_holes":
        strides[-2:] = [513, 2]
    elif layout == "zero_row":
        strides[-2:] = [0, 1]
    elif layout == "zero_all":
        strides = [0] * 64
    elif layout == "positive_overlap":
        strides[-2:] = [1, 1]
    need(layout in LAYOUTS, "one complete named layout")
    extent = offset + 1 + sum((size - 1) * step for size, step in zip(shape, strides)) + extra
    return dict(dtype=dtype, width=2, shape=shape, strides=strides, offset=offset,
                storage_elements=extent, physical_hex=pack([index & 65535 for index in range(extent)]))


def make(index, category, layout, action, root, seeds, provenance):
    need(len(seeds) == 3 and all(value["dtype"] == root["dtype"] and value["shape"] == root["shape"]
         for value in seeds), "complete three actual seed geometries")
    rank = len(root["shape"])
    return dict(index=index, id=f"direct-layout-{index:04d}-{category}-{root['dtype']}-r{rank}-{layout}-{action}",
        category=category, dtype=root["dtype"], rank=rank, kind="leaf", layout=layout,
        input=root, seeds=seeds[:2], compat_seed=seeds[2], views=[],
        triangles=[dict(name="triangle0", action=action, diagonal="0")],
        forward_opcode=60011, forward_version=2, backward_opcodes=[217,221,221,217,221,221,217,221],
        backward_versions=[3]*8, backward_targets=["result"]*8,
        seed_indices=[0,1,2,1,0,2,0,1], keeps=[1]*8,
        lifetime="gradient_first" if index % 2 == 0 else "graph_first",
        reverse_intermediates=index % 4 >= 2, exhaustive_raw16=category == "all65536",
        native_domain="direct_leaf_only_new2461_triangle_VJP",
        original_probe_recipe=provenance, user_public_view_created=False,
        old_interface_domains_preserved=True)

def cases():
    result = []
    originals = probe.recipes()
    need(len(originals) == 192, "entire original three-graph192 population remains fixed")
    direct = [value for value in originals if value["graph"] == "direct"]
    need(len(direct) == 64, "exact original64 direct input/seed recipes")
    for value in direct:
        root = probe.leaf_recipe(value)
        seeds = [probe.descriptor(value["dtype"], root["shape"],
                 probe.values(value["dtype"], value["count"], shift, value["ieee"])) for shift in (0,4,1)]
        result.append(make(len(result), "probe-direct-only", value["layout"], value["action"],
                           root, seeds, value))
    for dtype, layout, action in itertools.product((5,6), LAYOUTS, (1,2)):
        root = exhaustive_input(dtype, layout)
        patterns = [[index for index in range(65536)],
                    [(index + 32768) & 65535 for index in range(65536)],
                    [(index ^ 0x8001) & 65535 for index in range(65536)]]
        need(all(len(set(values)) == 65536 for values in patterns),
             "all65536 raw16 patterns in every independently declared seed")
        seeds = [probe.descriptor(dtype, root["shape"], values) for values in patterns]
        result.append(make(len(result), "all65536", layout, action, root, seeds, None))
    need(len(result) == DIRECT_TOTAL == 96, "64 direct-only successors plus32 complete raw16 pattern graphs")
    for old in legacy_population():
        for action in (1,2):
            result.append(make(len(result), "legacy-four-migration", "dense_permuted", action,
                               old["root"], [old["seed"], old["seed"], old["seed"]], old))
    need(len(result) == TOTAL and len({value["id"] for value in result}) == TOTAL,
         "all96 new direct-only graphs and eight companion graphs from four exact old refusal inputs")
    need(sum(value["category"] == "probe-direct-only" and value["layout"] not in
             ("contiguous_exact","contiguous_offset") for value in result) == 48,
         "all48 original non-C direct input geometries")
    need(all(value["backward_targets"] == ["result"]*8 and value["views"] == []
             and "compat_view" not in value and not value["user_public_view_created"] for value in result),
         "every actual graph and backward is direct-only; no compatibility view is renamed")
    return result


def session_plan():
    direct = [list(range(begin, begin+CHUNK)) for begin in range(0, DIRECT_TOTAL, CHUNK)]
    migration = [list(range(begin, begin+2)) for begin in range(DIRECT_TOTAL, TOTAL, 2)]
    result = direct + migration
    need(len(result) == SESSIONS and sum(result, []) == list(range(TOTAL)),
         "twelve direct-only children and four original-input migration children")
    return result


def graph_names(row):
    return ["root", *(triangle["name"] for triangle in row["triangles"])]


result_name = original.result_name
target_name = original.target_name
terminal_names = original.terminal_names
phase_names = original.phase_names


def coverage(rows):
    need(rows == cases(), "complete fixed independent input population")
    return dict(cases=TOTAL, direct_only_cases=DIRECT_TOTAL, migration_companion_cases=MIGRATION_TOTAL,
        native_sessions=SESSIONS, actual_lifetime_phases=16*TOTAL,
        backward_calls=8*TOTAL, new_typed_backward_calls=8*TOTAL, original221_backward_calls=0,
        preserved_original_probe_graphs=192, preserved_original_probe_backwards=1536,
        direct_input_successors=64, noncontiguous_direct_input_successors=48,
        original_four_refusal_inputs=4, migration_actions_per_original_input=2,
        direct_only_backwards=8*DIRECT_TOTAL, migration_backwards=8*MIGRATION_TOTAL,
        exhaustive_cases=32, exhaustive_seed_patterns_each_case=65536,
        dtypes=[5,6], ranks=[5,64], layouts=list(LAYOUTS), actions=[1,2],
        real_user_public_views_in_success_graphs=0,
        complete_old3104_must_run_on_same_image=True,
        original192_observations_not_transferred_as_native_qualification=True,
        no_reference_expected_value_or_Version_reset=True)
