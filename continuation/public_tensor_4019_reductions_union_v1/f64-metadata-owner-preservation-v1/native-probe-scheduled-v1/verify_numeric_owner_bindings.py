"""Exact source-only bridges from retained numerical adapters to the fixed Owner successor.

The four finite collectors retain their complete numerical programs and comparisons.
This module verifies full predecessor/current source routes; it does not construct a
Runtime, Tensor, Owner, native process or reference process.
"""
import hashlib
import json
import types

FIXED = json.loads("{\"canonical_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public-probe-relocations-v1/fixture-input.json\",\"blob_sha\":\"846cf790860b6b3c8423dcbc73e4741c42449689\",\"bytes\":271887,\"sha256\":\"840bd276fddf015a81942c6857da093bb965794f385e747c6f1cf1d6d2212907\"},\"adapter_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/derivation-native-adapters.json\",\"blob_sha\":\"dc38f8a75c7ce9fb4334e02229ce0bf990d79ba0\",\"bytes\":290720,\"sha256\":\"47a22598aa2e6f406f2e64e44e7abb2d0f355b946317224789309b804427656a\"},\"terminal_provenance_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public/terminal_provenance.py\",\"blob_sha\":\"abddc2d501e5c994bc981a8bcd72530e5c3886f7\",\"bytes\":9753,\"sha256\":\"d7822217dc918723c99a039d913a4baf61da77f297e3168fed6fdddc8144e5e0\"},\"owner_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"8438302f616cb34c2ff245ce0839422509a3fb73\",\"bytes\":49169,\"sha256\":\"97deafd2dd8161954ac4949247b48346d617e0ac929dc129d30791e6599a145e\"},\"owner_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"a7f3d5c089fc45af60d4e0cbee08f73a8dc2643f\",\"bytes\":44146,\"sha256\":\"66a44e4573658e7fe42e2b4001cd9bf3e18c488bc4352ce51cbd3ce77902adc1\"},\"complete_unit_inputs\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"ef86ee20a394baf1a5fe5c876ca7ede1884b05bf\",\"bytes\":152900,\"sha256\":\"c5be0a8852991322c5891abb1fee2ca344f99bf42aa783232db24e558b568e60\"},\"scalar_api\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/numeric/scalar_index_api.py\",\"blob_sha\":\"f769d159f18e92bca30f9f32f74702dffd5bb3f7\",\"bytes\":28384,\"sha256\":\"d72f531d8aba99782c8730e0039e8233d57bdda9ff1883f011a3465cb6ce9ef2\"},\"scalar_api_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/numeric/scalar-api-derivation.json\",\"blob_sha\":\"a1f85fedd92b637d5d64e8a241e884a4d442d45e\",\"bytes\":218194,\"sha256\":\"71b7c0845db88af48482bbc72313a13cb9b35f4e79965682d53072a112cb370d\"},\"previous_adapter_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/derivation-native-adapters.json\",\"blob_sha\":\"e8d303ae7482e25822bb081ac1a6adb33d24f955\",\"bytes\":79510,\"sha256\":\"eedd3538328cde5ca4b572d2b7f3232f3f3fb9d17afe0e881af6f412edc488b8\"},\"previous_scalar_api\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/scalar_index_api.py\",\"blob_sha\":\"f9da9c97788c9adb57cc5b2c57691ee6a887c4f8\",\"bytes\":22531,\"sha256\":\"ab47e62e367324906d92876f316f5786011fb3aaf751a31ed964317a99359101\"},\"previous_scalar_api_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/scalar-api-derivation.json\",\"blob_sha\":\"94b4c70b784e86851efaf2cb275e4277c2470dae\",\"bytes\":81853,\"sha256\":\"133eec0b7feafdfa30f1913d64cb5f1daf70aa1a5b1bef7ee1b54e7f65f843cb\"},\"previous_numeric_bindings\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/verify_numeric_owner_bindings.py\",\"blob_sha\":\"306255e675f7e4e4e59f2df2f114d2b04212a8c8\",\"bytes\":17279,\"sha256\":\"9babe2dd06d935d3df278922501181759749f5fc792125082372282308d00ff1\"}}")
ADAPTERS = json.loads("{\"public_mean\":{\"before\":{\"path\":\"continuation/f64_permute_gradient_layout_v1/version-native-qualification-v1/native_adapter.py\",\"blob_sha\":\"d83fbddd6567070bd500fa399cae40b15b319800\",\"bytes\":17542,\"sha256\":\"ca054d555bf0ad50439c250f83e7b394f0ff0ee774899decd615ae5ce73c6c77\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/public_mean_native_adapter.py\",\"blob_sha\":\"c3fc890785740e36c51026efb0191d23080a6c82\",\"bytes\":20275,\"sha256\":\"e4678b901183c9f3115b6097691710b582db88347f1292d84c0498e3c18ff925\"},\"profile\":\"public4019-f64-metadata-owner-candidate-v1\",\"immediate_predecessor\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/public_mean_native_adapter.py\",\"blob_sha\":\"a4dce1933e0402a28e979225665fdc6a062e5b29\",\"bytes\":20246,\"sha256\":\"fcf3c6a35a8a93b7c0cb5a565437bfde2e3e6e6eb2c19a4ff203fcbf8b85d84c\"}},\"public_interfaces\":{\"before\":{\"path\":\"continuation/tensor_public_interfaces_v1/native-qualification-v1/native_adapter.py\",\"blob_sha\":\"effae7b2be70f5b2e9803867ebddf576a9021ca7\",\"bytes\":17521,\"sha256\":\"3487bce43f88fd0c8e925fbfb1952045020d6965ecd8fbd263ad2214bb5ecf33\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/public_interfaces_native_adapter.py\",\"blob_sha\":\"edf6ee2a5050f783be9da865325c00aed6e1bb53\",\"bytes\":20254,\"sha256\":\"253b2ff1c4f0018e0cb532e3116aeedc641274ae68abf776d1b1da099d762fa0\"},\"profile\":\"public4019-f64-metadata-owner-candidate-v1\",\"immediate_predecessor\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/public_interfaces_native_adapter.py\",\"blob_sha\":\"6bb480311fa84f87d924c5e4c3fc135e465fd5e8\",\"bytes\":20225,\"sha256\":\"bd96aac4401940a0ef434c2f3b74adfed57523e5f0cfb56aab38a848212c6fb6\"}},\"f32_mean100\":{\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/f32_mean100_native_adapter.py\",\"blob_sha\":\"a06f0798bde6bee6c37d97bfaffa7af7f7b58b45\",\"bytes\":17519,\"sha256\":\"63e0c1a4d43283b984276df3ccee2981673fa4129e1f3ad9a42a8dafed2ad5d6\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/f32_mean100_native_adapter.py\",\"blob_sha\":\"4d7ba2e6a49975d39950a5105ec70abaea7266d4\",\"bytes\":20252,\"sha256\":\"92f87592c175f845304059396b19b09af5a8367e1b3c6ad86d40c61477652cf3\"},\"profile\":\"public4019-f64-metadata-owner-candidate-v1\",\"immediate_predecessor\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/f32_mean100_native_adapter.py\",\"blob_sha\":\"b1bdf95d616db8d3642828f0e22a801bbe94ca1f\",\"bytes\":20223,\"sha256\":\"e9d3bdeb58f75d323e319d64c79534936d402c26b1fb55c0ceefd8ca4f27d8ff\"}},\"arg164\":{\"before\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/native_adapter.py\",\"blob_sha\":\"fc120fd5834939b428cfcbb17eaa294f695f9b9a\",\"bytes\":17520,\"sha256\":\"6ba30181c4a36ac2a0d6e3460f78697f8902c5a72796a23160be7eb8a6eee608\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/arg164_native_adapter.py\",\"blob_sha\":\"8753f632c9b17a762f7c564381e1fc3e451f4870\",\"bytes\":20253,\"sha256\":\"8c6c2014cf0b1a17e381360d648e196e31dd771d11f4f34cc2bf3051d81973d2\"},\"profile\":\"public4019-f64-metadata-owner-candidate-v1\",\"immediate_predecessor\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/arg164_native_adapter.py\",\"blob_sha\":\"40d7f9900731536419405c19cb1ab384784eddbb\",\"bytes\":20224,\"sha256\":\"9df8e1165bb8fddbdd4e1ad4f88b9ff68278965de4cf405a88d485ba6d0ccc5b\"}},\"scalar_index29\":{\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/composition-v2/scalar_index_native_adapter.py\",\"blob_sha\":\"008f42204cf94744355e5af05deb2ffeb0fec775\",\"bytes\":17520,\"sha256\":\"de86553fb4ec35c3d6314df73d8dae095ba3f54c094e63b860530ad4a3cdff03\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"3e84652c9a9a5969e01e3db24036a1cc43bec154\",\"bytes\":20253,\"sha256\":\"90240f2e24ddda350e665570a9fcdde2e43543504eb8a90a4c421e15fdd5802b\"},\"profile\":\"public4019-f64-metadata-owner-candidate-v1\",\"immediate_predecessor\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"c2627ddd62f7370c384ef5438572edc95aab08ed\",\"bytes\":20224,\"sha256\":\"82c0ef82c9851e1fb3d915e06e7759a54b69e5b0c7b893cfbacd309f85e93eca\"}}}")
PARENT_FIXTURES = json.loads(r'''{"public_mean":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/mean-fixture-input.json","blob_sha":"b6b17937d6774456d793e82518046185bb29fc99","bytes":171143,"sha256":"b2f388b59d79657db3c432193629f587b4d08af16d84bc3d5ebd1c3b7e90f507"},"public_interfaces":{"path":"continuation/public_tensor_4019_reductions_union_v1/f64-public-composition-v2/interfaces-fixture-input.json","blob_sha":"335c1e152c2bb773542f068c270264f95711c41d","bytes":153869,"sha256":"647193d7d86ec827539e67b37c1fa45881d1abb53893f19ab3ca10814ed3b21c"},"f32_mean100":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/f32-mean-fixture-input.json","blob_sha":"535f443c50dd4121808c108835169b9f0b0a9329","bytes":164539,"sha256":"5021311d349b283142a79463e292b5e98c8bdbc68003e8784068f9ce2536e0a5"},"arg164":{"path":"continuation/public_tensor_4019_reductions_union_v1/numeric-composition-v2/arg-fixture-input.json","blob_sha":"e0eb51a23a4b5f76d9445561af95ff0c0c4372c6","bytes":162789,"sha256":"d7eb77a6e0d00c86701ef411bcc676e88809f10f644dd6ced9f3f44224516f14"}}''')
IMMEDIATE_FIXTURES = json.loads("{\"public_mean\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/mean-fixture-input.json\",\"blob_sha\":\"b0f38644ff0743778416c3e602992db72df5c59e\",\"bytes\":207872,\"sha256\":\"0011486db7965e4d7268d757315f18421afe257630346bbd0167ab6bb0480e5b\"},\"public_interfaces\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/interfaces-fixture-input.json\",\"blob_sha\":\"c598a608f7537e47ae4dc6a1085a3dff8cb992bd\",\"bytes\":193907,\"sha256\":\"84d5be453bd6716f901566ec9b68d8a523953edc63db72a91dc33cb5cea1f25f\"},\"f32_mean100\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/f32-mean-fixture-input.json\",\"blob_sha\":\"68c9fc24d8badd2fab4fdf67cefd56812a66372f\",\"bytes\":198021,\"sha256\":\"716ffadaeef11d771c2ce094360a6224a8c73e7e7c4049839d1050f10f412dfc\"},\"arg164\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/numeric/arg-fixture-input.json\",\"blob_sha\":\"90d36ad9214ac81549dcc21109843046e7cdd23f\",\"bytes\":197640,\"sha256\":\"a1c8a05396f4cf44ff2b6f72cb633a8353d35178f80db9b333a456584694f36d\"}}")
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


