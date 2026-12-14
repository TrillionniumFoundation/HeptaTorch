#!/usr/bin/env python3
"""Measure one actual Ubuntu runner and reproduce only the pinned compiler toolchain."""
import argparse
import hashlib
import os
from pathlib import Path
import platform
import shutil
import stat
import sys
import sysconfig
import traceback
import types

_COMMON_SHA = "1a3cf6de929a259cbbd7896f96607be4cdbd605ae3fe20b899bf6c1265824afb"
_common_path = Path(__file__).with_name("ci_common.py")
_common_bytes = _common_path.read_bytes()
if hashlib.sha256(_common_bytes).hexdigest() != _COMMON_SHA:
    raise RuntimeError("complete CI utility identity")
C = types.ModuleType("heptatorch_ci_common")
exec(compile(_common_bytes, str(_common_path), "exec"), C.__dict__)
BOOTSTRAP_COMMIT = "2da292ac2fd80706cd7cdf8889141cf3e19b7738"
HEPTA_COMMIT = "f33d8da316de8fdf27b504371f1a5310997ff548"
LEGACY_COMMIT = "31d5b1483714b32254730ba56787884c5c76e2fb"
ORIGINAL_WORKFLOW_SHA = "cff89a50c1600fb097491ee80cb42f7cc7abf6881cdf9842b19e7172658cb9e5"
COMPILER_SHA = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER_SHA = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"

def resolved_file(path):
    original = Path(path).absolute()
    target = original.resolve(strict=True)
    return dict(requested_path=str(original), resolved_path=str(target),
                requested_lstat=C.metadata(original.lstat()),
                symlink_text=os.readlink(original) if original.is_symlink() else None,
                identity=C.regular(target))

def stdlib_inventory():
    root = Path(sysconfig.get_path("stdlib")).resolve(strict=True)
    C.need(root.is_dir(), "actual stdlib directory")
    rows = []
    total = 0
    # -I -S prevents site/dist-packages from contributing to this process.
    # The exclusions are explicit and are recorded, rather than silently omitted.
    exclusions = {"site-packages", "dist-packages"}
    excluded = []
    for directory, directories, files in os.walk(root, followlinks=False):
        current = Path(directory)
        before = current.lstat()
        for name in list(directories):
            path = current / name
            rel = path.relative_to(root).as_posix()
            if name in exclusions:
                excluded.append(rel)
                directories.remove(name)
                continue
            C.need(not path.is_symlink(), "stdlib directory symlink needs a separately frozen closure: " + rel)
        rows.append(dict(path=current.relative_to(root).as_posix(), kind="directory",
                         mode=stat.S_IMODE(before.st_mode)))
        for name in sorted(files):
            path = current / name
            rel = path.relative_to(root).as_posix()
            if path.is_symlink():
                link_before = path.lstat()
                target = path.resolve(strict=True)
                C.need(target.is_file(), "stdlib symlink must resolve to an ordinary file")
                info = C.regular(target)
                C.need(C.signature(link_before) == C.signature(path.lstat()), "stable stdlib symlink")
                rows.append(dict(path=rel, kind="symlink", target=os.readlink(path),
                                 resolved_path=str(target), target_identity=C.identity_projection(info)))
            else:
                info = C.regular(path)
                rows.append(dict(path=rel, kind="file", **C.identity_projection(info)))
            total += info["bytes"]
            C.need(len(rows) <= 100000 and total <= 2147483648, "bounded complete stdlib census")
        C.need(C.signature(before) == C.signature(current.lstat()), "stable stdlib directory")
    # Existing bytecode remains in the full census: -B prevents writes but does
    # not prevent reads. No bytecode is dropped from the environment identity.
    search_paths = []
    for spelling in sys.path:
        path = Path(spelling)
        if path.is_dir():
            target = path.resolve(strict=True)
            C.need(target.is_relative_to(root), "isolated Python search directory outside complete stdlib")
            search_paths.append(dict(path=spelling, kind="directory", resolved_path=str(target)))
        elif path.is_file():
            target = path.resolve(strict=True)
            search_paths.append(dict(path=spelling, kind="file", resolved_path=str(target),
                                     identity=C.identity_projection(C.regular(target))))
        else:
            C.need(not os.path.lexists(path), "unexpected isolated Python search-path object")
            search_paths.append(dict(path=spelling, kind="absent"))
    return dict(root=str(root), entries=sorted(rows, key=lambda row: row["path"]),
                search_paths=search_paths,
                files_bytes=total, excluded_directories=sorted(excluded),
                pycache_prefix=sys.pycache_prefix, isolated_sys_path=list(sys.path),
                scope="stdlib source and extension files; site paths excluded by -I -S")

