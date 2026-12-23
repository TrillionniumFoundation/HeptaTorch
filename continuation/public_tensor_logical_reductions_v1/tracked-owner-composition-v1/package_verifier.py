"""Complete SOURCE-only logical/tracked composition; no native activation path."""
import hashlib
import json
import types

CONFIG = json.loads(r'''{"schema":"heptatorch.public-logical-reductions.tracked-owner-source-fixture.v1","status":"SOURCE_ONLY_NATIVE_CONSTRUCTION_HELD","prefix":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/","fixed":{"parent_fixture":{"path":"continuation/predicate_public_extension_v1/public-admission-v1/fixture-input.json","blob_sha":"aff599cbb03e787980d870c2bec458e2a0e3d2e6","bytes":272602,"sha256":"36ac9e8aad6eb491eeadc0b5dd486a322ffe3b26eef8cd56532b1bd0f17698f4"},"parent_verifier":{"path":"continuation/predicate_public_extension_v1/public-admission-v1/package_verifier.py","blob_sha":"5199c1e70e30985c806acc86dbf1eb9369cea8e0","bytes":99209,"sha256":"312678aae12003378280d4616100dc00ef3cffd778f6f6cd67f41658ede72c6c"},"parent_runtime":{"path":"continuation/predicate_public_extension_v1/public-admission-v1/candidate-tensors.py","blob_sha":"45f911c140b53f7b78d4732ad49acba087101609","bytes":159041,"sha256":"68604d6415a7fe10681069b073043d11cec02741bae00f25b920b4698740a7e0"},"parent_qualifier":{"path":"continuation/predicate_public_extension_v1/public-admission-v1/candidate_admission.py","blob_sha":"2df37e05be96caa42441bc257e18337054dc7d31","bytes":63179,"sha256":"b87efe24fb39b0b0d68cd74ba8132cc96e1538b7d1d1e55fd9805df25b5badd8"},"logical_input":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/source-input.json","blob_sha":"0aa7fd0e62f8a60e88a7c1a81d7e7423fa37366c","bytes":58013,"sha256":"1fd05a646a7db344de2814c97b0d2ebab910cd763e9ca11a50f88ac79e4d386b"},"logical_controls":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/source_controls.py","blob_sha":"d4b62a7ada18788386a1535bf20f7a491690bdab","bytes":60796,"sha256":"c02bf91b8fe3725ecad0ff2da49e0b711677de7d2e402f3050cb688cb21d02ca"},"logical_component":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/frontend-component.json","blob_sha":"a3aff9e4b3542231a82277f95423cde9fefc9918","bytes":506000,"sha256":"455c84bda7daf68beb6b13df366743b5ccd333c20f857cff40d04e74a8c1dd20"},"logical_runtime":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/candidate-tensors.py","blob_sha":"c656d162145bb3c7358473aae51b8e51d6f9444d","bytes":163938,"sha256":"5f7613dc886c9f2930aca05db332486184cd3490baa2a75066190b5cc3351ee6"},"logical_initializer":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/candidate-init.py","blob_sha":"3cc103f101721d45feaed153703cfb4338dfa232","bytes":635,"sha256":"6b6b1889f4195502676ffb4c743e3b0651ee9efe5a11aaaadd4e9ab62f88cb2c"},"logical_functional":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/logical_reductions.py","blob_sha":"3bb7a3cb413921bb66eb55f21a741145fb2f0ee8","bytes":682,"sha256":"1b59ed7499e0508a90095fd0c9da5bec6fe7b7c4a59989b0a8c2edcfb6d6ca63"},"tracked_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source-input.json","blob_sha":"df7cf8eca15cf682360f3ff5b2a7a6ae1a345935","bytes":66185,"sha256":"275eb341aa7a01b42a7397c2b01458a974ed67947c759e9d0e4de157bf38f8cf"},"tracked_controls":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source_controls.py","blob_sha":"7402a299aa3dd76cd7d3143f1cea1d48c886e115","bytes":94432,"sha256":"6d8c944e29080056a78b65c1310922233bcf6ff1d110e4e7734bf346e3b7e3f7"},"tracked_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"0fff0a64173adfeb64a5fe7f42c738d2d4a2efc8","bytes":83478,"sha256":"cb53df7f677ba5c7f382ce80fc2618562503cc8e7a2131b11961f90617e53159"},"tracked_construction":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/construction-input.json","blob_sha":"15fa25c84f94ebc72a643906aee7414cfdd61931","bytes":52269,"sha256":"e080dc3f2e20fd5cd4c47caa3621b1456394af5e33c606c53ea09df66fad7c0f"},"tracked_units":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"e84820628940751660b3177396da965985b38339","bytes":152908,"sha256":"e1b472cb6c6514bd6ebda7a176d177ca9848618854efcded5f0df9da891d2ac4"},"parent_units":{"path":"continuation/public_tensor_4019_reductions_union_v1/scalar-index-owner-repair-v1/complete-64-unit-inputs.json","blob_sha":"d8aace08b061b94515fd2560d558d4342ca2f03f","bytes":152888,"sha256":"4aa0b3451818dbc48fc43474d297a2a224e0916e6944c9603af60dc736b2c3f4"},"tracked_semantic":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/tracked-metadata-semantic-evidence.json","blob_sha":"a35bb226688c67d7075397bdbccb707f240e7926","bytes":150771,"sha256":"313537ff8dbbc7328e3d2242566b867329e218ef59ac5965287dbdebac7784f0"},"tracked_gate":{"path":"continuation/actual_collector_terminal_recovery_v1/tracked-metadata-owner-source/fcdbb14bfe1fca23a5b24e03410e355a899c235e/actual-source-gate.json","blob_sha":"b2e0e5615911bf91b87a9e71d7d371cdeac32b59","bytes":1846,"sha256":"28ff259f1acec260387b0a4355c82ebba872c491f01df60dd486290b68d2ba64"},"composition":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/source-composition-component.json","blob_sha":"845f51e643ad1ebac81312829b4fad2245823dc3","bytes":579669,"sha256":"4f3d598dcc982e65a998018145d7f0aec61f61900cf2a1bd7df42474e01d7c5f"},"runtime":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/candidate-tensors.py","blob_sha":"28a63e1dd434cd2c3fe7d3d0aa6e1e60e40996eb","bytes":165090,"sha256":"13297381cd433227a750f025d563fd84303526b0711a5c6933fbd33d980ca45f"},"qualifier":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-composition-v1/candidate_admission.py","blob_sha":"f5f829b21a3574787acca464e5717535be013e3b","bytes":63902,"sha256":"d5de9fc5c691a99e1ab0aaa270b2191835a24bb51cf59270ba55550c75258f7a"}},"parents":{"logical_frontend":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/frontend-component.json","blob_sha":"a3aff9e4b3542231a82277f95423cde9fefc9918","bytes":506000,"sha256":"455c84bda7daf68beb6b13df366743b5ccd333c20f857cff40d04e74a8c1dd20"},"logical_source_input":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/source-input.json","blob_sha":"0aa7fd0e62f8a60e88a7c1a81d7e7423fa37366c","bytes":58013,"sha256":"1fd05a646a7db344de2814c97b0d2ebab910cd763e9ca11a50f88ac79e4d386b"},"predicate_canonical":{"path":"continuation/predicate_public_extension_v1/public-admission-v1/fixture-input.json","blob_sha":"aff599cbb03e787980d870c2bec458e2a0e3d2e6","bytes":272602,"sha256":"36ac9e8aad6eb491eeadc0b5dd486a322ffe3b26eef8cd56532b1bd0f17698f4"},"tracked_owner_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"0fff0a64173adfeb64a5fe7f42c738d2d4a2efc8","bytes":83478,"sha256":"cb53df7f677ba5c7f382ce80fc2618562503cc8e7a2131b11961f90617e53159"},"tracked_source_input":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/source-input.json","blob_sha":"df7cf8eca15cf682360f3ff5b2a7a6ae1a345935","bytes":66185,"sha256":"275eb341aa7a01b42a7397c2b01458a974ed67947c759e9d0e4de157bf38f8cf"},"actual_tracked_gate":{"path":"continuation/actual_collector_terminal_recovery_v1/tracked-metadata-owner-source/fcdbb14bfe1fca23a5b24e03410e355a899c235e/actual-source-gate.json","blob_sha":"b2e0e5615911bf91b87a9e71d7d371cdeac32b59","bytes":1846,"sha256":"28ff259f1acec260387b0a4355c82ebba872c491f01df60dd486290b68d2ba64"}},"profile":{"filename":"profiles/public4019-logical-tracked-owner-runtime.json","schema":"heptatorch.public-logical-reductions.tracked-owner-source-profile.v1","status":"HELD_MISSING_TRACKED_COMMON_BUILD_AND_NATIVE_ADMISSION","runtime_profile":"public4019-logical-tracked-owner-source-candidate-v1","qualifier_filename":"_public4019_logical_tracked_owner_qualifier.py","verifier_filename":"_public4019_logical_tracked_owner_verifier.py","common_build_fixture":null,"native_image":null,"native_constructor_enabled":false,"old_profile_fallback":false,"logical_frontend":{"path":"continuation/public_tensor_logical_reductions_v1/frontend-source-v1/frontend-component.json","blob_sha":"a3aff9e4b3542231a82277f95423cde9fefc9918","bytes":506000,"sha256":"455c84bda7daf68beb6b13df366743b5ccd333c20f857cff40d04e74a8c1dd20"},"tracked_owner":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owners.hepta","blob_sha":"8c60cbb880203af9ba579b31567e7e11d6b6cf5c","bytes":50575,"sha256":"232bab5da26d0868a603e5949cef32fd5aae0ad3cfc2d52c995fbdd18b5e46c7"},"tracked_owner_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"0fff0a64173adfeb64a5fe7f42c738d2d4a2efc8","bytes":83478,"sha256":"cb53df7f677ba5c7f382ce80fc2618562503cc8e7a2131b11961f90617e53159"},"complete_unit_inputs":{"path":"continuation/public_tensor_4019_reductions_union_v1/tracked-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"e84820628940751660b3177396da965985b38339","bytes":152908,"sha256":"e1b472cb6c6514bd6ebda7a176d177ca9848618854efcded5f0df9da891d2ac4"}},"held_reason":"HELD: logical any/all plus tracked Owner source composition has no admitted tracked common build, complete native qualifier, or fresh numerical qualification","unit_names":["rng03","main_callforward_3908_v1_00","main_callforward_3908_v1_01","main_callforward_3908_v1_02","main_callforward_3908_v1_03","main_callforward_3908_v1_04","main_callforward_3908_v1_05","main_callforward_3908_v1_06","main_callforward_3908_v1_07","main_callforward_3908_v1_08","main_callforward_3908_v1_09","main_callforward_3908_v1_10","main_callforward_3908_v1_11","main_callforward_3908_v1_12","main_callforward_3908_v1_13","main_callforward_3908_v1_14","main_callforward_3908_v1_15","main_callforward_3908_v1_16","main_callforward_3908_v1_61","main_callforward_3908_v1_17","main_callforward_3908_v1_18","main_callforward_3908_v1_19","main_callforward_3908_v1_20","main_callforward_3908_v1_21","main_callforward_3908_v1_22","main_callforward_3908_v1_23","main_callforward_3908_v1_24","main_callforward_3908_v1_25","main_callforward_3908_v1_26","main_callforward_3908_v1_27","main_callforward_3908_v1_28","main_callforward_3908_v1_29","main_callforward_3908_v1_30","main_callforward_3908_v1_31","main_callforward_3908_v1_32","main_callforward_3908_v1_33","main_callforward_3908_v1_34","main_callforward_3908_v1_35","main_callforward_3908_v1_36","main_callforward_3908_v1_37","main_callforward_3908_v1_38","main_callforward_3908_v1_39","main_callforward_3908_v1_40","main_callforward_3908_v1_41","main_callforward_3908_v1_42","main_callforward_3908_v1_43","main_callforward_3908_v1_44","main_callforward_3908_v1_45","main_callforward_3908_v1_46","main_callforward_3908_v1_47","main_callforward_3908_v1_48","main_callforward_3908_v1_49","main_callforward_3908_v1_50","main_callforward_3908_v1_51","main_callforward_3908_v1_52","main_callforward_3908_v1_53","main_callforward_3908_v1_54","main_callforward_3908_v1_55","main_callforward_3908_v1_56","main_callforward_3908_v1_57","main_callforward_3908_v1_58","main_callforward_3908_v1_59","main_callforward_3908_v1_60","owners"],"unit_population":{"units":64,"definitions":4047,"exports":4030,"signatures":9773,"calls":45478,"external_declarations":5726,"external_calls":31889,"complete_source_bytes":14146787,"unchanged_units":63,"global_DFS_visited":4047}}''')
PIN_FIELDS = ("path", "blob_sha", "bytes", "sha256")


