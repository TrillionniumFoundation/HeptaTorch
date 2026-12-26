#!/usr/bin/env python3
"""Recover the exact main F32 parent82 and current client14 from immutable parts.

This is a source recovery entry. It does not compile or run HIA or Torch.
Historical producer context and physical facts remain historical evidence.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

SCHEMA = "heptatorch.main-f32-actual-source-recovery.input.v1"
OUTPUT_SCHEMA = "heptatorch.main-f32-actual-source-recovery.report.v1"
ORIGIN = {
    "repository": "TrillionniumFoundation/HeptaTorch",
    "run": "51719462207", "attempt": "1", "job": "159882360813",
    "job_name": "main-f32-source-export",
    "checkout_head": "f0dc745fa8b2272b9428511b178cd140c402b747",
    "fixed_main_commit": "e452f2518b743c202ee12d4f073f7a7b7aef8cf6",
    "fixed_main_tree": "812474713a9790fc6c65ba281f5e9c7dbc5655cb",
}
COUNTS = {"logical_files": 96, "logical_bytes": 31675941,
          "parent82": 82, "client14": 14, "physical_parts": 149,
          "part_uses": 157, "functions": 4374, "blocks": 44666,
          "instructions": 208074, "units": 64, "external_calls": 24053}
LIMITS = {"source_bytes": 1048576, "object_bytes": 1048576,
          "functions": 256, "blocks": 2560, "blocks_per_function": 256,
          "instructions": 8192, "parameters": 16, "results": 3,
          "objects": 64, "link_bytes": 33554432, "image_bytes": 16777216,
          "stack_path_bytes": 8384512, "stack_bytes": 8388608,
          "stack_reserve_bytes": 4096}
STAT = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
        "st_size", "st_mtime_ns", "st_ctime_ns")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii")
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_constant=lambda value: (_ for _ in ()).throw(
                          ValueError("non-finite JSON: " + value)))


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False)
            + "\n").encode("utf-8")


def same(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return (left.keys() == right.keys()
                and all(same(left[key], right[key]) for key in left))
    if isinstance(left, list):
        return len(left) == len(right) and all(
            same(a, b) for a, b in zip(left, right))
    return left == right


def relative(root, name):
    require(isinstance(name, str) and name and "\\" not in name,
            "normalized relative path required")
    parsed = PurePosixPath(name)
    require(not parsed.is_absolute() and str(parsed) == name
            and ".." not in parsed.parts, "relative path escaped root")
    target = root
    for part in parsed.parts:
        target /= part
        require(not target.is_symlink(), "symlink in verified path")
    return target


def physical(value):
    return {key: getattr(value, key) for key in STAT}


def complete(path, pin=None):
    require(path.is_absolute() and not path.is_symlink(),
            "complete absolute regular file required")
    before_path = path.lstat()
    require(stat.S_ISREG(before_path.st_mode) and before_path.st_nlink == 1,
            "single-link regular file required")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        require(physical(before) == physical(before_path),
                "file changed before whole read")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    require(physical(before) == physical(after) == physical(path.lstat())
            and len(raw) == after.st_size, "file changed during whole read")
    got = identity(raw)
    if pin is not None:
        require(set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and type(pin["bytes"]) is int, "complete four-field pin required")
        require(same(got, {key: pin[key] for key in got}),
                "complete file identity differs: " + str(path))
    return raw, {"path": str(path), **got, "physical": physical(after)}


def write_new(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    require(not path.exists() and not path.is_symlink(),
            "fresh physical output required")
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    reread, _ = complete(path)
    require(reread == raw, "complete new output readback")


def inventory(root):
    require(root.is_dir() and not root.is_symlink(), "regular output tree")
    names = []
    for path in root.rglob("*"):
        require(not path.is_symlink(), "symlink in recovered tree")
        if path.is_dir():
            continue
        require(path.is_file(), "nonregular recovered entry")
        names.append(path.relative_to(root).as_posix())
    return sorted(names)


def bind(repository, input_path, input_sha256):
    require(sys.implementation.name == "cpython"
            and sys.version_info[:2] == (3, 12)
            and sys.flags.isolated == 1 and sys.flags.no_site == 1
            and sys.dont_write_bytecode,
            "recovery SOURCE uses actual CPython3.12 -I -S -B")
    repository = Path(repository).resolve(strict=True)
    input_path = Path(input_path).resolve(strict=True)
    require(repository.is_dir() and repository in input_path.parents,
            "input belongs to the current repository")
    raw, fact = complete(input_path)
    require(identity(raw)["sha256"] == input_sha256,
            "externally fixed complete input SHA-256")
    I = decode(raw)
    require(I["schema"] == SCHEMA and same(I["origin"], ORIGIN)
            and same(I["counts"], COUNTS) and same(I["limits"], LIMITS),
            "exact source recovery contract")
    program_path = relative(repository, I["program"]["path"])
    program, _ = complete(program_path, I["program"])
    require(program_path.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "executing the fixed complete reader")
    return repository, I, fact


def load_inputs(repository, I):
    require(set(I["history"]) == {"export_manifest", "source_report",
                                  "final_readback", "source_index", "capture"},
            "complete fixed history roster")
    history, facts = {}, []
    for role in sorted(I["history"]):
        pin = I["history"][role]
        raw, fact = complete(relative(repository, pin["path"]), pin)
        history[role] = decode(raw)
        facts.append(fact)
    M, S, R, X, C = (history[key] for key in (
        "export_manifest", "source_report", "final_readback",
        "source_index", "capture"))
    require(M["schema"] == "heptatorch.main-f32-parent-source-export.manifest.v1"
            and M["status"] == "PASS_COMPLETE_IMMUTABLE_SOURCE_DOMAINS"
            and M["selection"] == S["selection"] == "parent",
            "original export source domain")
    require(S["status"] == "PASS_ORIGINAL_SOURCE_RECOVERY_AND_NINE_INVERSES"
            and R["status"] == "PASS_COMPLETE_STOPPED_SOURCE_AND_IMMUTABLE_READBACK"
            and R["all_original_source_bytes_rejoined"] is True
            and R["unique_verified_objects"] == 150
            and R["new_HTTP_requests"] == 0,
            "complete original recovery and stopped readback retained")
    require(M["fixed_main_commit"] == ORIGIN["fixed_main_commit"]
            and M["fixed_main_tree"] == ORIGIN["fixed_main_tree"],
            "fixed main is distinct from actual workflow checkout")
    context = M["context"]
    require(context["GITHUB_REPOSITORY"] == ORIGIN["repository"]
            and context["GITHUB_RUN_ID"] == ORIGIN["run"]
            and context["GITHUB_RUN_ATTEMPT"] == ORIGIN["attempt"]
            and context["GITHUB_SHA"] == ORIGIN["checkout_head"]
            and context["GITHUB_JOB"] == ORIGIN["job_name"],
            "real historical producer context retained")
    require(str(C["run"]) == ORIGIN["run"]
            and str(C["job"]) == ORIGIN["job"]
            and C["head"] == ORIGIN["checkout_head"]
            and C["original_run_conclusion"] == "success"
            and C["original_job_conclusion"] == "success"
            and C["log_GET_count"] == 1,
            "fixed original one-capture success evidence")
    for value in (M, S, R):
        require(value["native_executed"] is False
                and value["Torch_executed"] is False
                and value["numerical_qualification"] is False,
                "no historical runtime qualification")
    require(M["cold_build_executed"] is False
            and S["cold_build_executed"] is False
            and M["refs_written"] is False and R["refs_written"] is False,
            "source export did not build or change refs")
    for role, observed in (("export_manifest", R["manifest"]),
                           ("source_report", R["source_report"])):
        expected = I["history"][role]
        require(same({k: observed[k] for k in ("blob_sha", "bytes", "sha256")},
                     {k: expected[k] for k in ("blob_sha", "bytes", "sha256")}),
                "complete historical reader binding")
    require(same(M["original_source_report"], R["source_report"])
            and same(M["source_index"], I["original_source_index"]),
            "original source report and index bindings")
    proof = S["complete_original"]["proof"]["value"]
    require(proof["status"] == "PASS_COMPLETE_SOURCE_INVERSE_AND_ORDERED_WHOLE_EFFECT_PROOF"
            and proof["whole_parent82_inverse_exact"] is True
            and proof["all14clients_unchanged"] is True
            and proof["all14limits_and_module_dependencies_preserved"] is True
            and proof["all4374_old_ABIs_and_owners_preserved"] is True
            and proof["functions"] == 4374 and proof["units"] == 64
            and proof["external_calls"] == 24053
            and proof["native_Torch_compiler_linker_executed"] is False
            and proof["behavior_qualified"] is False,
            "complete original SOURCE proof remains strict and unchanged")
    require(set(M["domains"]) == set(S["domains"]) == {"parent82", "client14"},
            "two distinct complete source domains")
    logical, parts, total, uses = {}, {}, 0, 0
    for domain, index in (("parent82", X["parent82"]), ("client14", X["parent14"])):
        require(len(index) == COUNTS[domain]
                and set(index) == set(M["domains"][domain])
                == set(S["domains"][domain]) == set(I["logical"][domain]),
                "exact complete domain path set")
        for name in sorted(index):
            row = M["domains"][domain][name]
            original = row["original"]
            require(same(original, S["domains"][domain][name]),
                    "original complete physical facts are retained verbatim")
            ident = {k: original[k] for k in ("blob_sha", "bytes", "sha256")}
            require(same(ident, I["logical"][domain][name])
                    and same({k: ident[k] for k in ("bytes", "sha256")}, index[name]),
                    "fixed complete logical source identity")
            require(original["path"].endswith(
                ("/candidate/bitmap-cfg/inverse82/" if domain == "parent82"
                 else "/candidate/bitmap-cfg/client14/") + name),
                "historical domain path is not relabeled")
            chunks, offset = [], 0
            for part in row["parts"]:
                require(set(part) == {"blob_sha", "bytes", "offset", "sha256"}
                        and type(part["offset"]) is int and part["offset"] == offset
                        and type(part["bytes"]) is int and 0 < part["bytes"] <= M["part_bytes"],
                        "exact ordered complete part interval")
                key = part["blob_sha"]
                pin = I["parts"][key]
                require(same({k: part[k] for k in ("blob_sha", "bytes", "sha256")},
                             {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}),
                        "part pin is exact")
                if key not in parts:
                    raw, fact = complete(relative(repository, pin["path"]), pin)
                    parts[key] = raw
                    facts.append(fact)
                chunks.append(parts[key])
                offset += part["bytes"]
                uses += 1
            raw = b"".join(chunks)
            raw.decode("utf-8")
            require(offset == ident["bytes"] and same(identity(raw), ident),
                    "whole joined logical source matches all three identities")
            logical[(domain, name)] = raw
            total += len(raw)
    require(set(parts) == set(I["parts"]) and len(parts) == 149
            and len(logical) == 96 and total == 31675941 and uses == 157
            and M["logical_files"] == S["logical_files"] == R["logical_files"] == 96
            and M["logical_bytes"] == S["logical_bytes"] == R["logical_bytes"] == total,
            "complete physical and logical population")
    return logical, history, sorted(facts, key=lambda x: x["path"])


def source_checks(output, I, logical):
    parent = output / "parent82"
    builder_path = parent / "tools/current_runtime/build.py"
    builder_raw, _ = complete(builder_path)
    require(builder_raw == logical[("parent82", "tools/current_runtime/build.py")],
            "original complete builder, unchanged")
    B = types.ModuleType("main_f32_recovered_original_builder")
    B.__file__ = str(builder_path)
    exec(compile(builder_raw, str(builder_path), "exec"), B.__dict__)
    require(same(B.LIMITS, LIMITS), "all original 14 builder limits unchanged")
    source_root = parent / "tools/current_runtime/source"
    manifest_raw, _ = complete(source_root / "manifest.json")
    manifest = B.unique_object(decode(manifest_raw).items())
    def read_source(path, expected):
        raw, _ = complete(path)
        require(hashlib.sha256(raw).hexdigest() == expected,
                "original builder whole source binding")
        return raw
    runtime, units, summary = B.check_sources(manifest, source_root, read_source)
    require(runtime == logical[("parent82", "tools/current_runtime/source/runtime.hepta")]
            and summary["functions"] == 4374 and summary["blocks"] == 44666
            and summary["instructions"] == 208074
            and summary["units_planned"] == 64
            and summary["complete_core_bodies_matched"] == 4374,
            "complete original SOURCE check counts")
    census = []
    external = 0
    for entry, raw, parsed in units:
        calls = [target.decode("ascii") for target in B.CALL.findall(raw)]
        count = sum(target in parsed["imports"] for target in calls)
        external += count
        census.append({"name": entry["name"], "path": entry["path"],
                       "identity": identity(raw), "functions": parsed["functions"],
                       "signatures": len(parsed["signatures"]),
                       "imports": len(parsed["imports"]),
                       "blocks": parsed["blocks"],
                       "instructions": parsed["instructions"],
                       "external_calls": count})
    require(external == 24053, "complete source external-call population")
    clients = {}
    for (domain, name), raw in logical.items():
        if domain == "client14":
            compile(raw, str(output / domain / name), "exec")
            clients[name] = identity(raw)
    require(len(clients) == 14, "all separate current client modules compiled as SOURCE")
    return summary, census, clients


def calculate(repository, I, input_fact, output, logical, history, input_facts):
    require(output.is_absolute() and output != repository
            and repository not in output.parents and output not in repository.parents,
            "fresh recovery tree is outside the current repository")
    expected = sorted(domain + "/" + name for domain, name in logical)
    found = inventory(output)
    require(found == expected or found == sorted(expected + ["REPORT.json"]),
            "exact complete recovered 96-file tree")
    output_facts = []
    for (domain, name), original in sorted(logical.items()):
        raw, fact = complete(relative(output, domain + "/" + name))
        require(raw == original, "whole physical output differs from recovered source")
        output_facts.append(fact)
    summary, census, clients = source_checks(output, I, logical)
    return {
        "schema": OUTPUT_SCHEMA, "status": "PASS_COMPLETE_SOURCE_RECOVERY_ONLY",
        "input": input_fact, "origin": ORIGIN, "counts": COUNTS,
        "complete_original_builder_unchanged": True,
        "original_14_limits": LIMITS,
        "original_builder_check_sources_executed": True,
        "historical_original_source_guards_not_relaxed": True,
        "historical_original_controls_not_reexecuted": True,
        "historical_source_proof": history["source_report"]["complete_original"]["proof"],
        "historical_context": history["export_manifest"]["context"],
        "historical_source_report": I["history"]["source_report"],
        "historical_export_manifest": I["history"]["export_manifest"],
        "historical_final_readback": I["history"]["final_readback"],
        "current_physical_input_facts": input_facts,
        "current_physical_output_facts": output_facts,
        "original_builder_summary": summary, "module_census": census,
        "client14": clients, "domains_never_merged": True,
        "old_source82_historical_client_subset_not_substituted_for_current14": True,
        "current_recovery_did_not_contact_GitHub": True,
        "cold_build_executed": False, "native_executed": False,
        "Torch_executed": False, "numerical_qualification": False,
        "qualification_transferred": False, "refs_written": False,
    }


def read_recovery(repository, I, input_fact, output):
    logical, history, facts = load_inputs(repository, I)
    raw, report_fact = complete(output / "REPORT.json")
    value = calculate(repository, I, input_fact, output, logical, history, facts)
    require(raw == encode(value) and same(decode(raw), value),
            "complete original recovery report equals independent whole reread")
    return {"status": "PASS_COMPLETE_STOPPED_SOURCE_RECOVERY_READBACK",
            "report": {"fact": report_fact, "value": value},
            "complete_parent82": {name: identity(raw) for (domain, name), raw
                                  in sorted(logical.items()) if domain == "parent82"},
            "complete_client14": {name: identity(raw) for (domain, name), raw
                                  in sorted(logical.items()) if domain == "client14"},
            "native_executed": False, "Torch_executed": False,
            "numerical_qualification": False, "qualification_transferred": False}


def run_recovery(repository, I, input_fact, output):
    require(not output.exists() and not output.is_symlink(),
            "new recovery output must not exist")
    logical, history, facts = load_inputs(repository, I)
    require(repository not in output.parents and output not in repository.parents
            and output != repository, "independent source output")
    output.mkdir(parents=True)
    for (domain, name), raw in sorted(logical.items()):
        write_new(relative(output, domain + "/" + name), raw)
    value = calculate(repository, I, input_fact, output, logical, history, facts)
    write_new(output / "REPORT.json", encode(value))
    return read_recovery(repository, I, input_fact, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    repository, I, input_fact = bind(args.repository, args.input, args.input_sha256)
    output = Path(args.output).resolve()
    result = (run_recovery if args.mode == "run" else read_recovery)(
        repository, I, input_fact, output)
    sys.stdout.buffer.write(encode(result))


if __name__ == "__main__":
    main()