def exact_original_adapter_edit_annotations(prior_edits, current_edits):
    need(type(prior_edits) is list and type(current_edits) is list
         and len(prior_edits) == len(current_edits) == 3,
         "exactly three complete original and cumulative adapter edits")
    original_fields = {"role", "before", "after", "offset_in_current_before_bytes",
                       "offset_in_current_after_bytes"}
    annotated_fields = original_fields | {"before_identity", "after_identity"}
    identity_fields = {"blob_sha", "bytes", "sha256"}
    for original, annotated in zip(prior_edits, current_edits, strict=True):
        need(type(original) is dict and set(original) == original_fields
             and type(annotated) is dict and set(annotated) == annotated_fields,
             "exact five original fields and exactly two complete identity annotations")
        for field in ("role", "before", "after"):
            need(type(original[field]) is str and type(annotated[field]) is str,
                 "complete literal text and role remain strings")
        for field in ("offset_in_current_before_bytes", "offset_in_current_after_bytes"):
            need(type(original[field]) is int and original[field] >= 0
                 and type(annotated[field]) is int and annotated[field] >= 0,
                 "exact nonnegative integer byte offsets")
        for field in ("before_identity", "after_identity"):
            fact = annotated[field]
            need(type(fact) is dict and set(fact) == identity_fields
                 and type(fact["blob_sha"]) is str and type(fact["sha256"]) is str
                 and type(fact["bytes"]) is int and fact["bytes"] >= 0,
                 "closed complete literal identity annotation")
        expected = dict(original,
                        before_identity=identity(original["before"].encode("utf-8")),
                        after_identity=identity(original["after"].encode("utf-8")))
        need(annotated == expected,
             "every original field and both full UTF-8 literal identities match exactly")
    return True


