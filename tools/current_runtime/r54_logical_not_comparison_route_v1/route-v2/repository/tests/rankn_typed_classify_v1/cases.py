"""All 731 fixed unary input recipes; every result comes from actual Torch."""
import copy
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_logical_not_v2/cases.py"
ORIGINAL_SHA256 = "93ab5fec4621f37b2b62283d19a90f5fe8ecb40ac937fc7f9f309275ea633a55"
if hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete frozen unary input producer changed")
spec = importlib.util.spec_from_file_location("typed_classify_fixed_unary_inputs", ORIGINAL)
unary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(unary)
DTYPES, WIDTHS = unary.DTYPES, unary.WIDTHS
snapshot, digest = unary.snapshot, unary.digest
source, custom, make = unary.source, unary.custom, unary.make
WORDS, LENGTHS, GEOMETRIES = unary.WORDS, unary.LENGTHS, unary.GEOMETRIES
parent = unary.parent
ACTIONS = {1: "isnan", 2: "isinf", 3: "isfinite"}


def cases():
    original = unary.cases()
    assert len(original) == 731 and all(row["actions"] == [1] for row in original)
    rows = copy.deepcopy(original)
    for row in rows:
        row["actions"] = [1, 2, 3]
    restored = copy.deepcopy(rows)
    for row in restored:
        row["actions"] = [1]
    assert restored == original, "all 731 original input, graph and lifetime fixture bytes restore"
    assert len(rows) == len({row["id"] for row in rows}) == 731
    assert sum(len(row["actions"]) for row in rows) == 2193
    assert sum("gradient" in row for row in rows) == 93
    assert sum("gradient" not in row for row in rows) == 638
    return rows


DERIVATION = dict(original_path="tests/rankn_logical_not_v2/cases.py", original_sha256=ORIGINAL_SHA256,
                  complete_original_case_population_inverse=True,
                  only_recipe_change="actions [1] become [1,2,3] for actual isnan/isinf/isfinite calls",
                  no_host_numerical_expectations=True, original_input_population=731,
                  original_noad_inputs=638, original_graph_fixtures=93, actual_reference_calls_required=2193)
