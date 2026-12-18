"""An explicit interface to a real final3485 cold-profile implementation.

No example profile is supplied here.  Missing implementations, mismatched
physical paths and absent backend recipes are errors.  File-layout controls may
exercise the pure reader below without granting cold/materializer qualification.
"""
import ast
import hashlib
import json
from pathlib import Path
import re

PROFILE_RELATIVE = "tools/current_runtime/f64_factory3485_noalias_profile_v1/profile.py"
SOURCE = "e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d"
REQUIRED = ("Inputs", "admit_pair", "physical_inputs", "source_paths",
            "materializer_metadata_replacements")


def need(ok, message):
    if not ok:
        raise ValueError("final3485 materializer profile interface: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require_api(implementation, raw, expected):
    need(type(expected) is str and re.fullmatch(r"[0-9a-f]{64}", expected)
         and sha(raw) == expected, "explicit whole actual profile implementation SHA256")
    need(all(callable(getattr(implementation, name, None)) for name in REQUIRED),
         "complete real backend API; an absent profile or recipe is not a synthetic PASS")
    need(getattr(implementation, "CANONICAL", None)
         == "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c",
         "full original canonical800 subject")


def physical_inputs(profile, implementation, bind):
    value = implementation.physical_inputs(profile, bind)
    need(type(value) is dict and set(value) == {
        "source_path", "original_source_manifest", "cold_manifest_path", "unit_source_paths"},
        "four explicit physical input roles; no inferred old producer layout")
    need(profile["source_sha256"] == SOURCE and profile["functions"] == 3485
         and type(profile["units"]) is int and profile["units"] > 0,
         "the exact final source and its actual complete unit population")
    paths = [Path(value[k]) for k in ("source_path", "original_source_manifest", "cold_manifest_path")]
    need(all(p.is_absolute() and p.resolve(strict=True) == p for p in paths),
         "absolute existing physical source and manifest paths")
    source = bind(paths[0], profile["source_sha256"])
    need(len(source) == 11598882, "complete final3485 aggregate length")
    original = bind(paths[1], profile["manifest_sha256"])
    cold = bind(paths[2], profile["manifest_sha256"])
    need(original == cold and paths[1] != paths[2], "independent entire original and cold manifests")
    manifest = json.loads(original)
    units = manifest["units"]
    declared = value["unit_source_paths"]
    need(type(units) is list and type(declared) is list
         and len(units) == len(declared) == profile["units"]
         and [u["name"] for u in units] == profile["object_order"],
         "all actual units in unchanged producer order")
    seen, identities = set(), []
    for original_unit, row in zip(units, declared):
        need(type(row) is dict and set(row) == {"name", "original_path", "compiled_path", "sha256"}
             and row["name"] == original_unit["name"] and row["name"] not in seen
             and row["sha256"] == original_unit["sha256"], "one ordered complete unit role mapping")
        seen.add(row["name"])
        a, b = Path(row["original_path"]), Path(row["compiled_path"])
        need(a.is_absolute() and b.is_absolute() and a.resolve(strict=True) == a
             and b.resolve(strict=True) == b and a != b,
             "separate real input and actual compiled source files")
        need(a == (paths[1].parent / original_unit["path"]).resolve(strict=True),
             "the original unit is the unchanged manifest's actual input")
        left, right = bind(a, row["sha256"]), bind(b, row["sha256"])
        need(left == right, "all original source bytes equal the actual compiled copy")
        identities.append(dict(name=row["name"], bytes=len(left), sha256=sha(left),
                               original_path=str(a), compiled_path=str(b)))
    return dict(value, source_path=str(paths[0]), original_source_manifest=str(paths[1]),
                cold_manifest_path=str(paths[2]), unit_source_paths=identities)


def backend_recipe_rows(implementation, name, after_standard, profile):
    need(name in ("prepare.py", "rewrite.py", "recipes_core.py", "recipes_numeric.py",
                  "recipes_dependencies.py", "recipes_structural.py"), "one original metadata source")
    rows = implementation.materializer_metadata_replacements(name, after_standard, profile)
    need(type(rows) is list and all(type(r) in (tuple, list) and len(r) == 3
         and all(type(v) is str for v in r) and r[1] and r[1] != r[2] for r in rows),
         "explicit backend source edits, not an unrecorded monkeypatch")
    if name == "recipes_core.py":
        nodes = [n for n in ast.parse(after_standard).body
                 if isinstance(n, ast.FunctionDef) and n.name == "qualification"]
        need(len(nodes) == 1 and len(rows) == 1,
             "exactly one complete qualification-recipe replacement")
        whole = ast.get_source_segment(after_standard.decode(), nodes[0])
        before, after = rows[0][1:]
        need(before.rstrip("\n") == whole and before in after_standard.decode(),
             "the replacement names the entire original qualification function")
        emitted = ast.parse(after)
        need(len(emitted.body) == 1 and isinstance(emitted.body[0], ast.FunctionDef)
             and emitted.body[0].name == "qualification"
             and ast.dump(emitted.body[0].args, include_attributes=False)
                 == ast.dump(nodes[0].args, include_attributes=False),
             "same complete recipe API without injected declarations or statements")
    else:
        need(rows == [], "all other original metadata recipes remain unchanged beyond fixed identities")
    return rows