def verify(I, read, expected_role):
    need(expected_role in PARENT_FIXTURES and I["owner_adapter_role"] == expected_role,
         "one caller-fixed finite numerical role")
    need(I["public_source_fixture"] == FIXED["canonical_fixture"]
         and I["owner_predecessor_numeric_fixture"] == PARENT_FIXTURES[expected_role]
         and I["owner_adapter_derivation"] == FIXED["adapter_derivation"]
         and I["owner_terminal_provenance"] == FIXED["terminal_provenance_source"],
         "current canonical and complete original numerical source endpoints")
    need(I["owner_immediate_predecessor_numeric_fixture"] == IMMEDIATE_FIXTURES[expected_role]
         and I["owner_immediate_predecessor_adapter"] == ADAPTERS[expected_role]["immediate_predecessor"],
         "exact current c7 numerical fixture and adapter ancestry")
    Q = json.loads(read_fixed(read, IMMEDIATE_FIXTURES[expected_role]))
    need(Q["owner_predecessor_numeric_fixture"] == PARENT_FIXTURES[expected_role]
         and Q["programs"]["native_adapter"] == ADAPTERS[expected_role]["immediate_predecessor"]
         and Q["programs"]["owner_numeric_bindings"] == FIXED["previous_numeric_bindings"],
         "whole c7 numerical predecessor retains the same original finite suite path")
    read_fixed(read, FIXED["previous_numeric_bindings"])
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
    need(D["schema"] == "heptatorch.f64-metadata-owner-preservation.native-adapter-provenance-derivation.v1"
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
    D0 = json.loads(read_fixed(read, FIXED["previous_adapter_derivation"]))
    need(D0["schema"] == "heptatorch.scalar-index-owner-repair.native-adapter-provenance-derivation.v1"
         and D0["status"] == "COMPLETE_SOURCE_ROUTES_PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and len(D0["rows"]) == len({row["role"] for row in D0["rows"]}) == 7
         and D["parent_adapter_derivation"] == FIXED["previous_adapter_derivation"],
         "complete immutable original three-edit Owner adapter family")
    helper = D["complete_shared_helper"].encode("utf-8")
    provenance = read_fixed(read, FIXED["terminal_provenance_source"])
    need(len(helper) == 2616 and identity(helper) == D["complete_shared_helper_identity"]
         and provenance.count(helper) == 1,
         "the full exact shared terminal provenance helper")
    region = D["complete_shared_helper_region"].encode("utf-8")
    separator = D["complete_shared_helper_separator"].encode("utf-8")
    need(separator == b"\n" and identity(separator) == D["complete_shared_helper_separator_identity"]
         and len(region) == 2617 and region == helper + separator
         and identity(region) == D["complete_shared_helper_region_identity"]
         and provenance.count(region) == 1,
         "whole fixed helper body and exact one-byte separator, without normalization")
    checked = []
    roles = [expected_role] + (["scalar_index29"] if expected_role == "arg164" else [])
    for role in roles:
        rows = [row for row in D["rows"] if row["role"] == role]
        need(len(rows) == 1, "one exact adapter role")
        row, bound = rows[0], ADAPTERS[role]
        need(row["before"] == bound["before"] and row["after"] == bound["after"]
             and row["profile"] == bound["profile"] == "public4019-f64-metadata-owner-candidate-v1"
             and row["whole_forward_inverse"] is True
             and row["complete_shared_helper"] == identity(helper)
             and row["original_Owner_bytes_length_live_CAS_journal_frames_EOF_predicates_unchanged"] is True
             and row["original_empty_collection_scope_unchanged"] is True
             and row["unchanged_method_count"] == 9
             and [edit["role"] for edit in row["edits"]] ==
                 ["complete-fixed-Owner-provenance-helper", "accurate-terminal-Owner-source-provenance",
                  "strict-full-current-profile-and-three-Owner-identity-join",
                  "complete-provenance-helper-with-exact-separator",
                  "exact-fixed-runtime-profile-at-original-after-close-1"],
             "exact cumulative five provenance literals leave all actual Owner predicates and scopes intact")
        prior_rows = [item for item in D0["rows"] if item["role"] == role]
        need(len(prior_rows) == 1
             and row["original_three_edit_route_retained"] == prior_rows[0]
             and row["immediate_predecessor"] == bound["immediate_predecessor"]
             and prior_rows[0]["before"] == bound["before"]
             and prior_rows[0]["after"] == bound["immediate_predecessor"]
             and prior_rows[0]["profile"] == "public4019-scalar-owner-repair-candidate-v1"
             and prior_rows[0]["whole_forward_inverse"] is True
             and exact_original_adapter_edit_annotations(prior_rows[0]["edits"], row["edits"][:3]) is True
             and row["edits"][3:] == row["immediate_predecessor_edits"]
             and row["immediate_predecessor_whole_forward_inverse"] is True
             and len(row["complete_immediate_predecessor_method_regions"]) == 9,
             "entire original three-literal route and exact two-literal successor are independently bound")
        before = read_fixed(read, bound["before"])
        after = read_fixed(read, bound["after"])
        previous = read_fixed(read, bound["immediate_predecessor"])
        route(before, previous, prior_rows[0]["edits"], 3)
        route(previous, after, row["immediate_predecessor_edits"], 2)
        route(before, after, row["edits"], 5)
        need(after.count(helper) == after.count(region) == 1,
             "the actual adapter has the exact complete helper and separator region")
        compile(after, bound["after"]["path"], "exec", dont_inherit=True, optimize=0)
        checked.append(dict(role=role, before=bound["before"], after=bound["after"],
                            complete_literal_forward_inverse=True,
                            unchanged_original_methods=9, helper=identity(helper),
                            complete_helper_region=identity(region),
                            previous_owner_adapter=bound["immediate_predecessor"],
                            original_three_literal_route=True,
                            immediate_two_literal_route=True))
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
        need(A["schema"] == "heptatorch.f64-metadata-owner-preservation.numeric-scalar-api-derivation.v1"
             and A["before"]["pin"] == I["retained_scalar_index_api"]
             and A["after"]["pin"] == FIXED["scalar_api"]
             and A["whole_forward_inverse"] is True
             and len(A["complete_original_definitions_preserved"]) == 11
             and A["immediate_predecessor"]["pin"] == FIXED["previous_scalar_api"]
             and A["parent_derivation"] == FIXED["previous_scalar_api_derivation"]
             and A["immediate_whole_forward_inverse"] is True,
             "whole original and c7 API routes retain all eleven executable API bodies")
        before = read_fixed(read, A["before"]["pin"])
        after = read_fixed(read, A["after"]["pin"])
        need(before == A["before"]["source"].encode("utf-8")
             and after == A["after"]["source"].encode("utf-8"), "whole API endpoint source bodies")
        previous_api = read_fixed(read, FIXED["previous_scalar_api"])
        previous_api_derivation = json.loads(read_fixed(read, FIXED["previous_scalar_api_derivation"]))
        need(previous_api == A["immediate_predecessor"]["source"].encode("utf-8")
             and previous_api_derivation["before"]["pin"] == A["before"]["pin"]
             and previous_api_derivation["after"]["pin"] == FIXED["previous_scalar_api"]
             and previous_api_derivation["edits"] == A["edits"][:3]
             and A["immediate_edits"] == A["edits"][3:],
             "whole fixed c7 scalar API and original three-literal proof are retained")
        route(before, previous_api, previous_api_derivation["edits"], 3)
        route(previous_api, after, A["immediate_edits"], 4)
        route(before, after, A["edits"], 7)
        api = types.ModuleType("owner_numeric_fixed_scalar_api_source")
        api.__file__ = FIXED["scalar_api"]["path"]
        exec(compile(after, api.__file__, "exec", dont_inherit=True, optimize=0), api.__dict__)
        scalar = api.source_check(read, FIXED["scalar_api"])
        need(scalar["schema"] == "heptatorch.f64-metadata-owner-preservation.scalar-api-source-route.v1"
             and scalar["status"] == "PASS_COMPLETE_SOURCE_ROUTE_ONLY"
             and scalar["full_adapter_forward_inverse"] is True
             and scalar["original_164_adapter_changed"] is False
             and scalar["scalar_adapter_only_empty_count_changed"] is False
             and scalar["retained_scalar_adapter_only_empty_count_changed"] is True
             and scalar["original_count_only_route_full_forward_inverse"] is True
             and scalar["current_owner_provenance_route_full_forward_inverse"] is True
             and scalar["previous_owner_provenance_route_full_forward_inverse"] is True
             and scalar["immediate_F64_owner_route_full_forward_inverse"] is True
             and scalar["complete_shared_owner_provenance_region"] == identity(region)
             and scalar["exact_helper_separator_identity"] == identity(separator)
             and scalar["helper_source_normalization_performed"] is False
             and scalar["paired_cases"] == 29 and scalar["native_controls"] == 3
             and scalar["native_empty_proofs"] == 4
             and scalar["actual_native"] is False and scalar["actual_Torch"] is False,
             "whole retained count-only and current provenance routes, separate from actual29 qualification")
    return dict(schema="heptatorch.f64-metadata-owner-preservation.numeric-adapter-source-bindings.v1",
                status="PASS_COMPLETE_SOURCE_BINDINGS_ONLY", role=expected_role,
                canonical_fixture=FIXED["canonical_fixture"],
                original_numeric_fixture=PARENT_FIXTURES[expected_role],
                immediate_numeric_fixture=IMMEDIATE_FIXTURES[expected_role],
                complete_shared_helper_region=identity(region),
                exact_helper_separator_identity=identity(separator),
                helper_source_normalization_performed=False,
                complete_adapter_routes=checked, complete_scalar_API_source_route=scalar,
                complete_shared_helper=identity(helper), actual_native=False, actual_Torch=False,
                Runtime_constructed=False, Owner_constructed=False,
                numerical_qualification_claimed=False)
