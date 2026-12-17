#!/usr/bin/env python3
"""Archive all actual roots with the unchanged complete-mode-and-link packager."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time
import traceback

PACKAGER = "38954bdfae3dbb87c195c8f2cb775bee12dea96022ec6fd74ec97fcd3e6c3598"
ORIGINAL = Path("/home/runner/work/_temp/original33-actual-50133186540-1")
EXTERNAL = Path("/home/runner/work/HeptaTorch/HeptaTorch/producer")


def need(ok, message):
    if not ok:
        raise ValueError("complete F64 originals preservation: " + message)


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def pin(path):
    with path.open("rb") as stream:
        return dict(bytes=path.stat().st_size, sha256=hashlib.file_digest(stream, "sha256").hexdigest())


def links(root):
    found = {}
    pending = [root]
    while pending:
        path = pending.pop()
        mode = path.lstat().st_mode
        if stat.S_ISLNK(mode):
            target = os.readlink(path)
            try:
                confined = not Path(target).is_absolute() and path.resolve(strict=True).is_relative_to(root)
            except (OSError, RuntimeError):
                confined = False
            found[path.relative_to(root).as_posix()] = dict(target=target, relative_target_within_same_root=confined)
        elif stat.S_ISDIR(mode):
            pending.extend(path.iterdir())
    return found


def run(args):
    repository = args.repository.resolve(strict=True)
    packager = repository / "tools/ci/package_evidence_v1.py"
    need(pin(packager)["sha256"] == PACKAGER, "whole unchanged complete original packager")
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh independent archives directory")
    output.mkdir(parents=True)
    roots = {"complete-controller-reference-and-F64": args.root.absolute(),
             "complete-restored-original33-cold-and-candidate": ORIGINAL,
             "complete-restored-original-external-inputs": EXTERNAL}
    need(all(not output.is_relative_to(path) and not path.is_relative_to(output) for path in roots.values()),
         "archive outputs never become their own input members")
    report = dict(status="RUNNING", roots={}, exclusions=[], original_files_removed=False,
                  numerical_qualification_added_by_packaging=False)
    errors = []
    for name, root in roots.items():
        row = dict(root=str(root), present=root.exists(), error=None)
        report["roots"][name] = row
        if not root.exists():
            row["status"] = "ABSENT_BECAUSE_EARLIER_STAGE_DID_NOT_CREATE_THIS_ROOT"
            continue
        try:
            need(root.resolve(strict=True) == root and root.is_dir(), "whole physical input root")
            observed = links(root)
            row["symlinks"] = observed
            row["all_symlinks_confined"] = all(v["relative_target_within_same_root"] for v in observed.values())
            # The unchanged packager retains links without following them. Even an
            # invalid link must remain in a failure archive; it cannot grant PASS.
            process = output / (name + ".process")
            process.mkdir()
            argv = [sys.executable, "-I", "-S", "-B", str(packager), "--root", str(root),
                    "--output", str(output / (name + ".tar.gz"))]
            save(process / "request.json", dict(argv=argv, timeout_seconds=2400, exclusions=[]))
            started = time.monotonic()
            child = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     start_new_session=True)
            timed_out = False
            try:
                stdout, stderr = child.communicate(timeout=2400)
            except subprocess.TimeoutExpired:
                timed_out = True
                os.killpg(child.pid, signal.SIGKILL)
                stdout, stderr = child.communicate(timeout=30)
            (process / "stdout").write_bytes(stdout)
            (process / "stderr").write_bytes(stderr)
            terminal = dict(argv=argv, pid=child.pid, exit_code=child.returncode, timed_out=timed_out,
                stdout_EOF=True, stderr_EOF=True, stdout=pin(process / "stdout"), stderr=pin(process / "stderr"),
                elapsed_seconds=time.monotonic() - started)
            save(process / "terminal.json", terminal)
            need(child.returncode == 0 and not timed_out and not stderr, "complete original packager process")
            verification = json.loads((output / (name + ".tar.gz.verification.json")).read_bytes())
            need(verification["status"] == "PASS_COMPLETE_EVIDENCE_TAR_READBACK"
                 and verification["exclusions"] == [] and verification["original_inputs_unchanged"] is True
                 and verification["all_original_paths_bytes_modes_and_links_retained"] is True
                 and verification["full_gzip_crc_read"] is True, "all original bytes, modes, links and gzip EOF")
            row.update(status="PASS_COMPLETE_ORIGINAL_ROOT_ARCHIVE", verification=verification, terminal=terminal)
            need(row["all_symlinks_confined"], "all retained links confined to their own complete evidence root")
        except BaseException:
            row.update(status="FAIL_ORIGINAL_ROOT_ARCHIVE_ATTEMPT_RETAINED", error=traceback.format_exc())
            errors.append(name)
        save(output / "report.json", report)
    report.update(status="FAIL_COMPLETE_F64_ORIGINALS_PRESERVATION" if errors else "PASS_ALL_CREATED_ORIGINAL_ROOTS_PRESERVED",
                  failures=errors)
    save(output / "report.json", report)
    print(json.dumps(report, sort_keys=True), flush=True)
    return 1 if errors else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "root", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    raise SystemExit(run(parser.parse_args()))