def need(value, message):
    if not value:
        raise ValueError("logical/tracked SOURCE composition: " + message)


def identity(raw):
    need(type(raw) is bytes, "complete source bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def checked_pin(pin):
    need(type(pin) is dict and set(pin) == set(PIN_FIELDS),
         "only exact four-field source pins enter the read callback")
    need(type(pin["path"]) is str and pin["path"] and not pin["path"].startswith("/")
         and all(part not in ("", ".", "..") for part in pin["path"].split("/"))
         and type(pin["bytes"]) is int and pin["bytes"] >= 0,
         "canonical source path and exact integer byte count")
    for name, size in (("blob_sha", 40), ("sha256", 64)):
        value = pin[name]
        need(type(value) is str and len(value) == size
             and all(char in "0123456789abcdef" for char in value), "complete source identity")
    return pin


def module(pin, read, name):
    raw = read(pin)
    loaded = types.ModuleType(name)
    loaded.__file__ = pin["path"]
    exec(compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0), loaded.__dict__)
    need(read(pin) == raw, "complete imported source module remains unchanged")
    return loaded


def unit_pin(row):
    need(type(row) is dict and type(row["name"]) is str, "one fixed full manifest row")
    pin = row["candidate"]
    need(type(pin) is dict and set(pin) in (set(PIN_FIELDS), set(PIN_FIELDS) | {"name"}),
         "the closed current manifest permits only its exact name decoration")
    if "name" in pin:
        need(pin["name"] == row["name"], "the exact manifest unit name")
    return checked_pin({key: pin[key] for key in PIN_FIELDS})


