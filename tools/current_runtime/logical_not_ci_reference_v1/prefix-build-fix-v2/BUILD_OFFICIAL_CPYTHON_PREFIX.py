#!/usr/bin/env python3
"""Build one fresh official CPython prefix for independent numerical references."""
import argparse
import ast
import hashlib
import importlib.util
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import re
import resource
import signal
import socket
import stat
import subprocess
import sys
import tarfile
import time
import traceback
import urllib.request
import zlib

PYTHON_VERSION = "3.12.16"
SOURCE = {"url": "https://www.python.org/ftp/python/3.12.16/Python-3.12.16.tar.xz",
          "bytes": 20839652,
          "sha256": "b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c"}
DRIVER_PIN = (27635, "779c9e464bcd7d26d643a5d91c0ab522e527def587c985ddedc02756fb2de7a8")
OBSERVER_PIN = (13407, "f7cb098f2f028d600986e67e25ffc65679d8f993a35fc0cbbdb19021d1ee7112")
CONTROLLER_PIN = (39519, "3b7e2def4dc4e97ab9f227a7edccbed84d542abd5928a380c055f8556aa96a05")
SMOKE_PIN = (3292, "d48f328a9bd976cec038f9b1aa273a49979fcc8a1b1350203170bdee44a8c1d3")
MAX_SOURCE_TAR = 268435456
MAX_SOURCE_FILES = 20000
MAX_SOURCE_BYTES = 268435456

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def raw_file(path, expected=None):
    path = Path(os.path.abspath(path))
    need(path.resolve(strict=True) == path, "physical source control")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link source control")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(tuple(getattr(before, k) for k in fields) == tuple(getattr(after, k) for k in fields)
         and len(raw) == before.st_size, "complete unchanged source control")
    if expected is not None:
        need((len(raw), pin(raw)["sha256"]) == expected, "fixed whole source control")
    return raw

def module(raw, path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    need(spec is not None and spec.loader is not None, "fixed module specification")
    obj = importlib.util.module_from_spec(spec)
    sys.modules[name] = obj
    exec(compile(raw, str(path), "exec", dont_inherit=True), obj.__dict__)
    return obj

def write_raw(path, raw, mode=0o600):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(mode)
    need(raw_file(path) == raw, "complete created file readback")
    return {"path": str(path), **pin(raw)}

def download(output):
    class FixedRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, request, fp, code, message, headers, newurl):
            need(newurl == SOURCE["url"], "official source URL cannot redirect to another entity")
            return super().redirect_request(request, fp, code, message, headers, newurl)
    opener = urllib.request.build_opener(FixedRedirect())
    request = urllib.request.Request(SOURCE["url"], headers={"Accept-Encoding": "identity",
                                                           "User-Agent": "HeptaTorch-independent-reference-build/1"})
    started = time.monotonic()
    with opener.open(request, timeout=60) as response:
        need(response.status == 200 and response.geturl() == SOURCE["url"], "exact official HTTPS response")
        length = response.headers.get("Content-Length")
        need(length is not None and int(length) == SOURCE["bytes"], "official full source length")
        encoding = response.headers.get("Content-Encoding", "identity")
        need(encoding in ("identity", ""), "no transformed source response")
        chunks, total = [], 0
        while True:
            need(time.monotonic() - started <= 60, "bounded official source download")
            block = response.read(min(1048576, SOURCE["bytes"] + 1 - total))
            if not block:
                break
            chunks.append(block)
            total += len(block)
            need(total <= SOURCE["bytes"], "official source cannot exceed fixed extent")
        raw = b"".join(chunks)
        headers = dict(response.headers.items())
    need(pin(raw) == {k: SOURCE[k] for k in ("bytes", "sha256")}, "entire official source SHA256")
    row = write_raw(output / ("Python-" + PYTHON_VERSION + ".tar.xz"), raw)
    return raw, {"source": dict(SOURCE), "actual_url": SOURCE["url"], "response_headers": headers,
                 "elapsed_seconds": time.monotonic() - started, "archive": row}

