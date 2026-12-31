#!/usr/bin/env python3
"""Materialize a genuine same-job current110/65/64 and original975 input binding.

No Torch or native computation is executed by this factory.  The original
numerical comparison remains a separate actual invocation with every case.
"""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

CHECKPOINT_PINS = {"adapters.py":{"bytes":8456,"sha256":"0a0d2fa1481bcb1074c62a1b5e27fd59cdcbd12ef1c8759e18e100e2ef247b7e"},"fixtures.py":{"bytes":5869,"sha256":"d1d180040861cae2b71ed565c3d3da88d144c823513a54aea7bc20508df892b3"},"runtime_support.py":{"bytes":4386,"sha256":"f3102692ddafbb354f1fe7467270d8dba621e334ace0347a66a94ccd9b5f8d94"},"native_compare.py":{"bytes":17640,"sha256":"df74340680692ba3257a5242404f0aa484f2a0d844472a62984eb12b6c6a6db6"},"current_build.py":{"bytes":5573,"sha256":"6324378b9dbda73e8faa3b653cab59b0ee3b88e0852a9173b5afb45a6d93dfa0"},"NUMERIC_ACTUAL_ADMISSION.py":{"bytes":19560,"sha256":"8dedd359a83d51926dcaae4b12608d922cc1dbdb71c446444bb31ac02b810c65"},"CURRENT_NATIVE_AUTHORITY.py":{"bytes":15940,"sha256":"193e934146d775727adead00866503d836ff595768c609a56dd79811f035e168"},"additional_protocol_body.py":{"bytes":3197,"sha256":"f532ebf56e8fa07c879d2402dfb1d35084f9b0dc0c5cb5c93a094c70b24c1553"},"additional_resources_body.py":{"bytes":2310,"sha256":"8857d2b74801f0975753d41349215a7cd0769caca7b0f7c2db31485da49ad27b"},"COMPLETE_ROUTE_RELATIONS.json":{"bytes":37023,"sha256":"6efddba341ec3389f7bf1d18de1811c4690bd90d646a4005ab7b630b9b32d56d"},"PRODUCER_BINDING.json":{"bytes":34043,"sha256":"7014298eb5d31647d0f433240af16ae52718c51f1882ea330bf534300c0c390b"},"ORIGINAL_INPUTS.json":{"bytes":13220,"sha256":"e5593371a489b34135e630fdeb4a664a6fb1c9eb5fe889121b875421a08e4f9f"}}
BRIDGE_PINS = {
    "CI_NATIVE975_AUTHORITY.py": {"bytes": 21386, "sha256": "09068d20ccc6e13903a466a568e7a455d6746f5d44016af13ffbef867b8c988a"},
    "CI_REFERENCE975_PROVENANCE.py": {"bytes": 15990, "sha256": "f33579d74bcb9dcb7926b98ea8ca8611a687b2bfa784076c117fb90a1edcb6ab"},
    "CI_ADMISSION.py": {"bytes": 34307, "sha256": "350e251a7856b08263b61aac5f04041e13a06dae4ee6ee518976f3ce448c76f0"},
}
REFERENCE_DRIVER = {"bytes": 33231, "sha256": "c45a7d8671a74809ca63fd761cf95d1625d5f78f0fc546c0f016a906d7760f23"}
REFERENCE_FACTORY = {"bytes": 48106, "sha256": "2d099b82d3cd52d3ae76f5d3dea91194358bae675b9012a5348cc081c057cfa1"}

def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def identity(st):
    return tuple(getattr(st, field) for field in (
        "st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns", "st_uid", "st_gid"))


