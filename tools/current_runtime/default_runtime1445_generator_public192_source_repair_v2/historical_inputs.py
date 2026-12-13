#!/usr/bin/env python3
"""Explicit complete historical-copy projection; never skip a missing input."""
import copy
import hashlib
import json
import os
import sys
from pathlib import Path, PurePosixPath


def need(value, message):
    if not value:
        raise ValueError("exact historical input projection: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def row_valid(row):
    need(set(row) == {"bytes", "sha256", "mode"}
         and type(row["bytes"]) is int and row["bytes"] >= 0
         and type(row["mode"]) is int and 0 <= row["mode"] <= 0o777
         and isinstance(row["sha256"], str) and len(row["sha256"]) == 64
         and all(c in "0123456789abcdef" for c in row["sha256"]),
         "one complete original bytes/SHA/mode row")


def relative(path, root):
    need(isinstance(path, str) and path.startswith(str(root) + "/"), "declared exact root")
    name = path[len(str(root)) + 1:]
    p = PurePosixPath(name)
    need(name and not p.is_absolute() and p.as_posix() == name
         and all(x not in ("", ".", "..") for x in p.parts), "canonical relative member")
    return name


def plan(master, failed, copy_report, admission, posts, old_root, current_root, patched):
    old_root, current_root = Path(old_root), Path(current_root)
    need(old_root.is_absolute() and current_root.is_absolute() and old_root != current_root,
         "two distinct exact historical and current roots")
    need(len(master["inputs"]) == 26371 and len(failed["inputs"]) == 774,
         "all original26371 and774 rows retained")
    for report in (master, failed):
        for path, row in report["inputs"].items():
            need(Path(path).is_absolute() and str(Path(path)) == path, "absolute original spelling")
            row_valid(row)
    common = master["inputs"].keys() & failed["inputs"].keys()
    need(len(common) == 392 and all(master["inputs"][p] == failed["inputs"][p] for p in common),
         "all392 shared original identities agree")
    old = {relative(p, old_root): row for p, row in master["inputs"].items()
           if p.startswith(str(old_root) + "/")}
    need(len(old) == 11476 and sum(p.startswith(str(old_root) + "/") for p in failed["inputs"]) == 55,
         "complete original copy and55 old-original references")
    copied = {relative(p, current_root): row
              for p, row in admission["prepared_inputs_before_declared_transitions"].items()}
    need(copied.keys() == old.keys() and len(copied) == 11476,
         "every historical copy member has exactly one actual1092a copied identity")
    need(admission["status"] == "PASS_ACTUAL1092A_SOURCE_AND_CURRENT_PREPARED_BYTES_ONLY"
         and admission["actual_source_job"] == "1a26d250870-10ced-1092a"
         and admission["original206_job"] == "1a26cb1367c-10ced-10357"
         and copy_report["copied_files"] == 11476
         and copy_report["prepared"] == str(current_root)
         and copy_report["predecessor_root"] == str(old_root), "actual explicit copy provenance")
    need(copy_report["status"] == "PASS_EXPLICIT1445_ACTUAL_BUILDER_AND_COMPLETE206_SOURCE_EXTENSION_ONLY"
         and copy_report["source_sha256"] == master["source_sha256"]
         and copy_report["native_sha256"] == master["native_sha256"]
         and (copy_report["functions"], copy_report["units"], copy_report["whole_original_source_inverses"]) == (1445, 28, 206)
         and sum(row["bytes"] for row in old.values()) == 1303649119
         and sum(row["bytes"] for row in copied.values()) == copy_report["copied_bytes"] == 1303663061,
         "complete actual copy bytes and unchanged1445/28/206 identities")
    need(admission["original_preparation_sha256"] == old["preparation.json"]["sha256"]
         and admission["current_preparation_sha256"] == copied["preparation.json"]["sha256"],
         "both actual complete preparation identities")
    for key in ("native_executed", "Torch_executed", "compiler_executed", "linker_executed",
                "numerical_qualification_transferred", "complete206_generator_reexecuted"):
        need(copy_report[key] is False, "unchanged SOURCE-only original copy scope " + key)
    need(len(patched) == 9 and set(copy_report["changed_files"]) == set(patched),
         "only the nine actual1092a transformations")
    same = 0
    for name, old_row in old.items():
        new_row = copied[name]
        row_valid(new_row)
        need(old_row["mode"] == new_row["mode"], "the original copy preserves every mode")
        if name in patched:
            change = copy_report["changed_files"][name]
            need(set(change) == {"before_bytes", "before_sha256", "after_bytes", "after_sha256"}
                 and (old_row["bytes"], old_row["sha256"]) == (change["before_bytes"], change["before_sha256"])
                 and (new_row["bytes"], new_row["sha256"]) == (change["after_bytes"], change["after_sha256"]),
                 "each actual complete before/after copy endpoint")
        else:
            need(old_row == new_row, "every other historical copy row is byte/mode identical")
            same += 1
    need(same == 11467, "the complete11467 unchanged plus9 transformed denominator")
    cur = "candidate/tools/current_runtime/successor_admission/"
    duplicate = "derivations.json"
    phase_specs = (
        ("PREPARED_ALL206_INVERSES_AND_ACTUAL_MARKER_SPECIALIZATION_ONLY", "declared_source_transitions",
         "resource-predecessor-inputs", {"candidate/tests/current_runtime_resources/adapter.py",
          "candidate/tests/current_runtime_resources/qualify.py", cur + "derivations.json",
          cur + "run-config.json", duplicate}),
        ("PREPARED_ALL206_AND_EXACT_ORIGINAL87_SQRT_SOURCE_ONLY", "declared_predecessor_transitions",
         "f64-successor-predecessor-inputs", {"candidate/tests/current_runtime_f64_fixtures.py",
          "candidate/tests/current_runtime_f64_readback.py", cur + "derivations.json",
          cur + "run-config.json", duplicate}),
        ("PREPARED_UNIFIED_ALL206_RESOURCE_F64_AND_UNIQUE_HALF_ONLY", "declared_predecessor_transitions",
         "unified-predecessor-inputs", {"candidate/tests/qualify_current_runtime.py",
          cur + "derivations.json", cur + "run-config.json", duplicate}),
    )
    need(len(posts) == 3, "the three complete completed transition reports")
    chains, snapshots = {}, {}
    for post, (status, field, folder, names) in zip(posts, phase_specs):
        need(post["status"] == status and post["native_executed"] is False
             and post["Torch_executed"] is False, "actual completed SOURCE transition scope")
        transitions = post[field]
        need({relative(p, current_root) for p in transitions} == names,
             "all exact original transition members retained")
        for path, transition in transitions.items():
            name = relative(path, current_root)
            need(name in copied and set(transition) == {"bytes", "sha256", "snapshot", "replacement_sha256"},
                 "one declared complete existing copy transition")
            need(transition["snapshot"] == folder + "/" + transition["sha256"] + ".bin",
                 "exact content-addressed snapshot under its declared phase")
            before_path = str(current_root / (cur + "derivations.json")) if name == duplicate else path
            if name == duplicate:
                need(transition == transitions[before_path], "whole root/candidate duplicate transition")
            before_row = post["predecessor_inputs"][before_path]
            row_valid(before_row)
            need(before_row["bytes"] == transition["bytes"] and before_row["sha256"] == transition["sha256"]
                 and before_row["mode"] == copied[name]["mode"] == 0o600,
                 "complete actual predecessor row and unchanged physical mode")
            chain = chains.setdefault(name, [])
            if chain:
                need(chain[-1]["replacement_sha256"] == transition["sha256"],
                     "each complete phase starts at the exact preceding replacement")
            else:
                need(before_row == copied[name], "first phase starts at exact actual1092a bytes")
            item = dict(transition, final_row=post["final_inputs"][before_path])
            row_valid(item["final_row"])
            need(item["final_row"]["sha256"] == transition["replacement_sha256"]
                 and item["final_row"]["mode"] == copied[name]["mode"],
                 "complete phase after identity and mode")
            chain.append(item)
            snapshot = str(current_root / transition["snapshot"])
            snapshot_row = dict(before_row)
            need(snapshot not in snapshots or snapshots[snapshot] == snapshot_row,
                 "one exact snapshot identity, including duplicate roots")
            snapshots[snapshot] = snapshot_row
    need(sum(map(len, chains.values())) == 14 and len(chains) == 8 and len(snapshots) == 11,
         "all14 original transitions,8 changed members and11 physical snapshots")
    sources = {}
    for name, row in copied.items():
        if name in chains:
            chain = chains[name]
            sources[name] = dict(path=str(current_root / chain[0]["snapshot"]), row=row,
                                 method="completed_phase_snapshot")
        else:
            sources[name] = dict(path=str(current_root / name), row=row,
                                 method="actual1092a_unchanged_current_copy")
    need(sum(name not in patched and name in chains for name in old) == 4,
         "four otherwise-unchanged historical source bodies require their exact phase snapshot")
    return dict(old_root=str(old_root), current_root=str(current_root), historical=old,
                copied=copied, sources=sources, chains=chains, snapshots=snapshots,
                summary=dict(master_rows=26371, failed_rows=774, shared_rows=392,
                 distinct_logical_rows=26753, historical_copy_rows=11476,
                 unchanged_copy_rows=11467, complete_inverse_rows=9,
                 historical_current_copy_rows=11463, historical_snapshot_rows=4,
                 original_phase_transitions=14, original_phase_snapshots=11))


def recover_nine(after, project, derivation, rewrite, old_builder, actual_builder,
                 old_root, current_root, expected_before):
    need(set(after) == set(project.PATCHED) and len(after) == 9,
         "all nine complete actual1092a output files")
    qualification = derivation["qualification"]["before_complete_text"].encode()
    q_after, q_stage = project.qualification(qualification, old_builder, actual_builder, derivation, rewrite)
    fixture = derivation["f64_fixture"]["before_complete_text"].encode()
    f_after, f_stage = project.f64_fixture(fixture, derivation, rewrite)
    need(q_after == after["candidate/" + project.QUALIFICATION]
         and f_after == after["candidate/" + project.F64_FIXTURE], "the two complete physical source afterimages")
    need(after["profile.json"] == after[project.CURRENT + "actual-profile.json"]
         and after["derivations.json"] == after[project.CURRENT + "derivations.json"],
         "the two entire actual1092a metadata duplicates")
    records = json.loads(after["derivations.json"])
    for name, stage, old_sha in ((project.QUALIFICATION, q_stage, project.OLD_QUALIFICATION),
                                  (project.F64_FIXTURE, f_stage, project.OLD_F64_FIXTURE)):
        entry = records["files"][name]
        need(entry["derived_sha256"] == stage["derived_sha256"]
             and entry["stages"].pop() == stage, "one precise final complete source inverse")
        entry["derived_sha256"] = old_sha
    records_raw = encoded(records)
    profile = json.loads(after["profile.json"])
    need(profile["derived_qualification_sha256"] == project.NEW_QUALIFICATION, "actual reader identity")
    profile["derived_qualification_sha256"] = project.OLD_QUALIFICATION
    profile_raw = encoded(profile)
    config = json.loads(after[project.CURRENT + "run-config.json"])
    need(config["derived_qualification_sha256"] == project.NEW_QUALIFICATION
         and config["derivations_sha256"] == sha(after["derivations.json"])
         and config["actual_profile_sha256"] == sha(after["profile.json"]), "exact actual metadata links")
    config["derived_qualification_sha256"] = project.OLD_QUALIFICATION
    config["derivations_sha256"] = sha(records_raw)
    config["actual_profile_sha256"] = sha(profile_raw)
    fixed = json.loads(after["fixture-inputs.json"])
    need(fixed["candidate"] == str(Path(current_root) / "candidate"), "actual copied fixed-reference namespace")
    fixed["candidate"] = str(Path(old_root) / "candidate")
    fixed_raw = encoded(fixed)
    base = json.loads(after["preparation.json"])
    extension = base.pop("explicit_build_identity_source_extension")
    need(extension["predecessor_root"] == str(old_root) and extension["successor_root"] == str(current_root)
         and extension["predecessor_complete206_job"] == "1a26cb1367c-10ced-10357"
         and extension["predecessor_preparation_sha256"] == expected_before["preparation.json"]["sha256"],
         "the actual explicit build-identity extension and its whole predecessor")
    need(base["derived_files_sha256"][project.QUALIFICATION] == project.NEW_QUALIFICATION
         and base["derived_files_sha256"][project.F64_FIXTURE] == project.NEW_F64_FIXTURE,
         "the two actual complete206 source endpoints")
    base["derived_files_sha256"][project.QUALIFICATION] = project.OLD_QUALIFICATION
    base["derived_files_sha256"][project.F64_FIXTURE] = project.OLD_F64_FIXTURE
    base["profile_sha256"] = sha(profile_raw)
    base["derivations_sha256"] = sha(records_raw)
    base["fixture_preparation_sha256"] = sha(fixed_raw)
    before = {"candidate/" + project.QUALIFICATION:qualification,
              "candidate/" + project.F64_FIXTURE:fixture,
              project.CURRENT + "run-config.json":encoded(config),
              project.CURRENT + "actual-profile.json":profile_raw,
              project.CURRENT + "derivations.json":records_raw,
              "profile.json":profile_raw, "derivations.json":records_raw,
              "fixture-inputs.json":fixed_raw, "preparation.json":encoded(base)}
    for name, raw in before.items():
        row = expected_before[name]
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"],
             "the complete independently recorded original bytes, including64-bit JSON literals")
    rebuilt = project.metadata(before, q_after, q_stage, f_after, f_stage, old_root, current_root)
    need(rebuilt == after, "all nine complete forward bytes exactly recover the physical afterimages")
    return before


