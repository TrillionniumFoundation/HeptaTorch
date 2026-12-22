def permute_runtime_functional_inverse(inputs, public, packet, core, before, row):
    """Verify the fixed six functional edits and preserve the five original identity edits."""
    import json
    expected_profile = json.loads(r'''{"schema":"heptatorch.public.permute-source-profile.v1","runtime_component":{"path":"continuation/f64_permute_v1/public-runtime-functional-v1/complete-runtime-functional-component.json","blob_sha":"6419c9b89bd641bd552d940abc7ea2393569400a","bytes":261627,"sha256":"8d8f89baef9482a416f4bb08f8db40ce7daf91f5216797e5734cd94a1d8f8acb"},"HIA_component":{"path":"continuation/f64_permute_v1/r8-source-rebase-v1/rebased-function-component.json","blob_sha":"7ae3ccb310372dc6c1bd2b383052c59956ff43d9","bytes":81427,"sha256":"7d7d1a0a81ab81a6702605c930163cc8603189759e4462f4e504b51196613d07"},"source":{"bytes":13330061,"sha256":"d378a6a060a0589d8a3e1e11eef764611951dc55d9a7cc9dcf0e6de9ea2102a1"},"source_snapshot":"1ebef4628e0cc59b9d06803c79077cc79edc4188","opcode":116,"info_opcode":93,"dtype_codes":[0,4],"ranks":[0,1,2,3,4],"actual_native":false,"actual_Torch":false,"qualification":false}''')
    profile_pin = json.loads(r'''{"path":"continuation/f64_permute_v1/public-runtime-functional-v1/profile.json","blob_sha":"bd9de22d10cd5cb36829c7a21084393c6696debe","bytes":1043,"sha256":"a75cd3c20843ced1e1eee060005197fdeec5984376c431d1f98bd0f668230786"}''')
    expected_edits = json.loads(r'''[{"label":"Tensor.permute","offset":12519,"kind":"whole-method-insertion","before":{"blob_sha":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391","bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},"after":{"blob_sha":"39a745add1341f20d4374283619089754a28c385","bytes":169,"sha256":"7ea4fbf92ebbca4ebf3956fcd4596d094ed16bd0c2a337b979e114c780b384ee"}},{"label":"Runtime._permute","offset":76366,"kind":"whole-method-insertion","before":{"blob_sha":"e69de29bb2d1d6434b8b29ae775ad8c2e48c5391","bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},"after":{"blob_sha":"baac0635060715fbd65a76aa3cabda7fe7d0c095","bytes":1856,"sha256":"874f5c8cb2f9d862f730a379a43757663c1df14ab6a762b227b89cd83888c41c"}},{"label":"Tensor._permute_grad-slot","offset":5680,"kind":"unique-literal-marker","before":{"blob_sha":"247c5a77531f54a12a6453e61abb802642979fe6","bytes":53,"sha256":"343b21b1e90873f481d9b70f1c666375d9a022baed1f03846a80226b736ea58e"},"after":{"blob_sha":"573ec8d579c15e442d07d0f683b12eec184160de","bytes":70,"sha256":"5aa835716e48280c7da5a51d7758491036936aa6f102e74a34acd20d09d1b569"}},{"label":"Tensor._permute_grad-default-false","offset":6213,"kind":"unique-literal-marker","before":{"blob_sha":"0f79260879ad1708b56f217c5030880e61dee09a","bytes":58,"sha256":"a3cafe778e7eb3eb60b861acb69bf12dfcfcbecb59a1d9aa5124490e86717350"},"after":{"blob_sha":"ff6232be9e79cd32407fdf09778b465715291cea","bytes":85,"sha256":"bcb90cbd7c9f27039a4b1fc41527987e46aba490e8427d49c64761740e923ad1"}},{"label":"Runtime._retain_grad-admission","offset":51183,"kind":"unique-literal-marker","before":{"blob_sha":"d87ae6fae360f221fd20bf6d66579a8ec923664c","bytes":62,"sha256":"69d11e1fa92eafae35c0fbaeed77cbce63afa3ad32aaadea710738b10b1e57e3"},"after":{"blob_sha":"c3b274cf2bb0f3b329b53bc933f846cac850ca34","bytes":110,"sha256":"c2b54f0ca3a96cf7ac7247c196ac478234ea784d52c1f9aaa1d83f818c12bc36"}},{"label":"Runtime._permute-grad-mark","offset":77843,"kind":"unique-literal-marker","before":{"blob_sha":"01970a7dd734a6db853c3354b53cfbc712940dfc","bytes":167,"sha256":"07b3a30fe1b6ee69627a07f03d8472e4e4e6c847b1c469fa6bfe20e71a9e7928"},"after":{"blob_sha":"e5f389e56b7a5db66eeb860cecce0084a26fc131","bytes":267,"sha256":"049d85313a092a95af95a73cfc4e6b6a817ff2ab856fdfb9f6691b77c808b199"}}]''')
    original_literals = json.loads(r'''["_SPEC = {\"bytes\":21144,\"sha256\":\"545367cf07144fd0cdfc39da9876272df279695722e1a172a57c18f7645aee0a\"}","spec[\"profile\"] == \"main3908-unified-f64-mse-scalar-broadcast-native-v1\"","spec[\"source\"] == {\"bytes\":13271231,\"sha256\":\"2760852b8cdb9e3382168386200c228a03265e6256bf5c84d6d8ef668a4ef97e\"}","self._proof[\"actual_ELF_relocation_rows_per_cold\"] == 32455","self._proof[\"all_source_call_sites\"] == 45141"]''')
    before_identity = json.loads(r'''{"blob_sha":"6205fabaee6be9c4ce015424640de128fce3c664","bytes":121265,"sha256":"f8966021f1b913417296e9a931bef3c7c9a2442a43592d7cd85f602e288b1895"}''')
    after_identity = json.loads(r'''{"blob_sha":"8545393982785a26be8a4e437047f57e2a0419f7","bytes":123482,"sha256":"79b07059f5b6222fe0ec41c21d914c1ad61434b3c2beaf592a4bde8c01570731"}''')
    C.need(public.get("permute_profile") == expected_profile
           and packet.get("permute_profile") == expected_profile
           and core.get("permute_profile") == expected_profile
           and packet.get("Runtime_numerical_methods_changed") is True,
           "one fixed explicit public/core/packet permute SOURCE profile")
    C.need(core.get("permute_profile_declaration") == profile_pin
           and public["basis_files"].get(profile_pin["path"]) == profile_pin
           and C.decode(read(inputs, profile_pin)) == expected_profile,
           "whole fixed physical permute profile declaration")
    component_pin = expected_profile["runtime_component"]
    hia_pin = expected_profile["HIA_component"]
    C.need(row["role"] == "runtime"
           and row["method"] == "permute-functional-then-literal"
           and row["before"]["path"] == PUBLIC + "/package/heptatorch/tensors.py"
           and row["after"]["path"] == row["before"]["path"]
           and row.get("functional_component") == component_pin
           and public["basis_files"].get(component_pin["path"]) == component_pin
           and public["basis_files"].get(hia_pin["path"]) == hia_pin,
           "explicit Runtime role and both complete fixed functional components")
    source = C.decode(read(inputs, public["source_contract"]))
    C.need(source["source"] == public["candidate_source"] == expected_profile["source"]
           and source["permute_component"] == hia_pin,
           "actual complete current SOURCE and authored HIA permute component join")
    hia = C.decode(read(inputs, hia_pin))
    C.need(hia["schema"] == "heptatorch.native-permute.complete-function-component.v1"
           and hia["source_only"] is True and hia["public_opcode"] == 116
           and len(hia["complete_replacements"]) == 6
           and hia["complete_additions"] == [] and hia["moves"] == [],
           "whole six-function HIA component without additions or moves")
    component = C.decode(read(inputs, component_pin))
    C.need(component["schema"] == "heptatorch.public.permute-runtime-functional-component.v1"
           and component["source_only"] is True
           and component["actual_CPython"] is False and component["actual_native"] is False
           and component["actual_Torch"] is False and component["qualification"] is False
           and component["source_runtime_path"] == row["before"]["path"]
           and component["HIA_component"] == hia_pin
           and component["source_snapshot"] == expected_profile["source_snapshot"]
           and component["complete_identity_and_functional_commutation"] is True,
           "exact SOURCE-only frontend functional component and complete commutation")
    def exact(text, identity, label):
        C.need(type(text) is str and type(identity) is dict
               and set(identity) == {"blob_sha", "bytes", "sha256"},
               "complete text and three-field identity: " + label)
        raw = text.encode("utf-8")
        C.need(C.identity(raw) == pair(identity)
               and git_identity(raw) == identity["blob_sha"],
               "whole fixed frontend bytes: " + label)
    C.need(component["before"] == before
           and component["before_identity"] == before_identity
           and component["after_identity"] == after_identity
           and row.get("functional_after") == after_identity,
           "whole scalar Runtime before and separate functional intermediate")
    exact(before, before_identity, "scalar Runtime before")
    exact(component["after"], after_identity, "six-edit functional intermediate")
    edits = component["edits"]
    C.need(type(edits) is list and len(edits) == 6, "exact six declared Runtime functional edits")
    current = before
    for edit, expected in zip(edits, expected_edits):
        C.need(type(edit) is dict
               and set(edit) == {"label", "offset", "before", "after", "kind"}
               and edit["label"] == expected["label"]
               and type(edit["offset"]) is int and edit["offset"] == expected["offset"]
               and edit["kind"] == expected["kind"],
               "fixed six-edit Runtime role, order, offset and kind")
        exact(edit["before"], expected["before"], edit["label"] + " before")
        exact(edit["after"], expected["after"], edit["label"] + " after")
        start = edit["offset"]
        C.need(0 <= start <= len(current)
               and current[start:start + len(edit["before"])] == edit["before"]
               and (not edit["before"] or current.count(edit["before"]) == 1),
               "exact whole Runtime functional before span")
        current = current[:start] + edit["after"] + current[start + len(edit["before"]):]
    C.need(current == component["after"], "whole six-edit functional Runtime forward equality")
    inverse = current
    for edit in reversed(edits):
        start = edit["offset"]
        C.need(inverse[start:start + len(edit["after"])] == edit["after"]
               and inverse.count(edit["after"]) == 1,
               "exact whole Runtime functional inverse span")
        inverse = inverse[:start] + edit["before"] + inverse[start + len(edit["after"]):]
    C.need(inverse == before, "complete original scalar Runtime inverse after all six edits")
    literals = row["literal_edits"]
    C.need(type(literals) is list and len(literals) == 5,
           "exact five original Runtime identity and admission edits")
    compact = lambda value: json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    spec = public["installed_package"]["heptatorch/profiles/training-source-spec.json"]
    expected_after = [
        "_SPEC = " + compact(pair(spec)),
        'spec["profile"] == ' + compact(public["runtime_source_profile"]),
        'spec["source"] == ' + compact(public["candidate_source"]),
        'self._proof["actual_ELF_relocation_rows_per_cold"] == ' + str(public["source_population"]["external_calls"]),
        'self._proof["all_source_call_sites"] == ' + str(public["source_population"]["all_calls"])]
    for edit, old, new in zip(literals, original_literals, expected_after):
        C.need(type(edit) is dict and set(edit) == {"before", "after", "occurrences"}
               and type(edit["occurrences"]) is int and edit["occurrences"] == 1
               and edit["before"] == old and edit["after"] == new,
               "only original five exact current identity and admission replacements")
    return current


