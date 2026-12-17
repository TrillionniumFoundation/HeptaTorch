#!/usr/bin/env python3
"""Materialize exact Git blobs in small fixed batches, then run the unchanged original59 pipeline."""
import argparse
import ast
import base64
import contextlib
import gzip
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
V2_INDEX = "05191399461902184f4c1b0495630636c5d699b2583ea393232951832861db7a"
V2_SOURCE = "8cd159c23c267c827815c65af3c76e262153efc03eb613622ee37b6e0250e695"
V2_GIT_ERROR = "37d1884b2208550379d1a843ecd1acfc8a0ec0e6c99ea6c7d0ee5ee3d5f3f64e"
V2_OUTER_ERROR = "600cd0ab4bd0e16e21ce9274191559b358a6f47732e3ba12b17530163e25a960"
ORIGINAL_CI = "27bc98878fa5a990a6f8beb07b5f4d9084e0918939d11ec017253b06d84b5c32"
BATCH = 8


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_sha(raw):
    return hashlib.sha1(("blob %d\0" % len(raw)).encode() + raw).hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + "\n")


def identity(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical ordinary file")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link file")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    physical = {key: getattr(after, key) for key in fields}
    need(physical == {key: getattr(before, key) for key in fields}, "whole stable bytes")
    return raw, dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode), physical=physical)


def module(path, name, expected):
    raw, row = identity(path)
    need(row["sha256"] == expected, "fixed entire original module")
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def own(expected):
    raw, row = identity(HERE / "source-index.json")
    need(row["sha256"] == expected, "fixed complete transport source index")
    index = json.loads(raw)
    need(index["schema"] == "heptatorch.workspace32.desktop59-object-transport-source.v5"
         and index["file_count"] == len(index["files"]) == 4, "all four complete transport and closure producers")
    need({p.name for p in HERE.iterdir()} == set(index["files"]) | {"source-index.json"}, "exact producer census")
    result = {str(HERE / "source-index.json"): row}
    for name, wanted in index["files"].items():
        raw, row = identity(HERE / name)
        need({key: row[key] for key in ("bytes", "sha256", "mode")} == wanted, "complete source bytes and mode")
        if name.endswith(".py"):
            compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
        result[str(HERE / name)] = row
    return result