def recheck(files, evidence, module, save, here, output, contract, master, failed, rewrite):
    c = contract["historical_input_projection"]
    def read(name):
        row = c["inputs"][name]
        files.expect(row["path"], {k:row[k] for k in ("bytes", "sha256", "mode")})
        return files.bind(row["path"], row["sha256"])
    report_raw, authority_raw, admission_raw = read("copy_report"), read("copy_authority"), read("copy_admission")
    report, authority, admission = map(json.loads, (report_raw, authority_raw, admission_raw))
    need(authority["job_id"] == "1a26d250870-10ced-1092a"
         and authority["request"]["idempotency_key"] == "nativeops-default1445-exact-build-identity-source-repair-v1",
         "actual original1092a SOURCE job and exact fixed request")
    streams = evidence.original_streams(authority["job_id"], authority["request"],
        json.loads(authority["launch_raw"]), json.loads(authority["terminal_raw"]),
        [json.loads(x) for x in authority["output_pages_raw"]], "succeeded", 0, 11166)
    need(streams["stdout"] == report_raw and admission["source_report_sha256"] == sha(report_raw)
         and admission["actual_authority_sha256"] == sha(authority_raw)
         and master["actual_build_identity_source_report_sha256"] == sha(report_raw),
         "one exact original SOURCE emission, physical report, copy admission and completed master")
    project = module(Path(c["inputs"]["copy_project"]["path"]), read("copy_project"), "historical_original_copy_project")
    derivation = json.loads(read("copy_derivation"))
    posts = [json.loads(read(name)) for name in ("resource_report", "f64_report", "unified_report")]
    p = plan(master, failed, report, admission, posts, c["historical_root"], contract["predecessor_root"], project.PATCHED)
    # Every phase snapshot and every final current endpoint is independently read in full.
    for path, row in p["snapshots"].items():
        files.expect(path, row)
    for name, chain in p["chains"].items():
        files.expect(Path(p["current_root"]) / name, chain[-1]["final_row"])
    after = {}
    for name in sorted(project.PATCHED):
        source = p["sources"][name]
        files.expect(source["path"], source["row"])
        after[name] = files.bind(source["path"], source["row"]["sha256"])
    before = recover_nine(after, project, derivation, rewrite,
        files.bind(here / "origin/build.py", project.OLD_BUILDER_SHA),
        files.bind(here / "origin/build_portable.py", project.BUILDER_SHA),
        p["old_root"], p["current_root"], p["historical"])
    control_path = here / "historical_controls.py"
    controls = module(control_path, files.bind(control_path,
        contract["local_inputs"]["historical_controls.py"]["sha256"]), "generator_historical_projection_controls")
    control_result = controls.run(sys.modules[__name__], master, failed, report, admission, posts,
        p["old_root"], p["current_root"], project, after, derivation, rewrite,
        files.bind(here / "origin/build.py", project.OLD_BUILDER_SHA),
        files.bind(here / "origin/build_portable.py", project.BUILDER_SHA))
    need(control_result["refusal_count"] == c["expected_source_refusals"] == 33,
         "all33 new exact SOURCE refusals completed")
    save(output / "historical-input-source-controls.json", encoded(control_result))
    restored_root = output / "recovered-historical-copy-before-images"
    restored_root.mkdir(mode=0o700)
    restored_paths = {}
    for name, raw in before.items():
        path = restored_root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        save(path, raw)
        os.chmod(path, p["historical"][name]["mode"])
        files.expect(path, p["historical"][name])
        restored_paths[name] = str(path)
    records = {}
    direct_counts, projected_counts = [], []
    for source_report in (master, failed):
        direct = projected = 0
        for path, row in source_report["inputs"].items():
            if path.startswith(p["old_root"] + "/"):
                name = relative(path, p["old_root"])
                need(row == p["historical"][name], "same complete old row in either original report")
                if name in before:
                    actual = restored_paths[name]
                    method = "whole_original1092a_inverse_reconstructed_bytes"
                else:
                    actual = p["sources"][name]["path"]
                    method = p["sources"][name]["method"]
                files.expect(actual, row)
                proof = dict(original=row, physical_evidence_path=actual, method=method,
                             original_path_physically_rechecked=False)
                need(path not in records or records[path] == proof, "same exact repeated logical source proof")
                records[path] = proof
                projected += 1
            else:
                files.expect(path, row)
                direct += 1
        direct_counts.append(direct)
        projected_counts.append(projected)
    need(direct_counts == [14895, 719] and projected_counts == [11476, 55]
         and len(records) == 11476, "all26371/774 records checked, with no omission or fallback")
    ledger_raw = encoded(records)
    save(output / "historical-input-projection.json", ledger_raw)
    result = dict(p["summary"], status="PASS_COMPLETE_DECLARED_HISTORICAL_INPUT_BYTE_PROJECTION_ONLY",
                  original1092a_report_sha256=sha(report_raw), original1092a_authority_sha256=sha(authority_raw),
                  actual_copy_admission_sha256=sha(admission_raw), direct_record_checks=direct_counts,
                  projected_record_checks=projected_counts, reconstructed_before_images=9,
                  source_refusals=33, source_controls_sha256=sha(encoded(control_result)),
                  original_paths_physically_rechecked=False, missing_inputs_silently_skipped=False,
                  complete_forward_and_inverse_bytes=True, snapshot_and_current_endpoint_reads=True,
                  historical_input_projection_sha256=sha(ledger_raw), native_or_Torch_executed=False)
    save(output / "historical-input-projection-proof.json", encoded(result))
    return result
