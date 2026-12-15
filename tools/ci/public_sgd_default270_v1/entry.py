#!/usr/bin/env python3
"""Execute a separate270 migration through the real same-run2090 admission.

Required predecessors are the existing complete original270 and owned-SGD
preparers. This entry keeps their namespaces and source contracts unchanged.
Only three default mathematical consumers receive a new state API.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
SOURCE = "aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df"
INHERITED = "tests/successor2090_inherited270_v1"
OWNED = "tests/successor2090_owned_sgd_v1"


def need(value, rule):
    if not value:
        raise AssertionError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def identity(state):
    return [state.st_dev, state.st_ino, state.st_size, state.st_mode,
            state.st_nlink, state.st_mtime_ns, state.st_ctime_ns]


def stable(path, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical ordinary source " + str(path))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link ordinary complete input")
    fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
    try:
        need(identity(os.fstat(fd)) == identity(before), "same opened source")
        parts = []
        while True:
            part = os.read(fd, 1 << 20)
            if not part:
                break
            parts.append(part)
        need(identity(os.fstat(fd)) == identity(before), "whole input through EOF")
    finally:
        os.close(fd)
    raw = b"".join(parts)
    need(len(raw) == before.st_size and identity(path.lstat()) == identity(before),
         "full unchanged pathname identity")
    result = dict(pin(raw), path=str(path), physical=identity(before))
    if expected is not None:
        wanted = {"sha256": expected} if isinstance(expected, str) else expected
        need(all(result[key] == value for key, value in wanted.items()), "whole fixed input " + str(path))
    return raw, result


def put(path, raw, mode=0o644):
    path = Path(path).absolute()
    need(path.parent.resolve(strict=True) == path.parent, "canonical output parent")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    try:
        os.fchmod(fd, mode)
        at = 0
        while at < len(raw):
            count = os.write(fd, raw[at:])
            need(count > 0, "whole exclusive output")
            at += count
        os.fsync(fd)
    finally:
        os.close(fd)
    check, result = stable(path)
    need(check == raw, "full exclusive output reread")
    return result


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def load(path, name, expected):
    raw, _ = stable(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    need(name not in sys.modules, "no cached alternate module " + name)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def source_contract(expected):
    raw, own = stable(HERE / "source-contract.json", expected)
    table = json.loads(raw)
    need(table["schema"] == "heptatorch.public-state.default270-source.v1"
         and table["candidate_source_sha256"] == SOURCE
         and table["scope"] == dict(original_cases=270, unchanged_consumers=267,
             migrated_SGD_consumers=3, original_steps_each=6,
             original_SGD_numeric_queries=21, original_SGD_numeric_values=63,
             original_refusals=14, legacy_frames=281, Version_exceptions_allowed=0),
         "complete explicit migration scope; no altered old283 result")
    need("source-contract.json" not in table["files"], "noncircular complete source contract")
    observed = set()
    for path in HERE.rglob("*"):
        state = path.lstat()
        need(not stat.S_ISLNK(state.st_mode), "no source aliases")
        if stat.S_ISDIR(state.st_mode):
            continue
        need(stat.S_ISREG(state.st_mode) and state.st_nlink == 1,
             "no hidden source specials or hardlinks")
        observed.add(path.relative_to(HERE).as_posix())
    need(observed == set(table["files"]) | {"source-contract.json"}, "entire fixed adapter population")
    records = {str(HERE / "source-contract.json"): own}
    for name, wanted in table["files"].items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts and relative.as_posix() == name,
             "fixed ordinary source name")
        data, current = stable(HERE / relative, wanted)
        if relative.suffix == ".py":
            ast.parse(data, filename=str(HERE / relative))
        records[str(HERE / relative)] = current
    return table, records


def copy_archive(parent, output, run_body, tracked):
    need(not output.exists() and output.parent.resolve(strict=True) == output.parent,
         "new separate derived archive, original untouched")
    output.mkdir()
    copied = {}
    for path in sorted(parent.rglob("*")):
        relative = path.relative_to(parent)
        state = path.lstat()
        need(not stat.S_ISLNK(state.st_mode), "no archive source aliases")
        if stat.S_ISDIR(state.st_mode):
            (output / relative).mkdir(exist_ok=False)
            continue
        need(stat.S_ISREG(state.st_mode) and state.st_nlink == 1, "whole ordinary original archive source")
        original, physical = stable(path)
        tracked[str(path)] = physical
        body = run_body if relative.as_posix() == "run.py" else original
        copied[relative.as_posix()] = put(output / relative, body, stat.S_IMODE(state.st_mode))
    need("run.py" in copied, "actual derived runner materialized")
    return copied


def same_authority(inherited, owned, repository, directory):
    keys = ("state", "repository", "formal_source", "first", "second", "pair_path", "source",
            "actual_elf", "complete_receipts", "functions", "units_per_build",
            "dual_compile_link_processes", "complete_artifacts")
    need(all(inherited[key] == owned[key] for key in keys),
         "both original preparers bind the same entire actual SOURCE and two cold builds")
    need(inherited["state"] == "BOUND_FROM_COMPLETE_SAME_RUN_2090_SOURCE_AND_DUAL_COLD"
         and inherited["source"]["sha256"] == SOURCE
         and inherited["functions"] == 2090 and inherited["units_per_build"] == 38
         and inherited["dual_compile_link_processes"] == 78 and inherited["complete_artifacts"] == 120
         and Path(inherited["repository"]) == repository
         and Path(inherited["first"]) / "native" == directory
         and owned["Version_exceptions_allowed"] == 0,
         "same-run actual2090 activation, no previous image qualification")
    return {key: inherited[key] for key in keys}


def owned_role_admission(package, bodies, inputs):
    # This is the original complete thirteen-role predicate, with2090 supplied
    # by the already verified whole same-run inherited admission. It avoids
    # impersonating the cold Python inside this real Torch process.
    roles = inputs.json(package / "owner-role-source.json")
    names = ("private_hold", "public_hold", "public_hold_release", "public_saved", "saved_public_release",
             "saved_release", "so_saved_live", "native_softmin_protocol_public_count",
             "rankn_previous_public_node", "drop_tensor", "public_node", "graph_collect", "tensor_row_release")
    need(roles["schema"] == "heptatorch.owned-sgd.complete-current-public-owner-roles.v1"
         and roles["source"]["sha256"] == SOURCE and roles["functions"] == 2090
         and set(roles["roles"]) == set(names), "all current public-release source roles")
    for name in names:
        wanted = roles["roles"][name]
        need(set(wanted) == {"bytes", "sha256", "git_blob_sha1", "text"}
             and bodies[name] == wanted["text"].encode()
             and pin(bodies[name]) == {key: wanted[key] for key in ("bytes", "sha256", "git_blob_sha1")},
             "entire actual current Owner/public lifetime body " + name)
    return dict(functions=2090, whole_roles=list(names), source_sha256=SOURCE,
                complete_same_run_admission_reused=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--build-directory", type=Path, required=True)
    parser.add_argument("--expected-build-sha256", required=True)
    parser.add_argument("--expected-inherited-contract-sha256", required=True)
    parser.add_argument("--expected-owned-contract-sha256", required=True)
    parser.add_argument("--expected-contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    need(__debug__ and not sys.flags.optimize and sys.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), "unchanged actual CPython3.12 Torch process with assertions")
    repository = args.repository.absolute()
    directory = args.build_directory.absolute()
    output = args.output.absolute()
    need(repository.resolve(strict=True) == repository and directory.resolve(strict=True) == directory,
         "actual canonical repository and complete first native build")
    need(output.parent.resolve(strict=True) == output.parent and not output.exists()
         and not output.is_symlink() and not output.is_relative_to(repository),
         "independent new full-record output")
    need(shutil.disk_usage(output.parent).free >= 512 << 20, "original full-record free-space floor")
    need(not any(name in sys.modules for name in
                 ("common", "binding", "admission2090", "record_io", "owned_plan", "prepare", "wire", "transport")),
         "fresh process for the exact frozen module identities")
    output.mkdir()
    report = dict(schema="heptatorch.public-state.default270-entry.v1", status="RUNNING",
        actual_orig_argv=list(sys.orig_argv), actual_argv=list(sys.argv),
        prepare_only=args.prepare_only, source_sha256=SOURCE,
        old_public_state283="PRESERVED_HISTORICAL_DIFFERENT_API",
        Version_exceptions_allowed=0, original_cases=270, migrated_SGD_consumers=3,
        default_runtime_changed=False, all35_qualification=False,
        actual_new_native_and_Torch=None)
    tracked = {}
    before_path, before_argv = sys.path[:], sys.argv[:]
    legacy_inputs = owned_inputs = None
    failure = None
    code = 1
    original_source_admission = None
    prepared_module = None
    try:
        own_table, tracked = source_contract(args.expected_contract_sha256)
        inherited = repository / INHERITED
        owned = repository / OWNED
        old_contract_raw, original_contract_record = stable(
            inherited / "source-contract.json", args.expected_inherited_contract_sha256)
        old_contract = json.loads(old_contract_raw)
        tracked[str(inherited / "source-contract.json")] = original_contract_record
        owned_contract_raw, owned_contract_record = stable(
            owned / "source-contract.json", args.expected_owned_contract_sha256)
        owned_table = json.loads(owned_contract_raw)
        tracked[str(owned / "source-contract.json")] = owned_contract_record
        sys.path[:0] = [str(inherited), str(repository / "tests")]
        original_gate = load(inherited / "qualify270.py", "public_state_parent270_gate",
                             old_contract["runtime_files"]["qualify270.py"])
        need(original_gate.ROOT == repository and original_gate.HERE == inherited,
             "the exact unchanged inherited270 source namespace")
        legacy_inputs = original_gate.Inputs()
        need(original_gate.contract(args.expected_inherited_contract_sha256, legacy_inputs) == old_contract,
             "all ten generated inherited files and every original repository input")
        parent = load(inherited / "current270.py", "public_state_parent270_adapter",
                      old_contract["runtime_files"]["current270.py"])
        need(parent.ROOT == repository, "actual original inherited adapter repository")
        built, bodies = parent.bind_build(directory, args.expected_build_sha256, legacy_inputs)
        need(built["source_sha256"] == SOURCE and built["functions"] == len(bodies) == 2090
             and built["units_planned"] == len(built["units"]) == 38,
             "complete same-run SOURCE, two38-object builds, all120 artifacts and full ancestry")
        bound270 = json.loads(legacy_inputs.bind(inherited / "candidate-binding.json"))
        bound_owned_raw, bound_owned_record = stable(owned / "candidate-binding.json")
        bound_owned = json.loads(bound_owned_raw)
        authority = same_authority(bound270, bound_owned, repository, directory)
        need(built["native_sha256"] == authority["actual_elf"]["sha256"]
             and built["native_bytes"] == authority["actual_elf"]["bytes"],
             "actual image derived from this complete pair, no old diagnostic image")
        sys.path[:0] = [str(HERE), str(owned)]
        common = load(owned / "common.py", "common", owned_table["runtime_files"]["common.py"])
        need(common.ROOT == repository and common.HERE == owned and common.SOURCE == SOURCE
             and common.IMAGE == built["native_sha256"] and common.IMAGE_BYTES == built["native_bytes"],
             "the complete independently prepared owned support has the same current image")
        record_io = load(owned / "record_io.py", "record_io", owned_table["runtime_files"]["record_io.py"])
        owned_inputs = record_io.Inputs()
        own_admission = load(owned / "admission.py", "public_state_parent_owned_admission",
                             owned_table["runtime_files"]["admission.py"])
        need(own_admission.contract(args.expected_owned_contract_sha256, owned_inputs) == owned_table,
             "all45 owned files, original24/288 recipe origins and complete repository sources")
        owned_inputs.bind(owned / "candidate-binding.json", pin(bound_owned_raw))
        role_proof = owned_role_admission(owned, bodies, owned_inputs)
        helper = load(HERE / "archive_adapter.py", "archive_adapter", own_table["files"]["archive_adapter.py"])
        first_proof = json.loads(stable(HERE / "ancestry/first-oracle-derivation.json",
                                        own_table["files"]["ancestry/first-oracle-derivation.json"])[0])
        original_oracle = stable(HERE / "ancestry/pytorch_oracle.parent.py",
                                own_table["files"]["ancestry/pytorch_oracle.parent.py"])[0]
        first_oracle = stable(HERE / "ancestry/pytorch_oracle.first.py",
                             own_table["files"]["ancestry/pytorch_oracle.first.py"])[0]
        candidate, oracle_inverse = helper.derive_oracle(original_oracle, first_oracle, first_proof)
        archive = parent.restore_current270(repository, output / "original-archive", legacy_inputs)
        raw_run, original_run_record = stable(archive / "run.py")
        need(raw_run == stable(HERE / "ancestry/run.py", own_table["files"]["ancestry/run.py"])[0],
             "entire archive runner equals the frozen whole ancestor")
        run_body, run_inverse = helper.derive_runner(raw_run)
        physical_parent = stable(HERE / "ancestry/admission270.py",
                                 own_table["files"]["ancestry/admission270.py"])[0]
        physical, physical_inverse = helper.derive_reader(physical_parent)
        copied = copy_archive(archive, output / "derived-archive", run_body, tracked)
        put(output / "derived-archive/admission_public270.py", physical)
        put(output / "derived-archive/pytorch_oracle.public-state.py", candidate)
        _, old_profile = parent.make_bindings(archive, directory, args.expected_build_sha256, legacy_inputs)
        prepared_module = sys.modules["prepare"]
        original_source_admission = prepared_module.source_admission

        def migrated_source_admission(actual_repository):
            raw, overlay, old = original_source_admission(actual_repository)
            need(raw == original_oracle, "original source admission and all11 provenance source bytes")
            proof = dict(schema="heptatorch.current270.public-state-source-admission.v1",
                original_source_admission=old, candidate_source=pin(candidate),
                whole_original_inverse=oracle_inverse, original_Torch_provenance_setup_modified=False,
                original_numerical_comparison_modified=False, original_optimizer_arithmetic_modified=False,
                original_case_count=270, unchanged_consumers=267, migrated_consumers=3,
                complete_original_four_transport_comparators_unchanged=True,
                native_executed=False, Torch_executed=False)
            return candidate, overlay, proof

        prepared_module.source_admission = migrated_source_admission
        derivation = dict(oracle=oracle_inverse, runner=run_inverse, physical_reader=physical_inverse,
            full_original_archive_separately_retained=True, derived_archive=copied,
            original_complete_270_current_binding=old_profile,
            runtime_rebindings=["prepare.owner_module", "prepare.admission_module", "prepare.source_admission"],
            truthful_physical_oracle_path=True, sys_orig_argv_unchanged=True)
        put(output / "whole-source-derivation.json", encode(derivation))
        report.update(authority=authority, inherited_contract=pin(old_contract_raw),
            owned_contract=pin(owned_contract_raw), owned_release_roles=role_proof,
            same_run_admission_before=built, derived_oracle=pin(candidate),
            derived_runner=pin(run_body), derived_physical_reader=pin(physical))
        if args.prepare_only:
            code = 0
            report["status"] = "PASS_PUBLIC_STATE270_PREPARATION_ONLY"
        else:
            sys.path.insert(0, str(output / "derived-archive"))
            runner = load(output / "derived-archive/run.py", "public_state_actual_derived270_runner", pin(run_body))
            group = output / "execution"
            sys.argv = [str(output / "derived-archive/run.py"), "--repository", str(repository),
                "--binary", str(directory / "heptatorch"), "--source", str(directory / "runtime.hepta"),
                "--build-directory", str(directory), "--output", str(group),
                "--expected-source-sha256", built["source_sha256"],
                "--expected-native-sha256", built["native_sha256"],
                "--expected-build-sha256", args.expected_build_sha256]
            result = runner.main()
            need(result == 0, "all270 original mathematical comparisons actually succeeded")
            reader = load(output / "derived-archive/admission_public270.py",
                          "public_state_actual_physical270_reader", pin(physical))
            actual = json.loads(legacy_inputs.bind(group / "report.json"))
            verification = reader.qualify_public270(actual, args.expected_build_sha256, group,
                legacy_inputs, directory / "heptatorch", output / "pure")
            need(verification["cases"] == 270 and verification["migrated_SGD_consumers"] == 3
                 and verification["unchanged_consumers"] == 267 and verification["refusal_pairs"] == 14
                 and verification["oracle_provenance_checks"] == 11
                 and verification["original_SGD_compared_values"] == 63
                 and verification["Version_exceptions_allowed"] == 0,
                 "all actual math, original267 physical transports and3 whole owned replays")
            report.update(status="PASS_CURRENT270_WITH_THREE_REAL_PUBLIC_STATE_CONSUMERS",
                          physical_readback=verification, actual_new_native_and_Torch=True)
            code = 0
        need(parent.bind_build(directory, args.expected_build_sha256, legacy_inputs)[0] == built,
             "whole SOURCE and both cold builds unchanged after actual consumers and pure")
        need(original_gate.contract(args.expected_inherited_contract_sha256, legacy_inputs) == old_contract,
             "all original inherited sources unchanged")
        need(own_admission.contract(args.expected_owned_contract_sha256, owned_inputs) == owned_table,
             "all original owned sources and thirteen Owner roles unchanged")
        need(owned_role_admission(owned, bodies, owned_inputs) == role_proof, "whole current source roles unchanged")
        need(source_contract(args.expected_contract_sha256)[0] == own_table, "all new source bytes unchanged")
    except BaseException as caught:
        failure = dict(type=type(caught).__name__, message=str(caught), traceback=traceback.format_exc())
        report.update(status="FAIL", error=failure)
        traceback.print_exc(file=sys.stderr)
        code = 1
    finally:
        if prepared_module is not None and original_source_admission is not None:
            prepared_module.source_admission = original_source_admission
        sys.argv, sys.path[:] = before_argv, before_path
        changed = []
        for name, expected in tracked.items():
            try:
                if stable(name)[1] != expected:
                    changed.append(name)
            except BaseException:
                changed.append(name)
        legacy_changed = legacy_inputs.recheck() if legacy_inputs is not None else []
        owned_changed = owned_inputs.recheck() if owned_inputs is not None else []
        if changed or legacy_changed or owned_changed:
            report["status"] = "FAIL"
            code = 1
        report.update(error=failure, inputs=tracked, changed_inputs=changed,
            inherited_inputs=legacy_inputs.records if legacy_inputs is not None else {},
            inherited_changed=legacy_changed, owned_inputs=owned_inputs.records if owned_inputs is not None else {},
            owned_changed=owned_changed, all_partial_outputs_preserved=True,
            actual_old_run64866_replayed=False)
        put(output / "qualification.json", encode(report))
        print(json.dumps({key: report.get(key) for key in
            ("schema", "status", "prepare_only", "error", "original_cases", "migrated_SGD_consumers",
             "Version_exceptions_allowed", "actual_new_native_and_Torch")}, sort_keys=True), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