def second_failure(root, output):
    """Read and preserve the complete known failed v2 before touching its Git store."""
    previous = module(root / "source/run.py", "frozen_second_transport", V2_SOURCE)
    v2_sources = previous.own(V2_INDEX)
    original_root = root.parent / "heptatorch-generator59-desktop-r3-v1"
    V, O, P, old_failed, old_capture, old_sources, inverse = previous.previous(original_root, output)
    files = {}
    for path in sorted(root.rglob("*")):
        if path.is_dir():
            continue
        raw, row = identity(path)
        name = path.relative_to(root).as_posix()
        need(name not in files and ".git" not in Path(name).parts, "all original second-failure files, no mutable Git store")
        files[name] = dict(row, original_path=str(path), data_base64=base64.b64encode(raw).decode())

    def get(name):
        return base64.b64decode(files[name]["data_base64"])

    actual = json.loads(get("execution-v2/report.json"))
    labels = ["project-retained-remote", "project-actual-fixed-HEAD",
              "support-retained-remote", "support-retained-FETCH_HEAD",
              "support-resume-completed-failed-checkout"]
    need(actual["schema"] == "heptatorch.workspace32.desktop59.explicit-transport-resume.v2"
         and actual["status"] == "FAIL" and "actual_pipeline" not in actual
         and [row["label"] for row in actual["stages"]] == labels
         and set(actual["checkouts"]) == {"project"}, "exact completed five-stage second transport failure")
    need(actual["producer_inputs"] == v2_sources and actual["previous_capture"] == old_capture
         and actual["original_CI_source_inverse"] == inverse, "full actual predecessor source and original-failure join")
    for number, stage in enumerate(actual["stages"]):
        directory = root / "execution-v2/processes" / labels[number]
        need(stage["directory"] == str(directory), "actual complete second Git stage")
        prefix = directory.relative_to(root).as_posix()
        request = json.loads(get(prefix + "/request.json"))
        receipt = json.loads(get(prefix + "/runner.json"))
        need(request == stage["request"] and receipt == stage["receipt"]
             and receipt["argv"] == request["argv"], "entire predecessor request and process")
        need(receipt["started"] and receipt["pid"] > 0
             and receipt["exit_code"] == (128 if number == 4 else 0)
             and not receipt["forced_cleanup"] and not receipt.get("timed_out")
             and not receipt.get("execution_error") and not receipt["cleanup_errors"]
             and not receipt["terminated_process_groups"] and not receipt["running_descendants_after_cleanup"],
             "known completed predecessor, no unknown restart")
        for name in ("stdout", "stderr"):
            raw = get(prefix + "/runner." + name)
            need(receipt[name + "_EOF"] and len(raw) == receipt[name + "_bytes"]
                 and sha(raw) == receipt[name + "_sha256"], "every complete predecessor Git stream")
    request = json.loads(get("execution-authority/request.json"))
    receipt = json.loads(get("execution-authority/runner.json"))
    expected = [receipt["argv"][0], "-I", "-S", "-B", str(root / "source/run.py"),
                "--previous", str(original_root), "--output", str(root / "execution-v2"),
                "--source-manifest-sha256", V2_INDEX]
    need(receipt["argv"] == request["argv"] == expected
         and receipt["pid"] == 2976144 and receipt["exit_code"] == 1
         and receipt["started"] and not receipt["forced_cleanup"]
         and not receipt.get("timed_out") and not receipt.get("execution_error")
         and not receipt["cleanup_errors"] and not receipt["terminated_process_groups"]
         and not receipt["running_descendants_after_cleanup"], "entire authoritative second failed process")
    for name in ("stdout", "stderr"):
        raw = get("execution-authority/runner." + name)
        need(receipt[name + "_EOF"] and len(raw) == receipt[name + "_bytes"]
             and sha(raw) == receipt[name + "_sha256"], "entire actual failed outer streams")
    need(sha(get("execution-authority/runner.stderr")) == V2_OUTER_ERROR
         and sha(get("execution-v2/processes/" + labels[-1] + "/runner.stderr")) == V2_GIT_ERROR,
         "exact complete recorded Git-network failure")
    need(not (root / "execution-v2/actual-original59").exists(), "second failure never started bootstrap or numerical work")
    body = json.dumps(dict(schema="heptatorch.desktop59.second-transport-failure-files.v1", files=files),
                      sort_keys=True, separators=(",", ":")).encode()
    compressed = gzip.compress(body, mtime=0)
    encoded = base64.b64encode(compressed) + b"\n"
    (output / "second-failure.json.gz.b64").write_bytes(encoded)
    restored = output / "second-failure-restored"
    restored.mkdir()
    decoded = json.loads(gzip.decompress(base64.b64decode(encoded)))
    need(decoded["files"] == files, "entire second-failure bundle inverse")
    for name, row in decoded["files"].items():
        path = restored / name
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = base64.b64decode(row["data_base64"])
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"], "every original second-failure byte")
        path.write_bytes(raw)
        path.chmod(row["mode"])
        check, current = identity(path)
        need(check == raw and current["mode"] == row["mode"], "all second-failure bytes and original modes restored")
    proof = dict(status="PASS_COMPLETE_SECOND_FAILED_TRANSPORT_SOURCE_AND_PROCESS_BYTES",
                 files=len(files), payload_bytes=sum(row["bytes"] for row in files.values()),
                 encoded=dict(bytes=len(encoded), sha256=sha(encoded)),
                 compressed=dict(bytes=len(compressed), sha256=sha(compressed)),
                 bundle=dict(bytes=len(body), sha256=sha(body)), actual_pid=2976144, actual_exit_code=1,
                 Git_exit_code=128, numerical_pipeline_started=False, previous_failure_reclassified=False,
                 original_report={key: files["execution-v2/report.json"][key] for key in ("bytes", "sha256", "mode")})
    save(output / "second-failure-capture.json", proof)
    return previous, V, O, P, original_root, old_failed, old_sources, inverse, v2_sources, proof


