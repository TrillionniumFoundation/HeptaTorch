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

CURRENT = json.loads("{\"canonical_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/fixture-input.json\",\"blob_sha\":\"8f6f73ceb7aa80bf76de396e1f35ac6a74562cb2\",\"bytes\":291020,\"sha256\":\"592053090881ff773d823deb2ff39197302994d75484d392e7744618673986ea\"},\"predecessor_numeric_bindings\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/verify_numeric_owner_bindings.py\",\"blob_sha\":\"0bd1bfb9373eb0f903e71a6691a0788e771a29cd\",\"bytes\":29025,\"sha256\":\"5441d022cc9f821029e81fa2a419a94d43248b739026e09c2eea61b99a61e915\"},\"adapter_direct_routes\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/complete-current-adapter-routes.json\",\"blob_sha\":\"aff0c2ee52cc743916392aaf6ec3476dc70b5f9b\",\"bytes\":65748,\"sha256\":\"a63eaf8aef40e287f7b575b07ac09ba9dad95c697cb3838e4310e2de20ced60a\"},\"adapter_binding_map\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/complete-current-bindings.json\",\"blob_sha\":\"2a07809ae10dd8d3dd2ef97c22bffc8fb727150d\",\"bytes\":5719,\"sha256\":\"41d4e4bc063ef1bc536a2c536e523cc7b4d9732743fd9d32ff448f6807716f74\"},\"owner_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"00ea4f1eae4724c56de25c64774f6ed63fc43bb0\",\"bytes\":49592,\"sha256\":\"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f\"},\"owner_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"737e48f1449c8499f2ccc926f09e4f25c0234c32\",\"bytes\":62485,\"sha256\":\"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984\"},\"complete_unit_inputs\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"746b217187595d54a2db4aa83a940e3bdd0d7f5b\",\"bytes\":153001,\"sha256\":\"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8\"},\"terminal_provenance_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/terminal_provenance.py\",\"blob_sha\":\"b03668cbeb6cb5cb675ffe26a10b4b533e79ff17\",\"bytes\":9817,\"sha256\":\"52a31956beac5942903a4171bc325e980585d63719ab8a3043613e8268092c7c\"},\"scalar_api\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/numeric/scalar_index_api.py\",\"blob_sha\":\"58713f97c3948e809dbfac09f41503935514b789\",\"bytes\":47398,\"sha256\":\"c1dfcaa6cdabf39da3485090c11bbfa63c18192517b8027be7ff4ddb034c059d\"},\"scalar_api_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/numeric/derivation-scalar-index-api.json\",\"blob_sha\":\"2d156f1f72216bc90c5421ebeac921317d16c74a\",\"bytes\":147971,\"sha256\":\"cc57b6aa0afa05aaa976ecf5278a4935102125be23d399fe9545f4f8d1ed32b0\"},\"additional_binding\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/float32_regression_binding.py\",\"blob_sha\":\"fecd59dd896d5981bdb71c3c0f7f5381d8705759\",\"bytes\":28882,\"sha256\":\"81aaa1381adde8a7c844db9a9f5292b67a52fdea6d8fd4b9f5bc1f42ae14beb2\"},\"additional_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native_regressions.py\",\"blob_sha\":\"be1344165fa9d8c3823dc85328c044b4aaa7d783\",\"bytes\":16795,\"sha256\":\"5572ba62b517350a1ea8cb18bebd074408fbff4e51384382f302ded5d12cdfcc\"},\"additional_SOURCE\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/float32_regression_source_controls.py\",\"blob_sha\":\"7d04c4910e12b791e8a3842a898c69f7f49e8a10\",\"bytes\":25409,\"sha256\":\"e9460e161906cc31202622b495abd8687c8bb359d3c097ae4b8a035e82c10166\"}}")
CURRENT_FIXTURES = json.loads("{\"public_mean\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/mean-fixture-input.json\",\"blob_sha\":\"bd86913f8fb4d743901d3e60ad6d7e42a5c44081\",\"bytes\":238254,\"sha256\":\"3ad053bbd2219c61463095da8498c8b7c6515181a271e2fec7cb02ef447116b3\"},\"public_interfaces\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/interfaces-fixture-input.json\",\"blob_sha\":\"215e6a239d773d278dd38ba9e89483c52acc75b9\",\"bytes\":224259,\"sha256\":\"627744c80e89a1de842b034302ca33a4735931548b3d3d4c9f0050ef66d9fe68\"},\"f32_mean100\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/f32-mean-fixture-input.json\",\"blob_sha\":\"8cd51740174445908e90d710cd5872a98dd7bf20\",\"bytes\":227624,\"sha256\":\"aa8e46fffb5b4cadcdfe435d7276b136c1676ecf9763c65bcfd8c02c4a21e5b8\"},\"arg164\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/native-probe-scheduled-v1/arg-fixture-input.json\",\"blob_sha\":\"64e1b5ac87ea2415c437eca4a4e2773e0b47aeb3\",\"bytes\":227932,\"sha256\":\"4dd670a67f3428cbe432fb7478a30a989cf0a8e2904437851f488bade4c15230\"}}")
CURRENT_ADAPTERS = json.loads("{\"arg164\":{\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/arg164_native_adapter.py\",\"blob_sha\":\"8753f632c9b17a762f7c564381e1fc3e451f4870\",\"bytes\":20253,\"sha256\":\"8c6c2014cf0b1a17e381360d648e196e31dd771d11f4f34cc2bf3051d81973d2\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/arg164_native_adapter.py\",\"blob_sha\":\"240b00c980f407c6b061455e9fd162159e2c15ef\",\"bytes\":20285,\"sha256\":\"65d53b09ef55e1147198d0102f761d1d75dcf72cf8a62dbed443deedfacc9c11\"}},\"core_mean\":{\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/core_mean_native_adapter.py\",\"blob_sha\":\"a4746af26153851bd7fbde27fd4d6894096bfd9d\",\"bytes\":20275,\"sha256\":\"799d9b8fa3c004cb9ed755e27954eba7c83f9a7c35f3bc5cc9e2c50bad1f08bf\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/core_mean_native_adapter.py\",\"blob_sha\":\"62a78dde8c1ee23fb86bd94b82a9dcc40b755f06\",\"bytes\":20307,\"sha256\":\"3ee4786e6e91ce001b54656a1e7fd28ffa13dc06a38cf5368b9b999bfa292fcd\"}},\"core_typed\":{\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/core_typed_native_adapter.py\",\"blob_sha\":\"1620d082a0ec037884d97385af0d4b775f1fea36\",\"bytes\":20257,\"sha256\":\"ef8c24babc09909bafb34a3c3658c199927479ae3c9698dc88bb922d248aeb62\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/core_typed_native_adapter.py\",\"blob_sha\":\"a3bbe0de5a160ed8c6f442366090277724df56f1\",\"bytes\":20289,\"sha256\":\"f6589f36b1e4294d1ecd143845ae34a46162d60831dcedb2b763d4cf3bcd0109\"}},\"f32_mean100\":{\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/f32_mean100_native_adapter.py\",\"blob_sha\":\"4d7ba2e6a49975d39950a5105ec70abaea7266d4\",\"bytes\":20252,\"sha256\":\"92f87592c175f845304059396b19b09af5a8367e1b3c6ad86d40c61477652cf3\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/f32_mean100_native_adapter.py\",\"blob_sha\":\"a71082ffbed2527332e56b606a6f9c57b2274050\",\"bytes\":20284,\"sha256\":\"1407d7242879605242645e7cf3a03947ef3022ac8cd496152312c7a20e4b3199\"}},\"public_interfaces\":{\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/public_interfaces_native_adapter.py\",\"blob_sha\":\"edf6ee2a5050f783be9da865325c00aed6e1bb53\",\"bytes\":20254,\"sha256\":\"253b2ff1c4f0018e0cb532e3116aeedc641274ae68abf776d1b1da099d762fa0\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/public_interfaces_native_adapter.py\",\"blob_sha\":\"f0a95c7be2e45db52a9912d0de536993795a4c2d\",\"bytes\":20286,\"sha256\":\"61db3a2043163d250a90476bfd245eaf1ea239034dedebfc60cff02a8182bac1\"}},\"public_mean\":{\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/public_mean_native_adapter.py\",\"blob_sha\":\"c3fc890785740e36c51026efb0191d23080a6c82\",\"bytes\":20275,\"sha256\":\"e4678b901183c9f3115b6097691710b582db88347f1292d84c0498e3c18ff925\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/public_mean_native_adapter.py\",\"blob_sha\":\"fcc182ec0cf0e311a1e212e1a272bb19bf6ae5c6\",\"bytes\":20307,\"sha256\":\"9039f12696e8950a9fc6ecd5e460501633c23d7d86e7e488ec3657510d46e063\"}},\"scalar_index29\":{\"before\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"3e84652c9a9a5969e01e3db24036a1cc43bec154\",\"bytes\":20253,\"sha256\":\"90240f2e24ddda350e665570a9fcdde2e43543504eb8a90a4c421e15fdd5802b\"},\"after\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"5832c042f1f302dc7c99a5f820256e0cd4cc2652\",\"bytes\":20285,\"sha256\":\"ecf024f21e4209501f5073e325b3c081cc25dc17053887ffc0020240acf81093\"}}}")
CURRENT_PROFILES = json.loads("{\"public4019-float32-metadata-owner-candidate-v1\":\"heptatorch.float32-metadata-owner-preservation.complete-public-native-admission.v1\",\"float32-metadata-owner-original-core-suites-v1\":\"heptatorch.float32-metadata-owner-preservation.complete-core-candidate-native-admission.v1\"}")
CURRENT_HELPER = json.loads("\"def verify_owner_successor_provenance(base, terminal, proof, profile):\\n    expected = {\\\"owner_source\\\":{\\\"path\\\":\\\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta\\\",\\\"blob_sha\\\":\\\"00ea4f1eae4724c56de25c64774f6ed63fc43bb0\\\",\\\"bytes\\\":49592,\\\"sha256\\\":\\\"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f\\\"},\\\"owner_component\\\":{\\\"path\\\":\\\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json\\\",\\\"blob_sha\\\":\\\"737e48f1449c8499f2ccc926f09e4f25c0234c32\\\",\\\"bytes\\\":62485,\\\"sha256\\\":\\\"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984\\\"},\\\"complete_unit_inputs\\\":{\\\"path\\\":\\\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json\\\",\\\"blob_sha\\\":\\\"746b217187595d54a2db4aa83a940e3bdd0d7f5b\\\",\\\"bytes\\\":153001,\\\"sha256\\\":\\\"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8\\\"}}\\n    profiles = {\\\"public4019-float32-metadata-owner-candidate-v1\\\":\\\"heptatorch.float32-metadata-owner-preservation.complete-public-native-admission.v1\\\",\\\"float32-metadata-owner-original-core-suites-v1\\\":\\\"heptatorch.float32-metadata-owner-preservation.complete-core-candidate-native-admission.v1\\\"}\\n    base.need(type(profile) is str and profile in profiles,\\n              \\\"one explicitly fixed current Owner successor profile\\\")\\n    base.need(type(terminal) is dict and type(proof) is dict,\\n              \\\"complete terminal and independently admitted build proof\\\")\\n    base.need(terminal.get(\\\"owner_successor_profile\\\") == profile\\n              and proof.get(\\\"schema\\\") == profiles[profile]\\n              and proof.get(\\\"status\\\") == \\\"PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION\\\"\\n              and terminal.get(\\\"original_Owner_source_unchanged\\\") is False\\n              and proof.get(\\\"original_Owner_source_unchanged\\\") is False\\n              and proof.get(\\\"exact_owner_successor_verified\\\") is True\\n              and proof.get(\\\"all63_predecessor_non_owner_units_unchanged\\\") is True\\n              and terminal.get(\\\"complete_original_build_readback\\\") == proof,\\n              \\\"exact current profile and full terminal/build Owner provenance join\\\")\\n    for field, terminal_field in ((\\\"owner_source\\\", \\\"owner_successor_source\\\"),\\n                                  (\\\"owner_component\\\", \\\"owner_successor_component\\\"),\\n                                  (\\\"complete_unit_inputs\\\", \\\"owner_successor_complete_units\\\")):\\n        base.need(proof.get(field) == terminal.get(terminal_field) == expected[field],\\n                  \\\"full path/blob/bytes/SHA Owner successor provenance \\\" + field)\\n    return True\\n\\n\"")
CURRENT_SCALAR_SOURCE_ENTRY = json.loads("\"source_check_current\"")
CURRENT_SCALAR_SOURCE_CONTRACT = json.loads("{\"schema\":\"heptatorch.float32-metadata-owner-preservation.scalar-api-source-route.v1\",\"status\":\"PASS_COMPLETE_SOURCE_ROUTE_ONLY\",\"integration\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/numeric/scalar_index_api.py\",\"blob_sha\":\"58713f97c3948e809dbfac09f41503935514b789\",\"bytes\":47398,\"sha256\":\"c1dfcaa6cdabf39da3485090c11bbfa63c18192517b8027be7ff4ddb034c059d\"},\"complete_fixed_inputs\":{\"physical_common\":{\"path\":\"tests/public_tensor_training_main3908_v1/common.py\",\"blob_sha\":\"e0977580621dbc7eea905ad0e0aabde87f81ce84\",\"bytes\":5097,\"sha256\":\"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0\"},\"original_driver\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/run_arg_reduce.py\",\"blob_sha\":\"55079e3768e01b9c362895c325a4bf1f966821a6\",\"bytes\":57391,\"sha256\":\"819ca004b86db4f203f48bd4c99b8eacf309792b5ae5945d3935d51f41c68be9\"},\"original_native_adapter\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/native_adapter.py\",\"blob_sha\":\"fc120fd5834939b428cfcbb17eaa294f695f9b9a\",\"bytes\":17520,\"sha256\":\"6ba30181c4a36ac2a0d6e3460f78697f8902c5a72796a23160be7eb8a6eee608\"},\"scalar_native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"5832c042f1f302dc7c99a5f820256e0cd4cc2652\",\"bytes\":20285,\"sha256\":\"ecf024f21e4209501f5073e325b3c081cc25dc17053887ffc0020240acf81093\"},\"scalar_suite\":{\"path\":\"continuation/public_tensor_arg_reduce_scalar_index_v1/actual-api-v1/scalar_index_suite.py\",\"blob_sha\":\"c1889cc94e912bab65b599569aaf536e547df589\",\"bytes\":18969,\"sha256\":\"310cfb009be935c44fd8c3a30d2773515a173305a8c7717b400f931341aebb18\"},\"scalar_plan\":{\"path\":\"continuation/public_tensor_arg_reduce_scalar_index_v1/actual-api-v1/cases.json\",\"blob_sha\":\"caaf2e73030241933d28c938896e539f5992b1af\",\"bytes\":14767,\"sha256\":\"d081dd77420572b1127b3e2919249e0fc0439a841c65c38b3f15a81d2e814760\"},\"original_suite\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual_suite.py\",\"blob_sha\":\"4c4dd0a17ee27f3f19420ddf1da594cf7b3cc9c8\",\"bytes\":23026,\"sha256\":\"46db9fe44385c09eae9e08e019e80cb0456200adcbce932571ad08f7511e7d20\"},\"original_plan\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual-plan.json\",\"blob_sha\":\"e6427b75a4e8769c7ff49825b47f002ac9389213\",\"bytes\":84916,\"sha256\":\"4b48b29e5a85c9704db941b4e39453b49ef96c5ca6e0b81a015f934fb0fe4a03\"},\"serialized_return\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py\",\"blob_sha\":\"96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a\",\"bytes\":680,\"sha256\":\"cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f\"},\"retained_scalar_native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/composition-v2/scalar_index_native_adapter.py\",\"blob_sha\":\"008f42204cf94744355e5af05deb2ffeb0fec775\",\"bytes\":17520,\"sha256\":\"de86553fb4ec35c3d6314df73d8dae095ba3f54c094e63b860530ad4a3cdff03\"},\"owner_adapter_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/adapters/derivation-native-adapters.json\",\"blob_sha\":\"22a63580fd54643eca3a247da2225f886969ceab\",\"bytes\":608637,\"sha256\":\"29f366d71d924ba3b51bc13fc7874b2aae4b7ec3a8f6fc020c0b43406e4e4ece\"},\"terminal_provenance_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/terminal_provenance.py\",\"blob_sha\":\"b03668cbeb6cb5cb675ffe26a10b4b533e79ff17\",\"bytes\":9817,\"sha256\":\"52a31956beac5942903a4171bc325e980585d63719ab8a3043613e8268092c7c\"},\"previous_owner_scalar_native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"c2627ddd62f7370c384ef5438572edc95aab08ed\",\"bytes\":20224,\"sha256\":\"82c0ef82c9851e1fb3d915e06e7759a54b69e5b0c7b893cfbacd309f85e93eca\"},\"previous_owner_adapter_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/derivation-native-adapters.json\",\"blob_sha\":\"e8d303ae7482e25822bb081ac1a6adb33d24f955\",\"bytes\":79510,\"sha256\":\"eedd3538328cde5ca4b572d2b7f3232f3f3fb9d17afe0e881af6f412edc488b8\"},\"previous_f64_scalar_native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"3e84652c9a9a5969e01e3db24036a1cc43bec154\",\"bytes\":20253,\"sha256\":\"90240f2e24ddda350e665570a9fcdde2e43543504eb8a90a4c421e15fdd5802b\"},\"previous_f64_adapter_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/derivation-native-adapters.json\",\"blob_sha\":\"dc38f8a75c7ce9fb4334e02229ce0bf990d79ba0\",\"bytes\":290720,\"sha256\":\"47a22598aa2e6f406f2e64e44e7abb2d0f355b946317224789309b804427656a\"},\"current_adapter_method_regions\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/adapter-direct-method-regions.json\",\"blob_sha\":\"f6b86f1c3446467cc2d884ba1b2ade39223c461e\",\"bytes\":49337,\"sha256\":\"565008e1d9f5bfd08f1e3f911b14b0e63961f826f5a6b7c495f01c5e49339250\"},\"current_adapter_direct_routes\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-probe-scheduled-v1/complete-current-adapter-routes.json\",\"blob_sha\":\"aff0c2ee52cc743916392aaf6ec3476dc70b5f9b\",\"bytes\":65748,\"sha256\":\"a63eaf8aef40e287f7b575b07ac09ba9dad95c697cb3838e4310e2de20ced60a\"},\"current_owner_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"00ea4f1eae4724c56de25c64774f6ed63fc43bb0\",\"bytes\":49592,\"sha256\":\"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f\"},\"current_owner_component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"737e48f1449c8499f2ccc926f09e4f25c0234c32\",\"bytes\":62485,\"sha256\":\"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984\"},\"current_complete_units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"746b217187595d54a2db4aa83a940e3bdd0d7f5b\",\"bytes\":153001,\"sha256\":\"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8\"},\"current_public_runtime\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/candidate-tensors.py\",\"blob_sha\":\"bc66f058a47a8b75a61bcb9ce07722b0df4033e3\",\"bytes\":151164,\"sha256\":\"4ad67bc74501302e15486f33ff7201829c0b5a9eeb48a53270551dac33c0e668\"},\"current_public_fixture\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/public/fixture-input.json\",\"blob_sha\":\"8f6f73ceb7aa80bf76de396e1f35ac6a74562cb2\",\"bytes\":291020,\"sha256\":\"592053090881ff773d823deb2ff39197302994d75484d392e7744618673986ea\"}},\"original_ancestry_fixed_inputs\":{\"physical_common\":{\"path\":\"tests/public_tensor_training_main3908_v1/common.py\",\"blob_sha\":\"e0977580621dbc7eea905ad0e0aabde87f81ce84\",\"bytes\":5097,\"sha256\":\"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0\"},\"original_driver\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/run_arg_reduce.py\",\"blob_sha\":\"55079e3768e01b9c362895c325a4bf1f966821a6\",\"bytes\":57391,\"sha256\":\"819ca004b86db4f203f48bd4c99b8eacf309792b5ae5945d3935d51f41c68be9\"},\"original_native_adapter\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/native_adapter.py\",\"blob_sha\":\"fc120fd5834939b428cfcbb17eaa294f695f9b9a\",\"bytes\":17520,\"sha256\":\"6ba30181c4a36ac2a0d6e3460f78697f8902c5a72796a23160be7eb8a6eee608\"},\"scalar_native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"3e84652c9a9a5969e01e3db24036a1cc43bec154\",\"bytes\":20253,\"sha256\":\"90240f2e24ddda350e665570a9fcdde2e43543504eb8a90a4c421e15fdd5802b\"},\"scalar_suite\":{\"path\":\"continuation/public_tensor_arg_reduce_scalar_index_v1/actual-api-v1/scalar_index_suite.py\",\"blob_sha\":\"c1889cc94e912bab65b599569aaf536e547df589\",\"bytes\":18969,\"sha256\":\"310cfb009be935c44fd8c3a30d2773515a173305a8c7717b400f931341aebb18\"},\"scalar_plan\":{\"path\":\"continuation/public_tensor_arg_reduce_scalar_index_v1/actual-api-v1/cases.json\",\"blob_sha\":\"caaf2e73030241933d28c938896e539f5992b1af\",\"bytes\":14767,\"sha256\":\"d081dd77420572b1127b3e2919249e0fc0439a841c65c38b3f15a81d2e814760\"},\"original_suite\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual_suite.py\",\"blob_sha\":\"4c4dd0a17ee27f3f19420ddf1da594cf7b3cc9c8\",\"bytes\":23026,\"sha256\":\"46db9fe44385c09eae9e08e019e80cb0456200adcbce932571ad08f7511e7d20\"},\"original_plan\":{\"path\":\"continuation/public_tensor_arg_reduce_v1/native-qualification-v1/actual-plan.json\",\"blob_sha\":\"e6427b75a4e8769c7ff49825b47f002ac9389213\",\"bytes\":84916,\"sha256\":\"4b48b29e5a85c9704db941b4e39453b49ef96c5ca6e0b81a015f934fb0fe4a03\"},\"serialized_return\":{\"path\":\"continuation/f64_mean_avx2_order_union_v1/retention-source-v1/verify_serialized_return.py\",\"blob_sha\":\"96fd4ce3c9f78230df8483436b5e2f68d5dfbf5a\",\"bytes\":680,\"sha256\":\"cef6f01477df0aee1e399f96d3f2bf8de2c7ac6602125d1e56b05147d8debb2f\"},\"retained_scalar_native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/composition-v2/scalar_index_native_adapter.py\",\"blob_sha\":\"008f42204cf94744355e5af05deb2ffeb0fec775\",\"bytes\":17520,\"sha256\":\"de86553fb4ec35c3d6314df73d8dae095ba3f54c094e63b860530ad4a3cdff03\"},\"owner_adapter_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/adapters/derivation-native-adapters.json\",\"blob_sha\":\"dc38f8a75c7ce9fb4334e02229ce0bf990d79ba0\",\"bytes\":290720,\"sha256\":\"47a22598aa2e6f406f2e64e44e7abb2d0f355b946317224789309b804427656a\"},\"terminal_provenance_source\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/public/terminal_provenance.py\",\"blob_sha\":\"abddc2d501e5c994bc981a8bcd72530e5c3886f7\",\"bytes\":9753,\"sha256\":\"d7822217dc918723c99a039d913a4baf61da77f297e3168fed6fdddc8144e5e0\"},\"previous_owner_scalar_native_adapter\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/scalar_index29_native_adapter.py\",\"blob_sha\":\"c2627ddd62f7370c384ef5438572edc95aab08ed\",\"bytes\":20224,\"sha256\":\"82c0ef82c9851e1fb3d915e06e7759a54b69e5b0c7b893cfbacd309f85e93eca\"},\"previous_owner_adapter_derivation\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/adapters/derivation-native-adapters.json\",\"blob_sha\":\"e8d303ae7482e25822bb081ac1a6adb33d24f955\",\"bytes\":79510,\"sha256\":\"eedd3538328cde5ca4b572d2b7f3232f3f3fb9d17afe0e881af6f412edc488b8\"}},\"full_adapter_forward_inverse\":true,\"immediate_float32_owner_route_full_forward_inverse\":true,\"original_F64_route_preserved_and_reexecuted\":true,\"retained_original_adapter_edits\":5,\"current_adapter_literal_edits\":3,\"helper_source_normalization_performed\":false,\"original_Owner_snapshot_CAS_journal_frame_lifecycle_predicates_unchanged\":true,\"current_owner_source_unchanged\":false,\"paired_cases\":29,\"native_controls\":3,\"native_empty_proofs\":4,\"native_admission_owned_by_caller\":true,\"actual_native\":false,\"actual_Torch\":false,\"numerical_qualification_claimed\":false}")
CURRENT_ADDITIONAL_DECLARATION = json.loads("{\"schema\":\"heptatorch.float32-owner.separate-native-hook.v1\",\"program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native_regressions.py\",\"blob_sha\":\"be1344165fa9d8c3823dc85328c044b4aaa7d783\",\"bytes\":16795,\"sha256\":\"5572ba62b517350a1ea8cb18bebd074408fbff4e51384382f302ded5d12cdfcc\"},\"plan\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/native-regression-cases.json\",\"blob_sha\":\"bcfa928592e38a6992a079262d1c58265d9a6187\",\"bytes\":11011,\"sha256\":\"ebcff5884b710a5ce35517e1ca11a1a1344fc3976952bb1abe880a422b29d88e\"},\"cases_per_cold\":21,\"empty_Owner_checks_per_cold\":4,\"old_164_and29_replaced\":false,\"old_1320_comparisons180_controls74_empty_replaced\":false}")
# The complete preceding F64 verifier remains a byte-for-byte source ancestor.
# Its globals retain their original identities; this entry composes the new route.
verify_f64_predecessor = verify


