"""Derive the complete dual-options cold builder without discarding predecessor checks."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "dual_roll_actual_v1/build.py"
ORIGINAL_SHA = "0ec60fe4787aa3591c3db167cb66a0f877e80cf81a61af1a57cfe8c642b927e6"
DERIVED_SHA = "421756f1aa437a0d92445817bb9b1aca566e3b301b38b35e5fddd0b9f27be752"
EDITS = [
    [
        "\"\"\"Reconstruct the dual engine and cold-build both complete corrected applications.\"\"\"",
        "\"\"\"Reconstruct both exact source branches and cold-build their combined dual options image.\"\"\""
    ],
    [
        "sys.path.insert(0, str(HERE))\nfrom compose import FUNCTIONS, PREFIX, PINS, identity, load, need, read\n",
        "_parent_path = CURRENT / \"dual_roll_actual_v1/compose.py\"\n_parent_raw = _parent_path.read_bytes()\nassert hashlib.sha256(_parent_raw).hexdigest() == \"4404fba19268211f800709cb9fe7c001e452d3d7a808aaf5092a358e92633e3c\"\n_parent_spec = importlib.util.spec_from_file_location(\"dual_options_build_primitives\", _parent_path)\n_parent = importlib.util.module_from_spec(_parent_spec)\nexec(compile(_parent_raw, str(_parent_path), \"exec\", dont_inherit=True, optimize=0), _parent.__dict__)\nfor _name in (\"PINS\", \"identity\", \"load\", \"need\", \"read\"):\n    globals()[_name] = getattr(_parent, _name)\nFUNCTIONS = 2307\nPREFIX = \"hiadualoptions\"\n"
    ],
    [
        "TOOLS = {\n    \"compiler\":",
        "TOOLS = {\n    \"linker\": \"8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417\",\n    \"compiler\":"
    ],
    [
        "for name in (\"compiler\", \"linker-image16\", \"output\"):",
        "for name in (\"compiler\", \"linker\", \"linker-image16\", \"output\"):"
    ],
    [
        "schema=\"heptatorch.dual-roll-actual.cold-build.v1\", status=\"BUILDING\",",
        "schema=\"heptatorch.dual-options-training.cold-build.v1\", status=\"BUILDING\",\n        coordinator_derivation=COORDINATOR_DERIVATION,"
    ],
    [
        "        capture(__file__)\n        capture(HERE / \"compose.py\")\n",
        "        capture(__file__)\n        capture(HERE / \"derive.py\")\n        capture(CURRENT / \"dual_roll_actual_v1/build.py\", \"0ec60fe4787aa3591c3db167cb66a0f877e80cf81a61af1a57cfe8c642b927e6\")\n        capture(_parent_path, \"4404fba19268211f800709cb9fe7c001e452d3d7a808aaf5092a358e92633e3c\")\n        capture(HERE / \"compose.py\")\n"
    ],
    [
        "        corrected = stage(\"composed\", \"dual_roll_actual_v1\",\n                          [\"--parent\", parent, \"--dual\", dual, \"--common\", common, \"--roll\", roll],\n                          FUNCTIONS, \"PASS_COMPLETE_DUAL_AND_CORRECTED_LAYOUT_SOURCE_INVERSES\")\n",
        "        dual_source = stage(\"dual2182\", \"dual_roll_actual_v1\",\n                          [\"--parent\", parent, \"--dual\", dual, \"--common\", common, \"--roll\", roll],\n                          2182, \"PASS_COMPLETE_DUAL_AND_CORRECTED_LAYOUT_SOURCE_INVERSES\")\n        run(\"training2317\", CURRENT / \"typed_owned_options_training_v1/build.py\",\n            [\"--compiler\", args.compiler.resolve(strict=True), \"--linker\", args.linker.resolve(strict=True),\n             \"--linker-image16\", args.linker_image16.resolve(strict=True),\n             \"--source2019\", s2019, \"--source2077\", s2077,\n             \"--timeout\", args.timeout, \"--output\", output / \"training2317\"])\n        training = child_report(\"training2317\", output / \"training2317/report.json\",\n                                \"PASS_TYPED_OWNED_OPTIONS_TRAINING_NATIVE_BUILD_ONLY\")\n        need(training[\"all_reported_inputs_rechecked_after_final_build\"]\n             and training[\"all_declared_source_inverses_passed\"] and training[\"functions\"] == 2317\n             and training[\"native_application_built\"] and not training[\"native_application_executed\"],\n             \"complete original isolated training branch reproduced only as a source donor\")\n        for label, row in training[\"child_reports\"].items():\n            child_report(\"training2317/\" + label, Path(row[\"path\"]))\n        for row in training[\"sources\"].values():\n            capture(row[\"path\"], row[\"sha256\"])\n        training_base = source(\"isolated2191\", Path(training[\"sources\"][\"guarded2191\"][\"path\"]), 2191)\n        training_donor = source(\"options2317\", Path(training[\"sources\"][\"options\"][\"path\"]), 2317)\n        corrected = stage(\"composed\", \"dual_options_training_v1\",\n            [\"--parent\", dual_source, \"--parent-admission\", output / \"dual2182/source-admission.json\",\n             \"--base\", training_base, \"--training\", training_donor],\n            FUNCTIONS, \"PASS_COMPLETE_DUAL_AND_TRAINING_SOURCE_INVERSES\")\n"
    ],
    [
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"dual-roll-actual2182-v1\",",
        "\"--owners\", partition / \"owners.hepta\", \"--name\", \"dual-options-training2307-v1\","
    ],
    [
        "status=\"PASS_DUAL_ROLL_ACTUAL_NATIVE_BUILD_ONLY\", native_application_built=True,",
        "status=\"PASS_DUAL_OPTIONS_TRAINING_NATIVE_BUILD_ONLY\", native_application_built=True,"
    ],
    [
        "report.update(status=\"FAIL_DUAL_ROLL_ACTUAL_BUILD\", error_type=type(error).__name__, error=str(error))",
        "report.update(status=\"FAIL_DUAL_OPTIONS_TRAINING_BUILD\", error_type=type(error).__name__, error=str(error))"
    ],
    [
        "        need(receipt is not None and report[\"processes\"][label] == receipt\n",
        "        if receipt is None or receipt.get(\"exit_code\") != 0 or receipt.get(\"stderr_bytes\"):\n            print(json.dumps(dict(stage=label, diagnostic=\"failed-source-build-process\", receipt=receipt)), flush=True)\n            for channel in (\"stdout\", \"stderr\"):\n                stream = directory / (\"runner.\" + channel)\n                if stream.is_file():\n                    raw = stream.read_bytes()\n                    print(json.dumps(dict(stage=label, channel=channel, **identity(raw),\n                        tail=raw[-32768:].decode(\"utf-8\", errors=\"backslashreplace\"),\n                        original_complete_stream_retained=str(stream))), flush=True)\n        need(receipt is not None and report[\"processes\"][label] == receipt\n"
    ]
]


def derive():
    original = ORIGINAL.read_bytes()
    assert hashlib.sha256(original).hexdigest() == ORIGINAL_SHA
    derived = original
    for before, after in EDITS:
        a, b = before.encode(), after.encode()
        assert derived.count(a) == 1 and b not in derived, before
        derived = derived.replace(a, b, 1)
    inverse = derived
    for before, after in reversed(EDITS):
        a, b = before.encode(), after.encode()
        assert inverse.count(b) == 1, after
        inverse = inverse.replace(b, a, 1)
    assert inverse == original and hashlib.sha256(derived).hexdigest() == DERIVED_SHA
    return derived, dict(schema="heptatorch.dual-options-training.builder-derivation.v1",
        original_sha256=ORIGINAL_SHA, derived_sha256=DERIVED_SHA, complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        all_original_source_process_stream_and_two_cold_build_predicates_preserved=True,
        exact_isolated_options_donor_reconstructed=True, numerical_qualification_transferred=False)
