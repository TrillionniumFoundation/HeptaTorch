#!/usr/bin/env python3
"""Recover the exact historical 9d0b complete113 source from immutable inputs."""
import argparse, hashlib, json, os, re, resource, signal, stat, time, traceback, zlib
from pathlib import Path

def require(value, message):
    if not value:
        raise AssertionError(message)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def pin(raw):
    git = hashlib.sha1()
    git.update(b"blob " + str(len(raw)).encode() + b"\0")
    git.update(raw)
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "git_blob_sha": git.hexdigest(), "CRC": zlib.crc32(raw) & 0xffffffff}

def match(raw, expected, label):
    actual = pin(raw)
    for key in ("bytes", "sha256", "git_blob_sha", "CRC"):
        if key in expected:
            require(actual[key] == expected[key], label + ": " + key)
    return actual

def physical(path):
    s = path.stat()
    return {k: getattr(s, "st_" + k) for k in
            ("dev", "ino", "size", "mtime_ns", "ctime_ns", "mode", "uid", "gid", "nlink")}

def ordinary(path):
    require(path.is_absolute(), "absolute input path")
    require(not any(p.is_symlink() for p in (path, *path.parents)), "no symlink inputs")
    s = path.stat()
    require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, "single regular input")

def read_fixed(path, expected, watch):
    ordinary(path)
    before = physical(path)
    raw = path.read_bytes()
    actual = match(raw, expected, str(path))
    require(physical(path) == before, "stable full read: " + str(path))
    watch[str(path)] = {"physical": before, "pin": actual}
    return raw

def replace_once(raw, before, after, label):
    require(raw.count(before) == 1, "one complete before body: " + label)
    position = raw.index(before)
    result = raw[:position] + after + raw[position + len(before):]
    require(result.count(after) == 1, "one complete after body: " + label)
    require(result.replace(after, before, 1) == raw, "whole inverse: " + label)
    return result, position

def full_function(raw, name):
    matches = list(re.finditer(rb"(?m)^fn " + re.escape(name.encode()) +
                              rb"\([^\n]*\n(?:(?!^end$)[\s\S])*?^end\n", raw))
    require(len(matches) == 1, "one whole named definition: " + name)
    return matches[0].group(0)

def canonical_manifest(profile, inventory, relation):
    runtime = inventory["source82/tools/current_runtime/source/runtime.hepta"]
    result = {"schema": "heptatorch.complete-runtime-source.v1", "name": profile["name"],
              "runtime": {"path": "runtime.hepta", "sha256": runtime["sha256"],
                          **{k: profile["source_counts"][k] for k in
                             ("functions", "blocks", "instructions")}},
              "units": [{"name": row["name"], "path": "units/" + row["name"] + ".hepta",
                         "sha256": inventory["source82/tools/current_runtime/source/units/" +
                                             row["name"] + ".hepta"]["sha256"]}
                        for row in relation["units"]]}
    return encode(result)