def verify_current(I, read, expected_role):
    need(expected_role in CURRENT_FIXTURES and I["owner_adapter_role"] == expected_role,
         "one exact current float32 finite collector role")
    predecessor_pin = CURRENT_FIXTURES[expected_role]
    need(I["owner_immediate_predecessor_numeric_fixture"] == predecessor_pin
         and I["float32_owner_predecessor_numeric_fixture"] == predecessor_pin
         and I["public_source_fixture"] == CURRENT["canonical_fixture"]
         and I["owner_current_adapter_routes"] == CURRENT["adapter_direct_routes"],
         "current canonical fixture and exact retained F64 numerical predecessor")
    predecessor_raw = read_fixed(read, predecessor_pin)
    predecessor = json.loads(predecessor_raw)
    previous_verifier = read_fixed(read, CURRENT["predecessor_numeric_bindings"])
    own = read_fixed(read, I["programs"]["owner_numeric_bindings"])
    need(own.startswith(previous_verifier) and previous_verifier.endswith(b"\n"),
         "entire immutable original F64 verifier is the complete current source prefix")
    original = verify_f64_predecessor(predecessor, read, expected_role)
    need(original["status"] == "PASS_COMPLETE_SOURCE_BINDINGS_ONLY"
         and original["schema"] == "heptatorch.f64-metadata-owner-preservation.numeric-adapter-source-bindings.v1"
         and original["actual_native"] is original["actual_Torch"] is False
         and original["Runtime_constructed"] is original["Owner_constructed"] is False
         and original["numerical_qualification_claimed"] is False,
         "the original complete numerical source admission really replays without current qualification")
    need(I["files"][:len(predecessor["files"])] == predecessor["files"]
         and len({row["path"] for row in I["files"]}) == len(I["files"]),
         "every old numerical source input remains as an exact ordered prefix")
    for field in ("plan", "paired_cases", "native_only_controls", "fixed_reference",
                  "per_child_timeout_seconds", "original_supervisor_unchanged",
                  "original_private_helper_unchanged"):
        need(I[field] == predecessor[field], "unchanged complete original finite scope " + field)
    unchanged_roles = {
        "public_mean": ("suite", "source_interfaces", "api_extension", "public_suite", "public_api_extension"),
        "public_interfaces": ("suite",),
        "f32_mean100": ("suite", "source_controls", "mean_source_controls"),
        "arg164": ("suite", "source_controls"),
    }[expected_role]
    for role in unchanged_roles:
        need(I["programs"][role] == predecessor["programs"][role],
             "whole original finite suite or source control program " + role)
    need(I["owner_predecessor_numeric_fixture"] == predecessor["owner_predecessor_numeric_fixture"]
         and I["owner_adapter_parent"] == predecessor["owner_adapter_parent"]
         and I["owner_immediate_predecessor_adapter"] == predecessor["programs"]["native_adapter"],
         "complete earliest and immediate original numerical adapter ancestry")
    canonical = json.loads(read_fixed(read, CURRENT["canonical_fixture"]))
    need(canonical["schema"] == "heptatorch.float32-metadata-owner-preservation.public-surface-fixture.v1"
         and canonical["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
         and all(canonical[field] is False for field in
                 ("actual_native", "actual_Torch", "full_PyTorch_qualification",
                  "old_image_qualification_transferred")),
         "whole current canonical source remains unqualified")
    for field in ("candidate", "component", "runtime_loading_component", "common_build_fixture",
                  "build_fixture", "source_construction", "union_source_inputs", "profile_contract"):
        need(I[field] == canonical[field], "exact complete current public role " + field)
    canonical_roles = ("runtime_candidate", "qualifier", "package_verifier", "initializer", "bind_public_package")
    if expected_role in ("f32_mean100", "arg164"):
        canonical_roles += ("stage_package",)
    for role in canonical_roles:
        need(I["programs"][role] == canonical["programs"][role],
             "whole exact current canonical program " + role)
    for field in ("owner_source", "owner_component", "complete_unit_inputs"):
        need(I[field] == CURRENT[field], "whole current Owner declaration " + field)
    need(canonical["owner_source"] == CURRENT["owner_source"]
         and canonical["owner_component"] == CURRENT["owner_component"]
         and canonical["complete_core_unit_inputs"] == CURRENT["complete_unit_inputs"]
         and I["owner_terminal_provenance"] == CURRENT["terminal_provenance_source"],
         "current complete HIA Owner, all64 units and actual terminal provenance source")
    declared = {row["path"]: row for row in I["files"]}
    for pin in [CURRENT["canonical_fixture"], predecessor_pin, CURRENT["predecessor_numeric_bindings"],
                CURRENT["adapter_direct_routes"], CURRENT["adapter_binding_map"],
                CURRENT["owner_source"], CURRENT["owner_component"], CURRENT["complete_unit_inputs"],
                CURRENT["terminal_provenance_source"]]:
        need(declared.get(pin["path"]) == pin, "current complete four-field input is source bound")
        read_fixed(read, pin)
    for pin in canonical["files"]:
        need(declared.get(pin["path"]) == pin, "whole canonical dependency is retained in numerical source")
    mapping = json.loads(read_fixed(read, CURRENT["adapter_binding_map"]))
    current_routes = json.loads(read_fixed(read, CURRENT["adapter_direct_routes"]))
    need(mapping["schema"] == "heptatorch.float32-owner.seven-original-adapter-bindings.v1"
         and mapping["profiles"] == CURRENT_PROFILES
         and mapping["original_owner_pointer_length_live_bytes_and_close_predicates_unchanged"] is True
         and mapping["native_qualification_granted"] is False
         and current_routes["schema"] == "heptatorch.float32-owner.complete-seven-adapter-direct-routes.v1"
         and current_routes["binding_map"] == CURRENT["adapter_binding_map"]
         and current_routes["profiles"] == CURRENT_PROFILES
         and current_routes["complete_route_count"] == len(current_routes["rows"]) == len(mapping["bindings"]) == 7
         and current_routes["complete_literal_count"] == 21
         and current_routes["qualification_granted"] is False,
         "all seven current direct adapters and exact21 literals are source-only")
    expected_roles = ["arg164", "core_mean", "core_typed", "f32_mean100",
                      "public_interfaces", "public_mean", "scalar_index29"]
    need([row["role"] for row in current_routes["rows"]] == expected_roles
         and set(CURRENT_ADAPTERS) == set(expected_roles), "closed complete seven-adapter role population")
    checked = []
    terminal = read_fixed(read, CURRENT["terminal_provenance_source"])
    helper = CURRENT_HELPER.encode("utf-8")
    need(terminal.count(helper) == 1, "one full current exact shared terminal helper")
    for row, binding in zip(current_routes["rows"], mapping["bindings"], strict=True):
        role = row["role"]
        fixed = CURRENT_ADAPTERS[role]
        need(row["before"] == binding["before"] == fixed["before"]
             and row["after"] == binding["after"] == fixed["after"]
             and binding["groups"] == 3 and row["whole_forward_inverse"] is True
             and row["original_owner_pointer_length_live_bytes_and_close_predicates_unchanged"] is True
             and [edit["role"] for edit in row["complete_edits"]] ==
                 ["complete-three-owner-source-pins", "complete-current-two-profile-map",
                  "original-after-close-current-profile"],
             "exact complete direct adapter route leaves original observations unchanged")
        before, after = read_fixed(read, fixed["before"]), read_fixed(read, fixed["after"])
        need(identity(before) == row["complete_source_before_identity"]
             and identity(after) == row["complete_source_after_identity"]
             and after.count(helper) == 1, "whole adapter endpoints and exact common helper body")
        route(before, after, row["complete_edits"], 3)
        compile(after, fixed["after"]["path"], "exec", dont_inherit=True, optimize=0)
        checked.append(dict(role=role, before=fixed["before"], after=fixed["after"],
            complete_literal_count=3, whole_forward_inverse=True,
            original_Owner_pointer_length_live_bytes_predicates_unchanged=True,
            original_empty_journal_frame_EOF_predicates_unchanged=True))
    need(I["programs"]["native_adapter"] == CURRENT_ADAPTERS[expected_role]["after"]
         and predecessor["programs"]["native_adapter"] == CURRENT_ADAPTERS[expected_role]["before"],
         "the actual numerical collector uses exactly its direct current adapter")
    scalar = None
    if expected_role == "arg164":
        need(I["programs"]["scalar_index_api"] == I["scalar_index"]["api"] == CURRENT["scalar_api"]
             and I["programs"]["scalar_index_native_adapter"] == I["scalar_index"]["native_adapter"]
                 == CURRENT_ADAPTERS["scalar_index29"]["after"]
             and I["scalar_api_derivation"] == CURRENT["scalar_api_derivation"]
             and I["previous_numeric_scalar_index_api"] == predecessor["programs"]["scalar_index_api"]
             and I["scalar_index"]["paired_cases"] == 29
             and I["scalar_index"]["native_controls"] == 3
             and I["scalar_index"]["empty_Owner_proofs"] == 4
             and I["scalar_index"]["new_API_and_output_required"] is True
             and I["scalar_index"]["original_164_suite_replaced"] is False,
             "current original29 scalar successor retains its independent original scope")
        api_raw = read_fixed(read, CURRENT["scalar_api"])
        read_fixed(read, CURRENT["scalar_api_derivation"])
        api = types.ModuleType("current_float32_scalar_API_complete_source")
        api.__file__ = CURRENT["scalar_api"]["path"]
        exec(compile(api_raw, api.__file__, "exec", dont_inherit=True, optimize=0), api.__dict__)
        scalar = getattr(api, CURRENT_SCALAR_SOURCE_ENTRY)(read, CURRENT["scalar_api"])
        need(type(scalar) is dict and all(scalar[key] == value for key, value in
             CURRENT_SCALAR_SOURCE_CONTRACT.items()), "entire explicit current scalar SOURCE result contract")
        need(I["programs"]["float32_owner_binding"] == CURRENT["additional_binding"]
             and I["programs"]["float32_owner_regressions"] == CURRENT["additional_program"]
             and I["programs"]["float32_owner_source_controls"] == CURRENT["additional_SOURCE"]
             and I["float32_owner_regressions"] == CURRENT_ADDITIONAL_DECLARATION,
             "new21 additional cases use an independent API and never replace original164/29 counts")
        for pin in (CURRENT["additional_binding"], CURRENT["additional_program"], CURRENT["additional_SOURCE"],
                    CURRENT_ADDITIONAL_DECLARATION["plan"]):
            need(declared.get(pin["path"]) == pin, "every additional source pin is in the complete registry")
            read_fixed(read, pin)
    return dict(schema="heptatorch.float32-metadata-owner-preservation.numeric-adapter-source-bindings.v1",
        status="PASS_COMPLETE_SOURCE_BINDINGS_ONLY", role=expected_role,
        canonical_fixture=CURRENT["canonical_fixture"], immediate_numeric_fixture=predecessor_pin,
        original_numeric_fixture=predecessor["owner_predecessor_numeric_fixture"],
        complete_original_F64_numeric_admission=original,
        complete_current_adapter_routes=checked, complete_current_adapter_route_count=7,
        complete_current_adapter_literal_count=21, complete_scalar_API_source_route=scalar,
        current_complete_shared_helper=identity(helper),
        whole_original_verifier_prefix_preserved=True,
        actual_native=False, actual_Torch=False, Runtime_constructed=False,
        Owner_constructed=False, numerical_qualification_claimed=False)


verify = verify_current
