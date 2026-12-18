"""Bind the whole E48 profile to one exact separately published cold consumer."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
BF = "bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8"
SOURCE = dict(bytes=11598882, sha256="e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d")
PROFILE_BASIS = "e406b668bddfba15509739c5e22f8c658f3a3d18bdf01f97f707022d733fd33a"
HELPER_BASIS = "059bc4f11808b0ab180fd5dbcc64ddc5c3f5e75c32ee5953f16fb5f1f45cc6b5"
PARTITION = "ea264054011184ec4e06df45991c741088588688fcf45509b7756d87444eb496"
sha = lambda raw: hashlib.sha256(raw).hexdigest()
encoded = lambda value: (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def need(value, message):
    if not value: raise ValueError("complete noalias cold profile: " + message)


def change(raw, before, after, label):
    before, after = before.encode(), after.encode()
    need(raw.count(before) == 1 and before != after, "one whole exact edit: " + label)
    at = raw.index(before)
    current = raw[:at] + after + raw[at + len(before):]
    need(current[:at] + before + current[at + len(after):] == raw, "whole local inverse")
    return current, dict(label=label, offset=at, before=before.decode(), after=after.decode())


def reverse(raw, rows):
    for row in reversed(rows):
        at, before, after = row["offset"], row["before"].encode(), row["after"].encode()
        need(raw[at:at + len(after)] == after, "complete inverse extent")
        raw = raw[:at] + before + raw[at + len(after):]
    return raw


def definitions(raw):
    text = raw.decode()
    return {node.name: ast.get_source_segment(text, node) for node in ast.parse(text).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}


def write(path, raw):
    if path.exists():
        need(not path.is_symlink() and path.read_bytes() == raw, "preexisting produced file is exactly the same complete bytes")
    else:
        with path.open("xb") as stream: stream.write(raw)
        path.chmod(0o644)
    need(path.read_bytes() == raw, "whole produced-file readback")


def main():
    ap = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    ap.add_argument("--repository", type=Path, required=True)
    ap.add_argument("--cold-consumer", type=Path, required=True)
    ap.add_argument("--expected-cold-lock-sha256", required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    need(args.repository.resolve(strict=True) / "tools/current_runtime/f64_factory3485_noalias_profile_v1" == HERE,
         "the explicit complete repository package")
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize and sys.version_info[:3] == (3, 12, 16), "asserted isolated exact source interpreter")
    old_profile = (HERE / "basis-entry-profile.py").read_bytes()
    need(sha(old_profile) == PROFILE_BASIS, "complete fixed original BF profile")
    B = types.ModuleType("whole_original_BF_profile")
    B.__file__ = str(HERE / "basis-entry-profile.py")
    exec(compile(old_profile, B.__file__, "exec", dont_inherit=True, optimize=0), B.__dict__)
    inputs = B.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(HERE / "basis-entry-profile.py", PROFILE_BASIS)
    old_helper = inputs.bind(HERE / "basis-entry-helper_controls.py", HELPER_BASIS)
    inputs.bind(HERE / "source_partition.py", PARTITION)
    inputs.bind(HERE / "source_interpreter.py", B.SOURCE_INTERPRETER_SHA)
    inputs.bind(HERE / "runtime_binding.py", B.RUNTIME_BINDING_SHA)
    inputs.bind(HERE / "basis/source_runner.py", B.RUNNER_SHA)
    for relative in ("basis/build_portable.py", "basis/partition_portable.py", "basis/rng03.hepta", "basis/owners.hepta"):
        inputs.bind(HERE / relative)
    cold = args.cold_consumer.resolve(strict=True)
    lock_raw = inputs.bind(cold / "inputs.json", args.expected_cold_lock_sha256)
    lock = B.parse(lock_raw)
    need(type(lock["profile"]) is str and "NOALIAS" in lock["profile"] and lock["profile"] != B.COLD_PROFILE
         and type(lock["files"]) is dict and {"build.py", "binding.py", "custody.py", "derivation.py"} <= set(lock["files"]),
         "the entire explicitly identified new noalias cold-consumer population")
    for name, row in lock["files"].items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts, "ordinary full cold input")
        inputs.record(cold / relative, row)
    count = len(lock["files"]) + 1
    profile, profile_edits = old_profile, []
    for before, after, label in (
        (BF, SOURCE["sha256"], "entire actual noalias source"),
        ('FUNCTIONS, UNITS, PREFIX = 3485, 30, "hiafactory3485entry"', 'FUNCTIONS, UNITS, PREFIX = 3485, 30, "hiafactory3485noalias"', "actual deterministic module prefix"),
        (B.COLD_PROFILE, lock["profile"], "fixed new cold profile"),
        (B.COLD_LOCK_SHA, args.expected_cold_lock_sha256, "entire new cold lock"),
        (B.PARTITION_SHA, PARTITION, "complete new source partition wrapper"),
        ('source=dict(bytes=11582524, sha256=SOURCE)', 'source=dict(bytes=11598882, sha256=SOURCE)', "original interpreter selector source size"),
        ('len(source) == 11582524', 'len(source) == 11598882', "complete actual source size"),
        ('tools/current_runtime/f64_factory3485_entry_profile_v1/runtime_binding.py', 'tools/current_runtime/f64_factory3485_noalias_profile_v1/runtime_binding.py', "explicit metadata entry path"),
    ):
        profile, row = change(profile, before, after, label)
        profile_edits.append(row)
    need(reverse(profile, profile_edits) == old_profile, "every original BF profile byte is recovered")
    old_defs, new_defs = definitions(old_profile), definitions(profile)
    need(old_defs.keys() == new_defs.keys() and {name for name in old_defs if old_defs[name] != new_defs[name]} == {"whole_pair_reader", "physical_inputs", "metadata_entry"},
         "only explicit source-size and metadata-path literal changes inside the original functions")
    helper, helper_edits = old_helper, []
    additions = (
        ('need(backend_files == 32, "all32 entry cold-consumer inputs")',
         f'need(backend_files == {count}, "all{count} noalias cold-consumer inputs")', "entire current consumer population"),
        ('    ap.add_argument("--reject-previous-source-consumer", type=Path)',
         '    ap.add_argument("--reject-previous-source-consumer", type=Path)\n    ap.add_argument("--reject-entry-source-consumer", type=Path)', "additional BF refusal argument"),
        ('    inputs.recheck(); source_inputs.recheck()',
         '    rejected_entry_source_lock = None\n'
         '    if args.reject_entry_source_consumer is not None:\n'
         '        previous_entry = args.reject_entry_source_consumer.resolve(strict=True)\n'
         '        previous_entry_raw = inputs.bind(previous_entry / "inputs.json")\n'
         '        reject("previous complete BF entry source cold-consumer lock", lambda: P.backend(P.Inputs(), previous_entry))\n'
         '        rejected_entry_source_lock = dict(path=str(previous_entry / "inputs.json"), bytes=len(previous_entry_raw),\n'
         '                                          sha256=sha(previous_entry_raw), rejected=True)\n'
         '    inputs.recheck(); source_inputs.recheck()', "reject the full previous BF lock"),
        ('        rejected_previous_source_consumer_lock=rejected_previous_source_lock,',
         '        rejected_previous_source_consumer_lock=rejected_previous_source_lock,\n'
         '        rejected_entry_source_consumer_lock=rejected_entry_source_lock,', "retain the complete new refusal record"),
    )
    for before, after, label in additions:
        helper, row = change(helper, before, after, label)
        helper_edits.append(row)
    need(reverse(helper, helper_edits) == old_helper, "all original helper controls are recovered")
    compile(profile, "complete-noalias-profile", "exec", dont_inherit=True, optimize=0)
    compile(helper, "complete-noalias-helper-controls", "exec", dont_inherit=True, optimize=0)
    derivation = dict(schema="heptatorch.noalias3485.complete-profile-consumer-derivation.v1",
        source=SOURCE, prefix="hiafactory3485noalias", cold_profile=lock["profile"], cold_consumer=str(cold),
        cold_lock_sha256=args.expected_cold_lock_sha256, complete_cold_files=count,
        source_partition_sha256=PARTITION, source_interpreter_sha256=B.SOURCE_INTERPRETER_SHA,
        runtime_binding_sha256=B.RUNTIME_BINDING_SHA, runtime_binding_whole_bytes_unchanged=True,
        profile=dict(original_bytes=len(old_profile), original_sha256=sha(old_profile), derived_bytes=len(profile),
                     derived_sha256=sha(profile), changes=profile_edits, complete_previous_file_restored=True,
                     complete_definition_population_unchanged=list(new_defs)),
        helper_controls=dict(original_bytes=len(old_helper), original_sha256=sha(old_helper), derived_bytes=len(helper),
                             derived_sha256=sha(helper), changes=helper_edits, complete_previous_file_restored=True),
        all_previous_helper_refusals_preserved=11, additional_BF_lock_refusal=1,
        original_96_artifact_population_preserved=True, original_source_runner_unchanged=True,
        full_source_reader_and_all_original_numerical_predicates_unchanged=True,
        actual_two_cold_admitted=False, native_executed=False, Torch_executed=False,
        original35_numerically_qualified=False, full_pytorch_rewrite_complete=False)
    outputs = {"profile.py": profile, "helper_controls.py": helper, "profile-derivation.json": encoded(derivation)}
    for name, raw in outputs.items():
        write(HERE / name, raw)
        inputs.bind(HERE / name, sha(raw))
    inputs.recheck()
    output = args.output.absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.exists(), "fresh derivation report directory")
    output.mkdir()
    report = dict(status="PASS_COMPLETE_PROFILE_SOURCE_DERIVATION_ONLY", source=SOURCE, complete_derivation=derivation,
        produced={name: inputs.records[str(HERE / name)] for name in outputs}, inputs=inputs.records,
        all_inputs_unchanged=True, helper_controls_executed=False, actual_two_cold_admitted=False,
        native_executed=False, Torch_executed=False, original35_numerically_qualified=False)
    write(output / "report.json", encoded(report))
    print(json.dumps(dict(status=report["status"], produced={name: dict(bytes=len(raw), sha256=sha(raw)) for name, raw in outputs.items()},
                         complete_cold_files=count), sort_keys=True), flush=True)


if __name__ == "__main__": main()
