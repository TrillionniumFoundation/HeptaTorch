#!/usr/bin/env python3
"""Compose complete original F64 common ancestry with tracked Owner and HELD logical source."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import types

FIXED = json.loads("{\"parent_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/source_admission.py\",\"blob_sha\":\"68cc2eebb6d25ce315a83a35835a2c6c33e472ea\",\"bytes\":14211,\"sha256\":\"0f2894ce42cb23c1aefbc447999283ed6fb636e228d6284e05215fbab56f0105\"},\"parent_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/common/source-admission-input.json\",\"blob_sha\":\"666e8e28bb683e3ff5cd6766641183860a5e413a\",\"bytes\":3970,\"sha256\":\"bc4275e4a17311dce5a7f90699b4a0360505ace858725bda5db2a92426d8c6c1\"},\"owner_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source_controls.py\",\"blob_sha\":\"7402a299aa3dd76cd7d3143f1cea1d48c886e115\",\"bytes\":94432,\"sha256\":\"6d8c944e29080056a78b65c1310922233bcf6ff1d110e4e7734bf346e3b7e3f7\"},\"owner_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source-input.json\",\"blob_sha\":\"df7cf8eca15cf682360f3ff5b2a7a6ae1a345935\",\"bytes\":66185,\"sha256\":\"275eb341aa7a01b42a7397c2b01458a974ed67947c759e9d0e4de157bf38f8cf\"},\"owner_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"0fff0a64173adfeb64a5fe7f42c738d2d4a2efc8\",\"bytes\":83478,\"sha256\":\"cb53df7f677ba5c7f382ce80fc2618562503cc8e7a2131b11961f90617e53159\"},\"complete_units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"e84820628940751660b3177396da965985b38339\",\"bytes\":152908,\"sha256\":\"e1b472cb6c6514bd6ebda7a176d177ca9848618854efcded5f0df9da891d2ac4\"},\"construction\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/construction.json\",\"blob_sha\":\"78d59f2a9b9a03a6e95f284d905db50d6fd3e00c\",\"bytes\":21913,\"sha256\":\"f9daf3fc7659d1c8c98eafd435e87896610b9e499ffca8bee37a9e44575d70ab\"},\"predecessor_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"a7f3d5c089fc45af60d4e0cbee08f73a8dc2643f\",\"bytes\":44146,\"sha256\":\"66a44e4573658e7fe42e2b4001cd9bf3e18c488bc4352ce51cbd3ce77902adc1\"},\"predecessor_owner\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"8438302f616cb34c2ff245ce0839422509a3fb73\",\"bytes\":49169,\"sha256\":\"97deafd2dd8161954ac4949247b48346d617e0ac929dc129d30791e6599a145e\"},\"predecessor_units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"ef86ee20a394baf1a5fe5c876ca7ede1884b05bf\",\"bytes\":152900,\"sha256\":\"c5be0a8852991322c5891abb1fee2ca344f99bf42aa783232db24e558b568e60\"},\"logical_verifier\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/package_verifier.py\",\"blob_sha\":\"13eb5ab15e9ee1e1cacc4b2d15a992836734f813\",\"bytes\":27144,\"sha256\":\"6ae9ccd68fa7cf94a8fb2bcc0c40c5e4482ae788405180498804336f73447066\"},\"logical_fixture\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/fixture-input.json\",\"blob_sha\":\"10d117754c3c9583f2f5e95ee9b36ba9e80c5d44\",\"bytes\":219192,\"sha256\":\"96b344ad817912df54e6f34726078694eddf6da81f9301e980086007a9953d57\"},\"logical_component\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/source-composition-component.json\",\"blob_sha\":\"845f51e643ad1ebac81312829b4fad2245823dc3\",\"bytes\":579669,\"sha256\":\"4f3d598dcc982e65a998018145d7f0aec61f61900cf2a1bd7df42474e01d7c5f\"},\"logical_runtime\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/candidate-tensors.py\",\"blob_sha\":\"28a63e1dd434cd2c3fe7d3d0aa6e1e60e40996eb\",\"bytes\":165090,\"sha256\":\"13297381cd433227a750f025d563fd84303526b0711a5c6933fbd33d980ca45f\"},\"logical_qualifier\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/candidate_admission.py\",\"blob_sha\":\"f5f829b21a3574787acca464e5717535be013e3b\",\"bytes\":63902,\"sha256\":\"d5de9fc5c691a99e1ab0aaa270b2191835a24bb51cf59270ba55550c75258f7a\"},\"logical_profile\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/source-profile.json\",\"blob_sha\":\"78c37fca50b13530e1e03e9d2172334605de2a77\",\"bytes\":3679,\"sha256\":\"d4d4c333db7935c423da51cee2d94156a99a5f78e6498816d7294fb35a96ae6f\"},\"logical_source_program\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/source_controls.py\",\"blob_sha\":\"06a9da4686db49517d9ce571e3a87d8b4a034703\",\"bytes\":62605,\"sha256\":\"012d254ab23d7edfe3d77daa7fb6d0e8cd4bd8da4019ca469c3942d0dab0a2b5\"},\"logical_source_boundary_derivation\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/report-json-boundary-fix-v1/source-derivation.json\",\"blob_sha\":\"734ca72bc7435768c9b2217aef54f03d52815b16\",\"bytes\":162929,\"sha256\":\"55b885e0ecabf0f48237f3db20b8872a0b9aed104af0b9c860bd53aec4a48363\"},\"current_owner_probe\":{\"path\":\"continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/common/owners_probe.hepta\",\"blob_sha\":\"ee8bb6edab410d20867a68189f5c4848b6b2ed23\",\"bytes\":52979,\"sha256\":\"d90d8be98196cd102a720b03c51056b7543458b3665d33dc66112bf11d8cb0a1\"}}")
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



# Only complete descriptors selected from these five fixed JSON bodies cross this boundary.
ANCESTOR_DESCRIPTOR_SOURCES = json.loads("{\"numerical_bundle\":{\"path\":\"continuation/f64_mean_ad_v1/avx2-reduction-order-v1/reduction-bundle.json\",\"blob_sha\":\"35f1745c1c24c2ff132d734d58de3dc59480690f\",\"bytes\":44478,\"sha256\":\"b61058db27b874018d6f0002c671b9e72d2e3c167fe2cd9b88c72e991ec15d4d\"},\"export_units\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/export-closure-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"638f87aedf5d2df45785e81ba50bb8ac40079c8b\",\"bytes\":126272,\"sha256\":\"6f83aeb2ab553076e889dfdd56490ffb1db68199f7229f7acbbdffa05747f583\"},\"portable_parent_units\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/complete-64-unit-inputs.json\",\"blob_sha\":\"e219140fc783e1c89b7b356aa051e109cd6c9059\",\"bytes\":126218,\"sha256\":\"974144e120981682f6401a90fbc6e77a288f833f460065405fdb682bb8412c5e\"},\"base_contract\":{\"path\":\"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/contract.json\",\"blob_sha\":\"191540daad5585891282fffd02662cdc661b0a61\",\"bytes\":252799,\"sha256\":\"8de57c1a1b4e30bb846f90b6539b247959f848c11103aa40dc98ff7fc207dd7c\"},\"aggregate_parts\":{\"blob_sha\":\"eda313485ff85b8214029e293ba19eb374168240\",\"bytes\":3254,\"path\":\"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_v1/complete-plan.json.parts-manifest.json\",\"sha256\":\"a84a92dcca0cea380f75c4f9e96360a85292ea940d2ca9c3f825398a35922033\"}}")
ANCESTOR_DESCRIPTOR_CONTROL_NAMES = (
    "original-four-field-registry-rejects-all73-decorated-descriptors",
    "all73-exact-descriptors-and-canonical-requests-read-the-same-source",
    "all87-fixed-metadata-values-refused-before-delegation",
    "all73-unknown-fields-refused-before-delegation",
    "all73-changed-paths-refused-before-delegation",
    "all73-changed-Git-identities-refused-before-delegation",
    "all73-changed-byte-counts-refused-before-delegation",
    "all73-changed-SHA256-identities-refused-before-delegation",
    "all73-missing-identity-fields-refused-before-delegation",
    "all21-integer-metadata-values-refuse-bool-and-float-aliases",
    "four-field-unknown-identities-still-rejected-by-original-registry",
    "non-dictionary-descriptors-refused-before-delegation",
)


def exact_ancestor_descriptor(left, right):
    return (type(left) is dict and type(right) is dict and set(left) == set(right)
            and all(type(left[key]) is type(right[key]) and left[key] == right[key]
                    for key in right))


def ancestor_descriptor_inventory(read):
    values, source_rows = {}, []
    for role, pin in ANCESTOR_DESCRIPTOR_SOURCES.items():
        need(type(pin) is dict and set(pin) == set(PIN_FIELDS),
             "exact four-field original descriptor-container pin")
        raw = read(pin)
        need(type(raw) is bytes and whole(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
             "whole fixed original descriptor container")
        values[role] = decode(raw)
        source_rows.append(dict(role=role, pin=copy.deepcopy(pin), whole_original_bytes_verified=True))
    requests = []
    def selected(source_role, pointer, descriptor, extra):
        need(type(descriptor) is dict and set(descriptor) == set(PIN_FIELDS) | set(extra),
             "complete selected ancestor descriptor field set")
        need(type(descriptor["path"]) is str and type(descriptor["blob_sha"]) is str
             and type(descriptor["bytes"]) is int and type(descriptor["sha256"]) is str,
             "original descriptor identity types")
        if extra:
            requests.append(dict(source_role=source_role, json_pointer=pointer,
                                 descriptor=copy.deepcopy(descriptor)))
    numerical = values["numerical_bundle"]
    need(numerical["original_function_provider_unit58"]["role"] == "union58"
         and numerical["proposed_new_provider_unit57"]["name"] == "main_callforward_3908_v1_57",
         "both exact metadata roles in the original failure bundle")
    selected("numerical_bundle", "/original_function_provider_unit58",
             numerical["original_function_provider_unit58"], ("role",))
    selected("numerical_bundle", "/proposed_new_provider_unit57",
             numerical["proposed_new_provider_unit57"], ("name",))
    units = values["export_units"]["complete_units"]
    prior = values["portable_parent_units"]["complete_units"]
    need(type(units) is list and type(prior) is list and len(units) == len(prior) == 64
         and len({row["name"] for row in units}) == 64
         and [row["name"] for row in units] == [row["name"] for row in prior],
         "the complete unchanged export and portable-parent unit populations")
    selected_positions = 2
    for index, row in enumerate(units):
        for population in ("base", "typed_parent", "mean_parent", "parent_union", "candidate"):
            descriptor = row[population]
            extra = () if set(descriptor) == set(PIN_FIELDS) else ("name",)
            if extra:
                need(descriptor["name"] == row["name"], "original unit name metadata agrees with its complete row")
            selected("export_units", "/complete_units/%d/%s" % (index, population), descriptor, extra)
            selected_positions += 1
    for index, row in enumerate(prior):
        descriptor = row["candidate"]
        extra = () if set(descriptor) == set(PIN_FIELDS) else ("name",)
        if extra:
            need(descriptor["name"] == row["name"], "original portable-parent name metadata agrees")
        selected("portable_parent_units", "/complete_units/%d/candidate" % index, descriptor, extra)
        selected_positions += 1
    probe = values["base_contract"]["probe"]
    need(probe["before"] is None, "complete original probe descriptor retains its absent predecessor")
    selected("base_contract", "/probe", probe, ("before",))
    selected_positions += 1
    manifest = values["aggregate_parts"]
    need(manifest["whole"] == values["base_contract"]["complete_plan_identity"]
         and manifest["complete_original_bytes_verified"] is True
         and manifest["logical_aggregate_GET_permitted"] is False
         and len(manifest["complete_ordered_parts"]) == 7,
         "the original full aggregate remains seven physical parts")
    offset = 0
    for index, descriptor in enumerate(manifest["complete_ordered_parts"]):
        need(type(descriptor["ordinal"]) is type(descriptor["start"]) is type(descriptor["end_exclusive"]) is int
             and descriptor["ordinal"] == index and descriptor["start"] == offset
             and descriptor["end_exclusive"] - descriptor["start"] == descriptor["bytes"],
             "the complete fixed original part ordinal and byte interval")
        selected("aggregate_parts", "/complete_ordered_parts/%d" % index, descriptor,
                 ("ordinal", "start", "end_exclusive"))
        offset = descriptor["end_exclusive"]
        selected_positions += 1
    need(offset == manifest["whole"]["bytes"] == 4555762 and selected_positions == 394,
         "all original consumer descriptor positions and complete aggregate bytes")
    bindings = {}
    for row in requests:
        descriptor = row["descriptor"]
        path = descriptor["path"]
        if path not in bindings:
            bindings[path] = dict(descriptor=copy.deepcopy(descriptor),
                                  canonical_pin={key: descriptor[key] for key in PIN_FIELDS},
                                  provenance=[])
        need(exact_ancestor_descriptor(bindings[path]["descriptor"], descriptor),
             "repeated ancestor aliases have one exact complete descriptor per physical path")
        bindings[path]["provenance"].append(dict(source_role=row["source_role"],
                                                 json_pointer=row["json_pointer"]))
    counts = {role: sum(row["source_role"] == role for row in requests)
              for role in ANCESTOR_DESCRIPTOR_SOURCES}
    need(counts == dict(numerical_bundle=2, export_units=293, portable_parent_units=55,
                        base_contract=1, aggregate_parts=7)
         and len(requests) == 358 and len(bindings) == 73,
         "the closed full-object allowlist and every duplicate alias")
    return dict(schema="heptatorch.logical-tracked.exact-ancestor-descriptor-inventory.v1",
                source_containers=source_rows, selected_consumer_positions=394,
                decorated_descriptor_occurrences=358, canonical_descriptor_occurrences=36,
                unique_full_descriptors=73, distinct_physical_paths=73, duplicate_aliases=285,
                occurrences_by_container=counts,
                bindings=[bindings[path] for path in sorted(bindings)],
                source_descriptor_bytes_changed=False, unknown_metadata_accepted=False,
                original_four_field_reader_changed=False)


def ancestor_descriptor_reader(source_read, external_read):
    inventory = ancestor_descriptor_inventory(source_read)
    bindings = {row["descriptor"]["path"]: copy.deepcopy(row) for row in inventory["bindings"]}
    uses = {}
    def bound(descriptor):
        need(type(descriptor) is dict, "ancestor source request is a plain dictionary")
        if set(descriptor) == set(PIN_FIELDS):
            return external_read(copy.deepcopy(descriptor))
        path = descriptor.get("path")
        expected = bindings.get(path) if type(path) is str else None
        need(expected is not None and exact_ancestor_descriptor(descriptor, expected["descriptor"]),
             "complete fixed ancestor descriptor before four-field delegation")
        canonical = copy.deepcopy(expected["canonical_pin"])
        raw = external_read(canonical)
        need(type(raw) is bytes and whole(raw) == {key: canonical[key] for key in ("blob_sha", "bytes", "sha256")},
             "original complete descriptor delegates to the same verified source bytes")
        uses[path] = uses.get(path, 0) + 1
        return raw
    def snapshot():
        value = copy.deepcopy(inventory)
        value["actual_decorated_request_count"] = sum(uses.values())
        value["actual_distinct_decorated_paths"] = len(uses)
        value["actual_decorated_requests"] = [dict(path=path, requests=uses[path]) for path in sorted(uses)]
        value["all_fixed_decorated_paths_read"] = set(uses) == set(bindings)
        return value
    return bound, snapshot


def source_descriptor_controls(read):
    delegated = []
    def exact_delegate(pin):
        delegated.append(copy.deepcopy(pin))
        return read(pin)
    bound, snapshot = ancestor_descriptor_reader(read, exact_delegate)
    initial = snapshot()
    bindings = initial["bindings"]
    rows = []
    def record(name, details):
        need(name == ANCESTOR_DESCRIPTOR_CONTROL_NAMES[len(rows)], "ordered exact ancestor descriptor SOURCE controls")
        rows.append(dict(name=name, status="PASS", details=details))
    original_refusals = []
    for row in bindings:
        try:
            read(copy.deepcopy(row["descriptor"]))
        except ValueError as error:
            need(str(error) == "exact bound source input", "unchanged original registry rejects decorated inputs")
            original_refusals.append(dict(path=row["descriptor"]["path"], complete_error=str(error)))
        else:
            raise ValueError("original four-field registry accepted decorated ancestor metadata")
    record(ANCESTOR_DESCRIPTOR_CONTROL_NAMES[0], original_refusals)
    positives = []
    for row in bindings:
        canonical = row["canonical_pin"]
        original = read(copy.deepcopy(canonical))
        start = len(delegated)
        adapted = bound(copy.deepcopy(row["descriptor"]))
        unannotated = bound(copy.deepcopy(canonical))
        need(adapted == unannotated == original and type(original) is bytes
             and whole(original) == {key: canonical[key] for key in ("blob_sha", "bytes", "sha256")}
             and delegated[start:] == [canonical, canonical],
             "both exact requests reach the original same-file physical registry")
        positives.append(dict(pin=copy.deepcopy(canonical), whole_identity=whole(original),
                              original_reader_calls=2, same_complete_bytes=True))
    record(ANCESTOR_DESCRIPTOR_CONTROL_NAMES[1], positives)
    def refused(variant, label):
        before = len(delegated)
        try:
            bound(variant)
        except ValueError as error:
            need(str(error) == "complete fixed ancestor descriptor before four-field delegation"
                 and len(delegated) == before,
                 "unknown descriptor is refused before original source-reader delegation")
            return dict(path=variant.get("path"), changed_field=label,
                        complete_error=str(error), delegated_reader_calls=0)
        raise ValueError("mutated complete ancestor descriptor was admitted")
    metadata = []
    for row in bindings:
        for key in sorted(set(row["descriptor"]) - set(PIN_FIELDS)):
            variant = copy.deepcopy(row["descriptor"])
            value = variant[key]
            variant[key] = value + "-changed" if type(value) is str else (False if value is None else value + 1)
            metadata.append(refused(variant, key))
    need(len(metadata) == 87, "every fixed role, name, absent-before and part-position value")
    record(ANCESTOR_DESCRIPTOR_CONTROL_NAMES[2], metadata)
    for control, field in enumerate(("unexpected_metadata", "path", "blob_sha", "bytes", "sha256", "missing_sha256"), 3):
        rejected = []
        for row in bindings:
            variant = copy.deepcopy(row["descriptor"])
            if field == "unexpected_metadata":
                variant[field] = True
            elif field == "path":
                variant[field] += ".unbound"
            elif field in ("blob_sha", "sha256"):
                variant[field] = ("0" if variant[field][0] != "0" else "1") + variant[field][1:]
            elif field == "bytes":
                variant[field] += 1
            else:
                del variant["sha256"]
            rejected.append(refused(variant, field))
        need(len(rejected) == 73, "all full-object aliases individually refuse the changed field")
        record(ANCESTOR_DESCRIPTOR_CONTROL_NAMES[control], rejected)
    type_refusals = []
    for row in bindings:
        for key in sorted(set(row["descriptor"]) - set(PIN_FIELDS)):
            if type(row["descriptor"][key]) is int:
                for replacement in (bool(row["descriptor"][key]), float(row["descriptor"][key])):
                    variant = copy.deepcopy(row["descriptor"])
                    variant[key] = replacement
                    type_refusals.append(refused(variant, key + ":" + type(replacement).__name__))
    need(len(type_refusals) == 42, "all twenty-one exact integer metadata fields reject bool and float")
    record(ANCESTOR_DESCRIPTOR_CONTROL_NAMES[9], type_refusals)
    strict_refusals = []
    for field in PIN_FIELDS:
        variant = copy.deepcopy(bindings[0]["canonical_pin"])
        variant[field] = variant[field] + 1 if field == "bytes" else variant[field] + "changed"
        before = len(delegated)
        try:
            bound(variant)
        except ValueError as error:
            need(str(error) == "exact bound source input" and len(delegated) == before + 1,
                 "canonical unknown identity still reaches and fails the unchanged original registry")
            strict_refusals.append(dict(changed_field=field, complete_error=str(error),
                                        original_registry_delegations=1))
        else:
            raise ValueError("unknown four-field identity was accepted")
    record(ANCESTOR_DESCRIPTOR_CONTROL_NAMES[10], strict_refusals)
    plain_refusals = []
    for variant in (None, []):
        before = len(delegated)
        try:
            bound(variant)
        except ValueError as error:
            need(str(error) == "ancestor source request is a plain dictionary" and len(delegated) == before,
                 "non-object requests fail before source-reader delegation")
            plain_refusals.append(dict(type=type(variant).__name__, complete_error=str(error),
                                      delegated_reader_calls=0))
        else:
            raise ValueError("non-dictionary descriptor was accepted")
    record(ANCESTOR_DESCRIPTOR_CONTROL_NAMES[11], plain_refusals)
    final = snapshot()
    need(len(rows) == 12 and final["all_fixed_decorated_paths_read"] is True
         and final["actual_decorated_request_count"] == final["actual_distinct_decorated_paths"] == 73
         and len(delegated) == 150,
         "all complete positive, original-refusal and mutated-descriptor controls")
    return dict(schema="heptatorch.logical-tracked.exact-ancestor-descriptor-controls.v1",
                status="PASS_ACTUAL_FIXED_DESCRIPTOR_BOUNDARY_SOURCE_ONLY",
                controls=rows, control_count=12, positive_full_descriptor_cases=73,
                original_four_field_refusals=73, changed_descriptor_refusals_before_delegation=569,
                canonical_unknown_identity_refusals=4, total_refusal_cases=646,
                exact_canonical_delegations=len(delegated), complete_inventory=final,
                actual_CPython=True, actual_file_IO=True, actual_HIA_compiler=False,
                actual_native=False, actual_Torch=False, numerical_qualification=False)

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
    need(I["schema"] == "heptatorch.public-logical-reductions.tracked-common-source-admission-input.v1"
         and I["fixed"] == FIXED and I["source_only"] is True
         and I["native_execution_enabled"] is False
         and I["actual_logical_composition_SOURCE_gate"] is None
         and I["actual_tracked_common_SOURCE_gate"] is None
         and I["actual_tracked_common_build"] is None
         and I["actual_native_admission"] is None,
         "one exact HELD tracked common source declaration; no absent evidence is admitted")
    parent_module = module(FIXED["parent_program"], "owner_successor_original_four_parent_source")
    parent_read, descriptor_snapshot = ancestor_descriptor_reader(
        read, external_bind if external_bind is not None else read)
    parent = parent_module.verify_union(root, FIXED["parent_input"], parent_read)
    descriptor_readback = descriptor_snapshot()
    need(descriptor_readback["all_fixed_decorated_paths_read"] is True
         and descriptor_readback["actual_distinct_decorated_paths"] == 73,
         "the entire original parent chain consumes every explicitly bound decorated source")
    need(parent["schema"] == "heptatorch.f64-metadata-owner-preservation.actual-parent-source-admission.v1"
         and parent["status"] == "PASS_ACTUAL_CPYTHON_SOURCE_ONLY"
         and parent["actual_CPython"] is True and parent["actual_compiler"] is False
         and parent["actual_native"] is False and parent["actual_Torch"] is False
         and parent["original_Owner_unchanged"] is False
         and parent["exact_owner_successor_verified"] is True
         and parent["exact_c7_predecessor_verified"] is True
         and parent["exact_F64_metadata_domain_successor_verified"] is True
         and parent["candidate_owner_component"] == FIXED["predecessor_component"]
         and parent["complete_owner_unit_inputs"] == FIXED["predecessor_units"]
         and parent["complete_owner_source_admission"]["candidate_owner"] == FIXED["predecessor_owner"]
         and len(parent["whole_parent_routes"]) == 256
         and len(parent["complete_current_owner_routes"]) == 64
         and len(parent["complete_c7_to_metadata_unit_routes"]) == 64,
         "entire actual F64 predecessor admission, including c7 and all four original64 routes")
    owner_module = module(FIXED["owner_program"], "owner_successor_actual_complete_source")
    owner = owner_module.verify(root, FIXED["owner_input"], external_bind, controls=False)
    construction = decode(read(FIXED["construction"]))
    component = decode(read(FIXED["owner_component"]))
    units = decode(read(FIXED["complete_units"]))
    need(owner["status"] == "PASS_ACTUAL_TRACKED_METADATA_OWNER_CPYTHON_SOURCE_ONLY"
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
         and owner["f64_predecessor_candidate_owner"] == FIXED["predecessor_owner"]
         and component["f64_query_predecessor_component"] == FIXED["predecessor_component"]
         and component["f64_query_predecessor_manifest"] == FIXED["predecessor_units"]
         and owner["arithmetic_core_aggregate_changed"] is False
         and owner["C11_execution_bridge_changed"] is False
         and owner["tracked_metadata_dtypes"] == [0, 1, 2, 4, 5, 6]
         and owner["tracked_metadata_requires_grad_and_history_eligibility_extended"] is True
         and owner["original_trial_execution_and_complete_byte_equality_unchanged"] is True
         and owner["all_floating_value98_remain_fallback"] is True
         and owner["legitimate_refresh_changes_may_still_change_Owner"] is True
         and owner["public_whole_call_refusal_qualification"] is False
         and owner["native_qualification_granted"] is False
         and owner["global_source_counts"] == dict(all_calls=45478, external_calls=31889,
             strict_limit=32768, actual_ELF_rows_received=False)
         and owner["probe_source_counts"] == dict(all_calls=45486, external_calls=31896,
             strict_limit=32768, actual_ELF_rows_received=False)
         and construction["current_native_image"] is None
         and construction["current_actual_ELF_relocation_rows"] is None
         and construction["current_runtime_profile_admitted"] is False,
         "entire tracked HIA Owner source, strict original trial/equality and unbound actual native fields")
    logical_fixture = decode(read(FIXED["logical_fixture"]))
    logical_verifier = module(FIXED["logical_verifier"], "tracked_common_complete_logical_composition")
    logical = logical_verifier.verify(logical_fixture, read)
    need(logical["status"] == "PASS_COMPLETE_SOURCE_RELATIONS_NATIVE_HELD"
         and logical["composition"] == FIXED["logical_component"]
         and logical["runtime"] == FIXED["logical_runtime"]
         and logical["complete_existing_canonical_verifier_executed"] is True
         and logical["complete_unit_count"] == 64
         and logical["unchanged_non_owner_unit_count"] == 63
         and logical["tracked_Owner_literal_edits"] == 6
         and logical["current_constructor_and_qualifier_are_HELD"] is True
         and logical["native_common_build_fixture"] is None
         and logical["native_qualification_granted"] is False
         and logical_fixture["programs"]["qualifier"] == FIXED["logical_qualifier"]
         and logical_fixture["programs"]["source_profile"] == FIXED["logical_profile"],
         "the whole existing logical/tracked source verifier executes with its complete legacy qualifier ancestry")
    boundary_source = read(FIXED["logical_source_program"])
    boundary_derivation = decode(read(FIXED["logical_source_boundary_derivation"]))
    need(boundary_derivation["schema"] == "heptatorch.logical-tracked.report-json-boundary-source-derivation.v1"
         and boundary_derivation["routes"][0]["role"] == "source_controls"
         and boundary_derivation["routes"][0]["after"]["pin"] == FIXED["logical_source_program"]
         and boundary_derivation["routes"][0]["after"]["source"].encode("utf-8") == boundary_source,
         "whole repaired report-boundary source and its complete explicit derivation")
    need(logical_fixture["programs"]["source_controls"] == FIXED["logical_source_program"]
         and logical_fixture["source_report_boundary_derivation"] == FIXED["logical_source_boundary_derivation"]
         and logical_fixture["source_contract"]["report_json_boundary_controls"] == 7
         and whole(read(FIXED["current_owner_probe"])) == construction["probe"]["owner_probe"],
         "current repaired JSON-report producer and complete tracked Owner probe source")
    by_name = {row["name"]: row for row in owner["complete_unit_routes"]}
    need(len(by_name) == 64 and by_name["owners"]["whole_equal"] is False
         and all(row["whole_equal"] for name, row in by_name.items() if name != "owners"),
         "only the complete original Owner unit changes")
    predecessor_by_name = {row["name"]: row for row in parent["complete_current_owner_routes"]}
    need(len(predecessor_by_name) == 64 and set(predecessor_by_name) == set(by_name),
         "complete F64 and tracked metadata module populations")
    direct_routes = []
    for name, current in by_name.items():
        previous = predecessor_by_name[name]
        need(previous["before"] == current["before"]
             and (previous["after"] == current["after"]) is (name != "owners"),
             "exact F64-to-tracked endpoints and only the HIA Owner unit changes")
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
                           F64_parent_after=row["after"],
                           exact_owner_patch_applied=row["name"] == "owners"))
    need(len(routes) == len({(row["parent"], row["name"]) for row in routes}) == 256
         and sum(row["exact_owner_patch_applied"] for row in routes) == 4
         and len(direct_routes) == 64 and sum(row["whole_equal"] for row in direct_routes) == 63,
         "all four complete whole64 routes and the direct F64 HIA Owner successor")
    need(direct_routes == [
        dict(name=row["name"], before=row["before"], after=row["after"],
             original_before=by_name[row["name"]]["before"], whole_equal=row["whole_equal"])
        for row in owner["complete_f64_predecessor_unit_routes"]],
        "all direct F64-to-tracked endpoints equal the whole independently executed tracked verifier")
    result = copy.deepcopy(parent)
    result.update(schema="heptatorch.public-logical-reductions.tracked-common-parent-source-admission.v1",
                  candidate_component=parent["candidate_component"],
                  candidate_owner_component=FIXED["owner_component"],
                  complete_owner_unit_inputs=FIXED["complete_units"],
                  f64_parent_source_program=FIXED["parent_program"],
                  f64_parent_source_input=FIXED["parent_input"],
                  complete_F64_predecessor_source_admission=parent,
                  complete_F64_to_tracked_unit_routes=direct_routes,
                  exact_F64_predecessor_verified=True,
                  exact_tracked_metadata_successor_verified=True,
                  complete_logical_SOURCE_composition=logical,
                  logical_source_fixture=FIXED["logical_fixture"],
                  logical_source_profile=FIXED["logical_profile"],
                  logical_report_boundary_source=FIXED["logical_source_program"],
                  logical_report_boundary_derivation=FIXED["logical_source_boundary_derivation"],
                  complete_tracked_owner_probe_source=FIXED["current_owner_probe"],
                  complete_owner_source_admission=owner,
                  owner_source_input=FIXED["owner_input"],
                  source_construction=FIXED["construction"],
                  whole_parent_routes=routes,
                  complete_current_owner_routes=owner["complete_unit_routes"],
                  main=construction["main"], probe=owner["probe_source_counts"],
                  original_Owner_unchanged=False, exact_owner_successor_verified=True,
                  all63_non_owner_units_unchanged=True,
                  whole_four_parent_inverses_and_owner_inverse_verified=True,
                  numerical_comparators_and_Owner_predicates_unchanged=True,
                  current_native_constructor_enabled=False, current_native_image=None,
                  current_actual_ELF_relocation_rows=None, current_native_admission=None,
                  public_whole_call_refusal_Owner_equality_qualified=False,
                  original_F64_seven_family_pipeline_unchanged=True,
                  original_logical_finite_plan_unchanged=True)
    before_rows = copy.deepcopy(read_rows)
    for row in list(before_rows.values()):
        read(row["pin"])
    need(read_rows == before_rows, "all complete successor admission inputs rechecked")
    result["complete_successor_input_readbacks"] = [read_rows[path] for path in sorted(read_rows)]
    result["exact_ancestor_descriptor_readback"] = descriptor_readback
    result["complete_original_core_input_pins"] = parent["complete_original_core_input_pins"]
    result["complete_F64_predecessor_input_pins"] = parent["complete_input_pins"]
    combined = {pin["path"]: copy.deepcopy(pin) for pin in parent["complete_input_pins"]}
    for pin in ([row["pin"] for row in owner["complete_source_inputs"]]
                + [row["pin"] for row in read_rows.values()]):
        previous = combined.setdefault(pin["path"], pin)
        need(all(previous[key] == pin[key] for key in PIN_FIELDS),
             "one complete source identity across original and successor input inventories")
    result["complete_input_pins"] = [combined[path] for path in sorted(combined)]
    return result