def verify(I, read):
    def fixed(pin):
        chosen = checked_pin(pin)
        raw = read(chosen)
        need(type(raw) is bytes and identity(raw) == wanted(chosen),
             "whole immutable input " + chosen["path"])
        return raw

    need(type(I) is dict and I["schema"] == CONFIG["schema"] and I["status"] == CONFIG["status"]
         and I["parents"] == CONFIG["parents"] and I["profile_contract"] == CONFIG["profile"]
         and I["component"] == CONFIG["fixed"]["composition"]
         and I["source_only"] is True and I["native_constructor_enabled"] is False
         and I["required_common_build_fixture"] is None
         and I["required_actual_native_admission"] is None,
         "one explicitly HELD source composition; a source result cannot admit a native image")
    for key in ("actual_native", "actual_Torch", "actual_HIA_compiler", "full_PyTorch_qualification",
                "old_image_qualification_transferred", "current_F64_only_pipeline_modified"):
        need(I[key] is False, "no execution or qualification transfer: " + key)
    for role, name in (("runtime_candidate", "runtime"), ("qualifier", "qualifier"),
                       ("initializer", "logical_initializer"), ("functional", "logical_functional")):
        need(I["programs"][role] == CONFIG["fixed"][name], "exact composed installed role " + role)
    need(I["programs"]["package_verifier"]["path"] == CONFIG["prefix"] + "package_verifier.py"
         and I["programs"]["source_controls"]["path"] == CONFIG["prefix"] + "source_controls.py",
         "separate complete verifier and actual SOURCE entry paths")

    need(set(I["programs"]) == {"runtime_candidate", "qualifier", "initializer", "functional",
                               "package_verifier", "source_controls", "source_profile",
                               "post_stop_emitter", "emitter"},
         "complete closed set of current executable and profile roles")
    expected_profile = dict(CONFIG["profile"])
    expected_profile.update(source_bindings=dict(
        runtime=CONFIG["fixed"]["runtime"], qualifier=CONFIG["fixed"]["qualifier"],
        initializer=CONFIG["fixed"]["logical_initializer"], functional=CONFIG["fixed"]["logical_functional"],
        component=CONFIG["fixed"]["composition"]), native_admission=None,
        scope=dict(source_relations_only=True, native_or_Torch_execution=False,
                   profile_native_qualification=False, original_finite_HELD_plan_unchanged=True,
                   original_F64_only_seven_families_unchanged=True))
    need(I["programs"]["source_profile"]["path"] == CONFIG["prefix"] + "source-profile.json"
         and json.loads(fixed(I["programs"]["source_profile"])) == expected_profile,
         "the complete installed source profile binds the current runtime, qualifier and component")
    registry = {}
    for pin in I["files"]:
        chosen = checked_pin(pin)
        need(chosen["path"] not in registry, "unique complete current physical input")
        registry[chosen["path"]] = chosen
    for pin in list(CONFIG["fixed"].values()) + list(I["programs"].values()):
        chosen = checked_pin(pin)
        need(registry.get(chosen["path"]) == chosen, "all current profile and program pins declared before ancestry replay")

    parent = json.loads(fixed(CONFIG["fixed"]["parent_fixture"]))
    legacy = module(CONFIG["fixed"]["parent_verifier"], fixed, "logical_tracked_complete_legacy_parent_verifier")
    legacy_result = legacy.verify(parent, fixed)
    need(type(legacy_result) is tuple and len(legacy_result) == 3
         and legacy_result[0] == json.loads(fixed(parent["component"]))
         and legacy_result[2] == fixed(CONFIG["fixed"]["parent_runtime"]),
         "the whole existing canonical verifier executes before any new composition relation")
    logical_input = json.loads(fixed(CONFIG["fixed"]["logical_input"]))
    frontend = module(CONFIG["fixed"]["logical_controls"], fixed, "logical_tracked_complete_logical_frontend")
    logical_component, logical_proof = frontend.verify_component(logical_input, fixed)
    need(logical_component == json.loads(fixed(CONFIG["fixed"]["logical_component"]))
         and logical_proof["complete_original_definition_count"] == 213
         and logical_proof["complete_candidate_definition_count"] == 216
         and logical_proof["whole_literal_routes"] == [2, 2]
         and logical_proof["native_qualification_granted"] is False,
         "complete existing any/all frontend insertions remain an explicit separate ancestry stage")

    component = json.loads(fixed(CONFIG["fixed"]["composition"]))
    need(component["schema"] == "heptatorch.public-logical-reductions.tracked-owner-source-composition.v1"
         and component["status"] == "COMPLETE_SOURCE_CANDIDATE_NATIVE_CONSTRUCTION_HELD"
         and component["parents"] == CONFIG["parents"], "complete current source component")
    expected = (("runtime", CONFIG["fixed"]["logical_runtime"], CONFIG["fixed"]["runtime"]),
                ("qualifier", CONFIG["fixed"]["parent_qualifier"], CONFIG["fixed"]["qualifier"]))
    for role, before_pin, after_pin in expected:
        route = component[role]
        before, after = fixed(before_pin), fixed(after_pin)
        need(route["before"]["pin"] == before_pin and route["after"]["pin"] == after_pin
             and before == route["before"]["source"].encode("utf-8")
             and after == route["after"]["source"].encode("utf-8")
             and route["whole_forward_inverse"] is True, "whole current endpoints " + role)
        frontend.replay(before, after, route["edits"], 3)

    before_rows = frontend.definitions(fixed(CONFIG["fixed"]["logical_runtime"]))
    after_rows = frontend.definitions(fixed(CONFIG["fixed"]["runtime"]))
    need([(row["name"], row["occurrence"]) for row in before_rows] ==
         [(row["name"], row["occurrence"]) for row in after_rows]
         and len(before_rows) == len(after_rows) == 216, "all original logical declarations retained")
    changed, preserved = [], []
    for before, after in zip(before_rows, after_rows, strict=True):
        if before["source"] != after["source"]:
            changed.append(before["name"])
        else:
            preserved.append(dict(name=before["name"], occurrence=before["occurrence"],
                                  **identity(before["source"])))
    need(changed == ["Runtime.__init__", "Runtime._load", "Runtime._save"]
         and preserved == component["definition_preservation"]["unchanged_complete_regions"]
         and len(preserved) == 213, "only explicit construction/admission/provenance regions change")
    old = {(row["name"], row["occurrence"]): row["source"] for row in before_rows}
    new = {(row["name"], row["occurrence"]): row["source"] for row in after_rows}
    first_line = old[("Runtime.__init__", 0)].split(b"\n", 1)[0] + b"\n"
    guard = ("        raise RuntimeError(" + json.dumps(CONFIG["held_reason"]) + ")\n").encode("utf-8")
    need(new[("Runtime.__init__", 0)] == old[("Runtime.__init__", 0)].replace(first_line, first_line + guard, 1),
         "the whole old constructor follows one unconditional first statement before journal or path access")
    qualifier = module(CONFIG["fixed"]["qualifier"], fixed, "logical_tracked_current_held_qualifier")
    need(qualifier.HELD_REASON == CONFIG["held_reason"]
         and qualifier.SOURCE_PROFILE_SCHEMA == CONFIG["profile"]["schema"]
         and qualifier.SOURCE_PROFILE_STATUS == CONFIG["profile"]["status"],
         "the installed qualifier states the same HELD contract")
    need(component["native_requirements"]["common_build_fixture"] is None
         and component["native_requirements"]["actual_complete_native_admission"] is None
         and component["native_requirements"]["current_Source_profile_native_constructor_enabled"] is False,
         "no current common/native qualification has been substituted")

    tracked = json.loads(fixed(CONFIG["fixed"]["tracked_component"]))
    construction = json.loads(fixed(CONFIG["fixed"]["tracked_construction"]))
    need(tracked["construction_input"] == CONFIG["fixed"]["tracked_construction"]
         and tracked["complete_unit_inputs"] == CONFIG["fixed"]["tracked_units"]
         and construction["parent_owner"] == tracked["original_owner"]
         and construction["candidate_owner"] == tracked["candidate_owner"]
         and tracked["candidate_owner"] == CONFIG["profile"]["tracked_owner"]
         and tracked["tracked_metadata_semantic_evidence"] == CONFIG["fixed"]["tracked_semantic"]
         and tracked["exact_literal_edit_count"] == 6,
         "the complete fixed tracked Owner family and exact six-edit ancestry")
    edits = []
    for edit in construction["ordered_literal_edits"]:
        need(set(edit) == {"role", "before", "after", "offset_in_current_before_bytes",
                          "offset_in_current_after_bytes"}
             and type(edit["offset_in_current_before_bytes"]) is int
             and edit["offset_in_current_before_bytes"] == edit["offset_in_current_after_bytes"],
             "complete unchanged tracked literal row and two equal exact offsets")
        edits.append(dict(role=edit["role"], before=edit["before"], after=edit["after"],
                          offset_bytes=edit["offset_in_current_before_bytes"]))
    frontend.replay(fixed(tracked["original_owner"]), fixed(tracked["candidate_owner"]), edits, 6)
    before_units = json.loads(fixed(CONFIG["fixed"]["parent_units"]))
    units = json.loads(fixed(CONFIG["fixed"]["tracked_units"]))
    need([row["name"] for row in before_units["complete_units"]] ==
         [row["name"] for row in units["complete_units"]] == CONFIG["unit_names"]
         and len(units["complete_units"]) == 64
         and units["full_population"] == CONFIG["unit_population"]
         and units["core_sources_unchanged"] is units["core_aggregate_unchanged"] is True,
         "complete fixed64 source inventory; unchanged arithmetic core")
    changes, unit_rows = [], []
    for left, right in zip(before_units["complete_units"], units["complete_units"], strict=True):
        before_pin, after_pin = unit_pin(left), unit_pin(right)
        before, after = fixed(before_pin), fixed(after_pin)
        if before_pin != after_pin:
            changes.append(dict(name=right["name"], before=before_pin, after=after_pin))
        else:
            need(before == after, "whole unchanged non-Owner provider")
        unit_rows.append(dict(name=right["name"], before=before_pin, after=after_pin,
                              whole_equal=before == after))
    need(changes == component["complete_unit_join"]["changes"] and len(changes) == 1
         and changes[0]["name"] == "owners"
         and sum(row["whole_equal"] for row in unit_rows) == 63,
         "only the explicitly composed tracked Owner differs from the current predicate source family")
    domain = tracked["query_domain"]
    need(domain["metadata_dtypes"] == [0, 1, 2, 4, 5, 6] and domain["opcodes"] == [13, 96, 98]
         and domain["value98_dtypes"] == [1, 2] and domain["value98_requires_grad"] == 0
         and domain["value98_history_opcode"] == 0
         and domain["original_trial_success_and_complete_equality_mandatory"] is True
         and tracked["owner_preservation_condition"] == dict(
             whole_lengths_equal=True, every_byte_equal=True, ignored_byte_ranges=[],
             normalization=False, digest_substitution=False,
             trial_must_have_completed_all_original_entry_work=True),
         "metadata extension never skips the successful original trial, byte equality or value98 restrictions")
    fixed(CONFIG["fixed"]["tracked_semantic"])

    tracked_input = json.loads(fixed(CONFIG["fixed"]["tracked_input"]))
    required = list(parent["files"]) + list(logical_input["files"]) + list(tracked_input["files"])
    required += list(CONFIG["fixed"].values()) + list(I["programs"].values())
    for pin in required:
        chosen = checked_pin(pin)
        need(registry.get(chosen["path"]) == chosen, "all complete parent/current source dependencies remain declared")
    return dict(schema="heptatorch.public-logical-reductions.tracked-owner-source-composition-check.v1",
                status="PASS_COMPLETE_SOURCE_RELATIONS_NATIVE_HELD",
                composition=CONFIG["fixed"]["composition"], runtime=CONFIG["fixed"]["runtime"],
                parent_canonical_fixture=CONFIG["fixed"]["parent_fixture"],
                complete_existing_canonical_verifier_executed=True,
                logical_frontend_parent_only=logical_proof,
                original_runtime_declarations=216, unchanged_complete_runtime_declarations=213,
                complete_unit_count=64, unchanged_non_owner_unit_count=63,
                complete_unit_rows=unit_rows, tracked_Owner_literal_edits=6,
                current_constructor_and_qualifier_are_HELD=True,
                native_common_build_fixture=None, native_qualification_granted=False,
                original_trial_and_byte_equality_unchanged=True,
                public_whole_call_refusal_Owner_equality_qualified=False,
                actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
                old_image_qualification_transferred=False, full_PyTorch_qualification=False)
