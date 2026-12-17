"""All original 1125 physical inputs plus 144 actual-probed rank-zero tiny inputs."""
import copy
import hashlib
import importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_mixed_compare_v1/cases.py"
ORIGINAL_SHA256 = "d224939d842bc5e66ce67d7ea02a1012f5b24bba5f3311e423bf2ef8626c4d33"
if hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete frozen comparison fixture producer")
spec = importlib.util.spec_from_file_location("logical_binary_parent_cases", ORIGINAL)
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
DTYPES, WIDTHS = parent.DTYPES, parent.WIDTHS
source, custom, snapshot, digest = parent.source, parent.custom, parent.snapshot, parent.digest
ACTIONS = {1: "logical_and", 2: "logical_or", 3: "logical_xor"}
ORIGINAL_POPULATION_SHA256 = "562a43998f8da7a4548927520cc94649b593d9aa60d6b3d4f3acefd1b23b2eaf"

def cases():
    original = parent.cases()
    if len(original) != 1125 or digest(original) != ORIGINAL_POPULATION_SHA256:
        raise ValueError("entire original ordered 1125-case population")
    rows = copy.deepcopy(original)
    for row in rows:
        row["actions"] = list(ACTIONS)
    inverse = copy.deepcopy(rows)
    for restored, previous in zip(inverse, original):
        restored["actions"] = previous["actions"]
    if inverse != original or digest(inverse) != ORIGINAL_POPULATION_SHA256:
        raise ValueError("all original input fields and literal bytes restore")
    signs = {0: 1 << 31, 4: 1 << 63, 5: 1 << 15, 6: 1 << 15}
    nans = {0: 0x7f800001, 4: 0x7ff0000000000001, 5: 0x7c01, 6: 0x7f81}
    for source_dtype in (0, 4, 5, 6):
        for target_dtype in (0, 4, 5, 6):
            if source_dtype == target_dtype:
                continue
            for word in (0, signs[source_dtype], 1, signs[source_dtype] | 1,
                         nans[source_dtype], signs[source_dtype] | nans[source_dtype]):
                scalar = custom(source_dtype, [], [], words=[word], offset=0)
                other = source(target_dtype, [33], phase=3)
                for reverse in (False, True):
                    values = [scalar, other]
                    if reverse:
                        values.reverse()
                    rows.append(dict(id=f"tiny-d{source_dtype}-d{target_dtype}-w{word}-reverse{int(reverse)}",
                        tensors=values, actions=list(ACTIONS), group="scalar-tiny-and-nan-before-truth"))
    assert len(rows) == len({row["id"] for row in rows}) == 1269
    assert sum(len(row["actions"]) for row in rows) == 3807
    return rows

DERIVATION = dict(original_cases_source_sha256=ORIGINAL_SHA256,
                  original_cases=1125, original_population_sha256=ORIGINAL_POPULATION_SHA256,
                  complete_original_input_inverse=True, additional_actual_probed_cases=144,
                  original_action_list_only_specialized=True)