def selected_members(tree, patterns):
    """Interpret only the explicit simple rules already frozen in the original checkout plan."""
    rules = patterns.splitlines()
    need(rules[:2] == ["/*", "!/*/"], "unchanged original noncone root rules")
    for rule in rules[2:]:
        need((rule.startswith("/") and "*" not in rule and ".." not in Path(rule).parts)
             or (rule.startswith("!*.") and "/" not in rule), "only frozen explicit prefix/file/suffix rules")
    result = {}
    for name, row in tree.items():
        selected = False
        for rule in rules:
            if rule == "/*":
                selected = "/" not in name
            elif rule == "!/*/":
                if "/" in name:
                    selected = False
            elif rule.startswith("!*."):
                if any(part.endswith(rule[2:]) for part in Path(name).parts):
                    selected = False
            elif rule.endswith("/"):
                if name.startswith(rule[1:]):
                    selected = True
            elif name == rule[1:]:
                selected = True
        if selected:
            need(row["kind"] == "blob" and row["mode"] in ("100644", "100755"), "only complete original ordinary source members")
            result[name] = row
    need(result, "complete original sparse selection is nonempty")
    return result


def parse_tree(raw):
    rows = raw.split(b"\0")
    need(rows.pop() == b"", "complete NUL-terminated Git tree")
    tree = {}
    for row in rows:
        meta, encoded = row.split(b"\t", 1)
        mode, kind, blob = meta.decode().split()
        name = encoded.decode("utf-8")
        need(name and str(Path(name)) == name and not Path(name).is_absolute()
             and ".." not in Path(name).parts and name not in tree, "canonical unique original tree path")
        need(len(blob) == 40 and all(c in "0123456789abcdef" for c in blob), "exact Git object ID")
        tree[name] = dict(mode=mode, kind=kind, blob=blob)
    return tree


