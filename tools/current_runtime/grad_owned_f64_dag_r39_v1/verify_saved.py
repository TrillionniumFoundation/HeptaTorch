#!/usr/bin/env python3
"""Validate the published saved ownership sessions without running a native image."""
import argparse, base64, hashlib, importlib.util, io, json, os, re, stat, sys, tarfile
from pathlib import Path, PurePosixPath
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
CONTRACT = {"bytes": 12458, "sha256": "2abf1eb3f3353caeea79e65fec4c4930acab239f76aa4d89ce0f3d037ce1679c"}
FIELDS = ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(ok, message):
    if not ok:
        raise RuntimeError(message)
def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
def js(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
def physical(path):
    value = path.lstat()
    return {key: str(getattr(value, key)) for key in FIELDS}
def relative(value):
    need(isinstance(value, str) and value != "", "nonempty relative path")
    path = PurePosixPath(value)
    need(not path.is_absolute() and all(x not in ("", ".", "..") for x in path.parts)
         and str(path) == value, "canonical relative path: " + value)
    return path
def write(path, raw, mode=0o600):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete write: " + str(path))
    path.chmod(mode)
    need(path.read_bytes() == raw, "written bytes: " + str(path))
def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module
def apply_patch(raw, patch, reverse=False):
    source = raw.decode("utf-8").splitlines(keepends=True)
    lines = patch.decode("utf-8").splitlines()
    output, at, i, hunks = [], 0, 0, 0
    while i < len(lines):
        match = re.match(r"^@@ -(\d+),(\d+) \+(\d+),(\d+) @@", lines[i])
        if match is None:
            i += 1
            continue
        start = int(match.group(3 if reverse else 1)) - 1
        need(at <= start <= len(source), "ordered patch hunk")
        output.extend(source[at:start])
        at = start
        consumed = emitted = 0
        i += 1
        while i < len(lines) and not lines[i].startswith("@@ "):
            line = lines[i]
            need(line and line[0] in " +-", "complete unified patch line")
            sign, value = line[0], line[1:] + "\n"
            take = sign == " " or sign == ("+" if reverse else "-")
            give = sign == " " or sign == ("-" if reverse else "+")
            if take:
                need(at < len(source) and source[at] == value, "exact patch context")
                at += 1
                consumed += 1
            if give:
                output.append(value)
                emitted += 1
            i += 1
        need(consumed == int(match.group(4 if reverse else 2))
             and emitted == int(match.group(2 if reverse else 4)), "patch hunk extents")
        hunks += 1
    need(hunks == 2, "fixed two-hunk frontend patch")
    output.extend(source[at:])
    return "".join(output).encode("utf-8")
def run(output):
    out = Path(output).absolute()
    need(not os.path.lexists(out) and out.parent.is_dir(), "output must be absent with an existing parent")
    need(not any(p.is_symlink() for p in out.parents) and not out.is_relative_to(ROOT), "independent output path")
    watch, package = {}, {}
    def read(rel, expected):
        relative(rel)
        path = ROOT / rel
        value = path.lstat()
        need(stat.S_ISREG(value.st_mode) and value.st_nlink == 1
             and not any(p.is_symlink() for p in (path, *path.parents)), "regular package input: " + rel)
        before = physical(path)
        raw = path.read_bytes()
        need(physical(path) == before and pin(raw) == expected, "fixed complete package input: " + rel)
        watch[rel] = (path, before, raw)
        package[rel] = raw
        return raw
    inputs = json.loads(read("READER_INPUTS.json", CONTRACT))
    need(inputs["schema"] == "heptatorch.grad-owned-saved-reader-inputs.r39.v1"
         and inputs["all17_global_gates"] == "HOLD", "fixed reader contract")
    need(len(inputs["files"]) == 58 and len({r["path"] for r in inputs["files"]}) == 58, "exact input inventory")
    for row in inputs["files"]:
        read(row["path"], {key: row[key] for key in ("bytes", "sha256")})
    wire = inputs["wire"]
    index = json.loads(package[wire["index"]])
    need(index["schema"] == "heptatorch.grad-owned-controls31-wire-index.r39.v1"
         and index["archive"] == wire["archive"] and index["manifest"] == wire["manifest"]
         and index["member_count"] == wire["member_count"]
         and index["scientific_file_count"] == wire["file_count"]
         and index["scientific_uncompressed_bytes"] == wire["uncompressed_bytes"], "wire index bindings")
    need(len(index["parts"]) == 2 and len({r["path"] for r in index["parts"]}) == 2, "fixed carrier inventory")
    carrier = b""
    for row in index["parts"]:
        relative(row["path"])
        raw = package[wire["root"] + "/" + row["path"]]
        need(pin(raw) == {key: row[key] for key in ("bytes", "sha256")}, "carrier pin")
        carrier += raw
    archive = base64.b64decode(carrier, validate=True)
    need(base64.b64encode(archive) == carrier and pin(archive) == wire["archive"], "complete compressed archive")
    members = {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as bundle:
        for member in bundle:
            relative(member.name)
            need(member.isfile() and member.name not in members and member.uid == member.gid == member.mtime == 0
                 and member.uname == member.gname == "" and 0 <= member.mode <= 0o7777, "regular unique archive member")
            need(member.size <= wire["uncompressed_bytes"] + wire["manifest"]["bytes"], "bounded member")
            raw = bundle.extractfile(member).read()
            need(len(raw) == member.size, "complete archive member")
            members[member.name] = (member.mode, raw)
    need(len(members) == wire["member_count"] and "manifest.json" in members, "complete member set")
    manifest_raw = members["manifest.json"][1]
    need(pin(manifest_raw) == wire["manifest"] and members["manifest.json"][0] == 0o600, "full archive manifest")
    manifest = json.loads(manifest_raw)
    need(manifest["schema"] == "heptatorch.grad-owned-controls31-complete-wire-manifest.r39.v1"
         and manifest["historical_physical_identity_preserved_as_data_only"] is True
         and manifest["source_paths_not_repopulated"] is True and manifest["excluded_subtree"] == "client", "manifest scope")
    rows = manifest["files"]
    need(len(rows) == wire["file_count"] and len({r["path"] for r in rows}) == len(rows), "exact original file inventory")
    need(set(members) == {"manifest.json"} | {"records/" + r["path"] for r in rows}, "no missing or extra members")
    need(sum(r["bytes"] for r in rows) == wire["uncompressed_bytes"], "full original byte count")
    for row in rows:
        relative(row["path"])
        mode, raw = members["records/" + row["path"]]
        need(pin(raw) == {key: row[key] for key in ("bytes", "sha256")} and mode == row["mode"], "member bytes and mode")
        need(set(row["physical9"]) == set(FIELDS) and all(isinstance(v, str) and v.isdecimal()
             for v in row["physical9"].values()), "historical physical fields remain data")
    out.mkdir(mode=0o700)
    restored, restoration = {}, []
    for row in rows:
        path = out / "records" / row["path"]
        raw = members["records/" + row["path"]][1]
        write(path, raw, row["mode"])
        current = physical(path)
        restored[row["path"]] = (path, current, raw)
        restoration.append({"path": row["path"], "source": row["source"],
                            "historical_physical9": row["physical9"], "restored_physical9": current, **pin(raw)})
    write(out / "archive-manifest.json", manifest_raw)
    write(out / "restoration-records.json", js(restoration))
    baseline = package["companion/baseline/heptatorch/_tensor.py"]
    owned = package["companion/owned/heptatorch/_tensor.py"]
    patch = package["companion/source.patch"]
    need(apply_patch(baseline, patch) == owned and apply_patch(owned, patch, True) == baseline, "whole frontend inverse")
    names = {r["path"].split("/")[-1] for r in inputs["files"] if r["path"].startswith("companion/baseline/heptatorch/")}
    need(len(names) == 13, "frozen thirteen-module companion")
    for name in names - {"_tensor.py"}:
        need(package["companion/baseline/heptatorch/" + name] == package["companion/owned/heptatorch/" + name],
             "unchanged companion module: " + name)
    runner = load_module(ROOT / "probes/runner.py", "_heptatorch_frozen_saved_protocol")
    totals = {"sessions": 0, "frames": 0, "commands": 0}
    groups = []
    unique = set()
    for group in inputs["groups"]:
        name = group["name"]
        current_raw = restored[name + "/report.json"][2]
        need(current_raw == package[group["current"]], "full current report copy: " + name)
        current, reference = json.loads(current_raw), json.loads(package[group["reference"]])
        plan = json.loads(package[group["plan"]])
        cases, prior = current["cases"], reference["cases"]
        need(len(cases) == len(prior) == len(plan) == group["cases"], "fixed population: " + name)
        need(current["status"] == "COMPLETE_ACTUAL_NATIVE_OWNERSHIP_OBSERVATIONS" and current["native_sessions"] == group["cases"]
             and current["Torch_executed"] is False and current["whole_source_bytes_and_nine_fields_unchanged"] is True,
             "historical collection report: " + name)
        need({key: current["native_image"][key] for key in ("bytes", "sha256")} == inputs["native_image"], "executed image binding")
        frames = commands = 0
        ids = []
        for case, before, planned in zip(cases, prior, plan):
            cid = case.get("id", case.get("case", {}).get("id"))
            need(cid == planned["id"], "fixed ordered case id")
            ids.append(cid)
            unique.add(cid)
            if "case" in case:
                need(case["case"] == planned, "complete constructor plan")
            else:
                need(case["backwards"] == planned["backwards"] and case["getters"] == planned["getters"], "repeat plan")
            need({key: value for key, value in case.items() if key != "transport"} ==
                 {key: value for key, value in before.items() if key != "transport"}, "all frozen semantic fields: " + cid)
            need(case["audit_before"] is True and case["audit_after"] is True and not case.get("errors", []), "case audits: " + cid)
            actual = runner.protocol(out / "records" / name / "traces" / cid)
            need(actual == case["transport"], "full saved protocol and report: " + cid)
            for key in ("frames", "commands", "requests", "responses"):
                need(actual[key] == before["transport"][key], "frozen complete wire expectation: " + cid + ":" + key)
            if group["owned_frontend"]:
                need(all(r["status"] == "REJECTED" and r["native_status"] == 1 for r in case["revocation"]), "owned result released: " + cid)
            else:
                need(sum(r["label"] == "gradient" and r["status"] == "LIVE" for r in case["revocation"]) == 1,
                     "native-owned old-frontend control: " + cid)
                need(all(r["status"] == "REJECTED" and r["native_status"] == 1 for r in case["revocation"]
                         if r["label"] != "gradient"), "other old-frontend releases: " + cid)
            frames += actual["frames"]
            commands += actual["commands"]
        trace_ids = {PurePosixPath(rel).parts[2] for rel in restored if len(PurePosixPath(rel).parts) > 3
                     and PurePosixPath(rel).parts[:2] == (name, "traces")}
        need(trace_ids == set(ids) and frames == group["frames"] and commands == group["commands"], "complete group trace inventory")
        totals["sessions"] += len(cases)
        totals["frames"] += frames
        totals["commands"] += commands
        groups.append({"name": name, "cases": len(cases), "frames": frames, "commands": commands, "status": "PASS"})
    need(totals == {"sessions": 31, "frames": 729, "commands": 869} and len(unique) == 18, "complete bounded coverage")
    source = json.loads(package["evidence/source-replay-report.json"])
    need(source["runtime_sha256"] == inputs["source"]["sha256"] and source["manifest_sha256"] == inputs["manifest"]["sha256"]
         and source["units"] == 34 and source["functions"] == 3878 and source["source_external_calls_after"] == 32631
         and source["all_34_parent_units_and_runtime_recovered_byte_for_byte"] is True
         and source["all_other_3877_function_bodies_unchanged"] is True, "historical exact source report")
    pair = json.loads(package["evidence/two-cold/report.json"])
    need(pair["status"] == "PASS" and len(pair["actual_pairs"]) == 38 and all(p["byte_equal"] is True for p in pair["actual_pairs"])
         and pair["all34_objects_link_request_image_and_tools_byte_equal"] is True
         and pair["native_sha256"] == inputs["native_image"]["sha256"], "historical two-cold report")
    need(source["limits"] == pair["limits"] == inputs["limits"] and len(inputs["limits"]) == 14, "fourteen original limits")
    for cold in ("cold-v1", "cold-v2"):
        report = json.loads(package["evidence/" + cold + "/report.json"])
        raw = package["evidence/" + cold + "/native/build.json"]
        build = json.loads(raw)
        need(pin(raw) == {"bytes": report["build_report_bytes"], "sha256": report["build_report_sha256"]}, "cold report binding")
        need(report["status"] == build["status"] == "PASS_NATIVE_BUILD_ONLY"
             and report["units"] == len(build["units"]) == 34 and len(build["processes"]) == report["child_processes"] == 35,
             "historical independent cold population")
        need(report["native_bytes"] == build["native_bytes"] == inputs["native_image"]["bytes"]
             and report["native_sha256"] == build["native_sha256"] == inputs["native_image"]["sha256"]
             and build["manifest_sha256"] == inputs["manifest"]["sha256"]
             and build["source_sha256"] == inputs["source"]["sha256"]
             and build["limits"] == report["limits"] == inputs["limits"], "historical cold image and source")
        need(report["all14_limits_unchanged"] is True and report["all_child_processes_zero_and_complete"] is True
             and all(p["exit_code"] == 0 and p["stdout_EOF"] is True and p["stderr_EOF"] is True for p in build["processes"]),
             "historical compiler and linker terminals")
    adapter = load_module(ROOT / "relocate_probes.py", "_heptatorch_fixed_probe_relocator")
    relocation = adapter.materialize(out / "relocated-probes")
    need(relocation["status"] == "PASS" and all(r["full_source_inverse"] for r in relocation["probes"]), "explicit probe adapter")
    for rel, (path, before, raw) in watch.items():
        need(physical(path) == before and path.read_bytes() == raw, "package source bytes and current9 unchanged: " + rel)
    for rel, (path, before, raw) in restored.items():
        need(physical(path) == before and path.read_bytes() == raw, "restored bytes and current9 unchanged: " + rel)
    report = {"schema": "heptatorch.grad-owned-saved-reader-result.r39.v1",
              "status": "PASS_SAVED_WIRE_AND_FROZEN_REPORTS", "groups": groups, **totals,
              "fixed_unique_cases": len(unique), "archive_members": len(members), "original_files": len(rows),
              "original_file_bytes": wire["uncompressed_bytes"], "package_input_files_including_contract": len(watch),
              "all_saved_frame_bytes_and_protocol_verified": True, "all_frozen_semantic_fields_exact": True,
              "all_saved_request_response_bytes_match_frozen_hashes": True, "all18_owned_release_cases_revoked_status1": True,
              "native_only13_expected_public_references_remain_live": True, "bounded_frontend_full_inverse": True,
              "explicit_probe_root_adapter_full_inverse": True, "historical_source_and_two_cold_report_consistency": True,
              "all_package_and_restored_bytes_and_current9_unchanged": True,
              "historical_physical_identity_preserved_as_data_only": True, "source_paths_not_repopulated": True,
              "native_image_executed": False, "compiler_or_linker_executed": False, "Torch_executed": False,
              "cold_object_bytes_reinspected_by_this_reader": False, "native_image_bytes_bundled": False,
              "fresh_numerical_qualification": False, "default_frontend_changed": False,
              "all17_global_gates": "HOLD", "full_rewrite_complete": False}
    write(out / "report.json", js(report))
    print(json.dumps({"status": report["status"], **totals, "unique_cases": len(unique),
                      "original_files": len(rows), "native_image_executed": False, "all17_global_gates": "HOLD"}, sort_keys=True))
    return report
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    run(args.output)
if __name__ == "__main__":
    main()
