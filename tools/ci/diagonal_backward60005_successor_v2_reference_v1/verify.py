#!/usr/bin/env python3
"""Bind exact reference-only sources and independently read complete Torch capture."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys

BASE = "tools/ci/diagonal_backward60005_successor_v2_reference_v1"
PACKAGE = "tests/rankn_diagonal_backward60005_successor_v2_reference_v1"
WORKFLOW = ".github/workflows/diagonal-backward60005-successor-v2-reference.yml"
REFERENCE_LOCK = "d84918604111e6de00bd541ef630f97623b7d1e9edb085fb41fe3a36dde0499a"
SUPPORT = "411b38807ded0ba90230a6db9f6f162f6c3da2d232ad921053a44f1e2a0a45b2"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def unique(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, "no duplicate JSON key")
        value[key] = item
    return value


def document(raw):
    return json.loads(raw, object_pairs_hook=unique,
        parse_constant=lambda x: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def physical(st):
    return [st.st_dev, st.st_ino, st.st_mode, st.st_nlink,
            st.st_size, st.st_mtime_ns, st.st_ctime_ns]


def read(path):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "ordinary canonical single-link source")
    with path.open("rb") as stream:
        need(physical(os.fstat(stream.fileno())) == physical(before), "same opened source")
        raw = stream.read()
        need(physical(os.fstat(stream.fileno())) == physical(before), "stable full source fd")
    need(physical(path.lstat()) == physical(before) and len(raw) == before.st_size,
         "stable whole pathname and source")
    return raw, dict(bytes=len(raw), sha256=sha(raw), git_blob_sha1=git(raw),
                     physical=physical(before))


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with Path(path).open("xb") as stream:
        os.fchmod(stream.fileno(), 0o644)
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    return dict(bytes=len(raw), sha256=sha(raw))


def load(path, name, raw):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def relative(path):
    need(isinstance(path, str) and path and "\\" not in path, "ordinary source name")
    p = PurePosixPath(path)
    need(not p.is_absolute() and str(p) == path and ".." not in p.parts,
         "contained normalized source name")
    return path


def sources(root, contract_sha):
    contract_path = root / BASE / "source-lock.json"
    contract_raw, contract_info = read(contract_path)
    need(sha(contract_raw) == contract_sha, "explicit complete CI source contract")
    lock = document(contract_raw)
    need(lock["schema"] == "heptatorch.diagonal60005.reference-ci-sources.v1"
         and lock["template_head"] == "c857c971945ffac0905973e532a904eb1431fcd3"
         and lock["reference_source_lock"] == REFERENCE_LOCK
         and lock["native_execution"] is False and lock["actual_reference"] is None,
         "reference-only versioned contract")
    facts, bodies = {}, {}
    for name, wanted in sorted(lock["files"].items()):
        relative(name)
        raw, fact = read(root / name)
        need({key: fact[key] for key in ("bytes", "sha256", "git_blob_sha1")} == wanted,
             "complete fixed source identity: " + name)
        facts[name], bodies[name] = fact, raw
    need(PACKAGE + "/support.py" in bodies and sha(bodies[PACKAGE + "/support.py"]) == SUPPORT,
         "original complete independent source IO")
    need(Path(__file__).resolve() == root / BASE / "verify.py",
         "actual verifier under the declared repository")
    workflow, observed_workflow = read(root / WORKFLOW)
    facts[WORKFLOW], bodies[WORKFLOW] = observed_workflow, workflow
    facts[BASE + "/source-lock.json"], bodies[BASE + "/source-lock.json"] = contract_info, contract_raw
    return lock, facts, bodies


def before(args, root, lock, facts, bodies):
    out = args.output.absolute()
    need(out.parent.resolve(strict=True) == out.parent and not out.exists(),
         "new canonical source-only report")
    frozen = out.parent / "frozen-sources"
    need(not frozen.exists(), "new complete frozen source tree")
    frozen.mkdir()
    ast_names = []
    for name, raw in sorted(bodies.items()):
        if name.endswith(".py"):
            ast.parse(raw, filename=name)
            ast_names.append(name)
        if name.endswith(".json"):
            document(raw)
        target = frozen / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            os.fchmod(stream.fileno(), 0o644)
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        actual, actual_fact = read(target)
        need(actual == raw and stat.S_IMODE(actual_fact["physical"][2]) == 0o644,
             "entire independent frozen source")
    need(re.fullmatch("[0-9a-f]{40}", args.head) is not None
         and args.run_id.isdigit() and args.run_attempt.isdigit(),
         "actual GitHub invocation identifiers")
    result = dict(schema="heptatorch.diagonal60005.reference-ci-before.v1",
        status="PASS_EXACT_SOURCES_AND_PYTHON_AST_ONLY", repository=str(root),
        argv=sys.argv, orig_argv=sys.orig_argv, contract_sha256=args.contract_sha256,
        head=args.head, run_id=args.run_id, run_attempt=args.run_attempt,
        exact_contract_files=len(lock["files"]), all_files=len(facts),
        workflow_is_observed_trigger_source=True, inputs=facts,
        Python_AST=ast_names, frozen_sources=str(frozen),
        native_executed=False, Torch_executed=False, actual_reference=None,
        actual_comparison=None)
    save(out, result)
    print(json.dumps({key: result[key] for key in ("status", "exact_contract_files", "all_files",
        "head", "run_id", "run_attempt")}, sort_keys=True))


def after(args, root, lock, facts, bodies):
    first_raw, first_fact = read(args.before.resolve(strict=True))
    first = document(first_raw)
    need(first["schema"] == "heptatorch.diagonal60005.reference-ci-before.v1"
         and first["status"] == "PASS_EXACT_SOURCES_AND_PYTHON_AST_ONLY"
         and first["repository"] == str(root) and first["contract_sha256"] == args.contract_sha256
         and first["inputs"] == facts, "all original sources and physical identities unchanged")
    for key in ("head", "run_id", "run_attempt"):
        need(first[key] == getattr(args, key), "same actual workflow invocation")
    work = args.before.resolve(strict=True).parent
    support = load(root / PACKAGE / "support.py", "narrow_reference_ci_original_io",
                   bodies[PACKAGE + "/support.py"])
    inp = support.Inputs()
    for name, raw in bodies.items():
        need(inp.read(root / name) == raw, "entire checked runtime source")
    frozen = Path(first["frozen_sources"])
    need(frozen == work / "frozen-sources", "own exact frozen tree")
    frozen_files = support.census(frozen)
    need(set(frozen_files) == set(bodies), "complete frozen source set without aliases or extras")
    for name, raw in bodies.items():
        need(inp.read(frozen / name) == raw, "full unchanged retained source body")
    stage = work / "reference-repository"
    prepared = document(inp.read(stage / "prepared-reference.json"))
    ref_lock = document(bodies[PACKAGE + "/reference-source-lock.json"])
    installed_names = {PACKAGE + "/" + name for name in ref_lock["local"]}
    installed_names.update(ref_lock["repository"])
    installed_names.add(PACKAGE + "/reference-source-lock.json")
    need(prepared["schema"] == "heptatorch.diagonal-backward60005.reference-staging.v1"
         and prepared["status"] == "PASS_EXACT_REFERENCE_SOURCES_ONLY"
         and prepared["repository"] == str(stage)
         and prepared["source_lock_sha256"] == REFERENCE_LOCK
         and set(prepared["installed"]) == installed_names and len(installed_names) == 22,
         "the complete original exact22 staging result")
    stage_files = support.census(stage)
    need(set(stage_files) == installed_names | {"prepared-reference.json"},
         "the complete staged tree with original report")
    for name, fact in prepared["installed"].items():
        raw = inp.read(stage / name, fact)
        need(raw == bodies[name] and inp.rows[str(stage / name)] == fact,
             "all staged bytes and original seven-word identities")
    need(set(prepared["source_inputs"]) == {str(root / name) for name in installed_names},
         "all22 actual original staging sources")
    for path, fact in prepared["source_inputs"].items():
        inp.read(path, fact)
        need(inp.rows[path] == fact, "original staging-source physical identity")
    case_source = stage / PACKAGE / "cases.py"
    cases = load(case_source, "narrow_reference_ci_cases", inp.read(case_source))
    public_source = stage / PACKAGE / "public_arguments.py"
    public = load(public_source, "slice_reference_ci_public_arguments", inp.read(public_source))
    reader_source = stage / PACKAGE / "compare_reference.py"
    reader = load(reader_source, "narrow_reference_ci_original_complete_custody",
                  inp.read(reader_source))
    rows, report = reader.reference(work / "capture", stage, REFERENCE_LOCK, inp, support, cases)
    expected = cases.cases()
    counts = dict(recipes=len(expected), lifecycles=0, snapshots=0, fields=0,
                  captured=0, captured_exceptions=0, argument_observations=0)
    need(len(expected) == 132 and len(rows) == 264, "the full frozen132 and both release orders")
    for index, row in enumerate(rows):
        need(row["input"] == expected[index // 2]
             and row["input_sha256"] == cases.digest(expected[index // 2])
             and row["release_order"] == cases.RELEASE_ORDERS[index % 2],
             "entire unchanged original recipe and release order")
        need(row["status"] in ("captured", "exception"), "unmodified actual row outcome")
        counts["lifecycles"] += 1
        counts["captured" if row["status"] == "captured" else "captured_exceptions"] += 1
        actual_snapshots = actual_fields = 0
        for event in row["observations"]:
            need(set(event) == {"stage", "snapshots", "identities"}
                 and set(event["snapshots"]) == set(event["identities"]),
                 "complete actual snapshots and identity association")
            for name, value in event["snapshots"].items():
                need(set(value) == set(cases.FIELDS), "all17 raw observed fields, without rewriting")
                identity = event["identities"][name]
                need(set(identity) == {"python_object", "storage_data_ptr", "storage_bytes"}
                     and all(type(v) is int and v >= 0 for v in identity.values()),
                     "actual Python object identity and public storage pointer/length observations")
                actual_snapshots += 1
                actual_fields += len(value)
        need(row["snapshots"] == actual_snapshots and row["fields"] == actual_fields,
             "counts recomputed from every complete raw snapshot")
        if row["status"] == "captured":
            need([event["stage"] for event in row["observations"]] ==
                 ["source-created", "copied", "source-mutated", "output-mutated", "survivor"]
                 and actual_snapshots == 8 and actual_fields == 136,
                 "complete captured lifecycle population")
            need(type(row["first_public_object_released"]) is bool
                 and type(row["all_public_objects_released"]) is bool,
                 "actual release observations, not replacement expected values")
            need(len(row["errors"]) == len(public.recipes(row["input"]))
                 and [x["input"] for x in row["errors"]] == public.recipes(row["input"]),
                 "every original ordinary public argument observation")
        else:
            need(all(isinstance(row[name], str) for name in
                 ("exception_type", "message", "traceback")), "complete actual unexpected exception")
        need(row["operator_schema"] == public.OPERATOR_SCHEMA, "same actual declared public operator")
        for observed in row["errors"]:
            need(observed["status"] in ("error", "returned"), "actual argument outcome")
            need(type(observed["live_tensors_unchanged"]) is bool
                 and all(re.fullmatch("[0-9a-f]{64}", observed[key]) for key in
                         ("live_before_sha256", "live_after_sha256")), "original public live-tensor digest observations")
            if observed["status"] == "error":
                need(isinstance(observed["exception_type"], str)
                     and isinstance(observed["message"], str), "original exception class and message")
            else:
                need(set(observed["snapshot"]) == set(cases.FIELDS), "whole unexpected returned Tensor")
        counts["argument_observations"] += len(row["errors"])
        counts["snapshots"] += actual_snapshots
        counts["fields"] += actual_fields
    need(report["snapshots"] == counts["snapshots"] and report["fields"] == counts["fields"]
         and report["captured_exceptions"] == counts["captured_exceptions"],
         "raw rows agree with the complete original producer report")
    need(report["operator_schema"] == public.OPERATOR_SCHEMA
         and report["coverage"]["public_arguments"] == public.coverage(expected),
         "complete public-argument population including explicit rank65 domain observations")
    evidence = work / "evidence"
    preparation = document(inp.read(evidence / "private-prepare.json"))
    copy_raw = inp.read(evidence / "copied-environment.json")
    need(preparation["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
         and preparation["preparation_only"] is True and preparation["torch_executed"] is False
         and preparation["native_executed"] is False
         and preparation["copied_manifest_sha256"] == support.sha(copy_raw)
         and all(preparation[key] == value for key, value in report["environment_before"].items()),
         "the same complete private-prefix preparation and original wheel custody")
    proc = document(inp.read(evidence / "private-prepare.process.json"))
    out = inp.read(evidence / "private-prepare.stdout")
    err = inp.read(evidence / "private-prepare.stderr")
    prefix = work / "private-reference"
    need(proc["started"] and proc["exit_code"] == 0 and not proc["timed_out"]
         and proc["stdout_EOF"] and proc["stderr_EOF"] and not err
         and proc["stdout_bytes"] == len(out) and proc["stdout_sha256"] == support.sha(out)
         and proc["stderr_bytes"] == 0 and proc["stderr_sha256"] == support.sha(err)
         and proc["producer_sha256"] == support.sha(bodies["tools/strict_private_reference_v1/prepare.py"])
         and proc["copied_manifest_sha256"] == support.sha(copy_raw)
         and document(out) == preparation, "entire actual private-copy verifier process and both streams")
    need(len(proc["argv"]) == 9 and proc["argv"][:4] ==
         [str(prefix / "bin/python3.12"), "-I", "-B", "-c"]
         and proc["argv"][5:] == [str(prefix),
             str(root / "tests/rankn_float_copysign_v1/reference_environment.py"),
             str(evidence / "copied-environment.json"), str(evidence / "private-prepare.json")],
         "real independent Python prefix and original copy verification arguments")
    dependency_before = document(inp.read(evidence / "reference-import-before.json"))
    dependency_after = document(inp.read(evidence / "reference-import-after.json"))
    oracle_before = document(inp.read(evidence / "oracle-before.json"))
    oracle_after = document(inp.read(evidence / "oracle-after.json"))
    need(dependency_before == dependency_after
         and dependency_before["status"] == "PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT",
         "the entire original dependency import verification before and after")
    need(oracle_before == oracle_after
         and oracle_before["status"] == "PASS_PINNED_TORCH_ORACLE_IDENTITY"
         and oracle_before["immutable_installed_members"] == 12567,
         "the original full installed official member predicate before and after")
    # Source/readback check only: the reference() call performs every original custody
    # predicate. This helper never executes its native comparison main() or Torch.
    inp.recheck()
    result = dict(schema="heptatorch.diagonal60005.reference-ci-after.v1",
        status="PASS_COMPLETE_ORIGINAL_CAPTURE_NOT_NATIVE_COMPARISON",
        head=args.head, run_id=args.run_id, run_attempt=args.run_attempt,
        counts=counts, planned_complete_fields=35904,
        official_observations_are_actual=True, raw17_fields_unchanged=True,
        whole12567_before_after=True, original900_second_supervisor=True,
        actual_reference_report=report, reference_rows_digests=[
            support.sha(json.dumps(row, sort_keys=True, separators=(",", ":")).encode())
            for row in rows],
        exact_contract_files=len(lock["files"]), all_source_files=len(facts),
        source_before=first_fact, all_inputs=inp.rows,
        native_executed=False, Torch_executed_by_this_reader=False,
        actual_native_comparison=None, derivative_qualified=False,
        declaration_qualified=False, Version_exceptions=0, byte_normalization=False)
    save(args.output.absolute(), result)
    print(json.dumps({key: result[key] for key in ("status", "head", "run_id", "run_attempt",
        "counts", "planned_complete_fields", "actual_native_comparison")}, sort_keys=True))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase", choices=("before", "after"))
    for name in ("repository", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    p.add_argument("--before", type=Path)
    for name in ("contract-sha256", "head", "run-id", "run-attempt"):
        p.add_argument("--" + name, required=True)
    args = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.version_info[:2] == (3, 12),
         "actual CPython3.12 -I -S -B without optimization")
    root = args.repository.resolve(strict=True)
    lock, facts, bodies = sources(root, args.contract_sha256)
    need(args.phase == "before" or args.before is not None, "after requires original before report")
    (before if args.phase == "before" else after)(args, root, lock, facts, bodies)


if __name__ == "__main__":
    main()
