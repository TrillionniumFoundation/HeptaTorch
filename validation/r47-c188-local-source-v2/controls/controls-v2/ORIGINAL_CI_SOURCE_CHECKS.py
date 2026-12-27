"""Run the fixed CDE822e/half18/source/client chain as new bounded CI stages.

Every product command is a published source-only CLI.  No HIA compiler, linker,
Torch process, native image or qualification population is launched here.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time
import traceback
import types

GROUPS = (("source82", "source82", 82), ("client14", "client14", 14),
          ("canonical_client14", "canonical-client14", 14))

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def ident(row):
    return {key: row[key] for key in ("bytes", "sha256")}

def unique(rows):
    result = {}
    for key, value in rows:
        need(key not in result, "duplicate JSON member")
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def absolute(value):
    return Path(os.path.abspath(os.fspath(value)))

def relative(name):
    path = Path(name)
    need(bool(name) and not path.is_absolute() and ".." not in path.parts
         and path.as_posix() == name, "normalized relative path required")
    return path

def no_links(path):
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
         "absolute non-symlink path required")

def read(path, expected=None):
    no_links(path)
    with path.open("rb") as source:
        before = os.fstat(source.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "regular single-link input required")
        raw = source.read()
        after = os.fstat(source.fileno())
    current = path.lstat()
    need(all(getattr(before, name) == getattr(after, name) == getattr(current, name)
             for name in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "input changed during complete read")
    if expected is not None:
        need(pin(raw) == ident(expected), "complete file identity: " + str(path))
    return raw

def entry(path):
    return dict(path=str(path), **pin(read(path)))

def put(path, value):
    raw = value if isinstance(value, bytes) else encode(value)
    no_links(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as destination:
        destination.write(raw)
        destination.flush()
        os.fsync(destination.fileno())
    need(read(path) == raw, "complete output readback")
    return dict(path=str(path), **pin(raw))

def members(root):
    no_links(root)
    need(root.is_dir(), "member directory required: " + str(root))
    names = set()
    for path in root.rglob("*"):
        no_links(path)
        mode = path.lstat().st_mode
        need(stat.S_ISDIR(mode) or stat.S_ISREG(mode), "ordinary member required")
        if stat.S_ISREG(mode):
            names.add(path.relative_to(root).as_posix())
    return names

def select(value, keys):
    for key in keys:
        value = value[key]
    return value

def capacity(root):
    value = os.statvfs(root)
    return dict(available_bytes=value.f_bavail * value.f_frsize,
                available_inodes=value.f_favail, block_size=value.f_frsize)

def verify_assembly(root, index, exact_paths=False):
    result = {}
    for group, directory, count in GROUPS:
        need(len(index[group]) == count, "complete source/client index population")
        folder = root / directory
        need(members(folder) == set(index[group]), "exact assembly members: " + group)
        result[group] = {}
        for name, expected in index[group].items():
            path = folder / relative(name)
            raw = read(path, expected)
            if exact_paths:
                need(expected["path"] == str(path), "current output path identity")
            result[group][name] = pin(raw)
    return result

def verify_final(out, cfg):
    combined_root = out / "combined"
    material_root = out / "half-clients"
    source_index = parse(read(combined_root / "STATIC_SOURCE_INDEX.json"))
    final_index = parse(read(material_root / "STATIC_SOURCE_INDEX.json"))
    need(source_index["schema"] == "r47.portable-combined-cast-half-view-source.v1",
         "exact combined source schema")
    need(final_index["schema"] == "r47.combined-source-unified-half-clients.v1",
         "exact integrated source schema")
    need(final_index["unit_count"] == source_index["unit_count"] == 64
         and final_index["limits"] == source_index["limits"] == cfg["limits"],
         "original64 and complete14 limits")
    for key in ("functions", "blocks", "instructions", "external_calls"):
        need(final_index[key] == source_index[key], "source aggregate unchanged")
    source = verify_assembly(combined_root / "candidate", source_index, True)
    final = verify_assembly(material_root / "candidate", final_index, True)
    need(source["source82"] == final["source82"], "all82 source identities unchanged")
    for name in source["source82"]:
        need(read(combined_root / "candidate/source82" / relative(name)) ==
             read(material_root / "candidate/source82" / relative(name)),
             "all82 source bytes unchanged")
    client_index = parse(read(material_root / "CLIENT_INDEX.json"))
    need(client_index["client_count"] == 28, "complete28 client output")
    for group in ("client14", "canonical_client14"):
        need(members(material_root / group) == set(client_index[group]),
             "complete standalone client members")
        for name, expected in client_index[group].items():
            body = read(material_root / group / relative(name), expected)
            need(pin(body) == final[group][name], "standalone and candidate client bytes")
    report = parse(read(material_root / "REPORT.json"))
    need(report["status"] == "PASS_CLIENT_SOURCE_AND_SYNTAX_ONLY"
         and report["complete_client28_forward_inverse"]
         and report["source82_unchanged"] and report["integrated_candidate"]
         and report["original_source_gate"] is not None, "actual integrated source gates")
    need(report["compiler_executed"] is False and report["native_executed"] is False
         and report["original_native_results_transferred"] is False
         and report["full_SOURCE"] is None, "source-only qualification boundary")
    for key in ("actual_cold", "actual_native", "actual_full_SOURCE"):
        need(final_index[key] is None, "no inherited native qualification")
    return dict(source_index=entry(combined_root / "STATIC_SOURCE_INDEX.json"),
                final_index=entry(material_root / "STATIC_SOURCE_INDEX.json"),
                client_index=entry(material_root / "CLIENT_INDEX.json"),
                final_report=entry(material_root / "REPORT.json"),
                source_files=82, client_files=28, all82_byte_equal=True,
                all28_standalone_and_candidate_equal=True, original14_limits=cfg["limits"],
                compiler_executed=False, native_executed=False, full_SOURCE_admission=None)

def verify_fill(out, cfg, repo):
    before_root, after_root = out / "half-clients", out / "bfloat16-fill"
    before_index = parse(read(before_root / "STATIC_SOURCE_INDEX.json"))
    after_index = parse(read(after_root / "STATIC_SOURCE_INDEX.json"))
    need(before_index["schema"] == "r47.combined-source-unified-half-clients.v1"
         and after_index["schema"] == "r47.bf16-cast-nograd-fill-source.v1",
         "explicit before-fill and after-fill schemas")
    need(before_index["unit_count"] == after_index["unit_count"] == 64
         and before_index["limits"] == after_index["limits"] == cfg["limits"],
         "fill preserves all64 and original14 limits")
    spec_path = cfg["bfloat16_fill"]["spec"]
    spec = parse(read(repo / relative(spec_path), cfg["repository_inputs"][spec_path]))
    expected_changes = sorted(["tools/current_runtime/source/runtime.hepta",
                               "tools/current_runtime/source/manifest.json", spec["owner"]])
    need(len(set(expected_changes)) == 3, "one runtime, one owner and one manifest")
    before = verify_assembly(before_root / "candidate", before_index, True)
    after = verify_assembly(after_root / "candidate", after_index, True)
    changed = []
    for name in before["source82"]:
        left = read(before_root / "candidate/source82" / relative(name))
        right = read(after_root / "candidate/source82" / relative(name))
        if left != right:
            changed.append(name)
    need(sorted(changed) == expected_changes, "only three exact fill source members change")
    for group, directory, count in GROUPS[1:]:
        need(before[group] == after[group], "all28 client identities unchanged by fill")
        for name in before[group]:
            need(read(before_root / "candidate" / directory / relative(name)) ==
                 read(after_root / "candidate" / directory / relative(name)),
                 "all28 client bytes unchanged by fill")
    increments = {"functions": 0, "blocks": 2, "instructions": 17, "external_calls": 1}
    for key, increment in increments.items():
        need(after_index[key] == before_index[key] + increment,
             "exact fill aggregate increment: " + key)
    report_path = after_root / "REPORT.json"
    report = parse(read(report_path))
    need(report["status"] == "PASS_EXACT_BF16_FILL_SOURCE_ONLY"
         and report["changed_functions"] == [spec["function"]]
         and sorted(report["changed_source_members"]) == expected_changes
         and report["all28_clients_unchanged"], "actual one-function fill source report")
    need(report["original_parent_gate"] is not None
         and report["original64_source_gate"] is not None, "actual original fill source gates")
    for key in increments:
        need(report["original_parent_gate"][key] == before_index[key]
             and report["original64_source_gate"][key] == after_index[key],
             "actual gate counts agree with both output indexes")
    need(report["compiler_executed"] is False and report["native_executed"] is False
         and report["original318_qualification"] is None
         and report["image_size_unmeasured"] is True, "fill source-only qualification boundary")
    for key in ("actual_cold", "actual_native", "actual_full_SOURCE"):
        need(after_index[key] is None, "no transferred fill native qualification")
    return dict(before_fill_index=entry(before_root / "STATIC_SOURCE_INDEX.json"),
                after_fill_index=entry(after_root / "STATIC_SOURCE_INDEX.json"),
                fill_report=entry(report_path), changed_source_members=expected_changes,
                changed_function=spec["function"], source_files=82, client_files=28,
                all28_clients_byte_equal=True, original14_limits=cfg["limits"],
                exact_source_count_increments=increments, native_image_size_measured=False,
                compiler_executed=False, native_executed=False, full_SOURCE_admission=None)

def verify_format(out, cfg, repo):
    before_root, after_root = out / "bfloat16-fill", out / "half-channels-last"
    before_index_path = before_root / "STATIC_SOURCE_INDEX.json"
    after_index_path = after_root / "STATIC_SOURCE_INDEX.json"
    before_index, after_index = parse(read(before_index_path)), parse(read(after_index_path))
    need(before_index["schema"] == "r47.bf16-cast-nograd-fill-source.v1"
         and after_index["schema"] == "r47.half-channels-last-direct-cast-source.v1",
         "explicit before-format and after-format source schemas")
    need(before_index["unit_count"] == after_index["unit_count"] == 64
         and before_index["limits"] == after_index["limits"] == cfg["limits"],
         "format preserves all64 and original14 limits")
    spec_path = cfg["half_channels_last"]["spec"]
    spec = parse(read(repo / relative(spec_path), cfg["repository_inputs"][spec_path]))
    need(spec["schema"] == "r47.half-channels-last-direct-cast-complete-source.v1"
         and spec["frontend"]["complex_target_extension_enabled"] is False
         and spec["entry_scope"]["frontend_complex_extension_enabled"] is False,
         "fixed real-only format specification")
    functions = spec["functions"]
    need(sorted(functions) == sorted(cfg["half_channels_last"]["functions"])
         and len(functions) == 3, "exact three format functions")
    expected_changes = sorted({
        "tools/current_runtime/source/runtime.hepta",
        "tools/current_runtime/source/manifest.json",
        *(row["owner"] for row in functions.values()),
    })
    need(len(expected_changes) == 5, "runtime, manifest and three distinct owners")
    before = verify_assembly(before_root / "candidate", before_index, True)
    after = verify_assembly(after_root / "candidate", after_index, True)
    changed = []
    for name in before["source82"]:
        left = read(before_root / "candidate/source82" / relative(name))
        right = read(after_root / "candidate/source82" / relative(name))
        if left != right:
            changed.append(name)
    need(sorted(changed) == expected_changes, "only five exact format source members change")
    client_changes = {}
    for role, group, directory in (("matching", "client14", "client14"),
                                    ("canonical", "canonical_client14", "canonical-client14")):
        row = spec["frontend"]["roles"][role]
        changed_client = []
        for name in before[group]:
            left = read(before_root / "candidate" / directory / relative(name))
            right = read(after_root / "candidate" / directory / relative(name))
            if left != right:
                changed_client.append(name)
            if name == "heptatorch/_tensor.py":
                need(pin(left) == ident(row["parent_file"])
                     and pin(right) == ident(row["candidate_file"]),
                     "whole fixed before/after format Tensor source")
                old = row["whole_before_method_utf8"].encode()
                new = row["whole_after_method_utf8"].encode()
                need(pin(old) == ident(row["before"]) and pin(new) == ident(row["after"])
                     and len(old) == 5021 and len(new) == 6230,
                     "exact complete format methods")
                need(left.count(old) == right.count(new) == 1
                     and left.replace(old, new, 1) == right
                     and right.replace(new, old, 1) == left,
                     "whole frontend file forward and inverse")
            else:
                need(left == right, "other26 client bytes unchanged")
            ast.parse(left, filename=group + "/before/" + name)
            ast.parse(right, filename=group + "/after/" + name)
        need(changed_client == ["heptatorch/_tensor.py"], "only one Tensor file per client")
        client_changes[group] = changed_client
    increments = {"functions": 0, "blocks": 9, "instructions": 117}
    for key, increment in increments.items():
        need(after_index[key] == before_index[key] + increment,
             "exact format aggregate increment: " + key)
    report_path = after_root / "REPORT.json"
    report = parse(read(report_path))
    need(report["status"] == "PASS_EXACT_HALF_CHANNELS_LAST_DIRECT_CAST_SOURCE_ONLY"
         and report["changed_functions"] == sorted(functions)
         and sorted(report["changed_source_members"]) == expected_changes
         and report["changed_client_files"] == client_changes
         and report["complete82_and28_forward_inverse"] is True
         and report["all26_other_clients_unchanged"] is True
         and report["all28_Python_AST_parsed"] is True,
         "actual complete format source/client report")
    need(report["original18797_builder_source_gate_executed"] is True
         and report["original_parent_gate"] is not None
         and report["original64_source_gate"] is not None
         and report["original14limits"] == cfg["limits"],
         "actual original format source gates")
    for key in ("functions", "blocks", "instructions", "external_calls"):
        need(report["original_parent_gate"][key] == before_index[key]
             and report["original64_source_gate"][key] == after_index[key],
             "format gate counts agree with both actual source indexes")
    need(report["blocks_added"] == 9 and report["instructions_added"] == 117
         and report["no_new_functions"] is True
         and report["external_call_sites_added"] ==
             after_index["external_calls"] - before_index["external_calls"],
         "complete format increment and unchanged definition population")
    need(report["no_added_scan19_edge"] is True
         and report["complex_sibling_enabled"] is False
         and report["complex_frontend_extension_enabled"] is False,
         "no scan19 cycle or complex extension")
    need(report["input_source_schema"] == before_index["schema"]
         and report["input_source_index"] == entry(before_index_path)
         and after_index["parent_index"] == entry(before_index_path),
         "exact actual before-format index binding")
    for key in ("compiler_executed", "linker_executed", "native_executed",
                "Torch_executed", "historical_job_replayed"):
        need(report[key] is False, "format source-only execution boundary: " + key)
    for key in ("actual_cold", "actual_native", "full_SOURCE_admission",
                "original2819_qualification", "original3043_qualification"):
        need(report[key] is None, "no transferred format qualification: " + key)
    for key in ("actual_cold", "actual_native", "actual_full_SOURCE"):
        need(after_index[key] is None, "no transferred native source index qualification")
    need(report["image_size_unmeasured"] is True, "no fabricated compiled image measurement")
    return dict(before_format_index=entry(before_index_path),
                after_format_index=entry(after_index_path), format_report=entry(report_path),
                changed_source_members=expected_changes, changed_functions=sorted(functions),
                changed_client_files=client_changes, source_files=82, client_files=28,
                other26_clients_byte_equal=True, complete_two_Tensor_forward_inverse=True,
                original14_limits=cfg["limits"], exact_source_count_increments=increments,
                no_added_scan19_edge=True, complex_sibling_enabled=False,
                complex_frontend_extension_enabled=False, native_image_size_measured=False,
                compiler_executed=False, native_executed=False, full_SOURCE_admission=None)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repository", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, "invoke /usr/bin/python3 -I -S -B")
    repo, out = absolute(args.repository), absolute(args.output)
    code = absolute(__file__).parent
    for path in (repo, code, out):
        no_links(path)
    need(repo.is_dir() and not out.exists() and out != repo
         and repo not in out.parents and out not in repo.parents,
         "fresh output outside checkout required")
    out.mkdir(parents=True)
    result = dict(schema="r47.unified-cast-half-source.new-ci.v1", status="PREPARING",
                  stages=[], new_CI_execution=True, original_ai395_readback=False,
                  original_jobs_restarted=False, compiler_executed=False,
                  linker_executed=False, native_executed=False, Torch_executed=False,
                  cold_qualification=None, native_qualification=None,
                  full_SOURCE_admission=None, historical_qualification_transferred=False,
                  started_time_ns=time.time_ns(), initial_capacity=capacity(out))
    cfg = None
    try:
        identity = {key: os.environ.get(name, "") for key, name in
                    (("run_id", "GITHUB_RUN_ID"), ("run_attempt", "GITHUB_RUN_ATTEMPT"),
                     ("commit", "GITHUB_SHA"), ("workflow", "GITHUB_WORKFLOW"),
                     ("repository", "GITHUB_REPOSITORY"))}
        need(re.fullmatch("[0-9]+", identity["run_id"])
             and re.fullmatch("[0-9]+", identity["run_attempt"])
             and re.fullmatch("[0-9a-f]{40}", identity["commit"]),
             "actual GitHub run identity required")
        need(identity["repository"] == "TrillionniumFoundation/HeptaTorch",
             "fixed repository")
        head = subprocess.run(["/usr/bin/git", "-C", str(repo), "rev-parse", "HEAD"],
                              capture_output=True, check=True, timeout=15)
        need(not head.stderr and head.stdout.decode().strip() == identity["commit"],
             "actual checked-out commit")
        result.update(identity=identity, host=dict(uname=list(os.uname()),
                      python=sys.version, executable=sys.executable))
        need(Path("/sys/fs/cgroup/cgroup.controllers").is_file(), "cgroup v2 required")
        sudo = subprocess.run(["/usr/bin/sudo", "-n", "true"],
                              capture_output=True, timeout=10)
        need(sudo.returncode == 0, "passwordless system-service supervisor required")
        lock = parse(read(code / "LOCK.json"))
        manifest = parse(read(code / "PACKAGE_MANIFEST.json", lock["manifest"]))
        need(members(code) == set(manifest["files"]) | {"PACKAGE_MANIFEST.json", "LOCK.json"},
             "complete exact CI package membership")
        for name, expected in manifest["files"].items():
            read(code / relative(name), expected)
        cfg = parse(read(code / "INPUTS.json"))
        need(cfg["stage_count"] == len(cfg["stages"]) == 11, "fixed eleven-stage chain")
        need(len(cfg["limits"]) == 14, "complete original limit population")
        fixed = {name: read(repo / relative(name), expected)
                 for name, expected in cfg["repository_inputs"].items()}
        for name, expected in cfg["scripts"].items():
            body = read(code / relative(name), expected)
            if name.endswith(".py"):
                ast.parse(body, filename=name)
        revision = parse(read(code / "CONTROL_REVISION.json"))
        need(revision["whole_after_utf8"].encode() == read(code / "RUN_CI.py")
             and pin(read(code / "RUN_CI.py")) == revision["after"],
             "complete current orchestrator recorded")
        need(pin(revision["whole_before_utf8"].encode()) == revision["before"],
             "complete prior orchestrator recorded")
        projected = revision["whole_before_utf8"]
        for change in revision["changes"]:
            need(projected.count(change["before"]) == 1, "unique control forward preimage")
            projected = projected.replace(change["before"], change["after"], 1)
        need(projected == revision["whole_after_utf8"], "whole control forward")
        for change in reversed(revision["changes"]):
            need(projected.count(change["after"]) == 1, "unique control inverse preimage")
            projected = projected.replace(change["after"], change["before"], 1)
        need(projected == revision["whole_before_utf8"], "whole control inverse")
        need(revision["original_cgroup_helper_unchanged"]
             and revision["original_stage_entry_unchanged"],
             "unchanged supervisor and observation contracts")
        helper_body = read(code / "ORIGINAL_CGROUP_RUNNER.py",
                           cfg["scripts"]["ORIGINAL_CGROUP_RUNNER.py"])
        stage_body = read(code / "STAGE_ENTRY.py", cfg["scripts"]["STAGE_ENTRY.py"])
        need(pin(helper_body) == cfg["supervisor_origin"]["helper"]
             and pin(stage_body) == cfg["supervisor_origin"]["stage_entry"],
             "whole original supervisor and stage observer")
        old_calls = {}
        for node in ast.walk(ast.parse(helper_body)):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id == "bound" and len(node.args) >= 5
                    and isinstance(node.args[0], ast.Constant)):
                old_calls[node.args[0].value] = (
                    ast.literal_eval(node.args[3]), ast.literal_eval(node.args[4]))
        half_parent = parse(fixed[cfg["half_pipeline_inputs"]])
        need(len(half_parent["stages"]) == 5, "complete original half pipeline")
        resources = []
        for stage in cfg["stages"]:
            provenance = stage["budget_provenance"]
            current = (stage["timeout_seconds"], stage["memory_max_bytes"])
            if provenance["kind"] == "original_half_cli":
                row = next(row for row in half_parent["original_budgets"]
                           if row["name"] == provenance["original_name"])
                document = parse(read(repo / relative(row["document"]), row["document_identity"]))
                value = select(document, row["selector"])
                if row["json_string"]:
                    value = parse(value)
                need(current == (value["timeout_seconds"], value["memory_max_bytes"])
                     == (row["timeout_seconds"], row["memory_max_bytes"]),
                     "complete original half CLI resources")
                original_stage = next(row for row in half_parent["stages"]
                                      if row["name"] == provenance["original_name"])
                need(stage["published_half_stage"] == original_stage,
                     "whole published half stage contract")
                resources.append(dict(name=stage["name"], resource=value,
                                      document=entry(repo / row["document"]),
                                      selector=row["selector"], origin=provenance))
            elif provenance["kind"] == "published_cast_runner":
                need(current == old_calls[provenance["original_name"]],
                     "original published cast source-stage resources")
                resources.append(dict(name=stage["name"], timeout_seconds=current[0],
                                      memory_max_bytes=current[1], origin=provenance))
            else:
                need(provenance["kind"] == "new_source_stage"
                     and current == (180, 2147483648),
                     "explicit new180s/2GiB source-stage declaration")
                resources.append(dict(name=stage["name"], timeout_seconds=current[0],
                                      memory_max_bytes=current[1], origin=provenance,
                                      historical_execution_claimed=False))
        put(out / "RESOURCE_BINDINGS.json", resources)
        put(out / "INPUTS.json", read(code / "INPUTS.json"))
        put(out / "CONTROL_REVISION.json", read(code / "CONTROL_REVISION.json"))
        module = types.ModuleType("_original_bounded_source_stage_supervisor")
        module.__file__ = str(code / "ORIGINAL_CGROUP_RUNNER.py")
        sys.modules[module.__name__] = module
        exec(compile(helper_body, module.__file__, "exec"), module.__dict__)
        need(callable(module.run_bounded), "original bounded supervisor")
        states = {}
        names = [stage["name"] for stage in cfg["stages"]]
        need(len(set(names)) == 11, "unique exact stage names")
        for stage in cfg["stages"]:
            name = stage["name"]
            need(all(parent in states for parent in stage["dependencies"]),
                 "stage dependency must precede consumer")
            record = dict(name=name, status="PREPARING", resource=resources[len(states)],
                          dependencies=stage["dependencies"], initial_capacity=capacity(out))
            try:
                bad = [parent for parent in stage["dependencies"] if states[parent] != "PASS"]
                if bad:
                    record.update(status="SKIPPED_DEPENDENCY", failed_dependencies=bad,
                                  actual_execution=False)
                else:
                    command = ["/usr/bin/python3", "-I", "-S", "-B",
                               str(repo / relative(stage["script"]))]
                    for item in stage["arguments"]:
                        if isinstance(item, str):
                            need(item.startswith("--"), "literal CLI option required")
                            command.append(item)
                        else:
                            need(set(item) == {"root", "path"}
                                 and item["root"] in ("repository", "output"),
                                 "explicit repository/output argument")
                            base = repo if item["root"] == "repository" else out
                            command.append(str(base / relative(item["path"])))
                    plan = dict(name=name, argv=command, stdin=None, cwd=str(repo),
                                timeout_seconds=stage["timeout_seconds"],
                                memory_max_bytes=stage["memory_max_bytes"],
                                script=entry(repo / stage["script"]),
                                new_CI_execution=True, original_job_restarted=False,
                                dependencies=stage["dependencies"])
                    control = put(out / "controls" / (name + ".json"), plan)
                    record.update(control=control, actual_execution=True)
                    receipt, actual = module.run_bounded(
                        name, command, None, stage["timeout_seconds"],
                        stage["memory_max_bytes"], repo, out, code, identity)
                    record.update(receipt=receipt, exit_code=actual["exit_code"])
                    need(actual["observed_cgroup"] is not None
                         and actual["output_complete"] and not actual["supervisor_timeout"]
                         and actual["error"] is None, "complete bounded stage result")
                    need(actual["exit_code"] == 0, "source stage returned nonzero")
                    destination = out / relative(stage["output"])
                    report_path = destination / relative(stage["report"])
                    report = parse(read(report_path))
                    need(report["status"] == stage["expected_status"],
                         "exact source-stage terminal report")
                    record["report"] = entry(report_path)
                    if stage.get("expected_source_index"):
                        index = parse(fixed[stage["expected_source_index"]])
                        record["assembly_verified"] = verify_assembly(
                            out / relative(stage["output_assembly"]), index)
                    if name == "combined-source":
                        need(report["compiler_executed"] is False
                             and report["native_executed"] is False
                             and report["full_SOURCE_admission"] is None
                             and report["repair_half_orders_all82_equal"],
                             "source-only two-parent original gate")
                    if name == "unified-half-clients":
                        record["integration"] = verify_final(out, cfg)
                        result["before_fill_integration"] = record["integration"]
                    if name == "bfloat16-fill":
                        record["integration"] = verify_fill(out, cfg, repo)
                        result["after_fill_integration"] = record["integration"]
                        result["integration"] = record["integration"]
                    if name == "half-channels-last":
                        record["integration"] = verify_format(out, cfg, repo)
                        result["after_format_integration"] = record["integration"]
                        result["integration"] = record["integration"]
                    record["status"] = "PASS"
            except BaseException as error:
                record.update(status="FAIL", error=dict(type=type(error).__name__,
                              text=str(error), traceback=traceback.format_exc()))
            finally:
                record["final_capacity"] = capacity(out)
                record["finished_time_ns"] = time.time_ns()
                result["stages"].append(record)
                states[name] = record["status"]
                put(out / "stage-results" / (name + ".json"), record)
        need(len(result["stages"]) == 11, "all eleven stage dispositions recorded")
        result["status"] = ("PASS_NEW_CI_COMBINED_SOURCE_CLIENTS_FILL_AND_FORMAT"
                            if all(value == "PASS" for value in states.values())
                            else "FAIL_NEW_CI_SOURCE_OR_CLIENT_STAGE")
        result["stage_states"] = states
        result["all_original_product_CLIs_unchanged"] = True
        for name, original in fixed.items():
            need(read(repo / relative(name)) == original, "repository input changed")
        result["input_files_unchanged"] = True
    except BaseException as error:
        result.update(status="FAIL_NEW_CI_PREPARATION_OR_COLLECTION",
                      error=dict(type=type(error).__name__, text=str(error),
                                 traceback=traceback.format_exc()))
    finally:
        result["finished_time_ns"] = time.time_ns()
        result["final_capacity"] = capacity(out)
        try:
            rows = []
            for name in sorted(members(out)):
                if name in ("ARTIFACT_INDEX.json", "FINAL_REPORT.json"):
                    continue
                path = out / relative(name)
                rows.append(dict(relative_path=name, **entry(path)))
            index = dict(schema="r47.new-ci-complete-output-index.v1", files=rows,
                         file_count=len(rows), total_bytes=sum(row["bytes"] for row in rows),
                         excludes=["ARTIFACT_INDEX.json", "FINAL_REPORT.json"],
                         includes_failures=True, raw_outputs_preserved=True)
            result["artifacts"] = put(out / "ARTIFACT_INDEX.json", index)
        except BaseException as error:
            result.update(status="FAIL_NEW_CI_ARTIFACT_COLLECTION",
                          collection_error=dict(type=type(error).__name__, text=str(error),
                                                traceback=traceback.format_exc()))
        report = put(out / "FINAL_REPORT.json", result)
        print(json.dumps(dict(status=result["status"], report=report,
                              stages=len(result["stages"]), new_CI_execution=True,
                              compiler_executed=False, native_executed=False),
                         sort_keys=True), flush=True)
    return 0 if result["status"] == "PASS_NEW_CI_COMBINED_SOURCE_CLIENTS_FILL_AND_FORMAT" else 1

if __name__ == "__main__":
    raise SystemExit(main())
