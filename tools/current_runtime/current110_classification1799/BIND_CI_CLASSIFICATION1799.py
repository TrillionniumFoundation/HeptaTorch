#!/usr/bin/env python3
"""Materialize a genuine same-job current110/65/64 and original731/additional1068 input binding.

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

CHECKPOINT_PINS = {'adapters.py': {'bytes': 8471, 'sha256': '5e1253d28a1fa9a95e58332b65da8e86ce754440046c6b36fa3bc3a432b1d2b5'}, 'fixtures.py': {'bytes': 8511, 'sha256': '252b3c0db0b562f65da85c7a563174f43f8fb462129adbe5adb8328becf195a4'}, 'runtime_support.py': {'bytes': 1080, 'sha256': 'cffa0c97c31fb2158a1fc108d94f84c0acd08c5ac7c2eea57946ba47eca2d854'}, 'native_compare.py': {'bytes': 17035, 'sha256': '560b8ad40b58bcf23184efa68561996cff3afd7df5413b8957e209d3a2bd53ea'}, 'current_build.py': {'bytes': 5128, 'sha256': '870424825a7c1c6537488729f6f1130dd3dbd9de3733ec6e6997603b3df17c26'}, 'additional_protocol_body.py': {'bytes': 3157, 'sha256': '47f44ae040ff53129ad7317a1c16867ed91513aab34eb668b0dc5922dede91b6'}, 'additional_resources_body.py': {'bytes': 2306, 'sha256': '9592cd6ab11e306cc4d9fc4648b3ee43d8798db62ea9c1fd16eba7591ebca0af'}, 'COMPLETE_ROUTE_RELATIONS.json': {'bytes': 62002, 'sha256': '56e3f8ad31495ca5e81695a9d9e4a2d7427f71cf276e29308d2f2e4ee36d734b'}, 'ORIGINAL_INPUTS.json': {'bytes': 10094, 'sha256': '256c3cb5841ea7b763f8cc7d9af04e3aaf4beaed5a70e071719979e9d98c0c45'}, 'FIXED_PLAN.json': {'bytes': 3809, 'sha256': 'a6a24134688fc2e675360d13fa02e7bd622a4c03632ca252e1838d359076eba3'}}
BRIDGE_PINS = {'CI_CLASSIFICATION1799_AUTHORITY.py': {'bytes': 23327, 'sha256': '2a3c7908d5acb39eeb8cdd0e98e9e3ee625ca111bb3f76c7d0fde2e4f207ecd8'}, 'CI_CLASSIFICATION1799_PROVENANCE.py': {'bytes': 17120, 'sha256': '52b7d0687a4f2b770d7ebaab57b5a8f54aefd12f3bfe09139543a68e69acc80d'}, 'CI_ADMISSION.py': {'bytes': 34307, 'sha256': '350e251a7856b08263b61aac5f04041e13a06dae4ee6ee518976f3ce448c76f0'}, 'CURRENT_NATIVE_AUTHORITY.py': {'bytes': 15940, 'sha256': '193e934146d775727adead00866503d836ff595768c609a56dd79811f035e168'}, 'CLASSIFICATION_COMPLETE22_BODIES.json': {'bytes': 31608, 'sha256': '6fa3b835426f7b576e10d499b090329dde7a81bfcacd3e5cfe351bf1e8673ca3'}, 'CLASSIFICATION_CHECKPOINT_WHOLE_RELATIONS.json': {'bytes': 62730, 'sha256': 'd23b61204171b92b6d9f8684c0616cb85a8089942a9f9c734202ebffe53f1cde'}}
REFERENCE_DRIVER = {'bytes': 33649, 'sha256': '1c1438b5fb7bdb3d8d5fea910af42180f4322f2ea14de87cf127847ab922a3f7'}
REFERENCE_FACTORY = {'bytes': 48003, 'sha256': 'aeda95f8abc5aa67d85e87a4f999e4f5b810a14f2b4851536fdff0fe500d600c'}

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


def rewritten_sources(original, bridges):
    raw = bridges["CLASSIFICATION_CHECKPOINT_WHOLE_RELATIONS.json"]
    relation = parse(raw)
    need(relation["schema"] == "heptatorch.classification1799.whole-checkpoint-source-relations.v1"
         and relation["original"] == {n: pin(v) for n, v in original.items()}
         and relation["all_original_numerical_control_functions_unchanged"] is True,
         "complete fixed original classification checkpoint")
    output = dict(original)
    for name, item in relation["relations"].items():
        before = item["before"]["whole_utf8"].encode()
        need(before == original[name] and pin(before) == {k: item["before"][k] for k in ("bytes", "sha256")},
             "whole unchanged original source before every explicit interface edit")
        value = before
        for step in item["edits"]:
            at, old, new = step["offset"], step["before_utf8"].encode(), step["after_utf8"].encode()
            need(pin(value) == step["whole_before"] and value[at:at + len(old)] == old,
                 "exact complete original interface derivation input")
            value = value[:at] + new + value[at + len(old):]
            need(pin(value) == step["whole_after"], "complete interface derivation output")
        need(value == item["after"]["whole_utf8"].encode()
             and pin(value) == {k: item["after"][k] for k in ("bytes", "sha256")},
             "whole explicit interface derivative")
        output[name] = value
        for step in reversed(item["edits"]):
            at, old, new = step["offset"], step["before_utf8"].encode(), step["after_utf8"].encode()
            need(pin(value) == step["whole_after"] and value[at:at + len(new)] == new,
                 "complete interface inverse input")
            value = value[:at] + old + value[at + len(new):]
            need(pin(value) == step["whole_before"], "complete interface inverse output")
        need(value == before, "entire original source restored")
    need(set(relation["relations"]) == {"current_build.py", "runtime_support.py", "native_compare.py"}
         and relation["derived"] == {n: pin(v) for n, v in output.items()},
         "exact three interface derivatives and seven unchanged complete files")
    def body(raw, name):
        text = raw.decode(); lines = text.splitlines(keepends=True)
        node = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == name)
        return "".join(lines[node.lineno - 1:node.end_lineno]).encode()
    for name in ("derived_controls", "run_original", "execute_added", "module", "enc", "functions"):
        need(body(output["native_compare.py"], name) == body(original["native_compare.py"], name),
             "entire original numerical/control algorithm: " + name)
    return output, relation["relations"]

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
    B = module(bridges["CI_CLASSIFICATION1799_AUTHORITY.py"], controls / "CI_CLASSIFICATION1799_AUTHORITY.py",
               "_classification1799_full_ci_binding")
    P = module(bridges["CI_CLASSIFICATION1799_PROVENANCE.py"], controls / "CI_CLASSIFICATION1799_PROVENANCE.py",
               "_classification1799_original_reference_provenance")
    A = module(bridges["CI_ADMISSION.py"], controls / "CI_ADMISSION.py",
               "_classification1799_whole_ci_admission", {"need": need, "pin": pin, "enc": enc, "parse": parse, "Path": Path})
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
         and reference["status"] == "PASS_COMPLETE1799_GENUINE_INDEPENDENT_TORCH_REFERENCES",
         "both true references belong to the same actual checkout/run/attempt")
    producer_report = parse(take(reference["reference_binding"]))
    source_plan_row = producer_report["files"]["SOURCE_PLAN.json"]
    source_plan = parse(take(source_plan_row))
    binding_root = Path(reference["reference_binding"]["path"]).parent
    first_stage = parse(take(reference["actual_references"]["original731"]["stage_report"]))
    other_stage = parse(take(reference["actual_references"]["additional1068"]["stage_report"]))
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
    original = {}
    for name, expected in CHECKPOINT_PINS.items():
        row = row3(source_plan["files"]["repository/tests/r54_smallint_classify_v1/" + name])
        need({k: row[k] for k in ("bytes", "sha256")} == expected,
             "entire original classification checkpoint source: " + name)
        original[name] = take(row)
    strict = module(original["adapters.py"],
                    source_plan["files"]["repository/tests/r54_smallint_classify_v1/adapters.py"]["path"],
                    "_classification1799_original_strict_adapter")
    reference_fact, reference_inputs = P.verify(strict, producer, controls)
    for row in reference_inputs.values():
        take(row)
    output, relations = rewritten_sources(original, bridges)
    output["PRODUCER_BINDING.json"] = enc(producer)
    need(output["ORIGINAL_INPUTS.json"] == original["ORIGINAL_INPUTS.json"]
         and len(parse(output["ORIGINAL_INPUTS.json"])) == 66,
         "all66 complete original repository inputs remain byte-for-byte unchanged")
    plan_raw = original["FIXED_PLAN.json"]
    fixtures = module(original["fixtures.py"],
                      source_plan["files"]["repository/tests/r54_smallint_classify_v1/fixtures.py"]["path"],
                      "_classification1799_unchanged_full_fixed_fixtures")
    cases = fixtures.prepare(Path(producer["repository"]))
    need(enc(cases.plan) == plan_raw and len(cases.legacy) == 731 and len(cases.added) == 1068
         and sum(len(r["actions"]) for r in cases.legacy) == 2193
         and sum(len(r["actions"]) for r in cases.added) == 3204
         and cases.ACTIONS == {1: "isnan", 2: "isinf", 3: "isfinite"}
         and enc(cases.legacy) == take(source_plan["case_files"]["ORIGINAL731_FIXED_INPUT.json"])
         and enc(cases.added) == take(source_plan["case_files"]["ADDITIONAL1068_FIXED_INPUT.json"]),
         "entire original731 and additive1068 ordered cases and all5397 calls")
    index = parse(take(actual_lock["source_index"]))
    classification = B.complete_classification_bodies(controls, index, take)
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
        "schema": "heptatorch.classification1799.ci-classification1799.expected-source.v1",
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
        "schema": "heptatorch.classification1799.ci-classification1799.complete-source-adaptation.v1",
        "original_checkpoint_files": CHECKPOINT_PINS,
        "all_three_complete_original_source_interface_inverses": relations,
        "complete_generic_build_verifier_retained": True,
        "original_native_comparison_source": pin(original["native_compare.py"]),
        "derived_native_comparison_source": pin(output["native_compare.py"]),
        "complete_original_numerical_functions_unchanged": True,
        "complete22_current_classification_bodies": classification,
        "original_populations": {"original": 731, "additional": 1068, "total": 1799},
        "original_resource_population_unchanged": True,
        "old_H_qualification_inherited": False, "native_execution": False,
    })
    need({n for n in original if output[n] != original[n]} == {
        "current_build.py", "runtime_support.py", "native_compare.py"},
        "exact three interface changes and seven complete unchanged checkpoint files")
    source_manifest = {
        "schema": "heptatorch.r54.smallint-classify.comparison-source-inputs.v1",
        "qualification": None, "files": {n: pin(b) for n, b in sorted(output.items())},
    }
    output["COMPLETE_SOURCE_INPUTS.json"] = enc(source_manifest)
    native_request = {
        "schema": "heptatorch.r54.smallint-classify.native-request.v1", "ready": True,
        "source_manifest": dict(path=str(destination / "comparison/COMPLETE_SOURCE_INPUTS.json"),
                                **pin(output["COMPLETE_SOURCE_INPUTS.json"])),
        "cold": {"schema": B.ENDPOINT_SCHEMA, "candidate": str(destination / "candidate"),
                 "source_index": projection_row, "build_report": actual_lock["build"],
                 "native": actual_lock["native"], "supervised_report": actual_lock["cold_report"]},
        "legacy_reference": {
            "directory": str(Path(reference["actual_references"]["original731"]["reference_report"]["path"]).parent),
            "report": row3(reference["actual_references"]["original731"]["reference_report"])},
        "added_reference": {
            "directory": str(Path(reference["actual_references"]["additional1068"]["reference_report"]["path"]).parent),
            "report": row3(reference["actual_references"]["additional1068"]["reference_report"])},
        "output": str(destination.parent / "actual-numerical"),
    }
    need(not Path(native_request["output"]).exists(), "fresh original aggregate numerical output")
    products = {**copied, **{"comparison/" + n: raw for n, raw in output.items()}}
    products["NATIVE_REQUEST.json"] = enc(native_request)
    products["COMPLETE_BINDING.json"] = enc({
        "schema": "heptatorch.classification1799.ci-classification1799.actual-input-binding.v1",
        "status": "PASS_SOURCE_AND_ACTUAL_REFERENCE_BINDING_ONLY",
        "head": args.head, "run_id": args.run_id, "attempt": args.attempt,
        "complete_reference_provenance": reference_fact, "complete_current_source65_machine": admission,
        "all110_physical_copies_identical": True, "complete_original_numerical_algorithms_unchanged": True,
        "all_original731_plus1068_cases_and5397_calls_preserved": True, "original24MiB_resource_test_preserved": True,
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
        "schema": "heptatorch.classification1799.ci-classification1799.factory-result.v1",
        "head": args.head, "run_id": args.run_id, "attempt": args.attempt,
        "original_cases": 731, "additional_cases": 1068, "total_cases": 1799,
        "original_calls": 2193, "additional_calls": 3204, "total_calls": 5397,
        "copied_source_members": 110, "checkpoint_source_changes": 3,
        "other_complete_checkpoint_sources_unchanged": 7,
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
