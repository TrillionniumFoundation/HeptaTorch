#!/usr/bin/env python3
"""Compose the complete c7 four-parent admission with the exact F64 metadata Owner successor."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import types

FIXED = json.loads("{\"parent_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/source_admission.py\",\"blob_sha\":\"68cc2eebb6d25ce315a83a35835a2c6c33e472ea\",\"bytes\":14211,\"sha256\":\"0f2894ce42cb23c1aefbc447999283ed6fb636e228d6284e05215fbab56f0105\"},\"parent_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/source-admission-input.json\",\"blob_sha\":\"666e8e28bb683e3ff5cd6766641183860a5e413a\",\"bytes\":3970,\"sha256\":\"bc4275e4a17311dce5a7f90699b4a0360505ace858725bda5db2a92426d8c6c1\"},\"owner_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/source_controls.py\",\"blob_sha\":\"b236643526b168b2df923104a1a6e4dbfec36be4\",\"bytes\":32375,\"sha256\":\"247fe83a443f75d557c238823d8a5a08dcaa357599048d70d4cdb29112a799a4\"},\"owner_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/source-input.json\",\"blob_sha\":\"14675ee27cfe30215acde131bb2dcde1c009cfa5\",\"bytes\":50690,\"sha256\":\"3f4244ddd3220860d8c6a6d8f0a3a81777ad76f0706bd9e958eea1cfdad69f22\"},\"owner_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"737e48f1449c8499f2ccc926f09e4f25c0234c32\",\"bytes\":62485,\"sha256\":\"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984\"},\"complete_units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"746b217187595d54a2db4aa83a940e3bdd0d7f5b\",\"bytes\":153001,\"sha256\":\"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8\"},\"construction\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/common/construction.json\",\"blob_sha\":\"3f5bd813e6943b0f71296ce4b089bef3c91176b8\",\"bytes\":20502,\"sha256\":\"fcef1f3688b30dcb5240ffc9b7bc9c178cca3b18888b661c8746879476e89e50\"},\"predecessor_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"a7f3d5c089fc45af60d4e0cbee08f73a8dc2643f\",\"bytes\":44146,\"sha256\":\"66a44e4573658e7fe42e2b4001cd9bf3e18c488bc4352ce51cbd3ce77902adc1\"},\"predecessor_owner\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"8438302f616cb34c2ff245ce0839422509a3fb73\",\"bytes\":49169,\"sha256\":\"97deafd2dd8161954ac4949247b48346d617e0ac929dc129d30791e6599a145e\"},\"predecessor_units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"ef86ee20a394baf1a5fe5c876ca7ede1884b05bf\",\"bytes\":152900,\"sha256\":\"c5be0a8852991322c5891abb1fee2ca344f99bf42aa783232db24e558b568e60\"},\"predecessor_construction\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/construction.json\",\"blob_sha\":\"3de0c52e4175a5d82bef68a12112b6f6b84d5d84\",\"bytes\":18239,\"sha256\":\"5f82882ccf1616c77c3bc135bdc135a1c26d2a24869549d714173a5d03d3e7f2\"}}")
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
    need(I["schema"] == "heptatorch.float32-metadata-owner-preservation.source-admission-input.v1"
         and I["fixed"] == FIXED, "one exact Owner successor source-admission declaration")
    parent_module = module(FIXED["parent_program"], "owner_successor_original_four_parent_source")
    parent = parent_module.verify_union(root, FIXED["parent_input"], external_bind)
    need(parent["schema"] == "heptatorch.f64-metadata-owner-preservation.actual-parent-source-admission.v1"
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
         "entire actual F64 predecessor admission including all original four-parent64 and c7 routes")
    owner_module = module(FIXED["owner_program"], "owner_successor_actual_complete_source")
    owner = owner_module.verify(root, FIXED["owner_input"], external_bind, controls=False)
    construction = decode(read(FIXED["construction"]))
    component = decode(read(FIXED["owner_component"]))
    units = decode(read(FIXED["complete_units"]))
    need(owner["status"] == "PASS_COMPLETE_FLOAT32_OWNER_SOURCE_GRAPH_READBACK_ONLY"
         and owner["schema"] == "heptatorch.float32-metadata-owner-preservation.actual-source-admission.v1"
         and owner["controls_requested"] is False
         and owner["full_current_SOURCE_controls_completed"] is False
         and owner["current_source_classifier_control_count"] == 0
         and owner["current_source_classifier_positive_count"] == 0
         and owner["current_source_classifier_fallback_count"] == 0
         and owner["portable_rejection_control_count"] == 0
         and owner["original106_and76_and10_and10_controls_reexecuted"] is False
         and owner["actual_HIA_source_control_flow_interpreted"] is False
         and owner["complete_unit_routes_are_direct_F64_to_float32_successor"] is True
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
         and component["predecessor_component"] == FIXED["predecessor_component"]
         and component["parent_complete_unit_inputs"] == FIXED["predecessor_units"]
         and component["scalar_query_predecessor_component"] ==
             decode(read(FIXED["predecessor_component"]))["scalar_query_predecessor_component"]
         and component["scalar_query_predecessor_manifest"] ==
             decode(read(FIXED["predecessor_component"]))["scalar_query_predecessor_manifest"]
         and owner["arithmetic_core_aggregate_changed"] is False
         and owner["C11_execution_bridge_changed"] is False,
         "entire float32 metadata HIA Owner graph readback and all64 direct endpoint identities")
    by_name = {row["name"]: row for row in owner["complete_unit_routes"]}
    need(len(by_name) == 64 and by_name["owners"]["whole_equal"] is False
         and all(row["whole_equal"] for name, row in by_name.items() if name != "owners"),
         "only the complete original Owner unit changes")
    predecessor_by_name = {row["name"]: row for row in parent["complete_current_owner_routes"]}
    predecessor_construction = decode(read(FIXED["predecessor_construction"]))
    need(len(predecessor_by_name) == 64 and set(predecessor_by_name) == set(by_name)
         and parent["source_construction"] == FIXED["predecessor_construction"]
         and construction["direct_f64_predecessor_construction"] == FIXED["predecessor_construction"]
         and construction["baseline_owner_before"] == predecessor_construction["owner_before"],
         "complete F64 and float32 populations with exact original baseline Owner")
    direct_routes, cumulative_routes = [], []
    for name, current in by_name.items():
        previous = predecessor_by_name[name]
        need(previous["after"] == current["before"]
             and (previous["after"] == current["after"]) is (name != "owners"),
             "exact F64-to-float32 direct endpoints and only the HIA Owner unit changes")
        direct_routes.append(dict(name=name, before=current["before"], after=current["after"],
                                  original_before=previous["before"], whole_equal=name != "owners"))
        cumulative_routes.append(dict(name=name, before=previous["before"], after=current["after"],
                                      whole_equal=previous["before"] == current["after"]))
    routes = []
    for row in parent["whole_parent_routes"]:
        current = by_name[row["name"]]
        previous = predecessor_by_name[row["name"]]
        need(row["after"] == previous["after"] == current["before"]
             and row["core_parent_after"] == previous["before"],
             "complete historical route and exact original core plus direct F64 predecessor")
        retained = copy.deepcopy(row)
        retained.update(after=current["after"], f64_parent_after=row["after"],
                        exact_owner_patch_applied=row["name"] == "owners")
        routes.append(retained)
    need(len(routes) == len({(row["parent"], row["name"]) for row in routes}) == 256
         and sum(row["exact_owner_patch_applied"] for row in routes) == 4
         and len(direct_routes) == len(cumulative_routes) == 64
         and sum(row["whole_equal"] for row in direct_routes) == 63
         and sum(row["whole_equal"] for row in cumulative_routes) == 63
         and len(parent["complete_c7_to_metadata_unit_routes"]) == 64
         and parent["exact_c7_predecessor_verified"] is True
         and parent["exact_F64_metadata_domain_successor_verified"] is True,
         "all original256 routes, old c7-to-F64 route and new64 direct float32 route retained")
    result = copy.deepcopy(parent)
    result.update(schema="heptatorch.float32-metadata-owner-preservation.actual-parent-source-admission.v1",
                  candidate_component=parent["candidate_component"],
                  candidate_owner_component=FIXED["owner_component"],
                  complete_owner_unit_inputs=FIXED["complete_units"],
                  core_parent_source_program=parent["core_parent_source_program"],
                  core_parent_source_input=parent["core_parent_source_input"],
                  complete_original_four_parent_source_admission=parent["complete_original_four_parent_source_admission"],
                  f64_parent_source_program=FIXED["parent_program"],
                  f64_parent_source_input=FIXED["parent_input"],
                  complete_f64_predecessor_source_admission=parent,
                  complete_f64_to_float32_unit_routes=direct_routes,
                  exact_F64_predecessor_verified=True,
                  exact_float32_metadata_domain_successor_verified=True,
                  complete_owner_source_admission=owner,
                  owner_source_input=FIXED["owner_input"],
                  source_construction=FIXED["construction"],
                  whole_parent_routes=routes,
                  complete_current_owner_routes=cumulative_routes,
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
    result["complete_f64_predecessor_input_pins"] = parent["complete_input_pins"]
    combined = {pin["path"]: copy.deepcopy(pin) for pin in parent["complete_input_pins"]}
    for pin in ([row["pin"] for row in owner["complete_source_inputs"]]
                + [row["pin"] for row in read_rows.values()]):
        previous = combined.setdefault(pin["path"], pin)
        need(all(previous[key] == pin[key] for key in PIN_FIELDS),
             "one complete source identity across original and successor input inventories")
    result["complete_input_pins"] = [combined[path] for path in sorted(combined)]
    return result