def extract_source(raw, output, D):
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=268435456)
    decoded = decoder.decompress(raw, MAX_SOURCE_TAR + 1)
    need(decoder.eof and not decoder.unused_data and len(decoded) <= MAX_SOURCE_TAR,
         "complete bounded single XZ stream, checksum and EOF")
    root = output / "source"
    root.mkdir(mode=0o700, exist_ok=False)
    archive_root = "Python-" + PYTHON_VERSION
    with tarfile.open(fileobj=io.BytesIO(decoded), mode="r:") as archive:
        members = archive.getmembers()
        need(0 < len(members) <= MAX_SOURCE_FILES, "bounded complete official source member census")
        names, total = set(), 0
        for item in members:
            path = PurePosixPath(item.name)
            need(path.parts and path.parts[0] == archive_root and not path.is_absolute()
                 and ".." not in path.parts and "." not in path.parts
                 and path.as_posix() == item.name.rstrip("/")
                 and path.as_posix() not in names, "canonical unique official source member")
            names.add(path.as_posix())
            need(item.isfile() or item.isdir(), "source has only ordinary files and directories")
            need(item.size >= 0 and item.size <= 16777216 and item.mode & ~0o777 == 0,
                 "bounded ordinary source member mode and size")
            total += item.size
            need(total <= MAX_SOURCE_BYTES, "complete bounded source content")
        inventory = {}
        for item in members:
            relative = PurePosixPath(item.name).parts[1:]
            destination = root.joinpath(*relative)
            if not relative:
                need(item.isdir(), "one official archive root")
                continue
            destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            if item.isdir():
                destination.mkdir(mode=0o700, exist_ok=True)
                continue
            stream = archive.extractfile(item)
            need(stream is not None, "complete ordinary archive member")
            content = stream.read(item.size + 1)
            need(len(content) == item.size and stream.read(1) == b"", "whole archive member extent")
            stream.close()
            row = write_raw(destination, content, item.mode)
            os.utime(destination, (item.mtime, item.mtime), follow_symlinks=False)
            current, physical = D.read(destination, (row["bytes"], row["sha256"]))
            need(current == content, "original member bytes after source materialization")
            inventory["/".join(relative)] = {"bytes": row["bytes"], "sha256": row["sha256"],
                                            "mode": item.mode, "version": physical["version"]}
    proof = {"archive": pin(raw), "complete_decoded_tar": pin(decoded),
             "members": len(members), "regular_files": len(inventory),
             "source_bytes": total, "root": str(root), "files": inventory,
             "complete_member_headers": [{"name": item.name, "size": item.size, "mode": item.mode,
                 "mtime": item.mtime, "type": item.type.decode("ascii")} for item in members]}
    evidence = (json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    compressed = zlib.compress(evidence, 9)
    need(zlib.decompress(compressed) == evidence, "complete source inventory compression roundtrip")
    row = write_raw(output / "COMPLETE_OFFICIAL_SOURCE_MEMBERS.json.zlib", compressed)
    return root, inventory, {**row, "decoded": pin(evidence), "encoding": "zlib",
                             "complete_roundtrip": True}

def run_process(label, argv, cwd, output, environment, seconds, D, limits, records):
    directory = output / "processes" / label
    directory.mkdir(mode=0o700, exist_ok=False)
    stdout_path, stderr_path = directory / "stdout", directory / "stderr"
    started, process, failure, code = time.monotonic(), None, None, None
    try:
        with (output / "EMPTY_STDIN").open("rb") as stdin, stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
            try:
                process = subprocess.Popen(argv, stdin=stdin, stdout=stdout, stderr=stderr,
                                           cwd=cwd, env=environment, start_new_session=True)
                code = process.wait(timeout=seconds)
            except BaseException:
                failure = traceback.format_exc()
                if process is not None and process.poll() is None:
                    try:
                        os.killpg(process.pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
                    try:
                        process.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        try:
                            os.killpg(process.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                        process.wait(timeout=2)
                code = None if process is None else process.returncode
            stdout.flush()
            stderr.flush()
            os.fsync(stdout.fileno())
            os.fsync(stderr.fileno())
    finally:
        cgroup = Path("/sys/fs/cgroup").joinpath(*PurePosixPath(limits["cgroup"]).parts[1:])
        member_text = (cgroup / "cgroup.procs").read_text()
        children = sorted(str(p) for p in cgroup.iterdir() if p.is_dir())
        complete = {int(p) for p in member_text.split()} == {os.getpid()} and not children
        streams = {}
        for name, path in (("stdout", stdout_path), ("stderr", stderr_path)):
            if path.exists():
                need(path.stat().st_size <= 16777216, "bounded complete build stream")
                streams[name] = D.read(path)[1]
        record = {"label": label, "argv": argv, "cwd": str(cwd), "environment": environment,
                  "pid": None if process is None else process.pid, "exit_code": code,
                  "elapsed_seconds": time.monotonic() - started, "timeout_seconds": seconds,
                  "failure": failure, "streams": streams, "stdout_EOF": complete,
                  "stderr_EOF": complete, "cgroup_members_after_child_exit": member_text,
                  "child_cgroups": children, "all_descendants_terminated": complete}
        record_pin = D.save(directory / "PROCESS.json", record)
        records.append({"path": str(directory / "PROCESS.json"), **record_pin})
    need(failure is None and code == 0 and complete and len(streams) == 2,
         "actual official-prefix process success: " + label)
    return record

def fail_alarm(signum, frame):
    raise TimeoutError("official CPython source build exceeded its 600 second alarm")


def create_short_temporary_root(output):
    parent = Path("/tmp")
    need(parent.resolve(strict=True) == parent and parent.is_dir(), "physical independent short temporary parent")
    root = parent / ("htpy-" + hashlib.sha256(str(output).encode("utf-8")).hexdigest()[:16])
    need(not root.exists() and not root.is_symlink(), "create-only short temporary root")
    root.mkdir(mode=0o700, exist_ok=False)
    before = root.lstat()
    need(stat.S_ISDIR(before.st_mode) and stat.S_IMODE(before.st_mode) == 0o700
         and before.st_uid == os.geteuid(), "private fresh short temporary directory")
    probe_root = root / "pymp-abcdefgh"
    probe_root.mkdir(mode=0o700, exist_ok=False)
    address = probe_root / "listener-abcdefgh"
    need(len(os.fsencode(address)) < 100, "bounded actual Unix socket address with margin")
    socket_identity = None
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as listener:
            listener.bind(str(address))
            listener.listen(1)
            info = address.lstat()
            need(stat.S_ISSOCK(info.st_mode) and info.st_uid == os.geteuid(),
                 "actual short local listener bound successfully")
            socket_identity = (info.st_dev, info.st_ino)
    finally:
        if socket_identity is not None:
            info = address.lstat()
            need((info.st_dev, info.st_ino) == socket_identity and stat.S_ISSOCK(info.st_mode),
                 "remove only the exact locally created probe socket")
            address.unlink()
        probe_root.rmdir()
    final = root.lstat()
    need((final.st_dev, final.st_ino, final.st_uid, stat.S_IMODE(final.st_mode)) ==
         (before.st_dev, before.st_ino, before.st_uid, 0o700) and not list(root.iterdir()),
         "the fresh private temporary root remains empty after the listener probe")
    return root, {"path": str(root), "derived_from_output": str(output),
                  "mode": 0o700, "owner_uid": before.st_uid,
                  "device": before.st_dev, "inode": before.st_ino,
                  "probe_address_bytes": len(os.fsencode(address)),
                  "actual_AF_UNIX_bind_listen_close": True,
                  "probe_removed_and_private_root_empty": True}


def configured_original_modules(smoke_raw, stdout):
    tree = ast.parse(smoke_raw.decode("utf-8", "strict"))
    assignments = [node for node in tree.body if isinstance(node, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "names" for t in node.targets)]
    need(len(assignments) == 1, "one unchanged original full37 module declaration")
    names = ast.literal_eval(assignments[0].value)
    need(type(names) is tuple and len(names) == len(set(names)) == 37, "all original37 smoke modules")
    text = stdout.decode("utf-8", "strict")
    records = {}
    for name in names:
        matches = re.findall(r"^checking for stdlib extension module " + re.escape(name) +
                             r"\.\.\. ([^\r\n]+)$", text, re.MULTILINE)
        need(len(matches) <= 1, "unique actual configure result for original module: " + name)
        if matches:
            need(matches[0] == "yes", "actual configure missed original required module: " + name)
        records[name] = matches[0] if matches else None
    for name in ("_ctypes", "_ssl", "_hashlib", "_bz2", "_lzma", "zlib"):
        need(records[name] == "yes", "actual configure must find required external library: " + name)
    return {"original_modules": list(names), "actual_configure_results": records,
            "reported_modules": sum(value is not None for value in records.values()),
            "unreported_modules_require_original_actual_import": [n for n in names if records[n] is None],
            "all_original37_actual_imports_still_required": True}


def check_install_stderr(raw):
    text = raw.decode("utf-8", "strict")
    need("Traceback (most recent call last):" not in text
         and "AF_UNIX path too long" not in text
         and re.search(r"(?mi)^make(?:\[[0-9]+\])?:[^\r\n]*Error[^\r\n]*\(ignored\)", text) is None,
         "complete make-install stream contains no ignored failure or Python traceback")
    return {"complete_stderr": pin(raw), "no_ignored_make_errors": True,
            "no_Python_traceback": True, "no_AF_UNIX_path_overflow": True}



def bind_required_build_dependencies(bind):
    status_raw = bind(Path("/var/lib/dpkg/status"), committed=False)
    records = {}
    for paragraph in status_raw.decode("utf-8", "strict").split("\n\n"):
        fields = {}
        for line in paragraph.splitlines():
            if line and not line[0].isspace() and ": " in line:
                key, value = line.split(": ", 1)
                need(key not in fields, "unique package status field")
                fields[key] = value
        name = fields.get("Package")
        if name in ("libbz2-dev", "liblzma-dev"):
            need(name not in records and fields.get("Status") == "install ok installed"
                 and fields.get("Architecture") == "amd64" and fields.get("Version"),
                 "actual installed development package: " + str(name))
            records[name] = fields
    need(set(records) == {"libbz2-dev", "liblzma-dev"}, "both original37 compression build dependencies")
    lzma_directory = Path("/usr/include/lzma")
    need(lzma_directory.resolve(strict=True) == lzma_directory and lzma_directory.is_dir(),
         "physical complete liblzma include directory")
    headers = [Path("/usr/include/bzlib.h"), Path("/usr/include/lzma.h")]
    nested_headers = sorted(lzma_directory.iterdir())
    need(0 < len(nested_headers) <= 128 and all(p.suffix == ".h" and p.is_file()
         and not p.is_symlink() for p in nested_headers), "bounded complete installed liblzma headers")
    headers += nested_headers
    files = []
    for path in headers:
        content = bind(path, committed=False)
        files.append({"path": str(path), **pin(content)})
    libraries = []
    for path in (Path("/usr/lib/x86_64-linux-gnu/libbz2.so"),
                 Path("/usr/lib/x86_64-linux-gnu/liblzma.so")):
        target = path.resolve(strict=True)
        content = bind(target, committed=False)
        libraries.append({"declared_link": str(path), "physical_target": str(target), **pin(content)})
    return {"packages": records, "complete_package_status": pin(status_raw),
            "headers": files, "libraries": libraries,
            "all_dependency_bytes_in_final_readback": True}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--unit", required=True)
    parser.add_argument("--driver", type=Path, required=True)
    parser.add_argument("--observer", type=Path, required=True)
    parser.add_argument("--original-controller", type=Path, required=True)
    parser.add_argument("--original-smoke", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated assertion-enabled source build")
    need(sys.platform == "linux" and os.uname().machine == "x86_64", "independent Linux x86_64 ABI")
    need(re.fullmatch(r"[0-9a-f]{40}", args.head)
         and re.fullmatch(r"heptatorch-reference-python-[0-9]+-[0-9]+", args.unit),
         "fixed checkout and independent Python service")
    D = module(raw_file(args.driver, DRIVER_PIN), args.driver, "_official_prefix_supervisor")
    repo, output = D.plain_path(args.repo), D.plain_path(args.output)
    need(repo.is_dir() and not output.exists() and output.parent.is_dir()
         and repo != output and repo not in output.parents and output not in repo.parents,
         "fresh source-build output outside the checkout")
    watched = []
    def bind(path, expected=None, committed=True):
        path = D.plain_path(path)
        raw, row = D.read(path, expected)
        if committed:
            relative = path.relative_to(repo).as_posix()
            original = subprocess.check_output(
                ["/usr/bin/git", "--no-replace-objects", "-C", str(repo),
                 "cat-file", "blob", args.head + ":" + relative],
                timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
            need(original == raw, "whole committed build input: " + relative)
            row["commit_path"] = relative
            row["whole_commit_blob_equal"] = True
        watched.append((path, raw, row))
        return raw
    need(subprocess.check_output(["/usr/bin/git", "-C", str(repo), "rev-parse", "HEAD"],
         timeout=10, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}).decode().strip() == args.head,
         "actual checkout is the fixed source commit")
    bind(Path(__file__))
    bind(args.driver, DRIVER_PIN)
    bind(args.observer, OBSERVER_PIN)
    bind(args.original_controller, CONTROLLER_PIN)
    bind(args.original_smoke, SMOKE_PIN)
    limits = D.observe_limits(args.unit, 19)
    output.mkdir(mode=0o700, exist_ok=False)
    (output / "processes").mkdir(mode=0o700)
    (output / "tmp").mkdir(mode=0o700)
    write_raw(output / "EMPTY_STDIN", b"")
    report = {"schema": "heptatorch.reference-python.official-cpython-build.v1",
              "status": "FAIL", "head": args.head, "actual_argv": list(sys.orig_argv),
              "official_source": dict(SOURCE), "limits": limits, "processes": [],
              "source_prefix": str(output / "prefix"), "H_qualification_inherited": False,
              "Torch_executed": False, "Hepta_native_executed": False,
              "reference_qualification": None, "native_qualification": None}
    D.save(output / "START.json", dict(report))
    resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))
    resource.setrlimit(resource.RLIMIT_CPU, (600, 600))
    signal.signal(signal.SIGALRM, fail_alarm)
    signal.alarm(600)
    started, failure = time.monotonic(), None
    try:
        tools = {}
        for name in ("cc", "make"):
            path = (Path("/usr/bin") / name).resolve(strict=True)
            bind(path, committed=False)
            tools[name] = {"path": str(path), **pin(raw_file(path))}
        report["actual_build_tools"] = tools
        report["actual_build_dependencies"] = bind_required_build_dependencies(bind)
        temporary_root, temporary_proof = create_short_temporary_root(output)
        report["temporary_directory"] = temporary_proof
        archive_raw, source_download = download(output)
        report["source_download"] = source_download
        source, originals, source_proof = extract_source(archive_raw, output, D)
        report["complete_source_members"] = source_proof
        prefix, build = output / "prefix", output / "build"
        build.mkdir(mode=0o700, exist_ok=False)
        environment = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "CC": tools["cc"]["path"],
            "CFLAGS": "-O2 -g0", "PYTHONDONTWRITEBYTECODE": "1", "TMPDIR": str(temporary_root),
            "PIP_CONFIG_FILE": "/dev/null", "PIP_NO_CACHE_DIR": "1",
            "PIP_DISABLE_PIP_VERSION_CHECK": "1"}
        configure = [str(source / "configure"), "--prefix=" + str(prefix),
                     "--with-ensurepip=install", "--disable-test-modules", "--without-static-libpython"]
        commands = [
            ("configure", configure, 90),
            ("build", [tools["make"]["path"], "-j2"], 360),
            ("install", [tools["make"]["path"], "-j2", "install"], 120),
            ("observe", [str(prefix / "bin/python3.12"), "-I", "-S", "-B", str(args.observer),
                         "--original-controller", str(args.original_controller),
                         "--original-smoke", str(args.original_smoke),
                         "--output", str(output / "observation")], 30),
        ]
        for label, command, seconds in commands:
            record = run_process(label, command, build, output, environment, seconds, D, limits, report["processes"])
            if label == "configure":
                report["original37_configure"] = configured_original_modules(
                    raw_file(args.original_smoke, SMOKE_PIN), raw_file(output / "processes/configure/stdout"))
            if label == "install":
                report["complete_install_stream_check"] = check_install_stderr(
                    raw_file(output / "processes/install/stderr"))
            if label == "observe":
                need(record["streams"]["stderr"]["bytes"] == 0,
                     "actual original37 and complete prefix observer has empty stderr")
        observation_path = output / "observation/REPORT.json"
        observation_raw, observation_row = D.read(observation_path)
        observation = D.parse(observation_raw)
        need(observation["status"] == "PASS_INDEPENDENT_COMPLETE_PYTHON_PREFIX_ONLY"
             and observation["actual_executable"] == str(prefix / "bin/python3.12")
             and observation["Torch_executed"] is False and observation["native_executed"] is False,
             "actual fresh independent prefix, full original37 and no numerical execution")
        inputs = D.parse(D.read(Path(observation["inputs"]["path"]),
                                (observation["inputs"]["bytes"], observation["inputs"]["sha256"]))[0])
        need(inputs["python_version"] == [3, 12, 16]
             and inputs["source_prefix"] == str(prefix)
             and inputs["source_python"]["path"] == str(prefix / "bin/python3.12")
             and len(inputs["original37_modules"]) == 37,
             "official actual patch version, pip-only base prefix and original37 observed")
        for relative, row in originals.items():
            path = source.joinpath(*PurePosixPath(relative).parts)
            content, current = D.read(path, (row["bytes"], row["sha256"]))
            need(current["version"] == row["version"] and stat.S_IMODE(path.lstat().st_mode) == row["mode"],
                 "entire original source member unchanged after out-of-tree build")
        need(raw_file(output / ("Python-" + PYTHON_VERSION + ".tar.xz"),
                      (SOURCE["bytes"], SOURCE["sha256"])) == archive_raw,
             "entire original official archive unchanged")
        for path, before, row in watched:
            after, current = D.read(path, (row["bytes"], row["sha256"]))
            need(after == before and current["version"] == row["version"], "all source controls/tools unchanged")
        report.update(status="PASS_INDEPENDENT_OFFICIAL_CPYTHON_PREFIX_ONLY",
                      prefix_python=inputs["source_python"], observed_pip_version=inputs["pip_version"],
                      observation_report=observation_row, observation_inputs=observation["inputs"],
                      source_members_unchanged=len(originals), all_original_source_members_unchanged=True,
                      all_committed_controls_and_actual_tools_unchanged=True,
                      complete_source_prefix_observed=True, actual_processes=4,
                      compiler_optimization="-O2 -g0; no PGO or LTO",
                      configure_argv=configure, complete_input_rows=[row for _, _, row in watched])
    except BaseException:
        failure = traceback.format_exc()
        report["status"] = "FAIL"
        report["error"] = failure
    signal.alarm(0)
    report["elapsed_seconds"] = time.monotonic() - started
    row = D.save(output / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "report": {"path": str(output / "REPORT.json"), **row},
                      "reference_qualification": None, "native_qualification": None}, sort_keys=True), flush=True)
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0

if __name__ == "__main__":
    raise SystemExit(main())
