"""Complete input-only partition of the unchanged7043 upstream object requests."""
from collections import Counter
import hashlib
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "tests/layout_memory_format_reference_v1/cases.py"
PARENT_BYTES = 7925
PARENT_SHA256 = "4559ed8454f1ddd505d7571bdd72502dea8b24b532610843116de51714d0b70c"
SELECTED_GROUPS = {
    "attribute": 104, "comparison": 6006, "constructor": 92,
    "constructor_arity": 2, "constructor_keyword": 94, "format": 39,
    "intrinsic": 195, "layout_cache": 18, "pickle": 104,
    "reduce_ex": 117, "subclass": 2,
}
OPEN_GROUPS = {"factory_argument": 270}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def original():
    raw = PARENT.read_bytes()
    need(len(raw) == PARENT_BYTES and hashlib.sha256(raw).hexdigest() == PARENT_SHA256,
         "complete unchanged result-free7043 reference recipes")
    spec = importlib.util.spec_from_file_location("layout_memory_format_original_requests", PARENT)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(PARENT), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(PARENT.read_bytes() == raw, "complete recipe source unchanged during loading")
    rows = module.requests()
    need(len(rows) == 7043 and [row["index"] for row in rows] == list(range(7043))
         and dict(Counter(row["group"] for row in rows)) == {**SELECTED_GROUPS, **OPEN_GROUPS},
         "every original input occurs exactly once with its complete original group")
    return module


def requests():
    return original().requests()


def partition(rows=None):
    rows = requests() if rows is None else rows
    need(rows == requests(), "the complete unchanged input-only request list")
    result = {row["index"]: ("object" if row["group"] in SELECTED_GROUPS else "factory-open")
              for row in rows}
    need(len(result) == 7043 and Counter(result.values()) == {"object": 6773, "factory-open": 270},
         "all6773 object requests and all270 unimplemented factory requests are retained")
    return result


def census():
    parent = original()
    rows = parent.requests()
    selected = partition(rows)
    return dict(schema="heptatorch.public-layout-memory-format.object-population.v1",
        complete_original_population=parent.census(), complete_original_requests=7043,
        selected_object_requests=6773, retained_factory_requests=270,
        selected_groups=SELECTED_GROUPS, retained_open_groups=OPEN_GROUPS,
        complete_input_partition=selected,
        selection_uses_only_unchanged_recipe_inputs=True,
        outcomes_used_to_select_requests=False, expected_values_in_request_source=False,
        unimplemented_factory_requests_discarded=False, factory_candidate_credit=0)
