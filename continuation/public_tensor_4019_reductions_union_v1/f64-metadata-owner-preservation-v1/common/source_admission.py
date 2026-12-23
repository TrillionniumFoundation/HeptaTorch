#!/usr/bin/env python3
"""Compose the complete c7 four-parent admission with the exact F64 metadata Owner successor."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import types

FIXED = json.loads("{\"parent_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/source_admission.py\",\"blob_sha\":\"b8f27c37bec7600e9b8818d6231b1ab0879cce50\",\"bytes\":10681,\"sha256\":\"b3fe6ee3724b3d9b5c60d1ce1adc8f144ddf312882e6c5cc5d0f89c1d7941d1d\"},\"parent_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/source-admission-input.json\",\"blob_sha\":\"d16182f93599d6972fe02f96e0e5bdff366b1e22\",\"bytes\":2804,\"sha256\":\"47c60ee274ce0a303990550c32f553f284c1b56c31883c7cfdd30fde46eaad66\"},\"owner_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/source_controls.py\",\"blob_sha\":\"6d1121705a767680ba8a705d87459af992685256\",\"bytes\":52841,\"sha256\":\"e0c066e793ce3329c78f945260ec7b7b92202d3f05848c45be9ec79bab149b4d\"},\"owner_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/source-input.json\",\"blob_sha\":\"d8936b9a927af27a507e4f8989b972cb529e5176\",\"bytes\":46727,\"sha256\":\"e770361ac1daaeb0a04ef33032157def4ed35b389ea2352a3b49b2d9cc47482b\"},\"owner_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"a7f3d5c089fc45af60d4e0cbee08f73a8dc2643f\",\"bytes\":44146,\"sha256\":\"66a44e4573658e7fe42e2b4001cd9bf3e18c488bc4352ce51cbd3ce77902adc1\"},\"complete_units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"ef86ee20a394baf1a5fe5c876ca7ede1884b05bf\",\"bytes\":152900,\"sha256\":\"c5be0a8852991322c5891abb1fee2ca344f99bf42aa783232db24e558b568e60\"},\"construction\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/construction.json\",\"blob_sha\":\"3de0c52e4175a5d82bef68a12112b6f6b84d5d84\",\"bytes\":18239,\"sha256\":\"5f82882ccf1616c77c3bc135bdc135a1c26d2a24869549d714173a5d03d3e7f2\"},\"predecessor_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/owner-repair-component.json\",\"blob_sha\":\"4452cdd92f1cfded69a1c1da724e323a0d67929c\",\"bytes\":36221,\"sha256\":\"a0d3f53d9ebb9b08bfa49009d357f800429c0efe3ce23c4f404ad217d2f6c1f0\"},\"predecessor_owner\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/owners.hepta\",\"blob_sha\":\"c7cc035dc34abf1015f264d3cae42cda02a1a1f2\",\"bytes\":47630,\"sha256\":\"1be678d28bb9893a92d0b9f0b832e60481e74735a8c081e2a0a2ef885e5ad8cd\"},\"predecessor_units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"d8aace08b061b94515fd2560d558d4342ca2f03f\",\"bytes\":152888,\"sha256\":\"4aa0b3451818dbc48fc43474d297a2a224e0916e6944c9603af60dc736b2c3f4\"}}")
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
    need(I["schema"] == "heptatorch.f64-metadata-owner-preservation.source-admission-input.v1"
         and I["fixed"] == FIXED, "one exact Owner successor source-admission declaration")
    parent_module = module(FIXED["parent_program"], "owner_successor_original_four_parent_source")
    parent = parent_module.verify_union(root, FIXED["parent_input"], external_bind)
    need(parent["schema"] == "heptatorch.scalar-index-owner-repair.actual-parent-source-admission.v1"
         and parent["status"] == "PASS_ACTUAL_CPYTHON_SOURCE_ONLY"
         and parent["actual_CPython"] is True and parent["actual_compiler"] is False
         and parent["actual_native"] is False and parent["actual_Torch"] is False
         and parent["original_Owner_unchanged"] is False
         and parent["exact_owner_successor_verified"] is True
         and parent["candidate_owner_component"] == FIXED["predecessor_component"]
         and parent["complete_owner_unit_inputs"] == FIXED["predecessor_units"]
         and parent["complete_owner_source_admission"]["candidate_owner"] == FIXED["predecessor_owner"]
         and len(parent["whole_parent_routes"]) == 256
         and len(parent["complete_current_owner_routes"]) == 64,
         "entire actual c7 predecessor admission including all original four-parent64 routes")
    owner_module = module(FIXED["owner_program"], "owner_successor_actual_complete_source")
    owner = owner_module.verify(root, FIXED["owner_input"], external_bind, controls=False)
    construction = decode(read(FIXED["construction"]))
    component = decode(read(FIXED["owner_component"]))
    units = decode(read(FIXED["complete_units"]))
    need(owner["status"] == "PASS_ACTUAL_F64_METADATA_OWNER_CPYTHON_SOURCE_ONLY"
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
         and owner["complete_exported_functions"] == construction["main"]["global_exports"] == 4030
         and owner["predecessor_candidate_owner"] == FIXED["predecessor_owner"]
         and component["scalar_query_predecessor_component"] == FIXED["predecessor_component"]
         and component["scalar_query_predecessor_manifest"] == FIXED["predecessor_units"]
         and owner["arithmetic_core_aggregate_changed"] is False
         and owner["C11_execution_bridge_changed"] is False,
         "entire F64 metadata HIA Owner gate and all64 endpoint identities")
    by_name = {row["name"]: row for row in owner["complete_unit_routes"]}
    need(len(by_name) == 64 and by_name["owners"]["whole_equal"] is False
         and all(row["whole_equal"] for name, row in by_name.items() if name != "owners"),
         "only the complete original Owner unit changes")
    predecessor_by_name = {row["name"]: row for row in parent["complete_current_owner_routes"]}
    need(len(predecessor_by_name) == 64 and set(predecessor_by_name) == set(by_name),
         "complete c7 and F64 metadata module populations")
    direct_routes = []
    for name, current in by_name.items():
        previous = predecessor_by_name[name]
        need(previous["before"] == current["before"]
             and (previous["after"] == current["after"]) is (name != "owners"),
             "exact c7-to-F64 endpoints and only the HIA Owner unit changes")
        direct_routes.append(dict(name=name, before=previous["after"], after=current["after"],
                                  original_before=current["before"], whole_equal=name != "owners"))
    routes = []
    for row in parent["whole_parent_routes"]:
        current = by_name[row["name"]]
        previous = predecessor_by_name[row["name"]]
        need(row["after"] == previous["after"]
             and row["core_parent_after"] == current["before"],
             "complete c7 route endpoint and exact original core predecessor")
        routes.append(dict(parent=row["parent"], name=row["name"], before=row["before"],
                           after=current["after"], core_parent_after=row["core_parent_after"],
                           c7_parent_after=row["after"],
                           exact_owner_patch_applied=row["name"] == "owners"))
    need(len(routes) == len({(row["parent"], row["name"]) for row in routes}) == 256
         and sum(row["exact_owner_patch_applied"] for row in routes) == 4
         and len(direct_routes) == 64 and sum(row["whole_equal"] for row in direct_routes) == 63,
         "all four complete whole64 routes and the direct c7 HIA Owner successor")
    result = copy.deepcopy(parent)
    result.update(schema="heptatorch.f64-metadata-owner-preservation.actual-parent-source-admission.v1",
                  candidate_component=parent["candidate_component"],
                  candidate_owner_component=FIXED["owner_component"],
                  complete_owner_unit_inputs=FIXED["complete_units"],
                  core_parent_source_program=parent["core_parent_source_program"],
                  core_parent_source_input=parent["core_parent_source_input"],
                  complete_original_four_parent_source_admission=parent["complete_original_four_parent_source_admission"],
                  c7_parent_source_program=FIXED["parent_program"],
                  c7_parent_source_input=FIXED["parent_input"],
                  complete_c7_predecessor_source_admission=parent,
                  complete_c7_to_metadata_unit_routes=direct_routes,
                  exact_c7_predecessor_verified=True,
                  exact_F64_metadata_domain_successor_verified=True,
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
    result["complete_original_core_input_pins"] = parent["complete_original_core_input_pins"]
    result["complete_c7_predecessor_input_pins"] = parent["complete_input_pins"]
    combined = {pin["path"]: copy.deepcopy(pin) for pin in parent["complete_input_pins"]}
    for pin in ([row["pin"] for row in owner["complete_source_inputs"]]
                + [row["pin"] for row in read_rows.values()]):
        previous = combined.setdefault(pin["path"], pin)
        need(all(previous[key] == pin[key] for key in PIN_FIELDS),
             "one complete source identity across original and successor input inventories")
    result["complete_input_pins"] = [combined[path] for path in sorted(combined)]
    return result
