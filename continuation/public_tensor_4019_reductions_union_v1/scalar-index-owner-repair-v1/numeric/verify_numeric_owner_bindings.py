"""Exact source-only bridges from retained numerical adapters to the fixed Owner successor.

The four finite collectors retain their complete numerical programs and comparisons.
This module verifies full predecessor/current source routes; it does not construct a
Runtime, Tensor, Owner, native process or reference process.
"""
import hashlib
import json
import types

FIXED = json.loads(r'''{"canonical_fixture":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/fixture-input.json","blob_sha":"da99949c66272f7275b08eded74960154c2d172e","bytes":238643,"sha256":"49d0a2825f9d34a4188e0e0e9332c95bedba278bf9c60b6ca1b9a89b560d0f13"},"adapter_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/derivation-native-adapters.json","blob_sha":"e8d303ae7482e25822bb081ac1a6adb33d24f955","bytes":79510,"sha256":"eedd3538328cde5ca4b572d2b7f3232f3f3fb9d17afe0e881af6f412edc488b8"},"terminal_provenance_source":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/public/terminal_provenance.py","blob_sha":"77c0e3b2a529bc942f8398365e66e690e8de9766","bytes":9688,"sha256":"3f42526052a7709b6d3eeeaca7a3bae782a805f7989726a2126bd15841c01ecc"},"owner_source":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/owners.hepta","blob_sha":"c7cc035dc34abf1015f264d3cae42cda02a1a1f2","bytes":47630,"sha256":"1be678d28bb9893a92d0b9f0b832e60481e74735a8c081e2a0a2ef885e5ad8cd"},"owner_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/owner-repair-component.json","blob_sha":"4452cdd92f1cfded69a1c1da724e323a0d67929c","bytes":36221,"sha256":"a0d3f53d9ebb9b08bfa49009d357f800429c0efe3ce23c4f404ad217d2f6c1f0"},"complete_unit_inputs":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/complete-64-unit-inputs.json","blob_sha":"d8aace08b061b94515fd2560d558d4342ca2f03f","bytes":152888,"sha256":"4aa0b3451818dbc48fc43474d297a2a224e0916e6944c9603af60dc736b2c3f4"},"scalar_api":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/scalar_index_api.py","blob_sha":"f9da9c97788c9adb57cc5b2c57691ee6a887c4f8","bytes":22531,"sha256":"ab47e62e367324906d92876f316f5786011fb3aaf751a31ed964317a99359101"},"scalar_api_derivation":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/scalar-api-derivation.json","blob_sha":"94b4c70b784e86851efaf2cb275e4277c2470dae","bytes":81853,"sha256":"133eec0b7feafdfa30f1913d64cb5f1daf70aa1a5b1bef7ee1b54e7f65f843cb"}}''')
ADAPTERS = json.loads(r'''{"public_mean":{"before":{"path":"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py","blob_sha":"d83fbddd6567070bd500fa399cae40b15b319800","bytes":17542,"sha256":"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/public_mean_native_adapter.py","blob_sha":"a4dce1933e0402a28e979225665fdc6a062e5b29","bytes":20246,"sha256":"fcf3c6a35a8a93b7c0cb5a565437bfde2e3e6e6eb2c19a4ff203fcbf8b85d84c"},"profile":"public4019-scalar-owner-repair-candidate-v1"},"public_interfaces":{"before":{"path":"continuation/tensor_public_interfaces_v1/native-qualification-v1/native_adapter.py","blob_sha":"effae7b2be70f5b2e9803867ebddf576a9021ca7","bytes":17521,"sha256":"3487bce43f88fd0c8e925fbfb1952045020d6965ecd8fbd263ad2214bb5ecf33"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/public_interfaces_native_adapter.py","blob_sha":"6bb480311fa84f87d924c5e4c3fc135e465fd5e8","bytes":20225,"sha256":"bd96aac4401940a0ef434c2f3b74adfed57523e5f0cfb56aab38a848212c6fb6"},"profile":"public4019-scalar-owner-repair-candidate-v1"},"f32_mean100":{"before":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/f32_mean100_native_adapter.py","blob_sha":"a06f0798bde6bee6c37d97bfaffa7af7f7b58b45","bytes":17519,"sha256":"63e0c1a4d43283b984276df3ccee2981673fa4129e1f3ad9a42a8dafed2ad5d6"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/f32_mean100_native_adapter.py","blob_sha":"b1bdf95d616db8d3642828f0e22a801bbe94ca1f","bytes":20223,"sha256":"e9d3bdeb58f75d323e319d64c79534936d402c26b1fb55c0ceefd8ca4f27d8ff"},"profile":"public4019-scalar-owner-repair-candidate-v1"},"arg164":{"before":{"path":"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/native_adapter.py","blob_sha":"fc120fd5834939b428cfcbb17eaa294f695f9b9a","bytes":17520,"sha256":"6ba30181c4a36ac2a0d6e3460f78697f8902c5a72796a23160be7eb8a6eee608"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/arg164_native_adapter.py","blob_sha":"40d7f9900731536419405c19cb1ab384784eddbb","bytes":20224,"sha256":"9df8e1165bb8fddbdd4e1ad4f88b9ff68278965de4cf405a88d485ba6d0ccc5b"},"profile":"public4019-scalar-owner-repair-candidate-v1"},"scalar_index29":{"before":{"path":"continuation/public_tensor_4019_reductions_union_v1/composition-v2/scalar_index_native_adapter.py","blob_sha":"008f42204cf94744355e5af05deb2ffeb0fec775","bytes":17520,"sha256":"de86553fb4ec35c3d6314df73d8dae095ba3f54c094e63b860530ad4a3cdff03"},"after":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/scalar_index29_native_adapter.py","blob_sha":"c2627ddd62f7370c384ef5438572edc95aab08ed","bytes":20224,"sha256":"82c0ef82c9851e1fb3d915e06e7759a54b69e5b0c7b893cfbacd309f85e93eca"},"profile":"public4019-scalar-owner-repair-candidate-v1"}}''')
PARENT_FIXTURES = json.loads(r'''{"public_mean":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/mean-fixture-input.json","blob_sha":"b6b17937d6774456d793e82518046185bb29fc99","bytes":171143,"sha256":"b2f388b59d79657db3c432193629f587b4d08af16d84bc3d5ebd1c3b7e90f507"},"public_interfaces":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/interfaces-fixture-input.json","blob_sha":"335c1e152c2bb773542f068c270264f95711c41d","bytes":153869,"sha256":"647193d7d86ec827539e67b37c1fa45881d1abb53893f19ab3ca10814ed3b21c"},"f32_mean100":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/f32-mean-fixture-input.json","blob_sha":"535f443c50dd4121808c108835169b9f0b0a9329","bytes":164539,"sha256":"5021311d349b283142a79463e292b5e98c8bdbc68003e8784068f9ce2536e0a5"},"arg164":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/arg-fixture-input.json","blob_sha":"e0eb51a23a4b5f76d9445561af95ff0c0c4372c6","bytes":162789,"sha256":"d7eb77a6e0d00c86701ef411bcc676e88809f10f644dd6ced9f3f44224516f14"}}''')
PIN_FIELDS = ("path", "blob_sha", "bytes", "sha256")


