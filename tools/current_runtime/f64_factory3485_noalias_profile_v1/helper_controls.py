"""Actual source-process isolation and physical-input refusal controls only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import types

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(path, name):
    raw = path.read_bytes()
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--package", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--cold-consumer", type=Path)
    ap.add_argument("--reject-cold-consumer", type=Path)
    ap.add_argument("--reject-previous-source-consumer", type=Path)
    ap.add_argument("--reject-entry-source-consumer", type=Path)
    ap.add_argument("--metadata-basis", type=Path)
    ap.add_argument("--profile-interface", type=Path)
    args = ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__, "Python -I -S -B")
    args.output.mkdir(parents=True, exist_ok=False)
    package = args.package.resolve(strict=True)
    P = load(package / "profile.py", "final3485_profile_helper_controls")
    inputs = P.Inputs()
    inputs.bind(Path(__file__).resolve())
    for path in P.source_paths():
        inputs.bind(path)
    P.fixed_sources(inputs)
    backend_files = None
    if args.cold_consumer is not None:
        actual_backend, actual_lock = P.backend(inputs, args.cold_consumer.resolve(strict=True))
        backend_files = len(actual_lock["files"]) + 1
        need(backend_files == 66, "all66 noalias cold-consumer inputs")
    recipe_syntax = None
    if args.metadata_basis is not None:
        need(args.profile_interface is not None, "fixed complete materializer interface")
        original_recipe = inputs.bind(args.metadata_basis.resolve(strict=True),
            "6fb220865b1c7a04eeacd94c22f6ecd6d5278773ebece91f44291ed23d78a587")
        before = b"assert profile['units'] == len(profile['object_sha256']) == 21"
        after = b"assert profile['units'] == len(profile['object_sha256']) == 30"
        need(original_recipe.count(before) == 1, "one unchanged standard unit identity")
        standard = original_recipe.replace(before, after, 1)
        interface_path = args.profile_interface.resolve(strict=True)
        inputs.bind(interface_path,
            "b1a3737fa93ad01e739c6afe7bd3772f38535186efb2218ac933655ba2832185")
        interface = load(interface_path, "final3485_fixed_complete_profile_interface")
        metadata_only = dict(profile_implementation_sha256=sha((package / "profile.py").read_bytes()),
                             runtime_binding_sha256=P.RUNTIME_BINDING_SHA)
        rows = interface.backend_recipe_rows(P, "recipes_core.py", standard, metadata_only)
        need(len(rows) == 1, "one whole qualification function replacement")
        label, old, new = rows[0]
        need(standard.count(old.encode()) == 1, "one whole original qualification function")
        derived = standard.replace(old.encode(), new.encode(), 1)
        compile(derived, "complete-derived-metadata-recipe", "exec", dont_inherit=True, optimize=0)
        need(derived.replace(new.encode(), old.encode(), 1) == standard,
             "entire metadata recipe has an exact inverse")
        recipe_syntax = dict(original_sha256=sha(original_recipe), standard_sha256=sha(standard),
            derived_sha256=sha(derived), complete_inverse_verified=True, complete_module_compiled=True,
            constructed_two_field_metadata_only=True, profile_admission_attempted=False,
            qualification_recipe_executed=False, native_artifacts_admitted=False)
    runner = P.load(package / "basis/source_runner.py", "final3485_fixed_process_budget_controls", inputs, P.RUNNER_SHA)
    child_source = (
        "import json,os,resource,subprocess,sys\n"
        "assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__\n"
        "assert len(os.sched_getaffinity(0))==1\n"
        "assert resource.getrlimit(resource.RLIMIT_AS)==(4*(1<<30),4*(1<<30))\n"
        "def forbid(event,args):\n"
        " if event=='subprocess.Popen':raise RuntimeError('the original permanent source-only process boundary')\n"
        "sys.addaudithook(forbid)\n"
        "denied=False\n"
        "try:subprocess.run([sys.executable,'-I','-S','-B','-c','pass'],check=True)\n"
        "except RuntimeError as e:denied=str(e)=='the original permanent source-only process boundary'\n"
        "assert denied\n"
        "print(json.dumps({'permanent_child_hook_active':denied,'cpu_count':1,'address_space_bytes':4*(1<<30)}))\n")
    continuation_source = (
        "import json,os,resource,sys\n"
        "assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__\n"
        "assert len(os.sched_getaffinity(0))==1\n"
        "assert resource.getrlimit(resource.RLIMIT_AS)==(4*(1<<30),4*(1<<30))\n"
        "print(json.dumps({'separate_source_child_started_after_audit_reader':True}))\n")
    child = args.output / "permanent-reader-control.py"
    continuation = args.output / "subsequent-source-control.py"
    child.write_text(child_source); continuation.write_text(continuation_source)
    source_inputs = P.Inputs()
    source_inputs.bind(child); source_inputs.bind(continuation)
    process_one = runner.process([str(Path(sys.executable).resolve()), "-I", "-S", "-B", str(child)],
                                 args.output, args.output / "permanent-reader")
    process_two = runner.process([str(Path(sys.executable).resolve()), "-I", "-S", "-B", str(continuation)],
                                 args.output, args.output / "parent-continuation")
    need(P.parse((args.output / "permanent-reader/stdout").read_bytes())["permanent_child_hook_active"] is True,
         "the child kept its permanent source-only audit hook")
    need(P.parse((args.output / "parent-continuation/stdout").read_bytes())[
         "separate_source_child_started_after_audit_reader"] is True, "caller remains able to start its later source process")
    refusals = []
    def reject(name, action):
        try:
            action()
        except (ValueError, FileNotFoundError) as error:
            refusals.append(dict(name=name, exception=type(error).__name__, message=str(error), rejected=True))
        else:
            raise ValueError("refusal control was accepted: " + name)
    f = args.output / "input.bin"; f.write_bytes(b"original entire physical input\n")
    symlink = args.output / "linked-input.bin"; symlink.symlink_to(f)
    reject("symlink alias", lambda: P.Inputs().bind(symlink))
    hardlink = args.output / "hardlink-input.bin"; os.link(f, hardlink)
    reject("hardlinked original", lambda: P.Inputs().bind(f))
    reject("hardlinked alias", lambda: P.Inputs().bind(hardlink))
    hardlink.unlink()
    reject("wrong whole-file hash", lambda: P.Inputs().bind(f, "0" * 64))
    observed = P.Inputs(); observed.bind(f)
    f.write_bytes(b"changed entire physical input!\n")
    reject("changed bytes after first read", observed.recheck)
    fresh = P.Inputs(); fresh.bind(f)
    f.chmod(0o600)
    reject("changed mode after first read", fresh.recheck)
    reject("duplicate JSON field", lambda: P.parse(b'{"source":1,"source":2}'))
    reject("nonfinite JSON value", lambda: P.parse(b'{"source":NaN}'))
    reject("missing original physical source", lambda: P.Inputs().bind(args.output / "absent"))
    rejected_consumer_lock = None
    if args.reject_cold_consumer is not None:
        prior = args.reject_cold_consumer.resolve(strict=True)
        prior_raw = inputs.bind(prior / "inputs.json")
        reject("previous unordered final cold-consumer lock", lambda: P.backend(P.Inputs(), prior))
        rejected_consumer_lock = dict(path=str(prior / "inputs.json"), bytes=len(prior_raw),
                                     sha256=sha(prior_raw), rejected=True)
    rejected_previous_source_lock = None
    if args.reject_previous_source_consumer is not None:
        previous = args.reject_previous_source_consumer.resolve(strict=True)
        previous_raw = inputs.bind(previous / "inputs.json")
        reject("previous complete 8c source cold-consumer lock", lambda: P.backend(P.Inputs(), previous))
        rejected_previous_source_lock = dict(path=str(previous / "inputs.json"), bytes=len(previous_raw),
                                             sha256=sha(previous_raw), rejected=True)
    rejected_entry_source_lock = None
    if args.reject_entry_source_consumer is not None:
        previous_entry = args.reject_entry_source_consumer.resolve(strict=True)
        previous_entry_raw = inputs.bind(previous_entry / "inputs.json")
        reject("previous complete BF entry source cold-consumer lock", lambda: P.backend(P.Inputs(), previous_entry))
        rejected_entry_source_lock = dict(path=str(previous_entry / "inputs.json"), bytes=len(previous_entry_raw),
                                          sha256=sha(previous_entry_raw), rejected=True)
    inputs.recheck(); source_inputs.recheck()
    report = dict(schema="heptatorch.final3485.profile-helper-controls.v1",
        status="PASS_PHYSICAL_INPUT_REFUSALS_AND_SOURCE_PROCESS_ISOLATION_ONLY",
        profile_implementation_sha256=sha((package / "profile.py").read_bytes()),
        source_process_runner_sha256=P.RUNNER_SHA, refusals=refusals, refusal_count=len(refusals),
        original_source_processes=[process_one, process_two], complete_checker_inputs=inputs.records,
        checker_inputs_unchanged=True, child_sources=source_inputs.records, child_sources_unchanged=True,
        complete_actual_backend_files=backend_files,
        rejected_complete_consumer_lock=rejected_consumer_lock,
        rejected_previous_source_consumer_lock=rejected_previous_source_lock,
        rejected_entry_source_consumer_lock=rejected_entry_source_lock,
        metadata_recipe_syntax_control=recipe_syntax,
        permanent_source_audit_hook_enforced_in_child=True, subsequent_parent_source_child_started=True,
        actual_final_cold_pair_reader_executed=False, native_artifacts_admitted=False,
        original35_numerically_qualified=False, full_pytorch_rewrite_complete=False)
    raw = P.encoded(report)
    path = args.output / "report.json"; path.write_bytes(raw)
    need(path.read_bytes() == raw, "entire helper-control report readback")
    print(json.dumps(dict(status=report["status"], refusals=len(refusals), source_processes=2,
                         report=dict(bytes=len(raw), sha256=sha(raw))), sort_keys=True))

if __name__ == "__main__":
    main()

