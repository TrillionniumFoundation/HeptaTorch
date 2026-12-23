#!/usr/bin/env python3
"""Compose the complete original four-parent source admission with the exact Owner successor."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import types

FIXED = json.loads("{\"parent_program\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/source_admission.py\",\"blob_sha\":\"3c86f200491dafcd6c4c623b9864d31b38b7ad0a\",\"bytes\":48879,\"sha256\":\"72ceee7c6e4c458d05fe58f6230649a2145938fd9fd560c6012bdc8262611b3d\"},\"parent_input\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/source-input.json\",\"blob_sha\":\"c47b6aa20c755a6a06b95889ffe2bdc8ea86a3da\",\"bytes\":8526,\"sha256\":\"f292a7886089f4a657f6374eebb40f0cdf3a4db04572b4cb7e910e99ce5f873b\"},\"owner_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/source_controls.py\",\"blob_sha\":\"21eadf6254a9b803dfe4b067220e70d99af5e111\",\"bytes\":46255,\"sha256\":\"c1323db6184bbca21a6a0f9e883aa13925e61fc1dda098481294353b0a895be2\"},\"owner_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/source-input.json\",\"blob_sha\":\"73da5917cc16d749919c8dd58140707a1255aca4\",\"bytes\":39431,\"sha256\":\"8fe323db6890fe5240c64b1d9e0752190374dbe291df6d9704c67acde9391439\"},\"owner_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/owner-repair-component.json\",\"blob_sha\":\"4452cdd92f1cfded69a1c1da724e323a0d67929c\",\"bytes\":36221,\"sha256\":\"a0d3f53d9ebb9b08bfa49009d357f800429c0efe3ce23c4f404ad217d2f6c1f0\"},\"complete_units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"d8aace08b061b94515fd2560d558d4342ca2f03f\",\"bytes\":152888,\"sha256\":\"4aa0b3451818dbc48fc43474d297a2a224e0916e6944c9603af60dc736b2c3f4\"},\"construction\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/construction.json\",\"blob_sha\":\"09a58dd40dcc1095412d1f391402290c35c0ea56\",\"bytes\":17154,\"sha256\":\"eb0bb7e5f328aad8ab9301e57b49ed9f5470da316d62df30870931bf83b464ba\"}}")
PIN_FIELDS = ("path", "blob_sha", "bytes", "sha256")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def whole(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "unique source-admission JSON keys")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def verify_union(root, input_pin, external_bind=None):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "actual isolated CPython3.12 source admission")
    root = Path(root).resolve(strict=True)
    read_rows = {}
    def read(pin):
        need(type(pin) is dict and set(pin) == set(PIN_FIELDS), "exact four-field successor admission pin")
        relative = Path(pin["path"])
        need(not relative.is_absolute() and relative.as_posix() == pin["path"]
             and all(part not in ("", ".", "..") for part in relative.parts),
             "normalized successor input path")
        path = root / relative
        need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
             "whole immutable regular successor input")
        with path.open("rb") as stream:
            import os, stat
            before = os.fstat(stream.fileno())
            need(stat.S_ISREG(before.st_mode) and before.st_size == pin["bytes"]
                 and 0 <= before.st_size <= 1 << 20, "bounded complete successor input")
            raw = stream.read((1 << 20) + 1)
            need(stream.read(1) == b"", "complete successor input EOF")
            after = os.fstat(stream.fileno())
        fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, name) == getattr(after, name) for name in fields)
             and whole(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
             "all three whole successor input identities")
        if external_bind is not None:
            need(external_bind(pin) == raw, "same complete external source custody")
        row = dict(pin=pin, physical={name: getattr(after, name) for name in fields})
        need(pin["path"] not in read_rows or read_rows[pin["path"]] == row,
             "all successor source inputs remain unchanged")
        read_rows[pin["path"]] = row
        return raw
    def module(pin, name):
        value = types.ModuleType(name)
        value.__file__ = str(root / pin["path"])
        exec(compile(read(pin), value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
        return value
    I = decode(read(input_pin))
    need(I["schema"] == "heptatorch.scalar-index-owner-repair.source-admission-input.v1"
         and I["fixed"] == FIXED, "one exact Owner successor source-admission declaration")
    parent_module = module(FIXED["parent_program"], "owner_successor_original_four_parent_source")
    parent = parent_module.verify_union(root, FIXED["parent_input"], external_bind)
    need(parent["status"] == "PASS_ACTUAL_CPYTHON_SOURCE_ONLY"
         and parent["actual_CPython"] is True and parent["actual_compiler"] is False
         and parent["actual_native"] is False and parent["actual_Torch"] is False
         and parent["original_Owner_unchanged"] is True
         and len(parent["whole_parent_routes"]) == 256,
         "complete original four-parent64 routes are independently recomputed")
    owner_module = module(FIXED["owner_program"], "owner_successor_actual_complete_source")
    owner = owner_module.verify(root, FIXED["owner_input"], external_bind, controls=False)
    construction = decode(read(FIXED["construction"]))
    component = decode(read(FIXED["owner_component"]))
    units = decode(read(FIXED["complete_units"]))
    need(owner["status"] == "PASS_ACTUAL_SCALAR_INDEX_OWNER_CPYTHON_SOURCE_ONLY"
         and owner["actual_CPython"] is True and owner["actual_HIA_compiler"] is False
         and owner["actual_native"] is False and owner["actual_Torch"] is False
         and owner["source_input"] == FIXED["owner_input"]
         and owner["component"] == FIXED["owner_component"]
         and owner["core_aggregate"] == parent["candidate_source"] == construction["candidate_source"]
         and owner["candidate_owner"] == component["candidate_owner"] == construction["owner_after"]
         and owner["parent_owner"] == component["original_owner"] == construction["owner_before"]
         and owner["candidate_owner_probe"] == construction["probe"]["owner_probe"]
         and len(owner["complete_unit_routes"]) == len(units["complete_units"]) == 64
         and owner["unchanged_units"] == 63
         and owner["complete_defined_functions"] == construction["main"]["native_definitions"] == 4047
         and owner["complete_exported_functions"] == construction["main"]["global_exports"] == 4030,
         "entire new Owner source gate and all64 endpoint identities")
    by_name = {row["name"]: row for row in owner["complete_unit_routes"]}
    need(len(by_name) == 64 and by_name["owners"]["whole_equal"] is False
         and all(row["whole_equal"] for name, row in by_name.items() if name != "owners"),
         "only the complete original Owner unit changes")
    routes = []
    for row in parent["whole_parent_routes"]:
        current = by_name[row["name"]]
        need(row["after"] == current["before"], "whole exact parent-to-current source endpoint")
        routes.append(dict(parent=row["parent"], name=row["name"], before=row["before"],
                           after=current["after"], core_parent_after=row["after"],
                           exact_owner_patch_applied=row["name"] == "owners"))
    need(len(routes) == len({(row["parent"], row["name"]) for row in routes}) == 256
         and sum(row["exact_owner_patch_applied"] for row in routes) == 4,
         "all four complete whole64 parent routes explicitly cross the Owner successor")
    result = copy.deepcopy(parent)
    result.update(schema="heptatorch.scalar-index-owner-repair.actual-parent-source-admission.v1",
                  candidate_component=parent["candidate_component"],
                  candidate_owner_component=FIXED["owner_component"],
                  complete_owner_unit_inputs=FIXED["complete_units"],
                  core_parent_source_program=FIXED["parent_program"],
                  core_parent_source_input=FIXED["parent_input"],
                  complete_original_four_parent_source_admission=parent,
                  complete_owner_source_admission=owner,
                  owner_source_input=FIXED["owner_input"],
                  source_construction=FIXED["construction"],
                  whole_parent_routes=routes,
                  complete_current_owner_routes=owner["complete_unit_routes"],
                  main=construction["main"], probe=owner["probe_source_counts"],
                  original_Owner_unchanged=False, exact_owner_successor_verified=True,
                  all63_non_owner_units_unchanged=True,
                  whole_four_parent_inverses_and_owner_inverse_verified=True,
                  numerical_comparators_and_Owner_predicates_unchanged=True)
    before_rows = copy.deepcopy(read_rows)
    for row in list(before_rows.values()):
        read(row["pin"])
    need(read_rows == before_rows, "all complete successor admission inputs rechecked")
    result["complete_successor_input_readbacks"] = [read_rows[path] for path in sorted(read_rows)]
    result["complete_original_core_input_pins"] = parent["complete_input_pins"]
    combined = {pin["path"]: copy.deepcopy(pin) for pin in parent["complete_input_pins"]}
    for pin in ([row["pin"] for row in owner["complete_source_inputs"]]
                + [row["pin"] for row in read_rows.values()]):
        previous = combined.setdefault(pin["path"], pin)
        need(all(previous[key] == pin[key] for key in PIN_FIELDS),
             "one complete source identity across original and successor input inventories")
    result["complete_input_pins"] = [combined[path] for path in sorted(combined)]
    return result