def read(path, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "physical input without symlink components")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one regular input link")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        need(identity(os.fstat(fd)) == identity(before), "opened exact input")
        parts = []
        while True:
            part = os.read(fd, 1 << 20)
            if not part:
                break
            parts.append(part)
        raw = b"".join(parts)
        need(identity(os.fstat(fd)) == identity(before), "unchanged input during complete read")
    finally:
        os.close(fd)
    need(identity(path.lstat()) == identity(before) and len(raw) == before.st_size, "complete stable input EOF")
    if expected is not None:
        need(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")}, "full input pin: " + str(path))
    return raw



def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def parse(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, "duplicate native binding field")
            out[key] = value
        return out
    def invalid(value):
        raise ValueError("nonfinite native binding value: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid)


def module(raw, path, name, injected=None):
    ast.parse(raw, filename=str(path))
    value = types.ModuleType(name)
    value.__file__ = str(path)
    if injected:
        value.__dict__.update(injected)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def row3(row):
    need(type(row) is dict and {"path", "bytes", "sha256"} <= set(row), "complete physical input row")
    return {k: row[k] for k in ("path", "bytes", "sha256")}


def modify(before, old, new, label):
    need(before.count(old) == 1, "one whole native binding derivation site: " + label)
    at = before.index(old)
    after = before[:at] + new + before[at + len(old):]
    need(after[:at] + old + after[at + len(new):] == before, "whole native binding edit inverse")
    relation = {
        "label": label, "before": dict(**pin(before), whole_utf8=before.decode()),
        "after": dict(**pin(after), whole_utf8=after.decode()),
        "edits": [dict(offset=at, before=pin(before), after=pin(after),
                       removed=old.decode(), inserted=new.decode())],
        "complete_forward_reverse_equal": True,
    }
    return after, relation


def rewritten_sources(original):
    output = dict(original)
    relations = {}
    before = original["current_build.py"]
    site = b"def prepare(repository, controls, request, strict):\n"
    added = site + (
        '    if type(request) is dict and request.get("schema") == "heptatorch.logical-not.current-ci-native975-cold-endpoint.v1":\n'
        '        bridge = strict.module(Path(controls) / "CI_NATIVE975_AUTHORITY.py", "_native975_explicit_ci_authority")\n'
        '        return bridge.prepare(repository, controls, request, strict)\n').encode()
    output["current_build.py"], relations["current_build.py"] = modify(
        before, site, added, "explicit current CI branch; every historical build predicate remains")
    before = original["runtime_support.py"]
    site = b'    fixed = json.loads(fixed_raw)\n'
    added = site + (
        '    if fixed.get("schema") == "heptatorch.logical-not.ci-native975.reference-producers.v1":\n'
        '        authority = module(HERE / "CI_REFERENCE975_PROVENANCE.py", "_native975_actual_ci_reference_provenance")\n'
        '        return authority.producer_inputs(strict, fixed, HERE)\n').encode()
    output["runtime_support.py"], relations["runtime_support.py"] = modify(
        before, site, added, "explicit actual CI reference producer branch; complete historical branch retained")
    need({n for n in original if output[n] != original[n]} == {"current_build.py", "runtime_support.py"},
         "only two explicit source-interface branches before physical data binding")
    need(output["native_compare.py"] == original["native_compare.py"]
         and output["adapters.py"] == original["adapters.py"]
         and output["fixtures.py"] == original["fixtures.py"]
         and output["additional_protocol_body.py"] == original["additional_protocol_body.py"]
         and output["additional_resources_body.py"] == original["additional_resources_body.py"],
         "entire original aggregate, all cases and all numerical/Owner/protocol/resource algorithms")
    return output, relations


def declarations(args):
    need(all(getattr(args, name, None) is not None for name in (
        "repo", "head", "run_id", "attempt", "controls", "reference_report",
        "reference_bytes", "reference_sha256", "native_report", "machine_report")),
        "true current references, CI65 and all64 proof remain unbound")
    need(len(args.head) == 40 and all(c in "0123456789abcdef" for c in args.head)
         and args.run_id.isdecimal() and int(args.run_id) > 0
         and args.attempt.isdecimal() and int(args.attempt) > 0,
         "explicit current checkout/run/attempt")
    need(type(args.reference_bytes) is int and args.reference_bytes > 0
         and len(args.reference_sha256) == 64, "whole actual reference-pipeline report pin")


def derive(args, destination):
    declarations(args)
    destination = Path(destination)
    repo, controls = Path(args.repo), Path(args.controls)
    need(repo.is_absolute() and controls.is_absolute()
         and repo.resolve(strict=True) == repo and controls.resolve(strict=True) == controls
         and repo in controls.parents and destination.is_absolute()
         and destination.parent.resolve(strict=True) == destination.parent
         and not destination.exists() and repo not in destination.parents and destination not in repo.parents,
         "fresh isolated native inputs outside the entire fixed checkout")
    watched, versions = {}, {}
    def take(row):
        row = row3(row)
        p = Path(row["path"])
        before = identity(p.lstat())
        raw = read(p, row)
        after = identity(p.lstat())
        need(before == after and (row["path"] not in watched or watched[row["path"]] == row)
             and (row["path"] not in versions or versions[row["path"]] == after),
             "every complete native input has one stable version and byte identity")
        watched[row["path"]], versions[row["path"]] = row, after
        return raw
    def observe(path):
        path = Path(path)
        raw = read(path)
        row = dict(path=str(path), **pin(raw))
        need(take(row) == raw, "whole actual metadata observed twice")
        return row, raw
    bridges = {n: take(dict(path=str(controls / n), **p)) for n, p in BRIDGE_PINS.items()}
    B = module(bridges["CI_NATIVE975_AUTHORITY.py"], controls / "CI_NATIVE975_AUTHORITY.py",
               "_native975_full_ci_binding")
    P = module(bridges["CI_REFERENCE975_PROVENANCE.py"], controls / "CI_REFERENCE975_PROVENANCE.py",
               "_native975_original_reference_provenance")
    A = module(bridges["CI_ADMISSION.py"], controls / "CI_ADMISSION.py",
               "_native975_whole_ci_admission", {"need": need, "pin": pin, "enc": enc, "parse": parse, "Path": Path})
    package = repo / "runtime/current110"
    source_lock, actual_lock = A.ci_locks(observe, package, args.native_report, args.machine_report, args.head)
    admission = A.api_verify_ci_endpoint(take, source_lock, actual_lock)
    need(Path(actual_lock["cold"]["outer_report"]["path"]).parent.parent.name
         == "heptatorch-current110-" + args.run_id + "-" + args.attempt,
         "the actual native65 and machine stages belong to this live CI run")
    reference_row = dict(path=str(args.reference_report), bytes=args.reference_bytes,
                         sha256=args.reference_sha256)
    reference = parse(take(reference_row))
    need(reference["head"] == args.head and reference["run_id"] == args.run_id
         and reference["attempt"] == args.attempt
         and reference["status"] == "PASS_COMPLETE975_GENUINE_INDEPENDENT_TORCH_REFERENCES",
         "both true references belong to the same actual checkout/run/attempt")
    producer_report = parse(take(reference["reference_binding"]))
    source_plan_row = producer_report["files"]["SOURCE_PLAN.json"]
    source_plan = parse(take(source_plan_row))
    binding_root = Path(reference["reference_binding"]["path"]).parent
    first_stage = parse(take(reference["actual_references"]["original731"]["stage_report"]))
    other_stage = parse(take(reference["actual_references"]["additional244"]["stage_report"]))
    need(first_stage["actual_argv"][1:4] == other_stage["actual_argv"][1:4] == ["-I", "-S", "-B"]
         and first_stage["actual_argv"][4] == other_stage["actual_argv"][4],
         "both complete populations used the same original CI reference controller")
    driver_row = dict(path=first_stage["actual_argv"][4], **REFERENCE_DRIVER)
    factory_row = dict(path=producer_report["actual_argv"][4], **REFERENCE_FACTORY)
    producer = {
        "schema": P.SCHEMA, "root": str(binding_root / "reference-inputs"),
        "repository": str(binding_root / "reference-inputs/repository"),
        "report": row3(reference["reference_binding"]), "files": source_plan["files"],
        "bundle": row3(source_plan_row),
        "transport": row3(producer_report["files"]["COMPLETE92_SOURCE_RELATION.json"]),
        "ci_authority": {
            "head": args.head, "run_id": args.run_id, "attempt": args.attempt,
            "reference_pipeline": reference_row, "reference_driver": driver_row,
            "reference_factory": factory_row,
        },
    }
    environment = parse(take(reference["actual_environment_pipeline"]))
    bank = parse(take(environment["source_bank"]))
    need(bank["status"] == "PASS_EXACT123_INDEPENDENT_SOURCE_BANK_ONLY"
         and bank["all_target_files"] == len(bank["files"]) == 123
         and bank["all_complete_input_versions_unchanged"] is True,
         "complete same-run original92 plus recovered975 source bank")
    original = {}
    for name, expected in CHECKPOINT_PINS.items():
        row = row3(bank["files"]["checkpoint/source/" + name])
        need({k: row[k] for k in ("bytes", "sha256")} == expected,
             "entire original numerical checkpoint source: " + name)
        original[name] = take(row)
    strict = module(original["adapters.py"], bank["files"]["checkpoint/source/adapters.py"]["path"],
                    "_native975_original_strict_adapter")
    reference_fact, reference_inputs = P.verify(strict, producer, controls)
    for row in reference_inputs.values():
        take(row)
    output, relations = rewritten_sources(original)
    for name, value in (("PRODUCER_BINDING.json", producer),
                        ("ORIGINAL_INPUTS.json", {
                            n[len("repository/"):]: {k: r[k] for k in ("bytes", "sha256")}
                            for n, r in producer["files"].items() if n.startswith("repository/")})):
        need(name in original, "whole original declaration exists")
        output[name], relations[name] = modify(original[name], original[name], enc(value),
            "entire explicitly derived current CI data declaration: " + name)
    need(len(parse(output["ORIGINAL_INPUTS.json"])) == 85, "all85 original complete repository inputs")
    namespace = parse(take(environment["namespace"]))
    plan_raw = take(namespace["fixed_plan"])
    fixtures = module(original["fixtures.py"], bank["files"]["checkpoint/source/fixtures.py"]["path"],
                      "_native975_unchanged_full_fixed_fixtures")
    cases = fixtures.prepare(Path(producer["repository"]))
    need(enc(cases.plan) == plan_raw and len(cases.legacy) == 731 and len(cases.added) == 244
         and enc(cases.legacy) == take(producer["files"]["ORIGINAL731_FIXED_INPUT.json"])
         and enc(cases.added) == take(producer["files"]["ADDITIONAL244_PROJECTED_INPUT.json"]),
         "entire original731 and additive244 ordered case objects and every integer word")
    output["FIXED_PLAN.json"] = plan_raw
    index = parse(take(actual_lock["source_index"]))
    flat, copied = {}, {}
    for group, prefix in (("source82", "source82"), ("client14", "client14"),
                          ("canonical_client14", "canonical-client14")):
        for name, row in index[group].items():
            relative = prefix + "/" + name
            raw = take(row)
            flat[relative] = pin(raw)
            copied["candidate/" + relative] = raw
    need(len(copied) == len(flat) == 110, "all110 complete current physical source copies")
    projection = {
        "schema": B.SOURCE_SCHEMA, "status": B.SOURCE_STATUS, "actual_source": True, "unit_count": 64,
        "files": flat, "limits": source_lock["limits"], "canonical_source_index": actual_lock["source_index"],
        "canonical_source_binding": actual_lock["source_report"], "canonical_profile": source_lock["canonical_profile"],
        "copied_source_root": str(destination / "candidate"), "historical_H_source_index_fabricated": False,
        "native_qualification": None, "full_SOURCE_admission": None,
    }
    projection_raw = enc(projection)
    output["CI_SOURCE_PROJECTION.json"] = projection_raw
    projection_row = dict(path=str(destination / "comparison/CI_SOURCE_PROJECTION.json"), **pin(projection_raw))
    expected = {
        "schema": "heptatorch.logical-not.ci-native975.expected-source.v1",
        "files": flat, "limits": source_lock["limits"], "counts": source_lock["counts"],
        "runtime": flat["source82/tools/current_runtime/source/runtime.hepta"],
        "required_functions": source_lock["required_functions"],
        "actual_supervised_report": actual_lock["cold_report"],
        "ci_binding": {
            "schema": B.BINDING_SCHEMA, "head": args.head, "source_lock": source_lock,
            "actual_lock": actual_lock, "source_projection": projection_row,
            "copied_source_root": str(destination / "candidate"),
        },
    }
    output["EXPECTED_SOURCE.json"] = enc(expected)
    output.update(bridges)
    output["COMPLETE_CI_SOURCE_RELATIONS.json"] = enc({
        "schema": "heptatorch.logical-not.ci-native975.complete-source-adaptation.v1",
        "original_checkpoint_files": CHECKPOINT_PINS,
        "all_four_complete_original_source_data_inverses": relations,
        "complete_generic_build_verifier_retained": True,
        "complete_original_native_comparison_source_unchanged": pin(original["native_compare.py"]),
        "original_populations": {"original": 731, "additional": 244, "total": 975},
        "original_resource_population_unchanged": True,
        "old_H_qualification_inherited": False, "native_execution": False,
    })
    need({n for n in original if output[n] != original[n]} == {
        "current_build.py", "runtime_support.py", "PRODUCER_BINDING.json", "ORIGINAL_INPUTS.json"},
        "exact four source/data changes, other eight complete checkpoint sources retained")
    source_manifest = {
        "schema": "heptatorch.r54.logical-not.comparison-source-inputs.v1",
        "qualification": None, "files": {n: pin(b) for n, b in sorted(output.items())},
    }
    output["COMPLETE_SOURCE_INPUTS.json"] = enc(source_manifest)
    native_request = {
        "schema": "heptatorch.r54.logical-not.native-request.v1", "ready": True,
        "source_manifest": dict(path=str(destination / "comparison/COMPLETE_SOURCE_INPUTS.json"),
                                **pin(output["COMPLETE_SOURCE_INPUTS.json"])),
        "cold": {"schema": B.ENDPOINT_SCHEMA, "candidate": str(destination / "candidate"),
                 "source_index": projection_row, "build_report": actual_lock["build"],
                 "native": actual_lock["native"], "supervised_report": actual_lock["cold_report"]},
        "legacy_reference": {
            "directory": str(Path(reference["actual_references"]["original731"]["reference_report"]["path"]).parent),
            "report": row3(reference["actual_references"]["original731"]["reference_report"])},
        "added_reference": {
            "directory": str(Path(reference["actual_references"]["additional244"]["reference_report"]["path"]).parent),
            "report": row3(reference["actual_references"]["additional244"]["reference_report"])},
        "output": str(destination.parent / "actual-numerical"),
    }
    need(not Path(native_request["output"]).exists(), "fresh original aggregate numerical output")
    products = {**copied, **{"comparison/" + n: raw for n, raw in output.items()}}
    products["NATIVE_REQUEST.json"] = enc(native_request)
    products["COMPLETE_BINDING.json"] = enc({
        "schema": "heptatorch.logical-not.ci-native975.actual-input-binding.v1",
        "status": "PASS_SOURCE_AND_ACTUAL_REFERENCE_BINDING_ONLY",
        "head": args.head, "run_id": args.run_id, "attempt": args.attempt,
        "complete_reference_provenance": reference_fact, "complete_current_source65_machine": admission,
        "all110_physical_copies_identical": True, "complete_original_numerical_algorithms_unchanged": True,
        "all_original731_plus244_cases_preserved": True, "original24MiB_resource_test_preserved": True,
        "original120second_frame_timeout_preserved": True,
        "native_request": dict(path=str(destination / "NATIVE_REQUEST.json"), **pin(products["NATIVE_REQUEST.json"])),
        "native_execution": False, "native_qualification": None,
    })
    compiled = []
    for name, raw in products.items():
        relative = PurePosixPath(name)
        need(str(relative) == name and not relative.is_absolute() and ".." not in relative.parts,
             "closed ordinary create-only output path")
        if name.endswith(".py"):
            ast.parse(raw, filename=name)
            compile(raw, name, "exec", dont_inherit=True, optimize=0)
            compiled.append(name)
    for row in list(watched.values()):
        take(row)
    fact = {
        "schema": "heptatorch.logical-not.ci-native975.factory-result.v1",
        "head": args.head, "run_id": args.run_id, "attempt": args.attempt,
        "original_cases": 731, "additional_cases": 244, "total_cases": 975,
        "copied_source_members": 110, "checkpoint_source_changes": 4,
        "other_complete_checkpoint_sources_unchanged": 8,
        "Python_AST_files": compiled, "complete_reference_provenance": reference_fact,
        "complete_source65_machine": admission,
        "all_inputs": list(watched.values()), "all_input_versions": {p: list(v) for p, v in versions.items()},
        "all_whole_source_inverses": relations,
        "native_executed": False, "native_qualification": None,
    }
    return products, fact


def emit(root, name, raw):
    path = root.joinpath(*PurePosixPath(name).parts)
    need(not any(p.is_symlink() for p in (path, *path.parents)), "no output symlink")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(read(path, pin(raw)) == raw, "whole create-only native input readback")
    return dict(path=str(path), **pin(raw))


def materialize(args, destination):
    products, fact = derive(args, destination)
    destination.mkdir(mode=0o700, exist_ok=False)
    files = {n: emit(destination, n, raw) for n, raw in sorted(products.items())}
    need(len(list(destination.rglob("*"))) >= len(files), "all prepared native inputs exist")
    for name, raw in products.items():
        need(read(destination / name, pin(raw)) == raw, "all complete prepared inputs survive materialization")
    fact["files"] = files
    fact["complete_output_files"] = len(files)
    fact["whole_output_bytes"] = sum(row["bytes"] for row in files.values())
    return fact
