"""Derive the options2317 coordinator from the complete captured2299 body."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "typed_owned_captured_training_v1"
PARENT_DERIVER_SHA = "f249a5aaefceb58aaaf43deaaf1684f178b05303814656ac2d12f14b8829464a"
PARENT_WRAPPER_SHA = "be06c7a17bda8aaec1dfbe18649daefc2b46870060256591afe2944dd23be169"
PARENT_BODY_SHA = "ee8b2674bbb38c691cf403a5dfaf1ca451edc420eb2fbaa9f2f06ac4261b8ff9"
SOURCE_SHA = "1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820"
NATIVE_SHA = "b0368b0a2f0753edacfb72efe5e6a6776f8bfcce9c8a68f2bc72b2c71d0e4dd8"


def derive():
    path = PARENT / "derive.py"
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PARENT_DERIVER_SHA
    assert hashlib.sha256((PARENT / "build.py").read_bytes()).hexdigest() == PARENT_WRAPPER_SHA
    spec = importlib.util.spec_from_file_location("complete_captured2299_coordinator", path)
    parent = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), parent.__dict__)
    original, inherited = parent.derive()
    assert inherited["complete_original_inverse"]
    assert hashlib.sha256(original).hexdigest() == PARENT_BODY_SHA
    edits = [
        (")\nTOOLS = {", "    (\"options\", \"typed_owned_sgd_options_v1\", 2317,\n     \"1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820\"),\n)\nTOOLS = {"),
        ("heptatorch.typed-owned-captured-training-build.v1", "heptatorch.typed-owned-options-training-build.v1"),
        ("        bind(HERE / \"derive.py\")\n", "        bind(HERE / \"derive.py\")\n        bind(CURRENT / \"typed_owned_captured_training_v1/derive.py\", \"f249a5aaefceb58aaaf43deaaf1684f178b05303814656ac2d12f14b8829464a\")\n        bind(CURRENT / \"typed_owned_captured_training_v1/build.py\", \"be06c7a17bda8aaec1dfbe18649daefc2b46870060256591afe2944dd23be169\")\n"),
        ("[\"--runtime\", parent, \"--require\", \"--output\", output / \"request-mode-registry.json\"]", "[\"--runtime\", Path(report[\"sources\"][\"captured\"][\"path\"]), \"--require\", \"--output\", output / \"request-mode-registry.json\"]"),
        ("        partition = CURRENT / \"integrated_is_set_to1317_v1\"\n", "        options_package = CURRENT / \"typed_owned_sgd_options_v1\"\n        bind(options_package / \"request-mode-profile.json\")\n        run(\"options-mode-profile\", options_package / \"check_mode.py\",\n            [\"--runtime\", parent, \"--require\", \"--output\", output / \"options-mode-profile.json\"])\n        options_mode = child_report(\"options-mode-profile\", output / \"options-mode-profile.json\",\n                                    \"PASS_OPTIONS_MODE_PROFILE_RUNTIME_SOURCE\")\n        need(options_mode[\"runtime\"][\"present\"] and options_mode[\"runtime\"][\"functions\"] == 2317,\n             \"complete options mode registered on final source\")\n        partition = CURRENT / \"integrated_is_set_to1317_v1\"\n"),
        ("\"typed-owned-captured2299\", \"--prefix\", \"captured2299\"", "\"heptatorch-options2317\", \"--prefix\", \"options2317\""),
        ("89c26eeadfc56d7c0c41b321f5ea43c6bb085a65260c965b8382c1a79f38d61f", "b0368b0a2f0753edacfb72efe5e6a6776f8bfcce9c8a68f2bc72b2c71d0e4dd8"),
        ("complete reproduced captured-training native image", "complete reproduced options-training native image"),
        ("PASS_TYPED_OWNED_CAPTURED_TRAINING_NATIVE_BUILD_ONLY", "PASS_TYPED_OWNED_OPTIONS_TRAINING_NATIVE_BUILD_ONLY"),
        ("FAIL_TYPED_OWNED_CAPTURED_TRAINING_BUILD", "FAIL_TYPED_OWNED_OPTIONS_TRAINING_BUILD"),
    ]
    actual = original
    for before, after in edits:
        a, b = before.encode(), after.encode()
        assert actual.count(a) == 1 and b not in actual, before
        actual = actual.replace(a, b, 1)
    inverse = actual
    for before, after in reversed(edits):
        assert inverse.count(after.encode()) == 1, after
        inverse = inverse.replace(after.encode(), before.encode(), 1)
    assert inverse == original
    return actual, dict(schema="heptatorch.typed-owned-options-training.coordinator-derivation.v1",
        original_sha256=PARENT_BODY_SHA, derived_sha256=hashlib.sha256(actual).hexdigest(),
        parent_wrapper_sha256=PARENT_WRAPPER_SHA, parent_deriver_sha256=PARENT_DERIVER_SHA,
        complete_original_inverse=True, inherited_coordinator_derivation=inherited,
        explicit_edits=[dict(before=a, after=b, count=1) for a, b in edits],
        inherited_process_input_registry_and_cold_build_predicates_preserved=True,
        captured2299_mode_checked_on_complete_parent_stage=True,
        options2317_mode_checked_on_complete_final_source=True,
        nested_new_session_timeout_cleanup_limitation_unchanged=True,
        numerical_qualification_transferred=False)