def mapped_libraries():
    raw = C.proc_text("/proc/self/maps")
    names = set()
    for line in raw.decode().splitlines():
        fields = line.split(None, 5)
        if len(fields) == 6 and fields[5].startswith("/"):
            C.need(not fields[5].endswith(" (deleted)"), "no deleted mapped file")
            names.add(str(Path(fields[5]).resolve(strict=True)))
    return raw, {name: C.regular(Path(name)) for name in sorted(names)}

def repository(path, expected):
    path = Path(path).resolve(strict=True)
    head = C.command(["/usr/bin/git", "-C", str(path), "rev-parse", "HEAD"])
    C.need(head["returncode"] == 0 and head["stdout"].strip() == expected, "exact checked-out tool source")
    status = C.command(["/usr/bin/git", "-C", str(path), "status", "--porcelain=v1", "--untracked-files=no"])
    C.need(status["returncode"] == 0 and status["stdout"] == "", "tracked tool source tree unchanged")
    tree = C.command(["/usr/bin/git", "-C", str(path), "rev-parse", "HEAD^{tree}"])
    C.need(tree["returncode"] == 0, "actual checked-out source tree")
    return dict(path=str(path), head=head, tree=tree, status=status)

def runtime_identity(args, output):
    python = resolved_file(sys.executable)
    C.need(python["identity"]["physical_metadata"]["nlink"] == 1
           and python["identity"]["mode"] & 0o111,
           "unchanged controller requires a single-link executable Python")
    C.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and sys.flags.optimize == 0, "isolated stdlib-only assertions-enabled witness")
    stdlib = stdlib_inventory()
    stdlib_pin = C.save(output, "python-stdlib.json", stdlib)
    mapped_raw, mapped = mapped_libraries()
    C.put(output, "python-process-maps.txt", mapped_raw)
    tools = {}
    for name in ("python3", "bash", "git", "ld", "as", "systemd-run", "systemctl", "sudo", "timeout", "env", "mount", "umount", "install", "true"):
        path = shutil.which(name, path="/usr/bin:/bin")
        C.need(path is not None, "required host tool missing: " + name)
        tools[name] = resolved_file(path)
    C.need(os.environ.get("PATH") == "/usr/bin:/bin"
           and tools["python3"]["resolved_path"] == python["resolved_path"],
           "the verbatim bootstrap uses this same explicitly witnessed Python")
    sudo_probe = C.command([tools["sudo"]["resolved_path"], "-n", tools["true"]["resolved_path"]])
    C.need(sudo_probe["returncode"] == 0, "noninteractive CI resource-control capability")
    versions = {}
    for name, flags in (("git", ["--version"]), ("ld", ["--version"]),
                        ("as", ["--version"]), ("systemd-run", ["--version"])):
        versions[name] = C.command([tools[name]["resolved_path"], *flags])
        C.need(versions[name]["returncode"] == 0, "host tool version query: " + name)
    meminfo = C.proc_text("/proc/meminfo")
    cpuinfo = C.proc_text("/proc/cpuinfo")
    cgroup = C.proc_text("/proc/self/cgroup")
    C.put(output, "meminfo.txt", meminfo)
    C.put(output, "cpuinfo.txt", cpuinfo)
    C.put(output, "self-cgroup.txt", cgroup)
    cgroups = {}
    for name in ("cgroup.controllers", "cpu.max", "memory.max", "memory.swap.max",
                 "memory.current", "memory.events", "pids.max"):
        path = Path("/sys/fs/cgroup") / name
        if path.is_file():
            cgroups[name] = C.proc_text(path, 1048576).decode()
        else:
            cgroups[name] = {"absent": True}
    root_cgroups = {"location": "/sys/fs/cgroup", "files": cgroups}
    C.need(Path("/run/systemd/system").is_dir() and Path("/sys/fs/cgroup/cgroup.controllers").is_file(),
           "systemd/cgroup-v2 required for later independently bounded stages")
    paths = [Path(value) for value in sys.path]
    for path in paths:
        C.need("site-packages" not in path.parts and "dist-packages" not in path.parts,
               "no installed package path under isolated witness")
    stable = dict(schema="heptatorch.ci-runtime-compatibility.v1",
                  python=dict(path=python["resolved_path"],
                              identity=C.identity_projection(python["identity"]),
                              version=list(sys.version_info[:3]), implementation=platform.python_implementation()),
                  stdlib_sha256=stdlib_pin["sha256"],
                  mapped_libraries={name: C.identity_projection(row) for name, row in mapped.items()},
                  tools={name: dict(path=row["resolved_path"], identity=C.identity_projection(row["identity"]))
                         for name, row in tools.items()})
    # Stdlib inventory includes no inode or timestamp, so independent jobs compare
    # actual content/modes while retaining their own separate physical witnesses.
    return dict(python=python, python_version=sys.version,
                stdlib=stdlib_pin, compatibility=stable, compatibility_sha256=C.sha(C.encoded(stable)),
                host_tools=tools, tool_versions=versions, sudo_probe=sudo_probe, mapped_libraries=mapped,
                memory=dict(meminfo_sha256=C.sha(meminfo), parsed_kib={
                    line.split(":", 1)[0]: int(line.split()[1])
                    for line in meminfo.decode().splitlines()
                    if line.endswith(" kB")}),
                cpu=dict(logical=os.cpu_count(), affinity=sorted(os.sched_getaffinity(0)),
                         cpuinfo_sha256=C.sha(cpuinfo)),
                root_cgroups=root_cgroups, uname=list(os.uname()))