class QuietMirror:
    """The original supervisor still writes complete raw stdout; avoid duplicating it into the outer h stream."""
    def write(self, value):
        return len(value)

    def flush(self):
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-manifest-sha256", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "real assertion-enabled -I -S -B")
    producer = own(args.source_manifest_sha256)
    previous_root = args.previous.resolve(strict=True)
    root = args.output.absolute()
    root.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.workspace32.desktop59.explicit-object-transport.v5", status="FAIL",
                  original_two_failures_preserved=False, original_unknown_job_restarted=False,
                  GitHub_CI_execution=False, original131_qualified=False, original35_qualified=False,
                  full_pytorch_rewrite_complete=False, producer_inputs=producer, stages=[], checkouts={},
                  object_materialization={}, original_pipeline_started=False, error=None)
    code = 1
    try:
        prior, V, O, P, old, old_failed, old_sources, inverse, v2_sources, failure = second_failure(previous_root, root)
        report.update(second_failure=failure, original_CI_source_inverse=inverse, original_two_failures_preserved=True)
        closure = module(HERE / "support_closure.py", "whole_original_support_closure",
                         producer[str(HERE / "support_closure.py")]["sha256"])
        contract = closure.load(HERE / "source-contract.json",
                                producer[str(HERE / "source-contract.json")]["sha256"])
        report["support_transport_closure_contract"] = producer[str(HERE / "source-contract.json")]
        actual_python = Path(sys.executable).resolve(strict=True)
        actual_git = Path(old_failed["actual_git"]["path"]).resolve(strict=True)
        need(identity(actual_git)[1]["sha256"] == old_failed["actual_git"]["sha256"], "same complete real Git executable")
        execution_id = "desktop-object-pid-%d-time-%d" % (os.getpid(), time.time_ns())
        report["actual_process"] = dict(pid=os.getpid(), argv=list(sys.orig_argv), execution_id=execution_id)
        os.umask(0o022)

        def execute(label, argv, timeout, clean_stderr=False):
            directory = root / "processes" / label
            directory.mkdir(parents=True, exist_ok=False)
            argv = list(map(str, argv))
            request = dict(argv=argv, cwd=str(root), timeout_seconds=timeout,
                           original_process_supervisor_sha256=O.SUPERVISOR)
            save(directory / "request.json", request)
            with contextlib.redirect_stdout(QuietMirror()):
                receipt = P.execute(argv, directory, timeout, cwd=root, mirror_stderr=False)
            need(receipt["argv"] == argv and json.loads((directory / "runner.json").read_bytes()) == receipt,
                 "entire actual original-supervisor process")
            for name in ("stdout", "stderr"):
                raw = (directory / ("runner." + name)).read_bytes()
                need(receipt[name + "_EOF"] and len(raw) == receipt[name + "_bytes"]
                     and sha(raw) == receipt[name + "_sha256"], "complete actual Git/pipeline stream")
            report["stages"].append(dict(label=label, directory=str(directory), request=request, receipt=receipt))
            need(receipt["started"] and receipt["exit_code"] == 0 and not receipt["forced_cleanup"]
                 and not receipt.get("timed_out") and not receipt.get("execution_error")
                 and not receipt["cleanup_errors"] and not receipt["terminated_process_groups"]
                 and not receipt["running_descendants_after_cleanup"]
                 and (not clean_stderr or receipt["stderr_bytes"] == 0), "actual fixed object stage: " + label)
            return directory

        def local_objects(label, directory):
            saved = execute(label, [actual_git, "-C", directory, "cat-file", "--batch-all-objects",
                                   "--batch-check=%(objectname) %(objecttype) %(objectsize)"], 180)
            need((saved / "runner.stderr").read_bytes() == b"warning: This repository uses promisor remotes. Some objects may not be loaded.\n",
                 "exact original Git promisor warning, with all bytes and successful terminal retained")
            result = {}
            for line in (saved / "runner.stdout").read_text().splitlines():
                blob, kind, size = line.split()
                need(blob not in result and int(size) >= 0, "unique entire local object inventory")
                result[blob] = dict(kind=kind, bytes=int(size))
            return result

        for original_config in O.CHECKOUT:
            config = dict(original_config)
            if config["label"] == "support":
                config, closure_proof = closure.derive(original_config, contract)
                report["support_transport_closure_derivation"] = closure_proof
            label = config["label"]
            if label == "project":
                directory = old / "execution-v1/checkouts" / label
                need((directory / ".git/info/sparse-checkout").read_text() == config["patterns"],
                     "unchanged actual original sparse-checkout file")
                saved = execute(label + "-retained-remote",
                                [actual_git, "-C", directory, "remote", "get-url", "origin"], 60, True)
                need((saved / "runner.stdout").read_bytes() == ("https://github.com/" + config["repo"] + ".git\n").encode(),
                     "same actual public fixed remote")
            else:
                directory = root / "checkouts" / label
                directory.parent.mkdir(parents=True, exist_ok=True)
                execute(label + "-git-init", [actual_git, "init", "--quiet", "--initial-branch=temporary", directory], 60)
                execute(label + "-git-remote", [actual_git, "-C", directory, "remote", "add", "origin",
                                               "https://github.com/" + config["repo"] + ".git"], 60)
                execute(label + "-fixed-commit-trees",
                        [actual_git, "-C", directory, "-c", "protocol.version=2", "fetch", "--depth=1",
                         "--filter=blob:none", "--no-tags", "origin", config["ref"]], 1800)
                execute(label + "-sparse-enabled", [actual_git, "-C", directory, "config", "core.sparseCheckout", "true"], 60)
                execute(label + "-sparse-noncone", [actual_git, "-C", directory, "config", "core.sparseCheckoutCone", "false"], 60)
                sparse = directory / ".git/info/sparse-checkout"
                with sparse.open("x") as stream:
                    stream.write(config["patterns"])
            saved = execute(label + "-retained-fixed-FETCH_HEAD", [actual_git, "-C", directory, "rev-parse", "FETCH_HEAD"], 60, True)
            need((saved / "runner.stdout").read_bytes() == config["ref"].encode() + b"\n", "real exact fetched commit")
            saved = execute(label + "-complete-fixed-tree", [actual_git, "-C", directory, "ls-tree", "-r", "-z", "FETCH_HEAD"], 180, True)
            tree_raw = (saved / "runner.stdout").read_bytes()
            tree = parse_tree(tree_raw)
            selected = selected_members(tree, config["patterns"])
            # Attribute blobs can be read by Git even when outside the sparse working tree.
            attribute_names = set()
            for name in selected:
                for parent in Path(name).parents:
                    candidate = (parent / ".gitattributes").as_posix()
                    if candidate in tree:
                        attribute_names.add(candidate)
            objects = {row["blob"] for row in selected.values()}
            objects.update(tree[name]["blob"] for name in attribute_names)
            local = local_objects(label + "-local-objects-before", directory)
            for blob in objects & set(local):
                need(local[blob]["kind"] == "blob", "fixed selected object really is a blob")
            missing = sorted(objects - set(local))
            # Each actual Git request is bounded to eight explicitly named fixed blobs.
            for offset in range(0, len(missing), BATCH):
                group = missing[offset:offset + BATCH]
                execute(label + "-fixed-objects-%05d" % (offset // BATCH),
                        [actual_git, "-C", directory, "-c", "protocol.version=2", "fetch",
                         "--no-tags", "--no-write-fetch-head", "--no-recurse-submodules",
                         "--no-auto-maintenance", "origin", *group], 600)
            after = local_objects(label + "-local-objects-after", directory)
            need(all(blob in after and after[blob]["kind"] == "blob" for blob in objects),
                 "every complete original selected blob is locally present before checkout")
            saved = execute(label + "-fixed-FETCH_HEAD-after-objects", [actual_git, "-C", directory, "rev-parse", "FETCH_HEAD"], 60, True)
            need((saved / "runner.stdout").read_bytes() == config["ref"].encode() + b"\n", "blob transport did not change fixed fetched commit")
            execute(label + "-fully-local-original-checkout",
                    [actual_git, "-C", directory, "checkout", "--detach", "--quiet", "FETCH_HEAD"], 1800)
            saved = execute(label + "-actual-fixed-HEAD", [actual_git, "-C", directory, "rev-parse", "HEAD"], 60, True)
            need((saved / "runner.stdout").read_bytes() == config["ref"].encode() + b"\n", "actual original exact checkout HEAD")
            members = {}
            for path in sorted(directory.rglob("*")):
                if ".git" in path.relative_to(directory).parts or path.is_dir():
                    continue
                name = path.relative_to(directory).as_posix()
                need(name in selected, "no extra worktree file outside unchanged sparse selection")
                raw, row = identity(path)
                wanted = selected[name]
                need(git_sha(raw) == wanted["blob"] and row["mode"] == int(wanted["mode"], 8) & 0o777,
                     "complete actual working file equals fixed Git blob and original mode")
                members[name] = dict(row, blob=wanted["blob"])
            need(set(members) == set(selected), "all original sparse working-tree members materialized")
            materialization = dict(config=config, complete_tree=dict(bytes=len(tree_raw), sha256=sha(tree_raw), entries=len(tree)),
                                   selected_files=len(selected), complete_selected_blob_objects=len(objects),
                                   selected_attribute_paths=sorted(attribute_names), initial_missing_blobs=len(missing),
                                   actual_blob_fetch_batches=(len(missing) + BATCH - 1) // BATCH,
                                   maximum_blob_ids_per_fetch=BATCH, files=members)
            if label == "support":
                materialization["complete_original_bootstrap_dependencies"] = closure.verify_files(
                    directory, contract, selected, original_config, config)
            save(root / "materialization" / (label + ".json"), materialization)
            report["object_materialization"][label] = materialization
            report["checkouts"][label] = dict(path=str(directory), ref=config["ref"], repository=config["repo"])
            print(json.dumps(dict(stage="complete-fixed-checkout", family=label, files=len(members),
                                  actual_blob_batches=materialization["actual_blob_fetch_batches"]), sort_keys=True), flush=True)
        paths = {key: Path(row["path"]) for key, row in report["checkouts"].items()}
        need((paths["project"] / "tests/generator_workspace32_abi59_ci_v1/ci.py").read_bytes()
             == (old / "source/basis-ci.py").read_bytes(), "entire original Git CI remains unchanged")
        need(identity(old / "source/derived-desktop-ci.py")[1]["sha256"] == ORIGINAL_CI,
             "entire unchanged original desktop pipeline")
        command = [actual_python, "-I", "-S", "-B", old / "source/derived-desktop-ci.py",
                   "--repository", paths["project"], "--support", paths["support"], "--upstream", paths["hepta"],
                   "--capsule-repository", paths["capsule"], "--output", root / "actual-original59",
                   "--execution-id", execution_id, "--execution-attempt", "1", "--head-sha", O.CHECKOUT[0]["ref"]]
        report["original_pipeline_started"] = True
        execute("original-bootstrap-double-cold-pair59-and-pure", command, 14400, True)
        raw = (root / "actual-original59/ci-report.json").read_bytes()
        actual = json.loads(raw)
        need(actual["schema"] == "heptatorch.workspace32.original59.independent-desktop.v1"
             and actual["status"] == "PASS_FRESH_ORIGINAL_BOOTSTRAP_TWO_WORKSPACE32_COLDS_STRICT_PAIR_AND_ORIGINAL59"
             and actual["desktop_execution_id"] == execution_id and actual["fixed_project_head_sha"] == O.CHECKOUT[0]["ref"]
             and actual["GitHub_CI_execution"] is False and actual["independent_zero_process_original59_replay"] is True
             and actual["original131_qualified"] is False and actual["original35_qualified"] is False,
             "unchanged original complete pipeline actually completed")
        for key, value in [("original_bootstrap_phases", 12), ("original_capacity_controls", 16),
                           ("ABI_tool_native_processes", 20), ("complete_ABI_inputs", 425), ("complete_ABI_artifacts", 108),
                           ("identical_nonreport_artifact_pairs", 53), ("actual_tool_and_probe_processes", 71),
                           ("original_empty_exit2_refusals", 10), ("persistent_services", 2), ("persistent_frames", 5),
                           ("complete_Owner_endpoints", 10), ("original59_cases", 59)]:
            need(actual[key] == value, "unchanged original denominator: " + key)
        for config in O.CHECKOUT:
            saved = execute(config["label"] + "-final-HEAD",
                            [actual_git, "-C", paths[config["label"]], "rev-parse", "HEAD"], 60, True)
            need((saved / "runner.stdout").read_bytes() == config["ref"].encode() + b"\n", "all four actual heads unchanged")
        need(V.verify(prior.ORIGINAL_INDEX) == (old_sources, inverse) and prior.own(V2_INDEX) == v2_sources
             and own(args.source_manifest_sha256) == producer, "all original and successor source inputs unchanged")
        current, _ = identity(previous_root / "execution-v2/report.json")
        need(dict(bytes=len(current), sha256=sha(current)) ==
             {key: failure["original_report"][key] for key in ("bytes", "sha256")}, "complete original second failure unchanged")
        report.update(status="PASS_FIXED_OBJECT_TRANSPORT_AND_COMPLETE_ORIGINAL59_PIPELINE",
                      native_executed=True, Torch_executed=False, actual_pipeline=actual,
                      original_pipeline_report=dict(bytes=len(raw), sha256=sha(raw)))
        code = 0
    except BaseException:
        report["error"] = traceback.format_exc()
    finally:
        save(root / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "original131_qualified", "GitHub_CI_execution")}, sort_keys=True))
    if report["error"]:
        print(report["error"], file=sys.stderr)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
