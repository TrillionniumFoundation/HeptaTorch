"""Replay the fixed profile at its recorded physical origin.

The integration copy remains a source dependency and a materialization input.
This selector does not execute admit_pair or grant cold/runtime qualification.
"""
import ast
import hashlib
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
PROFILE_RELATIVE = "tools/current_runtime/f64_factory3485_noalias_profile_v1/profile.py"
PROFILE_SHA256 = "8e841c8885195b65ad7b7bb73879ae792015eb65ef8b1b087872c3a9e27fe607"
PROFILE_BYTES = 31627
PAIR_RELATIVE = "tools/current_runtime/portable_f64_factory3485_noalias_pair_v2"
PAIR_PINS = {
    "basis-binding.py": {"bytes": 25830, "mode": 420, "sha256": "0c9e4175bd008f1f5d41e951856cae0cb62e13931773378b2e2bfb03ce8bf39a"},
    "basis-custody.py": {"bytes": 10024, "mode": 420, "sha256": "de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45"},
    "inputs.json": {"bytes": 1094, "mode": 420, "sha256": "11e889e1538a3f3e34d6cdf9f0cee0e6103cc37bde3a7c9a0d14083f8f8e16bc"},
    "isolation.py": {"bytes": 48511, "mode": 420, "sha256": "1aa84edc7113695ecada55f56e7d2a8c49f1eb87af0bf452b5e79d6b002886f6"},
    "read_pair.py": {"bytes": 27601, "mode": 420, "sha256": "81b610cf6b94841c6504873cf28ea5955b8ac2d1a1d72bee3eb98bd2777db9b9"},
    "reader-inverse.json": {"bytes": 3176, "mode": 420, "sha256": "2dc300d8e1a5cccc72d20da276dfc5427bb4611c30ae78481a28ed76badf3ba9"},
}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
BASIS = {
    "prepare_execution.py": (33973, "721e44d9a46866f90b2a76bb46b4e861f2219b898a9d6f2b5f6ea8d708dc9b10"),
    "derive.py": (11958, "5b91cef88137eeeb92a4674c228bb3fd98be617a1bb901ab9c551e59c033d9fe"),
}
PREVIOUS = {
    "profile_origin.py": (11137, "865aab5238ccea4c9c0e4acd5078a6af36960abf65df759c86a4b5edfc34c6db"),
    "prepare_execution.py": (34713, "4f4dbeb9dba954a36d55d6566c6680c76186afe25356db74d34260fb8bad7157"),
    "derive.py": (12078, "dd6010effac0a3671c4e2431b8fbb8fcbb19b89910d8102c838f8f518e03392a"),
    "generator_bridge.py": (9193, "9f33f905b38b1574ab15e108fa93ba565ffa1e95fd59bdd0ca112f0952d283da"),
    "profile.py": (28576, "882251cd128b73bd6ec606b8411da747f6bdff1660dd7b9c1a71d1ffc71a1597"),
}