def toolchain(args, output):
    compiler = args.temporary / "hepta-stack-budget/native/stack-module-compiler"
    linker = args.temporary / "hepta-current-entropy/generator-session-linker"
    files = {"compiler": (compiler, COMPILER_SHA), "linker": (linker, LINKER_SHA)}
    result = {}
    for label, (path, digest) in files.items():
        raw, identity = C.regular(path, {"sha256": digest}, keep=True)
        C.need(identity["mode"] & 0o111, "native tool executable bit")
        artifact = C.put(output, "tools/" + label, raw, 0o500)
        result[label] = dict(path=str(path), identity=identity, artifact=artifact)
    result["source_repositories"] = {
        "hepta": repository(args.bootstrap / ".toolchain/hepta", HEPTA_COMMIT),
        "legacy": repository(args.bootstrap / ".toolchain/heptatorch-legacy", LEGACY_COMMIT),
        "bootstrap": repository(args.bootstrap, BOOTSTRAP_COMMIT)}
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("before", "after"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--bootstrap", type=Path, required=True)
    parser.add_argument("--temporary", type=Path, required=True)
    parser.add_argument("--bootstrap-status", default="NOT_STARTED")
    args = parser.parse_args()
    os.umask(0o077)
    output = C.fresh_directory(args.output)
    report = dict(schema="heptatorch.own1565.ci-environment-witness.v2", phase=args.phase,
                  status="STARTED", qualification="environment-and-toolchain-only",
                  product_SOURCE_executed=False, product_cold_executed=False,
                  product_native_or_Torch_executed=False, original_ai395_H_replayed=False,
                  bootstrap_status=args.bootstrap_status,
                  workflow={key: os.environ.get(key) for key in
                            ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF",
                             "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_JOB",
                             "RUNNER_OS", "RUNNER_ARCH", "RUNNER_NAME", "ImageOS", "ImageVersion")},
                  errors=[])
    C.save(output, "initial.json", report)
    def capture(label, action):
        try:
            report[label] = action()
        except BaseException as exc:
            report["errors"].append(dict(stage=label, type=type(exc).__name__,
                                         message=str(exc), traceback=traceback.format_exc()))
    capture("disk", lambda: C.disk(output))
    capture("runtime", lambda: runtime_identity(args, output))
    capture("bootstrap_repository", lambda: repository(args.bootstrap, BOOTSTRAP_COMMIT))
    capture("original_workflow", lambda: C.regular(
        args.bootstrap / ".github/workflows/current-runtime.yml", {"sha256": ORIGINAL_WORKFLOW_SHA}))
    capture("adapter_repository", lambda: repository(Path(__file__).resolve().parents[3], os.environ["GITHUB_SHA"]))
    capture("adapter_source", lambda: {
        "entry": C.regular(Path(__file__).resolve()),
        "common": C.regular(_common_path.resolve(), {"sha256": _COMMON_SHA}),
        "workflow": C.regular(Path(__file__).resolve().parents[3] / ".github/workflows/own1565-ci-witness.yml")})
    if args.phase == "after":
        capture("toolchain", lambda: toolchain(args, output))
    if sys.version_info[:2] != (3, 12) or sys.platform != "linux" or platform.machine() != "x86_64":
        report["errors"].append(dict(stage="runtime_contract", type="UnsupportedRuntime",
                                     message="own1565 controller still requires CPython3.12/Linux/x86_64"))
    if not report.get("disk", {}).get("passed", False):
        report["errors"].append(dict(stage="disk_gate", type="ActualFreeSpaceBelowOriginalLimit",
                                     message="measured statvfs available bytes must be at least17179869184"))
    if args.phase == "after" and args.bootstrap_status != "success":
        report["errors"].append(dict(stage="bootstrap_outcome", type="EarlierWorkflowStepFailed",
                                     message=args.bootstrap_status))
    report["status"] = ("PASS_ACTUAL_CI_ENVIRONMENT_AND_PINNED_TOOLCHAIN"
                        if args.phase == "after" and not report["errors"] else
                        "PASS_ACTUAL_CI_PREFLIGHT" if not report["errors"] else "FAIL_ACTUAL_CI_WITNESS")
    C.save(output, "result.json", report)
    print(C.encoded(report).decode(), end="")
    return 1 if report["errors"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
