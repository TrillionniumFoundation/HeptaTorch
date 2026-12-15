#!/usr/bin/env python3
"""Fixed original60 recipes with one detached-alias value mutation event."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "rankn_strided_autograd_v1/cases.py"
PARENT_SHA = "5ede238052cd82660de3269ad05f57b4207c1071d40a91ecbe810726a240f368"
raw = PARENT.read_bytes()
if hashlib.sha256(raw).hexdigest() != PARENT_SHA:
    raise ValueError("whole frozen original2088 fixture source")
spec = importlib.util.spec_from_file_location("strided_version_original_population", PARENT)
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
canonical, digest = original.canonical, original.digest
SCHEMA = "heptatorch.rankn-strided-autograd.shared-version.v1"


def cases():
    parents = original.cases()
    if original.digest(parents) != "0c677bff7183c9de05798dc3b2fbeef11ecd5abb1ed9acdcfc7050bebbf4a53a":
        raise ValueError("entire independently fixed parent population")
    rows = []
    for parent in parents:
        if parent["family"] == "all-60-ranks" and len(parent["leaf"]["shape"]) in (5, 64):
            row = copy.deepcopy(parent)
            row.update(id="shared-version-" + parent["id"], schema=SCHEMA,
                original_id=parent["id"], original_recipe_sha256=original.digest(parent),
                mutation=dict(action="detached_alias_fill_", scalar=9.0,
                    alias_created_before_requires_grad=True,
                    when="after_view_construction_before_backward"))
            rows.append(row)
    if len(rows) != 60 or len({row["id"] for row in rows}) != 60 or PARENT.read_bytes() != raw:
        raise ValueError("all original rank5/rank64 profiles and variants, without omissions")
    return rows


if __name__ == "__main__":
    rows = cases()
    print(json.dumps(dict(schema=SCHEMA, cases=60, population_sha256=digest(rows),
        backward_calls=240, clear_calls=60, mutation_calls=60, ranks=[5, 64],
        actual_torch_executed=False, native_executed=False,
        numerical_expected_values_computed=False), sort_keys=True))
