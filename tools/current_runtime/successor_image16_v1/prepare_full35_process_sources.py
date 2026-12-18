#!/usr/bin/env python3
"""Freeze launcher observations and separate tools before one complete joint gate.

The unchanged historical205 plus the original constructor remain source206.
The current35 wrapper is an explicitly separate whole-file subject. Preparation
never runs native, Torch, numerical, cold-build or reference-install processes.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
EXTRA = "tools/current_runtime/successor_image16_v1/"
PREFIX = "tools/current_runtime/successor_admission/"
GENERATOR = "tools/current_runtime/generator131_full35_tools_v1/"
SELF = EXTRA + "prepare_full35_process_sources.py"
BASIS = EXTRA + "full35-process-source-basis/"
POLICY = EXTRA + "full35-process-policy.json"
LEDGER = EXTRA + "full35-process-source-ledger.json"
BASE_SHA = "95d30e620bec867522fa4bbe9804a3baaa98fa56f81cf46e4c6001d80607385b"
INVENTORY_SHA = "a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78"
REWRITE_SHA = "0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
CURRENT = "tests/tensor_to_frozen35_accounting/run_frozen35_accounted.py"
CURRENT_BYTES = 11356
CURRENT_SHA = "45b635448e7c4d2db48cbc3a9b31e722eaf3ec93be7e252ef0c51c740d04d949"
CONSTRUCTOR = "tests/current_runtime_original35/observer.py"
CONSTRUCTOR_SHA = "b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509"
LEGACY_TARGETS = (CURRENT, "tests/current_runtime_live32.py")
PACKET_TARGETS = ("tests/current_runtime_cat4/run.py", "tests/current_runtime270.py")
GENERATOR_TARGETS = ("tests/current_runtime_generator_fixtures.py",
                     "tests/current_runtime_generator131.py", "tests/qualify_current_runtime.py")
TARGETS = (*LEGACY_TARGETS, *PACKET_TARGETS, *GENERATOR_TARGETS, CONSTRUCTOR)
FIXED = {
    "tools/current_runtime/successor_image16_v1/full35_process_family_binding.py": "7341d78f620ce31e9232b5675e265af05e1f51d54b261a6670e659b9f30877ac",
    "tools/current_runtime/successor_image16_v1/full35_execution_custody.py": "e8fb38791bf7ffb4e8578be6ea67c953c714ed1718de95558c7865f300be6f39",
    "tools/current_runtime/successor_image16_v1/full35_process_expectations.py": "9cbf9d51bb6bd285c47cdf46d4ffd2729972ddb301018dadddd56cfbc57604ad",
    "tools/current_runtime/successor_image16_v1/full35_entry_classifier.py": "7fd5bcd4730cc8a920a3e80c906cf211f9592c561ad16ed986229aa0647900e7",
    "tools/current_runtime/successor_image16_v1/full35_entry_classifier_basis.json": "cb1f451e4fbfabb5803abb638420119b4140b5d35d5afb8e0d2e53f1186b4c63",
    "tools/current_runtime/successor_image16_v1/f64_process_family_binding.py": "1f64dae91dae43cdb8d897fa62c7973f630671af662c1593e41140a04b63f8c7",
    "tools/current_runtime/successor_image16_v1/joint_f64_process_family_binding.py": "73aa054d7d335ab2d5cb33807f1e1ead010a6c823e4ec13c2bd68cace080d260",
    "tools/current_runtime/successor_image16_v1/resource_process_sources.py": "4c05ab4e1dac06893772c3df2f8fec3b60e5c22b09096c8cc79969fdc1426a0e",
    "tools/current_runtime/successor_image16_v1/full35_archived_process_identity.py": "5848d45858b16e20c61722e6c83126c77b8318dd0885862406f9821dbb87ada4",
    "tools/current_runtime/successor_image16_v1/full35_archived_process_basis.json": "02cf458d97b8220502abc30781a0a2d8d9783b0b304067c214b28e86e3f6d167",
    "tools/current_runtime/successor_image16_v1/full35_archived_process_sources.py": "f204aa75e17b10059438f422f34275ce376330c648098a7bc7ca461ff90415e9",
    "tools/current_runtime/successor_image16_v1/prepare_archived_process_sources.py": "10b3aa509017374c9a09d52efdf349fb9660ce0ab48c437cb32483b5ad8235a1",
    "tools/current_runtime/family_word_watchpoint_v5_v1/watchpoint.py": "74f283f6854f4ec54a7c73173c9ba316519cd8aac925dfbf372190048444331c",
    "tools/current_runtime/family_word_watchpoint_v5_v1/family_observation.py": "f382cf2ef3532900280de6ede89c19f035c394975fbb311a33331d97ac2e5cf6",
    EXTRA + "prepare_f64_process_identity.py": BASE_SHA,
    EXTRA + "joint_capture_domains.py":
        "75570f31070611d4f646e9277ee04e48f9b3371976257e3b6f7369aa0b6add5a",
    EXTRA + "joint_standard_process_sources.py":
        "1e55729d057cc666f14c99a0301ac856801bd50f7414bbc2960b5bb183c5a785",
    EXTRA + "full35_standard_process_sources.py":
        "7d022bad064b9371147671fbf920eca315fca4afbe62aed5cad7b5edd6515666",
    EXTRA + "full35_standard_process_identity.py":
        "2306411c4e320103057032a5c5e912f3991dc935c6b77c6deeca828660985abb",
    EXTRA + "full35_legacy_process_sources.py":
        "8b51736ffad95afd60b2ca46cf1d1cdcdbc1eea292ce21fd3c7c557608fb3ec1",
    EXTRA + "full35_legacy_process_identity.py":
        "fc82a263324992c3a34f4444ffce820c8ff49793b559891133b9acf48c43f3ce",
    EXTRA + "full35_packet_process_sources.py":
        "57208872a58b3612e226e28f73d8f3b641fc03c61ec7cd8d2aa24e5b2df1886e",
    EXTRA + "full35_packet_process_identity.py":
        "aba3fb3b0b179d79508ce19f74f8395bba9773743e496b71d69060a656e59e24",
    EXTRA + "resource_process_identity.py":
        "e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b",
    GENERATOR + "source.py":
        "a66d507decfe1381a2ea1409436466b555098318c5c53395e6bda88b6e3ef940",
    GENERATOR + "common.py":
        "5308515a6bd730ac4d3f583bbc7964abe03d22e4e48a32a7a55ac1367d666fd4",
    GENERATOR + "process_population.py":
        "886f0e100acc7c9e8c149e7a27cb8c70c0a121daa7760d0a966cc0d16732ec42",
    GENERATOR + "process_births.py":
        "1ee2500fff0c8071bd5ddfdf89d5f95ebbcd56b123aefcc33e07d0e8085f7185",
}


def need(value, message):
    if not value:
        raise ValueError("full35 joint source preparation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def strict(raw):
    def pairs(rows):
        value = {}
        for key, item in rows:
            need(key not in value, "no duplicate JSON field")
            value[key] = item
        return value
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def same(left, right):
    return encoded(left) == encoded(right)


def load(path, expected, name, bind=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical complete source module")
    before = path.stat()
    need(before.st_nlink == 1, "independent source module")
    raw = path.read_bytes() if bind is None else bind(path, expected)
    need(type(raw) is bytes and (expected is None or sha(raw) == expected), "complete module identity")
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_mode", "st_nlink")
    need(tuple(getattr(before, field) for field in fields) ==
         tuple(getattr(after, field) for field in fields)
         and path.read_bytes() == raw, "entire module remains unchanged during loading")
    return result


def source_paths():
    root = HERE.parents[2]
    return [Path(__file__).resolve(), *(root / relative for relative in FIXED)]


def inverse_stage(raw, proof):
    need(type(raw) is bytes and proof["whole_file_inverse_exact"] is True
         and sha(raw) == proof["derived_sha256"], "complete derived source at this stage")
    for row in reversed(proof["replacements"]):
        before, after = row["before"].encode(), row["after"].encode()
        need(type(row["count"]) is int and row["count"] == 1
             and before and before != after and raw.count(after) == 1, "one complete inverse source anchor")
        raw = raw.replace(after, before, 1)
    need(sha(raw) == proof["original_sha256"], "every predecessor byte recovered")
    return raw


def restore(raw, record, expected):
    need(sha(raw) == record["derived_sha256"] and record["original_sha256"] == expected,
         "same declared complete historical source subject")
    for proof in reversed(record["stages"]):
        raw = inverse_stage(raw, proof)
    need(sha(raw) == expected, "whole historical source recovered through every stage")
    return raw


def registered(config, inventory):
    need(inventory["schema"] == "heptatorch.canonical-current-original35-inputs.v1"
         and len(inventory["original_files"]) == 205
         and type(inventory["original_group_count"]) is int and inventory["original_group_count"] == 35
         and type(inventory["original_case_count"]) is int and inventory["original_case_count"] == 16365
         and type(inventory["additional_f64_view_cases"]) is int and inventory["additional_f64_view_cases"] == 1124
         and type(inventory["additional_f64_view_sessions"]) is int and inventory["additional_f64_view_sessions"] == 1175,
         "all unchanged original source and numerical denominators")
    need(same(config["additional_original_inputs"], {CONSTRUCTOR: CONSTRUCTOR_SHA})
         and CONSTRUCTOR not in inventory["original_files"], "the original additional constructor only")
    value = {**inventory["original_files"], CONSTRUCTOR: CONSTRUCTOR_SHA}
    need(CURRENT not in value and set(TARGETS) - {CURRENT} <= set(value),
         "seven registered targets and one explicitly separate additional launcher")
    return value


def original206(candidate, config, records, inventory, bind):
    """Re-read and reverse all original206, without executing their code."""
    selected = registered(config, inventory)
    need(set(records["files"]) <= set(selected)
         and type(records["total_original_files_verified"]) is int
         and records["total_original_files_verified"] == 206
         and same(records["additional_original_inputs"], {CONSTRUCTOR: CONSTRUCTOR_SHA}),
         "no expansion or omission in the existing whole-source domain")
    root = Path(config["original_repository"]).absolute()
    need(root.resolve(strict=True) == root and root.is_dir()
         and not root.is_relative_to(candidate) and not candidate.is_relative_to(root),
         "the original historical repository remains physically separate")
    report = {}
    for relative, expected in sorted(selected.items()):
        old = bind(root / relative, expected)
        actual = bind(candidate / relative)
        row = records["files"].get(relative)
        recovered = actual if row is None else restore(actual, row, expected)
        need(type(old) is bytes and old == recovered and sha(old) == expected,
             "entire registered original source: " + relative)
        report[relative] = dict(original_sha256=expected, actual_sha256=sha(actual),
            bytes=len(actual), stages=0 if row is None else len(row["stages"]),
            whole_file_inverse_exact=True)
    return report


def canonical_future(path):
    path = Path(path).absolute()
    need(path.resolve(strict=False) == path and not path.is_symlink(), "canonical frozen future root")
    return path


def separated(paths):
    values = [canonical_future(path) for path in paths]
    need(len(set(values)) == len(values), "all explicit roots are distinct")
    for index, one in enumerate(values):
        for two in values[index + 1:]:
            need(not one.is_relative_to(two) and not two.is_relative_to(one),
                 "all execution, capture, source and preparation domains are disjoint")
    return values


def make_policy(candidate, standard, packet_capture, legacy_capture):
    need(standard["candidate"] == str(candidate), "the standard policy names this candidate")
    captures = [standard["domains"][kind]["capture_root"] for kind in ("f64", "full35")]
    transports = [standard["domains"][kind]["transport_root"] for kind in ("f64", "full35")]
    values = separated([candidate, packet_capture, legacy_capture, *captures, *transports])
    packet, legacy = values[1:3]
    return dict(schema="heptatorch.full35.frozen-packet-legacy-domains.v1",
        candidate=str(candidate), source_sha256=SOURCE, native_sha256=IMAGE,
        packet_capture_root=str(packet), legacy_capture_root=str(legacy),
        packet_subdomains=["cat4", "base270"], legacy_subdomains=["current35", "live32"],
        key="SHA256 of original absolute suite output path",
        standard_policy=standard, registered_original_sources=206,
        additional_whole_source_subjects=[CURRENT], original_groups=35, original_cases=16365,
        mandatory_F64_cases=1124, mandatory_F64_sessions=1175,
        expected_populations_must_come_from_original_reports=True,
        capture_scan_as_expected_population_forbidden=True,
        all_source_changes_must_precede_same_source33_F64_and_original35=True,
        original35_numeric_qualification=False)


def modules(candidate, bind=None):
    return {
        "legacy": load(candidate / EXTRA / "full35_legacy_process_sources.py",
            FIXED[EXTRA + "full35_legacy_process_sources.py"], "joint_complete_legacy_adapter", bind),
        "packet": load(candidate / EXTRA / "full35_packet_process_sources.py",
            FIXED[EXTRA + "full35_packet_process_sources.py"], "joint_complete_packet_adapter", bind),
        "generator": load(candidate / GENERATOR / "source.py",
            FIXED[GENERATOR + "source.py"], "joint_complete_generator_adapter", bind),
    }


def observer_stage(raw, rewrite, candidate, own_sha):
    before = "    inputs.bind(LAUNCHER, LAUNCHER_SHA)\n"
    after = (
        "    import types as _joint_launcher_types\n"
        "    _joint_launcher_path = ROOT / " + repr(SELF) + "\n"
        "    _joint_launcher_raw = inputs.bind(_joint_launcher_path, " + repr(own_sha) + ")\n"
        "    _joint_launcher_reader = _joint_launcher_types.ModuleType('complete_additional_launcher_source')\n"
        "    _joint_launcher_reader.__file__ = str(_joint_launcher_path)\n"
        "    exec(compile(_joint_launcher_raw, str(_joint_launcher_path), 'exec',\n"
        "         dont_inherit=True, optimize=0), _joint_launcher_reader.__dict__)\n"
        "    _joint_original_launcher, _joint_launcher_proof = _joint_launcher_reader.verify_additional_launcher(\n"
        "        ROOT, LAUNCHER, LAUNCHER_SHA, inputs.bind)\n"
        "    require(sha(_joint_original_launcher) == LAUNCHER_SHA,\n"
        "            'complete original launcher recovered before actual loading')\n"
    )
    return rewrite.derive(raw, [dict(label="explicit complete additional launcher source inverse",
        before=before, after=after, count=1)], ["configure"])


def plan(candidate, prior, originals, config_raw, records_raw, profile_raw, inventory_raw, *,
         rewrite, policy, helper_pins):
    """Produce eight complete transitions; existing source bytes stay separate."""
    candidate = Path(candidate).absolute()
    config, records, profile, inventory = map(strict, (config_raw, records_raw, profile_raw, inventory_raw))
    need(type(prior) is dict and set(prior) == set(TARGETS)
         and all(type(value) is bytes for value in prior.values()), "all eight complete current source subjects")
    need(sha(records_raw) == config["derivations_sha256"]
         and sha(profile_raw) == config["actual_profile_sha256"] and sha(inventory_raw) == INVENTORY_SHA,
         "whole predecessor metadata and original205 inventory")
    selected = registered(config, inventory)
    need(set(originals) == set(TARGETS) - {CURRENT}
         and all(type(value) is bytes and sha(value) == selected[name] for name, value in originals.items()),
         "all seven complete original registered subjects")
    need((len(prior[CURRENT]), sha(prior[CURRENT])) == (CURRENT_BYTES, CURRENT_SHA),
         "the separate whole original current35 launcher")
    need(type(profile["functions"]) is int and profile["functions"] == 2831
         and type(profile["units"]) is int and profile["units"] == 54
         and profile["source_sha256"] == SOURCE and profile["native_sha256"] == IMAGE,
         "the unchanged actual2831 source, image and complete object population")
    need(config["schema"] == "heptatorch.canonical-current-isolated-admission.v1"
         and config["full_original35_execution_inputs_complete"] is True
         and config["full_validation2829_materialized"] is True
         and config["all33_source_gates_executed"] is False
         and config["independently_required_family_observation"] == "PENDING"
         and config["native_execution_performed_by_preparation"] is False
         and config["whole_pytorch_rewrite_complete"] is False,
         "only the complete materialized, still unqualified joint candidate")
    need("full35_process_source_preparation" not in config
         and CURRENT not in records["files"] and set(records["files"]) <= set(selected),
         "one fresh eight-subject stage without another historical source")
    need(same(policy, make_policy(candidate, policy["standard_policy"],
                                  policy["packet_capture_root"], policy["legacy_capture_root"])),
         "complete exact frozen domains")
    need(set(helper_pins) == {SELF, *FIXED}
         and all(type(value) is str and len(value) == 64 for value in helper_pins.values())
         and all(helper_pins[key] == value for key, value in FIXED.items()),
         "all exact production helpers including this producer")
    old_records = strict(records_raw)
    predecessors = {}
    for relative in set(TARGETS) - {CURRENT}:
        expected = selected[relative]
        row = records["files"].get(relative,
            dict(original_sha256=expected, derived_sha256=expected, stages=[]))
        need(restore(prior[relative], row, expected) == originals[relative],
             "every prior complete registered source inverse")
        predecessors[relative] = row
    adapted = modules(candidate)
    output, stages = {}, {}
    for relative in LEGACY_TARGETS:
        output[relative], stages[relative] = adapted["legacy"].derive(
            prior[relative], relative, rewrite, profile=profile,
            identity_path=candidate / EXTRA / "full35_legacy_process_identity.py",
            capture_root=Path(policy["legacy_capture_root"]))
    for relative in PACKET_TARGETS:
        output[relative], stages[relative] = adapted["packet"].derive(
            prior[relative], relative, rewrite, profile=profile,
            identity_path=candidate / EXTRA / "full35_packet_process_identity.py",
            capture_root=Path(policy["packet_capture_root"]), original_raw=originals[relative],
            prior_stages=predecessors[relative]["stages"])
    generator_outputs, generator_proof = adapted["generator"].repository_sources(
        {relative: prior[relative] for relative in GENERATOR_TARGETS}, FIXED[GENERATOR + "source.py"])
    need(set(generator_outputs) == set(GENERATOR_TARGETS)
         and set(generator_proof["files"]) == set(GENERATOR_TARGETS),
         "all three complete separate-tool repository subjects")
    for relative in GENERATOR_TARGETS:
        upstream = generator_proof["files"][relative]
        need(upstream["whole_file_inverse_exact"] is True
             and upstream["original"] == dict(bytes=len(prior[relative]), sha256=sha(prior[relative])),
             "whole tool adapter predecessor")
        result, proof = rewrite.derive(prior[relative], upstream["edits"], upstream["changed_definitions"])
        need(result == generator_outputs[relative]
             and upstream["derived"] == dict(bytes=len(result), sha256=sha(result)),
             "independent complete original rewrite of every tool delta")
        proof["independent_generator_source_adapter"] = upstream
        output[relative], stages[relative] = result, proof
    output[CONSTRUCTOR], stages[CONSTRUCTOR] = observer_stage(
        prior[CONSTRUCTOR], rewrite, candidate, helper_pins[SELF])
    for relative in TARGETS:
        need(inverse_stage(output[relative], stages[relative]) == prior[relative],
             "all eight complete stage inverses")
        if relative != CURRENT:
            row = predecessors[relative]
            records["files"][relative] = dict(row, derived_sha256=sha(output[relative]),
                                             stages=[*row["stages"], stages[relative]])
            need(restore(output[relative], records["files"][relative], selected[relative])
                 == originals[relative], "the entire registered historical source remains recoverable")
    reduced = strict(encoded(records))
    for relative in set(TARGETS) - {CURRENT}:
        if relative in old_records["files"]:
            reduced["files"][relative] = old_records["files"][relative]
        else:
            del reduced["files"][relative]
    need(same(reduced, old_records), "all other complete original206 derivation metadata remains identical")
    basis = {
        BASIS + "run-config-before.json": config_raw,
        BASIS + "derivations-before.json": records_raw,
        **{BASIS + relative: raw for relative, raw in prior.items()},
    }
    policy_raw = encoded(policy)
    ledger = dict(schema="heptatorch.full35.eight-complete-source-stages.v1",
        candidate=str(candidate), source_sha256=SOURCE, native_sha256=IMAGE,
        old_configuration_sha256=sha(config_raw), old_derivations_sha256=sha(records_raw),
        profile_sha256=sha(profile_raw), inventory_sha256=sha(inventory_raw),
        policy_relative=POLICY, policy_sha256=sha(policy_raw), helper_pins=dict(helper_pins),
        basis={name:dict(bytes=len(raw), sha256=sha(raw)) for name, raw in sorted(basis.items())},
        targets=list(TARGETS), stages=stages, independent_generator_proof=generator_proof,
        registered_stage_targets=sorted(set(TARGETS) - {CURRENT}),
        additional_subjects={CURRENT:dict(original_bytes=CURRENT_BYTES, original_sha256=CURRENT_SHA,
            derived_bytes=len(output[CURRENT]), derived_sha256=sha(output[CURRENT]),
            basis_relative=BASIS + CURRENT, stage=stages[CURRENT], counted_in_original206=False)},
        registered_original_sources=206, additional_source_subjects=1,
        original_groups=35, original_cases=16365, mandatory_F64_cases=1124, mandatory_F64_sessions=1175,
        native_executed=False, Torch_executed=False, numerical_assertions_modified=False,
        cold_build_modified=False, original_source_gate_transferred=False,
        same_new_source33_gate_required_for_F64_and_all35=True,
        remaining_archive_launcher_consumers_required=True, original35_qualified=False)
    ledger_raw = encoded(ledger)
    new_records = encoded(records)
    config["derivations_sha256"] = sha(new_records)
    additions = {**basis, POLICY:policy_raw, LEDGER:ledger_raw}
    for relative, digest in helper_pins.items():
        need(relative not in config["helper_inputs"] or config["helper_inputs"][relative] == digest,
             "no unrelated existing complete helper replaced")
        config["helper_inputs"][relative] = digest
    for relative, raw in additions.items():
        need(relative not in config["helper_inputs"], "fresh whole observation basis and ledger")
        config["helper_inputs"][relative] = sha(raw)
    if CURRENT in config["helper_inputs"]:
        need(config["helper_inputs"][CURRENT] == CURRENT_SHA, "same explicit additional whole predecessor")
    config["helper_inputs"][CURRENT] = sha(output[CURRENT])
    config["full35_process_source_preparation"] = dict(
        ledger_relative=LEDGER, ledger_sha256=sha(ledger_raw), policy_relative=POLICY,
        policy_sha256=sha(policy_raw), registered_subjects_unchanged=206,
        additional_source_subjects=1, new_same_source33_F64_original35_gate_required=True,
        numerical_qualification_transferred=False)
    before_config = strict(config_raw)
    reduced_config = strict(encoded(config))
    for name in ("helper_inputs", "derivations_sha256"):
        reduced_config[name] = before_config[name]
    del reduced_config["full35_process_source_preparation"]
    need(same(reduced_config, before_config), "all other whole configuration fields retained")
    output[PREFIX + "derivations.json"] = new_records
    output[PREFIX + "run-config.json"] = encoded(config)
    return output, additions, ledger


def verify_additional_launcher(candidate, launcher, historical_sha256, bind):
    """Consume the separate full wrapper inverse from the unchanged206 observer."""
    candidate = Path(candidate).absolute()
    launcher = Path(launcher).absolute()
    need(candidate.resolve(strict=True) == candidate and launcher == candidate / CURRENT
         and Path(__file__).resolve() == candidate / SELF and historical_sha256 == CURRENT_SHA,
         "one exact additional launcher, original pin and current producer")
    config_raw = bind(candidate / PREFIX / "run-config.json")
    config = strict(config_raw)
    bind(candidate / SELF, config["helper_inputs"][SELF])
    reference = config["full35_process_source_preparation"]
    need(reference["ledger_relative"] == LEDGER and reference["policy_relative"] == POLICY,
         "the frozen exact source ledger and domains")
    ledger_raw = bind(candidate / LEDGER, reference["ledger_sha256"])
    ledger = strict(ledger_raw)
    policy_raw = bind(candidate / POLICY, reference["policy_sha256"])
    policy = strict(policy_raw)
    need(ledger["candidate"] == str(candidate) and ledger["source_sha256"] == SOURCE
         and ledger["native_sha256"] == IMAGE
         and type(ledger["registered_original_sources"]) is int and ledger["registered_original_sources"] == 206
         and type(ledger["additional_source_subjects"]) is int and ledger["additional_source_subjects"] == 1
         and set(ledger["additional_subjects"]) == {CURRENT}
         and ledger["policy_relative"] == POLICY and ledger["policy_sha256"] == sha(policy_raw),
         "whole additional subject and source domain declaration")
    row = ledger["additional_subjects"][CURRENT]
    need(type(row["original_bytes"]) is int and row["original_bytes"] == CURRENT_BYTES
         and type(row["derived_bytes"]) is int and row["original_sha256"] == CURRENT_SHA
         and row["basis_relative"] == BASIS + CURRENT and row["counted_in_original206"] is False
         and same(row["stage"], ledger["stages"][CURRENT]), "exact whole historical wrapper subject")
    actual = bind(launcher, row["derived_sha256"])
    original = bind(candidate / row["basis_relative"], CURRENT_SHA)
    need(type(original) is bytes and len(original) == CURRENT_BYTES
         and len(actual) == row["derived_bytes"] and inverse_stage(actual, row["stage"]) == original,
         "complete actual wrapper recovers every original byte")
    profile_raw = bind(candidate / PREFIX / "actual-profile.json", config["actual_profile_sha256"])
    need(sha(profile_raw) == ledger["profile_sha256"], "same entire actual native profile")
    rewrite_path = candidate / "tools/current_runtime/canonical972_admission/metadata/rewrite.py"
    rewrite = load(rewrite_path, REWRITE_SHA, "additional_launcher_complete_rewrite", bind)
    legacy = load(candidate / EXTRA / "full35_legacy_process_sources.py",
                  FIXED[EXTRA + "full35_legacy_process_sources.py"], "additional_launcher_complete_adapter", bind)
    result, proof = legacy.derive(original, CURRENT, rewrite, profile=strict(profile_raw),
        identity_path=candidate / EXTRA / "full35_legacy_process_identity.py",
        capture_root=Path(policy["legacy_capture_root"]))
    need(result == actual and same(proof, row["stage"])
         and config["helper_inputs"][CURRENT] == sha(actual),
         "whole additional launcher and all source-proof fields independently reproduced")
    need(bind(candidate / PREFIX / "run-config.json") == config_raw
         and bind(candidate / LEDGER, reference["ledger_sha256"]) == ledger_raw
         and bind(candidate / POLICY, reference["policy_sha256"]) == policy_raw
         and bind(launcher, row["derived_sha256"]) == actual,
         "complete actual launcher/source binding unchanged after reproduction")
    return original, dict(status="PASS_ADDITIONAL_CURRENT35_WHOLE_SOURCE_INVERSE_ONLY",
        original_sha256=CURRENT_SHA, actual_sha256=sha(actual), complete_stage=proof,
        original206_population_unchanged=True, native_executed=False, numerical_qualification_transferred=False)


def verify_sources(candidate, bind):
    """Recreate all eight stages, the entire original206 and the three standard sources."""
    candidate = Path(candidate).absolute()
    need(candidate.resolve(strict=True) == candidate and Path(__file__).resolve() == candidate / SELF,
         "the actual candidate's explicitly registered complete producer")
    config_raw = bind(candidate / PREFIX / "run-config.json")
    config = strict(config_raw)
    info = config["full35_process_source_preparation"]
    need(info["ledger_relative"] == LEDGER and info["policy_relative"] == POLICY
         and type(info["registered_subjects_unchanged"]) is int and info["registered_subjects_unchanged"] == 206
         and type(info["additional_source_subjects"]) is int and info["additional_source_subjects"] == 1
         and info["new_same_source33_F64_original35_gate_required"] is True
         and info["numerical_qualification_transferred"] is False, "explicit complete joint observation record")
    ledger_raw = bind(candidate / LEDGER, info["ledger_sha256"])
    policy_raw = bind(candidate / POLICY, info["policy_sha256"])
    ledger, policy = strict(ledger_raw), strict(policy_raw)
    need(same(ledger["helper_pins"],
        {relative:config["helper_inputs"][relative] for relative in {SELF, *FIXED}}),
         "the complete producer/helper population")
    for relative, digest in ledger["helper_pins"].items():
        bind(candidate / relative, digest)
    basis = {relative:bind(candidate / relative, row["sha256"]) for relative, row in ledger["basis"].items()}
    need(set(basis) == {BASIS + "run-config-before.json", BASIS + "derivations-before.json",
                       *(BASIS + relative for relative in TARGETS)}
         and all(type(row["bytes"]) is int and len(basis[key]) == row["bytes"]
                 for key, row in ledger["basis"].items()),
         "all ten whole predecessor source and metadata artifacts")
    profile_raw = bind(candidate / PREFIX / "actual-profile.json", config["actual_profile_sha256"])
    inventory_raw = bind(candidate / PREFIX / "original-inputs.json", INVENTORY_SHA)
    inventory = strict(inventory_raw)
    selected = registered(config, inventory)
    originals = {relative:bind(Path(config["original_repository"]) / relative, selected[relative])
                 for relative in set(TARGETS) - {CURRENT}}
    rewrite_path = candidate / "tools/current_runtime/canonical972_admission/metadata/rewrite.py"
    rewrite = load(rewrite_path, REWRITE_SHA, "joint_observation_independent_original_rewrite", bind)
    outputs, additions, reproduced = plan(candidate,
        {relative:basis[BASIS + relative] for relative in TARGETS}, originals,
        basis[BASIS + "run-config-before.json"], basis[BASIS + "derivations-before.json"],
        profile_raw, inventory_raw, rewrite=rewrite, policy=policy, helper_pins=ledger["helper_pins"])
    need(encoded(reproduced) == ledger_raw, "every field of the complete source ledger recomputed")
    for relative, raw in {**outputs, **additions}.items():
        need(bind(candidate / relative, sha(raw)) == raw,
             "every complete actual source artifact independently reproduced")
    records = strict(outputs[PREFIX + "derivations.json"])
    historical = original206(candidate, config, records, inventory, bind)
    standard = load(candidate / EXTRA / "joint_standard_process_sources.py",
        FIXED[EXTRA + "joint_standard_process_sources.py"], "joint_existing_three_source_complete_reader", bind)
    original_standard = standard.verify_sources(candidate, bind)
    archive = load(candidate / EXTRA / "prepare_archived_process_sources.py",
        FIXED[EXTRA + "prepare_archived_process_sources.py"], "joint_all_five_archived_source_reader", bind)
    archive_source = archive.verify_sources(candidate, bind)
    need(archive_source["status"] == "PASS_FIVE_ARCHIVED_SOURCE_INVERSES_ONLY"
         and same([archive_source["original_sources"], archive_source["source_subjects"],
                   archive_source["archive_groups"], archive_source["expected_archive_native_processes"]],
                  [206, 5, 8, 317]), "all five complete archived source stages and original process populations")
    separated([candidate, Path(archive_source["policy"]["capture_root"]),
        Path(policy["packet_capture_root"]), Path(policy["legacy_capture_root"]),
        *[Path(row["capture_root"]) for row in policy["standard_policy"]["domains"].values()],
        *[Path(row["transport_root"]) for row in policy["standard_policy"]["domains"].values()]])
    additional_original, additional_proof = verify_additional_launcher(
        candidate, candidate / CURRENT, CURRENT_SHA, bind)
    need(sha(additional_original) == CURRENT_SHA, "whole original additional launcher")
    for relative, digest in ledger["helper_pins"].items():
        bind(candidate / relative, digest)
    need(bind(candidate / PREFIX / "run-config.json") == config_raw
         and bind(candidate / LEDGER, info["ledger_sha256"]) == ledger_raw
         and bind(candidate / POLICY, info["policy_sha256"]) == policy_raw,
         "all complete bindings unchanged after independent source reconstruction")
    return dict(status="PASS_EIGHT_COMPLETE_SOURCE_INVERSES_ONLY",
        candidate=str(candidate), ledger_sha256=sha(ledger_raw), policy_sha256=sha(policy_raw),
        complete_source_ledger=reproduced, all_original206=historical,
        all_original_three_standard_sources=original_standard,
        all_original_five_archived_sources=archive_source,
        additional_launcher_source_proof=additional_proof,
        registered_original_sources=206, explicit_additional_source_subjects=1,
        all35_execution_ready=False, remaining_archive_launcher_consumers_required=False,
        all_launcher_source_consumers_bound_before_same_source33=True,
        numerical_qualification_transferred=False, native_executed=False, Torch_executed=False)


def prepare(candidate, output, *, expected_config_sha256, packet_capture, legacy_capture):
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated original CPython3.12 -I -S -B with all assertions enabled")
    candidate = canonical_future(candidate)
    need(candidate.is_dir() and candidate.resolve(strict=True) == candidate, "complete physical working candidate")
    output = canonical_future(output)
    need(not output.exists(), "fresh independent source evidence root")
    base = load(HERE / "prepare_f64_process_identity.py", BASE_SHA, "joint_original_physical_source_utilities")
    bind = lambda path, expected=None: base.physical(path, expected)[0]
    config_raw = bind(candidate / PREFIX / "run-config.json", expected_config_sha256)
    config = strict(config_raw)
    records_raw = bind(candidate / PREFIX / "derivations.json", config["derivations_sha256"])
    profile_raw = bind(candidate / PREFIX / "actual-profile.json", config["actual_profile_sha256"])
    inventory_raw = bind(candidate / PREFIX / "original-inputs.json", INVENTORY_SHA)
    before = base.census(candidate)
    original206(candidate, config, strict(records_raw), strict(inventory_raw), bind)
    standard = load(candidate / EXTRA / "joint_standard_process_sources.py",
        FIXED[EXTRA + "joint_standard_process_sources.py"], "joint_predecessor_complete_standard_reader", bind)
    standard_proof = standard.verify_sources(candidate, bind)
    archive = load(candidate / EXTRA / "prepare_archived_process_sources.py",
        FIXED[EXTRA + "prepare_archived_process_sources.py"], "joint_predecessor_all_five_archived_reader", bind)
    archive_before = archive.verify_sources(candidate, bind)
    need(archive_before["status"] == "PASS_FIVE_ARCHIVED_SOURCE_INVERSES_ONLY",
         "the prior five complete archived source stages actually execute their full reader")
    archive_capture = canonical_future(archive_before["policy"]["capture_root"])
    policy = make_policy(candidate, standard_proof["policy"], packet_capture, legacy_capture)
    separated([output, candidate, archive_capture, policy["packet_capture_root"], policy["legacy_capture_root"],
        *[row["capture_root"] for row in policy["standard_policy"]["domains"].values()],
        *[row["transport_root"] for row in policy["standard_policy"]["domains"].values()]])
    for path in [archive_capture, policy["packet_capture_root"], policy["legacy_capture_root"],
                 *[row["capture_root"] for row in policy["standard_policy"]["domains"].values()],
                 *[row["transport_root"] for row in policy["standard_policy"]["domains"].values()]]:
        need(not Path(path).exists(), "no new native, F64 or capture population already exists")
    reference = config["full35_execution_input_preparation"]
    bind(Path(reference["proof"]), reference["sha256"])
    for relative in (POLICY, LEDGER, BASIS):
        need(not (candidate / relative).exists(), "no previous eight-subject preparation output")
    output.mkdir(parents=True)
    base.save(output / "candidate-before.json", encoded(before))
    base.save(output / "complete-archived-source-before.json", encoded(archive_before))
    producer_root = HERE.parents[2]
    producer_rows, helper_pins, added = {}, {}, []
    status = dict(status="FAIL_EIGHT_SUBJECT_SOURCE_PREPARATION", native_executed=False,
        Torch_executed=False, original33_executed=False, original35_qualified=False)
    try:
        for path in source_paths():
            relative = path.relative_to(producer_root).as_posix()
            raw, row = base.physical(path, FIXED.get(relative))
            producer_rows[relative], helper_pins[relative] = row, sha(raw)
            base.save(output / "producer" / relative, raw, row["mode"])
        for relative, digest in helper_pins.items():
            raw, row = base.physical(producer_root / relative, digest)
            target = candidate / relative
            if target.exists():
                need(base.physical(target, digest)[0] == raw, "unchanged already-present complete producer")
            else:
                base.save(target, raw, row["mode"])
                added.append(relative)
        prior = {relative:bind(candidate / relative, before[relative]["sha256"]) for relative in TARGETS}
        selected = registered(config, strict(inventory_raw))
        originals = {relative:bind(Path(config["original_repository"]) / relative, selected[relative])
                     for relative in set(TARGETS) - {CURRENT}}
        rewrite_path = candidate / "tools/current_runtime/canonical972_admission/metadata/rewrite.py"
        rewrite = load(rewrite_path, REWRITE_SHA, "joint_original_complete_rewrite", bind)
        changed, extra, ledger = plan(candidate, prior, originals, config_raw, records_raw, profile_raw,
            inventory_raw, rewrite=rewrite, policy=policy, helper_pins=helper_pins)
        for relative, raw in changed.items():
            path = candidate / relative
            old, row = base.physical(path, before[relative]["sha256"])
            base.save(output / "before" / relative, old, row["mode"])
            path.unlink()
            base.save(path, raw, row["mode"])
            base.save(output / "after" / relative, raw, row["mode"])
        for relative, raw in extra.items():
            base.save(candidate / relative, raw)
            added.append(relative)
        after = base.census(candidate)
        expected = dict(before)
        for relative, raw in changed.items():
            expected[relative] = dict(bytes=len(raw), sha256=sha(raw), mode=before[relative]["mode"])
        for relative in added:
            _, row = base.physical(candidate / relative)
            expected[relative] = {field:row[field] for field in ("bytes", "sha256", "mode")}
        need(same(after, expected), "every candidate byte, mode and full population accounted for")
        actual = load(candidate / SELF, helper_pins[SELF], "actual_joint_source_reconstruction", bind)
        readback = actual.verify_sources(candidate, bind)
        need(same(archive_before["policy"], readback["all_original_five_archived_sources"]["policy"]),
             "the prior complete archive policy and all capture roots remain unchanged")
        base.save(output / "candidate-after.json", encoded(after))
        base.save(output / "complete-source-readback.json", encoded(readback))
        for relative, row in producer_rows.items():
            _, current = base.physical(Path(row["path"]), row["sha256"])
            need(same(row, current), "all source producers unchanged at completion")
        status.update(status="PREPARED_EIGHT_COMPLETE_SOURCE_STAGES_ONLY",
            candidate=str(candidate), changed=sorted(changed), added=sorted(added),
            before_files=len(before), after_files=len(after),
            actual_configuration_sha256=sha(changed[PREFIX + "run-config.json"]),
            ledger_sha256=sha(encoded(ledger)), policy=policy, producers=producer_rows,
            complete_readback=readback, all_candidate_bytes_modes_reread=True,
            old_source_gate_transferred=False, original_registered_sources=206,
            explicit_additional_source_subjects=1, remaining_archive_launcher_consumers_required=False,
            all_final_consumer_sources_fixed_before_shared_source33=True,
            new_same_source33_F64_original35_gate_required=True)
        return status
    except BaseException:
        status["error"] = traceback.format_exc()
        raise
    finally:
        base.save(output / "report.json", encoded(status))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-config-sha256", required=True)
    parser.add_argument("--packet-capture", type=Path, required=True)
    parser.add_argument("--legacy-capture", type=Path, required=True)
    args = parser.parse_args()
    result = prepare(args.candidate, args.output, expected_config_sha256=args.expected_config_sha256,
        packet_capture=args.packet_capture, legacy_capture=args.legacy_capture)
    print(json.dumps({name:result[name] for name in ("status", "changed", "added",
        "actual_configuration_sha256", "original35_qualified")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