def validate_inventory(inventory, label):
    require(len(inventory["members"]) == 113, label + " 113 paths")
    result = {}
    for row in inventory["members"]:
        name = row["path"]
        require(isinstance(name, str) and name and not name.startswith("/") and
                "\\" not in name and all(p not in ("", ".", "..") for p in name.split("/")),
                label + " ordinary relative path")
        require(name not in result, label + " unique path")
        result[name] = row
    require(len([p for p in result if "/source/units/" in p]) == 64, label + " all64 units")
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--baseline-package", type=Path, required=True)
    parser.add_argument("--artifact-readback", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))
    signal.alarm(45)
    started = time.monotonic()
    cpu_started = time.process_time()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    package = output / "package"
    package.mkdir()
    watch = {}
    report = {"schema": "heptatorch.local.exact-9d0b-complete113-recovery.v1",
              "status": "FAIL", "new_local_physical_identity": True,
              "H_process_started": False, "native_executed": False, "models_executed": False,
              "full_SOURCE_admission": None, "Core_gate_grant_issued": False,
              "historical_native_qualification_transferred": False,
              "original_gzip_or_ZIP_bytes_reconstructed": False}
    try:
        inputs_dir = args.inputs.absolute()
        table_raw = read_fixed(inputs_dir / "FIXED_INPUTS.json", {}, watch)
        table = json.loads(table_raw)
        require(table["schema"] == "heptatorch.exact-9d0b-recovery.fixed-inputs.v1", "fixed input table")
        texts = {}
        for row in table["files"]:
            name = row["name"]
            require(name not in texts and re.fullmatch(r"[A-Za-z0-9_.-]+", name), "fixed input name")
            texts[name] = read_fixed(inputs_dir / name, row, watch)
        parent = validate_inventory(json.loads(texts["PARENT_7CD_INDEX.json"]), "parent")
        current = validate_inventory(json.loads(texts["CANDIDATE_9D0B_INDEX.json"]), "candidate")
        require(set(parent) == set(current), "identical complete113 path population")
        relation = json.loads(texts["COMPLETE_TWELVE_FUNCTION_RELATION.json"])
        require(relation["schema"] == "heptatorch.nonentry-dead-parameter-complete-source-relation.v1",
                "original twelve-function relation")
        require(len(relation["units"]) == 64 and len(relation["functions"]) == 12, "64 / 12 population")
        require(len({u["name"] for u in relation["units"]}) == 64 and
                len({f["function"] for f in relation["functions"]}) == 12, "unique complete relation")
        require(sum(f["removed_nonentry_parameters"] for f in relation["functions"]) == 89 and
                sum(f["removed_incoming_argument_slots"] for f in relation["functions"]) == 138,
                "original dead-argument census")
        artifact_raw = read_fixed(args.artifact_readback.absolute(),
                                  {"bytes": 198123, "sha256": "f408be684a29538014abb676b6ae32fa7a3a7c75ea3b10e174244b3f363bb840"}, watch)
        artifact = json.loads(artifact_raw)
        require(artifact["artifact_id"] == 18382311829 and artifact["files"] == 873 and
                artifact["member_bytes"] == 302774099 and
                artifact["all_member_CRC_and_EOF_read"] is True, "bound original full-artifact extraction report")
        archive_members = {r["path"]: r for r in artifact["members"]}
        require(len(archive_members) == 873, "unique full original artifact census")
        baseline = args.baseline_package.absolute()
        require(baseline.is_dir() and not baseline.is_symlink(), "ordinary source package directory")
        found = {p.relative_to(baseline).as_posix() for p in baseline.rglob("*") if p.is_file()}
        require(found == set(parent), "baseline complete113 path population")
        original = {}
        baseline_rows = []
        for name in sorted(parent):
            archived_name = "candidate-preparation/package/" + name
            require(archived_name in archive_members, "full artifact source member: " + name)
            raw = read_fixed(baseline / name, archive_members[archived_name], watch)
            original[name] = raw
            baseline_rows.append({"path": name, **pin(raw), "archive_path": archived_name})
        runtime_path = "source82/tools/current_runtime/source/runtime.hepta"
        unit_prefix = "source82/tools/current_runtime/source/units/"
        baseline_runtime = original[runtime_path]
        match(baseline_runtime, {"bytes": 15674964,
                                "sha256": "6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd"},
              "exact historical 6e6 runtime")
        te_before = full_function(baseline_runtime, "te220_tensor")
        match(te_before, {"bytes": 1150,
                         "sha256": "42afe8d435ae7f7cdb1149fc71492ec832e7c936ba1bf1af8ce0572808b5daee"},
              "original empty-leaf whole function")
        te_after = texts["TE220_8762_COMPLETE.hepta"]
        where_before = texts["WHERE_BEFORE_COMPLETE.hepta"]
        where_after = texts["WHERE_AFTER_COMPLETE.hepta"]
        te_alpha = texts["TE220_ALPHA_COMPLETE.hepta"]
        alpha_relation = json.loads(texts["TE220_ALPHA_COMPLETE_RELATION.json"])
        require(alpha_relation["before"]["whole_utf8"].encode() == te_after and
                alpha_relation["after"]["whole_utf8"].encode() == te_alpha, "whole alpha relation")
        where_relation = json.loads(texts["WHERE_COMPLETE_RELATION.json"])
        require(where_relation["candidate_function"]["whole_utf8"].encode() == where_after,
                "whole final where body from frozen relation")
        prior_edits = [("te220-empty-gradient", te_before, te_after),
                       ("where-bool-half-float", where_before, where_after),
                       ("te220-native-block-alpha", te_after, te_alpha)]
        pre = dict(original)
        prior_rows = []
        for label, before, after in prior_edits:
            runtime_before = pre[runtime_path]
            pre[runtime_path], pos = replace_once(runtime_before, before, after, "runtime/" + label)
            owners = [name for name, raw in pre.items() if name.startswith(unit_prefix) and before in raw]
            require(len(owners) == 1, "one complete owning unit for prior edit: " + label)
            owner = owners[0]
            unit_before = pre[owner]
            pre[owner], unit_pos = replace_once(unit_before, before, after, owner + "/" + label)
            prior_rows.append({"label": label, "complete_function_before": pin(before),
                               "complete_function_after": pin(after), "runtime_before": pin(runtime_before),
                               "runtime_after": pin(pre[runtime_path]), "runtime_offset": pos,
                               "unit": owner, "unit_before": pin(unit_before), "unit_after": pin(pre[owner]),
                               "unit_offset": unit_pos, "entire_runtime_and_unit_inverse_equal": True})
            if label == "te220-empty-gradient":
                match(pre[runtime_path], {"bytes": 15675715,
                                         "sha256": "8762b923955b76eae48e37dbdaa1eb378cc63f4c5894d45a40dd51bc7a8ddb60"},
                      "exact intermediate 8762 runtime")
        match(pre[runtime_path], parent[runtime_path], "exact whole recovered 7cd runtime")
        parent_profile = json.loads(texts["PARENT_PROFILE.json"])
        current_profile = json.loads(texts["CANDIDATE_PROFILE.json"])
        pre["PROFILE.json"] = texts["PARENT_PROFILE.json"]
        manifest_path = "source82/tools/current_runtime/source/manifest.json"
        pre[manifest_path] = canonical_manifest(parent_profile, parent, relation)
        match(pre[manifest_path], parent[manifest_path], "exact parent manifest")
        for name, expected in parent.items():
            match(pre[name], expected, "complete113 parent " + name)
        post = dict(pre)
        dead_rows = []
        for f in relation["functions"]:
            before = f["complete_before_utf8"].encode()
            after = f["complete_after_utf8"].encode()
            match(before, f["before"], "whole original function " + f["function"])
            match(after, f["after"], "whole new function " + f["function"])
            unit_path = unit_prefix + f["unit"] + ".hepta"
            post[runtime_path], runtime_pos = replace_once(post[runtime_path], before, after,
                                                          "new runtime/" + f["function"])
            post[unit_path], unit_pos = replace_once(post[unit_path], before, after,
                                                    unit_path + "/" + f["function"])
            dead_rows.append({"function": f["function"], "unit": unit_path,
                              "before": pin(before), "after": pin(after),
                              "runtime_offset": runtime_pos, "unit_offset": unit_pos,
                              "whole_each_step_inverse_equal": True})
        inverse_runtime = post[runtime_path]
        inverse_units = {unit_prefix + u["name"] + ".hepta": post[unit_prefix + u["name"] + ".hepta"]
                         for u in relation["units"]}
        for f in reversed(relation["functions"]):
            before, after = f["complete_before_utf8"].encode(), f["complete_after_utf8"].encode()
            inverse_runtime, _ = replace_once(inverse_runtime, after, before, "reverse runtime/" + f["function"])
            path = unit_prefix + f["unit"] + ".hepta"
            inverse_units[path], _ = replace_once(inverse_units[path], after, before, "reverse unit/" + f["function"])
        require(inverse_runtime == pre[runtime_path], "entire 9d0b to 7cd runtime inverse")
        for path, raw in inverse_units.items():
            require(raw == pre[path], "entire all64 unit inverse: " + path)
        post["PROFILE.json"] = texts["CANDIDATE_PROFILE.json"]
        post[manifest_path] = canonical_manifest(current_profile, current, relation)
        require(set(post) == set(current), "exact final113 output paths")
        output_rows = []
        for name in sorted(post):
            actual = match(post[name], current[name], "exact final source member " + name)
            target = package / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(post[name])
                stream.flush()
                os.fsync(stream.fileno())
            identity = physical(target)
            require(target.read_bytes() == post[name] and physical(target) == identity,
                    "complete stable output readback: " + name)
            output_rows.append({"path": name, **actual, "new_local_physical": identity})
        require({p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file()} == set(current),
                "no extra output members")
        for path, row in watch.items():
            target = Path(path)
            require(physical(target) == row["physical"], "all input entities unchanged: " + path)
            match(target.read_bytes(), row["pin"], "all input bytes unchanged: " + path)
        report.update(status="PASS_EXACT_9D0B_COMPLETE113_SOURCE_RECOVERY",
                      baseline_original_artifact=pin(artifact_raw), baseline_source_members=baseline_rows,
                      parent_7cd_complete113_match=True, prior_three_function_edits=prior_rows,
                      complete_twelve_function_edits=dead_rows, whole_runtime_inverse_equal=True,
                      whole_all64_unit_inverses_equal=True, all113_final_members=output_rows,
                      files=113, logical_bytes=sum(len(x) for x in post.values()),
                      unique_bodies=len({r["git_blob_sha"] for r in output_rows}),
                      final_runtime=pin(post[runtime_path]), all_inputs_unchanged=True,
                      actual_input_entities=watch, fixed_input_table=pin(table_raw))
    except BaseException as exc:
        report["exception"] = {"type": type(exc).__name__, "message": str(exc),
                               "traceback": traceback.format_exc()}
    finally:
        report.update(elapsed_seconds=time.monotonic() - started,
                      cpu_seconds=time.process_time() - cpu_started,
                      reported_limits={"RLIMIT_CPU": list(resource.getrlimit(resource.RLIMIT_CPU)),
                                       "RLIMIT_AS": list(resource.getrlimit(resource.RLIMIT_AS)),
                                       "alarm_seconds_requested": 45},
                      aggregate_cgroup_qualification=False)
        raw = encode(report)
        destination = output / "REPORT.json"
        with destination.open("xb") as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
        require(destination.read_bytes() == raw, "entire report readback")
        print(json.dumps({"status": report["status"], "report": {"path": str(destination), **pin(raw)},
                          "files": report.get("files"), "logical_bytes": report.get("logical_bytes"),
                          "runtime": report.get("final_runtime"),
                          "elapsed_seconds": report["elapsed_seconds"], "exception": report.get("exception")},
                         sort_keys=True), flush=True)
    return 0 if report["status"] == "PASS_EXACT_9D0B_COMPLETE113_SOURCE_RECOVERY" else 1

if __name__ == "__main__":
    raise SystemExit(main())