def need(ok, message):
    if not ok:
        raise ValueError("materializer recorded profile origin: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def source_paths():
    root = HERE.parents[2]
    return [Path(__file__).resolve(),
            *[HERE / "basis/profile-origin-c1ec" / name for name in BASIS],
            *[HERE / "basis/isolated-profile-ae240" / name for name in PREVIOUS],
            *[root / PAIR_RELATIVE / name for name in PAIR_PINS]]


def original_sources(bind=None):
    result = {}
    for name, (length, digest) in BASIS.items():
        path = HERE / "basis/profile-origin-c1ec" / name
        raw = bind(path, digest) if bind is not None else path.read_bytes()
        need(type(raw) is bytes and len(raw) == length and sha(raw) == digest,
             "complete unchanged c1ec source " + name)
        result[name] = dict(bytes=length, sha256=digest)
    for name, (length, digest) in PREVIOUS.items():
        path = HERE / "basis/isolated-profile-ae240" / name
        raw = bind(path, digest) if bind is not None else path.read_bytes()
        need(type(raw) is bytes and len(raw) == length and sha(raw) == digest,
             "complete unchanged ae240 source " + name)
        result["isolated-profile-ae240/" + name] = dict(bytes=length, sha256=digest)
    return result


def physical_record(row, *, expected_bytes=PROFILE_BYTES, expected_sha256=PROFILE_SHA256):
    need(type(row) is dict and set(row) == {"bytes", "sha256", "mode", "physical_identity"},
         "complete original profile physical record")
    need(type(row["bytes"]) is int and row["bytes"] == expected_bytes
         and type(row["sha256"]) is str and row["sha256"] == expected_sha256
         and type(row["mode"]) is int, "fixed original profile bytes and mode types")
    identity = row["physical_identity"]
    need(type(identity) is dict and set(identity) == set(FIELDS)
         and all(type(identity[name]) is int for name in FIELDS),
         "all seven original physical fields")
    need(identity["st_size"] == expected_bytes and identity["st_nlink"] == 1
         and stat.S_ISREG(identity["st_mode"])
         and stat.S_IMODE(identity["st_mode"]) == row["mode"],
         "one ordinary original file and consistent mode/length")
    return row


def reader_copies(original_path, copied_path, records, all_records, inputs):
    suffix = Path(PROFILE_RELATIVE).parts
    need(copied_path.parts[-len(suffix):] == suffix,
         "integration profile has the exact repository role")
    original_root = original_path.parents[len(suffix) - 1]
    integration_root = copied_path.parents[len(suffix) - 1]
    rows = []
    for name, pin in PAIR_PINS.items():
        origin = original_root / PAIR_RELATIVE / name
        copied = integration_root / PAIR_RELATIVE / name
        spelling = str(origin)
        need(spelling in records and spelling in all_records,
             "every isolated reader input has an original physical record: " + name)
        record = physical_record(records[spelling],
            expected_bytes=pin["bytes"], expected_sha256=pin["sha256"])
        admission = physical_record(all_records[spelling],
            expected_bytes=pin["bytes"], expected_sha256=pin["sha256"])
        need(record["mode"] == admission["mode"] == pin["mode"]
             and encoded(record) == encoded(admission),
             "the same complete isolated reader producer record: " + name)
        raw = inputs.record(origin, record)
        copy = inputs.record(copied, pin)
        need(raw == copy, "whole isolated reader producer and integration bytes: " + name)
        rows.append(dict(relative=str(Path(PAIR_RELATIVE) / name),
                         original_path=spelling, original_record=record,
                         integration_path=str(copied),
                         integration_record=inputs.records[str(copied)],
                         complete_bytes_equal=True,
                         original_physical_record_not_rewritten=True))
    return rows


def select_profile(receipt, copied_path, copied_raw, inputs, loader, *, expected_profile_sha256):
    need(expected_profile_sha256 == PROFILE_SHA256
         and type(copied_raw) is bytes and len(copied_raw) == PROFILE_BYTES
         and sha(copied_raw) == PROFILE_SHA256, "complete fixed integration profile source")
    need(type(receipt) is dict
         and receipt.get("schema") == "heptatorch.final3485.actual-two-cold-admission.v1"
         and receipt.get("status") == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
         and receipt.get("numerical_qualification_transferred") is False,
         "one bound original admission interface")
    prior = receipt["profile"]
    need(type(prior) is dict and prior.get("profile_implementation_sha256") == PROFILE_SHA256,
         "original profile implementation identity")
    records = prior["complete_physical_input_records"]
    all_records = receipt["inputs"]
    need(type(records) is dict and type(all_records) is dict, "original complete physical mappings")
    suffix = Path(PROFILE_RELATIVE).parts
    selected = [spelling for spelling in records
                if type(spelling) is str and Path(spelling).parts[-len(suffix):] == suffix]
    need(len(selected) == 1, "exactly one original profile producer path")
    spelling = selected[0]
    original_path, copied_path = Path(spelling), Path(copied_path)
    need(original_path.is_absolute() and original_path.resolve(strict=True) == original_path,
         "canonical recorded profile origin")
    need(copied_path.is_absolute() and copied_path.resolve(strict=True) == copied_path,
         "canonical integration source-copy path")
    record = physical_record(records[spelling])
    need(spelling in all_records
         and encoded(physical_record(all_records[spelling])) == encoded(record),
         "profile and admission retain the same entire producer record")
    retained = original_sources(inputs.bind)
    need(inputs.bind(copied_path, PROFILE_SHA256) == copied_raw,
         "entire integration copy remains unchanged")
    original_raw = inputs.record(original_path, record)
    need(original_raw == copied_raw, "entire actual producer equals the bound integration copy")
    reader_rows = reader_copies(original_path, copied_path, records, all_records, inputs)
    implementation = loader(original_path, original_raw, "E48_materializer_recorded_profile")
    need(Path(implementation.__file__) == original_path, "actual module location is the recorded producer")
    need(inputs.record(original_path, record) == original_raw
         and inputs.bind(copied_path, PROFILE_SHA256) == copied_raw,
         "both complete files and actual producer identity unchanged after loading")
    for row in reader_rows:
        need(inputs.record(Path(row["original_path"]), row["original_record"])
             == inputs.record(Path(row["integration_path"]), row["integration_record"]),
             "all complete isolated reader inputs unchanged after loading")
    proof = dict(
        schema="heptatorch.E48.materializer.recorded-profile-origin.v1",
        status="PASS_RECORDED_PROFILE_SOURCE_SELECTION_ONLY",
        profile_implementation_sha256=PROFILE_SHA256,
        original_profile_path=str(original_path),
        original_profile_record=record,
        integration_profile_path=str(copied_path),
        integration_profile_record=inputs.records[str(copied_path)],
        paths_are_distinct=original_path != copied_path,
        complete_source_bytes_equal=True,
        original_record_not_rewritten=True,
        integration_materializer_sources_not_relocated=True,
        original_c1ec_sources=retained,
        complete_isolated_reader_sources=reader_rows,
        isolated_reader_lock_sha256=PAIR_PINS["inputs.json"]["sha256"],
        isolated_reader_executed=False,
        original_admit_pair_execution_required=True,
        original_complete_profile_and_replay_hash_comparisons_required=True,
        actual_cold_profile_admitted=False,
        original206_materialized=False,
        original221_inputs_materialized=False,
        original33_source_gates_passed=False,
        native_executed=False,
        Torch_executed=False,
        full_original35_qualified=False,
    )
    return implementation, proof


def prepare_edits():
    original_sources()
    digest = sha(Path(__file__).resolve().read_bytes())
    first = '    profile_interface.require_api(profile_module, profile_raw, expected_profile_sha256)\n'
    inserted = first + (
        '    origin_path = PACKAGE / "profile_origin.py"\n'
        '    origin_raw = origin_path.read_bytes()\n'
        '    need(sha(origin_raw) == ' + repr(digest) + ', "whole recorded profile-origin selector")\n'
        '    origin_bridge = module(origin_path, origin_raw, "E48_recorded_profile_origin_bridge")\n')
    before = '                                              *profile_module.source_paths(),\n'
    after = before + '                                              *origin_bridge.source_paths(),\n'
    prior = '    prior_profile = receipt["profile"]\n'
    replay = prior + (
        '    profile_module, profile_origin_proof = origin_bridge.select_profile(\n'
        '        receipt, profile_path, profile_raw, inputs, module,\n'
        '        expected_profile_sha256=expected_profile_sha256)\n'
        '    profile_interface.require_api(profile_module, profile_raw, expected_profile_sha256)\n')
    report = '    report["coordinator_source_derivations_sha256"] = sha(encoded(coordinator_proof))\n'
    recorded = '    report["profile_implementation_origin"] = profile_origin_proof\n' + report
    previous_profile = (
        '    need(expected_profile_sha256 == "882251cd128b73bd6ec606b8411da747f6bdff1660dd7b9c1a71d1ffc71a1597"\n'
        '         and sha(profile_raw) == expected_profile_sha256,\n'
        '         "the caller binds the complete frozen36bf E48 profile implementation")')
    current_profile = (
        '    need(expected_profile_sha256 == "' + PROFILE_SHA256 + '"\n'
        '         and sha(profile_raw) == expected_profile_sha256,\n'
        '         "the caller binds the complete frozen isolated E48 profile implementation")')
    return [
        ("explicit whole isolated-profile version after the preserved 36bf stage",
         previous_profile, current_profile),
        ("load the whole fixed physical-origin selector", first, inserted),
        ("copy only integration-owned source dependencies", before, after),
        ("replay the actual recorded producer after admission is bound", prior, replay),
        ("retain complete physical-origin proof without changing original fields", report, recorded),
    ]


def transform_prepare(original):
    need(type(original) is bytes and len(original) == BASIS["prepare_execution.py"][0]
         and sha(original) == BASIS["prepare_execution.py"][1], "whole c1ec actual materializer")
    current, rows = original, []
    generator = (HERE / "generator_bridge.py").read_bytes()
    explicit_generator = (
        "whole generated reader now binds the exact isolated profile",
        PREVIOUS["generator_bridge.py"][1], sha(generator))
    for label, before, after in [explicit_generator, *prepare_edits()]:
        left, right = before.encode(), after.encode()
        need(current.count(left) == 1 and right not in current, "one actual source anchor: " + label)
        offset = current.index(left)
        current = current[:offset] + right + current[offset + len(left):]
        rows.append(dict(label=label, offset=offset, before=before, after=after))
    restored = current
    for row in reversed(rows):
        offset, left, right = row["offset"], row["before"].encode(), row["after"].encode()
        need(restored[offset:offset + len(right)] == right, "complete reverse byte range")
        restored = restored[:offset] + left + restored[offset + len(right):]
    need(restored == original, "whole c1ec inverse including every other byte")
    def definitions(raw):
        text = raw.decode()
        return {node.name: ast.get_source_segment(text, node)
                for node in ast.parse(text).body if isinstance(node, ast.FunctionDef)}
    old, new = definitions(original), definitions(current)
    need(list(old) == list(new) and [name for name in old if old[name] != new[name]] == ["prepare"],
         "only actual prepare body changes")
    required = (
        '    profile, replay = profile_module.admit_pair(prior_profile["build_directory"], prior_profile["second_build_directory"],\n'
        '        callback.verify, expected_build_sha256=(prior_profile["build_sha256"], prior_profile["second_build_sha256"]),\n'
        '        bind=inputs.bind)\n'
        '    need(profile == prior_profile and replay["profile_sha256"] == receipt["profile_sha256"],\n'
        '         "complete physical build/source admission replays before source adaptation")\n'
    )
    need(original.count(required.encode()) == current.count(required.encode()) == 1,
         "entire original actual admission and equality predicate retained")
    need(current.index(b"materializer_sources =") < current.index(b"origin_bridge.select_profile("),
         "integration source-copy paths captured before recorded-origin selection")
    return current, dict(
        schema="heptatorch.E48.materializer.profile-origin-whole-inverse.v1",
        before=dict(bytes=len(original), sha256=sha(original)),
        after=dict(bytes=len(current), sha256=sha(current)),
        edits=rows, whole_inverse_exact=True, changed_definitions=["prepare"],
        unchanged_complete_definitions=[name for name in old if name != "prepare"],
        actual_admit_pair_and_original_equalities_unchanged=True,
        original_population_and_deadline_statements_unchanged=True,
        actual_cold_profile_admitted=False, native_executed=False, Torch_executed=False,
        original206_materialized=False, original221_inputs_materialized=False,
        original33_source_gates_passed=False, full_original35_qualified=False,
    )