def need(value, message):
    if not value:
        raise ValueError("exact Owner numerical source binding: " + message)


def identity(raw):
    need(type(raw) is bytes, "complete fixed source bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("bytes", "sha256", "blob_sha")}


def read_fixed(read, pin):
    need(type(pin) is dict and set(pin) == set(PIN_FIELDS), "one complete four-field physical pin")
    raw = read(pin)
    need(identity(raw) == wanted(pin), "whole exact numerical source input " + pin["path"])
    return raw


def route(before, after, edits, expected_count):
    need(type(edits) is list and len(edits) == expected_count, "closed complete literal population")
    current = before
    for edit in edits:
        old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        offset = edit.get("offset_in_current_before_bytes", edit.get("offset_bytes"))
        after_offset = edit.get("offset_in_current_after_bytes", offset)
        need(type(offset) is int and offset >= 0 and after_offset == offset
             and old != new and current.count(old) == 1
             and current[offset:offset + len(old)] == old,
             "whole unique forward literal at its complete byte offset")
        current = current[:offset] + new + current[offset + len(old):]
    need(current == after, "whole forward route reaches exactly the fixed candidate")
    for edit in reversed(edits):
        old, new = edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        offset = edit.get("offset_in_current_after_bytes",
                          edit.get("offset_in_current_before_bytes", edit.get("offset_bytes")))
        need(type(offset) is int and offset >= 0 and current.count(new) == 1
             and current[offset:offset + len(new)] == new,
             "whole unique inverse literal at its complete byte offset")
        current = current[:offset] + old + current[offset + len(new):]
    need(current == before, "whole inverse restores every original byte")


def verify(I, read, expected_role):
    need(expected_role in PARENT_FIXTURES and I["owner_adapter_role"] == expected_role,
         "one caller-fixed finite numerical role")
    need(I["public_source_fixture"] == FIXED["canonical_fixture"]
         and I["owner_predecessor_numeric_fixture"] == PARENT_FIXTURES[expected_role]
         and I["owner_adapter_derivation"] == FIXED["adapter_derivation"]
         and I["owner_terminal_provenance"] == FIXED["terminal_provenance_source"],
         "current canonical and complete original numerical source endpoints")
    for field in ("owner_source", "owner_component", "complete_unit_inputs"):
        need(I[field] == FIXED[field], "full current Owner identity " + field)
    S = json.loads(read_fixed(read, FIXED["canonical_fixture"]))
    P = json.loads(read_fixed(read, PARENT_FIXTURES[expected_role]))
    need(I["owner_adapter_parent"] == P["programs"]["native_adapter"] == ADAPTERS[expected_role]["before"]
         and I["programs"]["native_adapter"] == ADAPTERS[expected_role]["after"],
         "whole original numerical adapter and only its explicitly derived successor")
    for field in ("candidate", "component", "runtime_loading_component", "common_build_fixture",
                  "build_fixture", "source_construction", "union_source_inputs", "profile_contract"):
        need(I[field] == S[field], "exact current public source and build field " + field)
    need(S["owner_source"] == FIXED["owner_source"]
         and S["owner_component"] == FIXED["owner_component"]
         and S["complete_core_unit_inputs"] == FIXED["complete_unit_inputs"],
         "canonical full Owner and complete64-unit identities")
    D = json.loads(read_fixed(read, FIXED["adapter_derivation"]))
    need(D["schema"] == "heptatorch.scalar-index-owner-repair.native-adapter-provenance-derivation.v1"
         and D["status"] == "COMPLETE_SOURCE_ROUTES_PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and D["terminal_provenance_source"] == FIXED["terminal_provenance_source"]
         and D["original_full_Owner_snapshot_and_CAS_predicates_unchanged"] is True
         and D["original_request_frames_and_journal_predicates_unchanged"] is True
         and D["original_lifecycle_and_EOF_predicates_unchanged"] is True
         and D["checkpoint_read_or_drain_added"] is False
         and D["numerical_suites_or_comparators_changed"] is False
         and D["original_5_and_4_scalar_scopes_unchanged"] is True
         and len(D["rows"]) == 7 and len({row["role"] for row in D["rows"]}) == 7,
         "complete seven-adapter source derivation and every original evidence boundary")
    helper = D["complete_shared_helper"].encode("utf-8")
    provenance = read_fixed(read, FIXED["terminal_provenance_source"])
    need(len(helper) == 2586 and identity(helper) == D["complete_shared_helper_identity"]
         and provenance.count(helper) == 1,
         "the full exact shared terminal provenance helper")
    checked = []
    roles = [expected_role] + (["scalar_index29"] if expected_role == "arg164" else [])
    for role in roles:
        rows = [row for row in D["rows"] if row["role"] == role]
        need(len(rows) == 1, "one exact adapter role")
        row, bound = rows[0], ADAPTERS[role]
        need(row["before"] == bound["before"] and row["after"] == bound["after"]
             and row["profile"] == bound["profile"] == "public4019-scalar-owner-repair-candidate-v1"
             and row["whole_forward_inverse"] is True
             and row["complete_shared_helper"] == identity(helper)
             and row["original_Owner_bytes_length_live_CAS_journal_frames_EOF_predicates_unchanged"] is True
             and row["original_empty_collection_scope_unchanged"] is True
             and row["unchanged_method_count"] == 9
             and [edit["role"] for edit in row["edits"]] ==
                 ["complete-fixed-Owner-provenance-helper", "accurate-terminal-Owner-source-provenance",
                  "strict-full-current-profile-and-three-Owner-identity-join"],
             "exact three provenance literals leave all actual Owner predicates and scopes intact")
        before = read_fixed(read, bound["before"])
        after = read_fixed(read, bound["after"])
        route(before, after, row["edits"], 3)
        need(after.count(helper) == 1, "the actual adapter has the same complete helper")
        compile(after, bound["after"]["path"], "exec", dont_inherit=True, optimize=0)
        checked.append(dict(role=role, before=bound["before"], after=bound["after"],
                            complete_literal_forward_inverse=True,
                            unchanged_original_methods=9, helper=identity(helper)))
    scalar = None
    if expected_role == "arg164":
        need(I["programs"]["scalar_index_api"] == I["scalar_index"]["api"] == FIXED["scalar_api"]
             and I["programs"]["scalar_index_native_adapter"] == I["scalar_index"]["native_adapter"]
                 == ADAPTERS["scalar_index29"]["after"]
             and I["scalar_api_derivation"] == FIXED["scalar_api_derivation"]
             and I["retained_scalar_index_api"] == S["programs"]["scalar_index_api"]
             and I["retained_scalar_index_native_adapter"] == S["programs"]["scalar_index_native_adapter"]
                 == ADAPTERS["scalar_index29"]["before"],
             "explicit numeric API successor remains separate from canonical retained SOURCE ancestry")
        A = json.loads(read_fixed(read, FIXED["scalar_api_derivation"]))
        need(A["schema"] == "heptatorch.scalar-index-owner-repair.numeric-scalar-api-derivation.v1"
             and A["before"]["pin"] == I["retained_scalar_index_api"]
             and A["after"]["pin"] == FIXED["scalar_api"]
             and A["whole_forward_inverse"] is True
             and len(A["complete_original_definitions_preserved"]) == 11,
             "three exact API source literals retain all eleven executable API bodies")
        before = read_fixed(read, A["before"]["pin"])
        after = read_fixed(read, A["after"]["pin"])
        need(before == A["before"]["source"].encode("utf-8")
             and after == A["after"]["source"].encode("utf-8"), "whole API endpoint source bodies")
        route(before, after, A["edits"], 3)
        api = types.ModuleType("owner_numeric_fixed_scalar_api_source")
        api.__file__ = FIXED["scalar_api"]["path"]
        exec(compile(after, api.__file__, "exec", dont_inherit=True, optimize=0), api.__dict__)
        scalar = api.source_check(read, FIXED["scalar_api"])
        need(scalar["schema"] == "heptatorch.scalar-index-owner-repair.scalar-api-source-route.v1"
             and scalar["status"] == "PASS_COMPLETE_SOURCE_ROUTE_ONLY"
             and scalar["full_adapter_forward_inverse"] is True
             and scalar["original_164_adapter_changed"] is False
             and scalar["scalar_adapter_only_empty_count_changed"] is False
             and scalar["retained_scalar_adapter_only_empty_count_changed"] is True
             and scalar["original_count_only_route_full_forward_inverse"] is True
             and scalar["current_owner_provenance_route_full_forward_inverse"] is True
             and scalar["paired_cases"] == 29 and scalar["native_controls"] == 3
             and scalar["native_empty_proofs"] == 4
             and scalar["actual_native"] is False and scalar["actual_Torch"] is False,
             "whole retained count-only and current provenance routes, separate from actual29 qualification")
    return dict(schema="heptatorch.scalar-index-owner-repair.numeric-adapter-source-bindings.v1",
                status="PASS_COMPLETE_SOURCE_BINDINGS_ONLY", role=expected_role,
                canonical_fixture=FIXED["canonical_fixture"],
                original_numeric_fixture=PARENT_FIXTURES[expected_role],
                complete_adapter_routes=checked, complete_scalar_API_source_route=scalar,
                complete_shared_helper=identity(helper), actual_native=False, actual_Torch=False,
                Runtime_constructed=False, Owner_constructed=False,
                numerical_qualification_claimed=False)
