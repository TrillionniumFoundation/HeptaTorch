"""Read a fresh offline wheel installation through its installed public reader.

This ordinary installation check validates whole files and records. It does not
run a native process or grant numerical or full PyTorch qualification.
"""
import argparse
import base64
import csv
from email.parser import Parser
import hashlib
import importlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import sysconfig
import traceback
import zipfile

PROFILE = "operator-inputs-gc-775ed"
PACKAGE = "heptatorch_bundled"
DISTRIBUTION = "heptatorch_operator775"
TAG = "cp312-none-linux_x86_64"
PROGRAMS = {
    "__init__.py": dict(blob_sha="a09b93e5731ffa8aead81add99dbc91dcdf11cc3",
        bytes=147, sha256="2812120154c3d0c5d5ea3dd64d1a6f1dbe3df0f3109b32c590233c3dc6579ded"),
    "_runtime.py": dict(blob_sha="da09cf8e35d5d8929c24c1eb5ede14b38830b941",
        bytes=9254, sha256="26f811680c9ea26692839b3a5c4032f13a3b176b3926cfa7ab4fb6de548fb22c"),
    "_client.py": dict(blob_sha="9043a66add6b1e6d1914ac67d8d52fe368e39f14",
        bytes=11423, sha256="646f5cb1632e0058e62a8d3de8c2358e7393ee7085c183681346d8d5f3218046"),
}
REPORT_LIMIT = 64 << 20
WHEEL_LIMIT = 128 << 20


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def only(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def same(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[key], b[key]) for key in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def parse(raw):
    def unique(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "unique complete JSON keys")
            result[key] = value
        return result
    def nonfinite(value):
        raise ValueError("nonfinite JSON constant")
    result = json.loads(raw, object_pairs_hook=unique, parse_constant=nonfinite)
    need(type(result) is dict, "complete JSON object")
    return result


def read_file(path, expected=None, limit=REPORT_LIMIT):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_size <= limit,
         "bounded complete regular installation file: " + str(path))
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before, key) == getattr(opened, key) for key in fields),
             "same opened installation file")
        raw = stream.read(limit + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and len(raw) <= limit
         and all(getattr(before, key) == getattr(after, key) == getattr(final, key) for key in fields),
         "whole stable installation file")
    if expected is not None:
        need(same(identity(raw), only(expected)), "complete expected installation identity")
    return raw


def member_path(root, name):
    path = PurePosixPath(name)
    need(type(name) is str and name and "\\" not in name and not path.is_absolute()
         and str(path) == name and all(part not in ("", ".", "..") for part in path.parts),
         "normalized installed wheel member")
    result = root.joinpath(*path.parts)
    for parent in (result.parent, *result.parent.parents):
        if parent == root:
            break
        need(parent.is_dir() and not parent.is_symlink(), "ordinary installed member directory")
    need(result.is_relative_to(root), "member stays inside installed site directory")
    return result


def check_archive_hash(info, expected):
    need(type(info) is dict, "complete local archive origin")
    hashes = info.get("hashes")
    need(type(hashes) is dict and hashes.get("sha256") == expected,
         "pip recorded the exact local wheel SHA256")
    if "hash" in info:
        need(info["hash"] == "sha256=" + expected, "matching optional legacy pip archive hash")


def inspect_installed(venv, export_report, export_sha256, pip_report, pip_sha256):
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and not sys.flags.no_site and sys.dont_write_bytecode,
         "actual isolated CPython3.12 wheel interpreter with its own site enabled")
    venv = Path(venv).resolve(strict=True)
    executable = venv / "bin/python3.12"
    need(executable.resolve(strict=True) == executable and executable.is_file()
         and Path(sys.executable).resolve(strict=True) == executable
         and Path(sys.prefix).resolve(strict=True) == venv
         and Path(sys.exec_prefix).resolve(strict=True) == venv
         and Path(sys.base_prefix).resolve(strict=True) != venv,
         "the actual fresh venv interpreter and prefixes")
    site = Path(sysconfig.get_path("platlib")).resolve(strict=True)
    need(site == Path(sysconfig.get_path("purelib")).resolve(strict=True)
         and site.is_relative_to(venv) and not site.is_symlink(),
         "same actual venv purelib and platlib installation")
    config_raw = read_file(venv / "pyvenv.cfg", limit=1 << 20)
    config = {}
    for line in config_raw.decode("utf-8").splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            need(key.strip() not in config, "unique venv configuration keys")
            config[key.strip()] = value.strip()
    need(config.get("include-system-site-packages") == "false",
         "fresh venv excludes system site packages")
    export_report = Path(export_report).resolve(strict=True)
    export_raw = read_file(export_report)
    need(identity(export_raw)["sha256"] == export_sha256, "same whole actual export receipt")
    exported = parse(export_raw)
    need(exported["schema"] == "heptatorch.operator775.portable-wheel-export.v1"
         and exported["status"] == "PASS_COMPLETE_OPERATOR775_WHEEL_EXPORT_ONLY"
         and exported["source_profile"] == PROFILE and exported["tag"] == TAG
         and exported["original_complete_reader_called_before_and_after"] is True
         and exported["actual_wheel_installation"] is False
         and exported["actual_relocated_native_execution"] is False,
         "original exporter succeeded without transferring installation qualification")
    wheel = Path(exported["wheel"]["path"]).resolve(strict=True)
    need(wheel.parent == export_report.parent and wheel.suffix == ".whl",
         "the single locally exported wheel")
    wheel_raw = read_file(wheel, exported["wheel"], WHEEL_LIMIT)
    version = "0.1.0+gc775ed." + exported["binary"]["sha256"][:16]
    info_name = DISTRIBUTION + "-" + version + ".dist-info"
    need(wheel.name == DISTRIBUTION + "-" + version + "-" + TAG + ".whl",
         "exact exporter wheel name and actual image version")
    pip_report = Path(pip_report).resolve(strict=True)
    pip_raw = read_file(pip_report)
    need(identity(pip_raw)["sha256"] == pip_sha256, "same whole actual pip report")
    installed = parse(pip_raw)
    need(installed["version"] == "1" and type(installed["pip_version"]) is str
         and len(installed["install"]) == 1,
         "complete pip report records exactly one local distribution")
    row = installed["install"][0]
    need(row["requested"] is True and row["is_direct"] is True
         and row["download_info"]["url"] == wheel.as_uri()
         and row["metadata"]["name"].lower().replace("_", "-") == "heptatorch-operator775"
         and row["metadata"]["version"] == version
         and row["metadata"].get("requires_dist", []) == [],
         "only the requested dependency-free local wheel was installed")
    check_archive_hash(row["download_info"]["archive_info"], exported["wheel"]["sha256"])
    archived = {}
    with zipfile.ZipFile(io.BytesIO(wheel_raw)) as archive:
        members = archive.infolist()
        need(len(members) == 25 and len({item.filename for item in members}) == 25
             and set(item.filename for item in members) == set(exported["members"]),
             "all25 original wheel members and exact exporter roster")
        for item in members:
            target = member_path(site, item.filename)
            need(not item.is_dir() and item.file_size <= REPORT_LIMIT,
                 "complete ordinary wheel content member")
            raw = archive.read(item)
            need(same(identity(raw), exported["members"][item.filename]),
                 "whole original wheel member identity")
            archived[item.filename] = raw
    record_name = info_name + "/RECORD"
    expected_archive = {PACKAGE + "/" + name for name in
        (*PROGRAMS, "bin/heptatorch", "ORIGIN.json", "BUNDLE.json")}
    expected_archive.update(PACKAGE + "/client14/" + name for name in exported["complete_client14"])
    expected_archive.update(info_name + "/" + name for name in
        ("METADATA", "WHEEL", "licenses/LICENSE", "licenses/NOTICE", "RECORD"))
    need(set(archived) == expected_archive and len(exported["complete_client14"]) == 14,
         "exact complete package and distribution content")
    original_rows = list(csv.reader(io.StringIO(archived[record_name].decode("utf-8"))))
    need(len(original_rows) == 25 and len({row[0] for row in original_rows}) == 25,
         "complete original wheel RECORD")
    for name, digest, size in original_rows:
        need(name in archived, "original RECORD member exists")
        if name == record_name:
            need(digest == size == "", "original RECORD self entry")
        else:
            raw = archived[name]
            expected_digest = "sha256=" + base64.urlsafe_b64encode(
                hashlib.sha256(raw).digest()).rstrip(b"=").decode("ascii")
            need(digest == expected_digest and size == str(len(raw)),
                 "whole original RECORD hash and length")
    bodies = {}
    for name, raw in archived.items():
        if name == record_name:
            continue
        actual = read_file(member_path(site, name))
        need(actual == raw, "installed whole member equals original wheel: " + name)
        bodies[name] = actual
    extras = {info_name + "/" + name for name in ("INSTALLER", "REQUESTED", "direct_url.json")}
    for name in extras | {record_name}:
        bodies[name] = read_file(member_path(site, name))
    need(bodies[info_name + "/INSTALLER"] == b"pip\n"
         and bodies[info_name + "/REQUESTED"] == b"",
         "actual pip installer and requested-distribution markers")
    direct = parse(bodies[info_name + "/direct_url.json"])
    need(direct["url"] == wheel.as_uri(), "installed origin records this local wheel")
    check_archive_hash(direct["archive_info"], exported["wheel"]["sha256"])
    metadata = Parser().parsestr(bodies[info_name + "/METADATA"].decode("utf-8"))
    need(metadata["Name"] == "heptatorch-operator775" and metadata["Version"] == version
         and metadata.get_all("Requires-Dist", []) == [], "installed dependency-free metadata")
    actual_files = set()
    for directory in (site / PACKAGE, site / info_name):
        need(directory.is_dir() and not directory.is_symlink(), "real installed distribution directory")
        for path in directory.rglob("*"):
            need(not path.is_symlink(), "installed distribution has no linked content")
            if path.is_dir():
                continue
            need(path.is_file(), "ordinary complete installed file")
            actual_files.add(path.relative_to(site).as_posix())
    need(actual_files == set(bodies), "all installed package and distribution files read completely")
    installed_rows = list(csv.reader(io.StringIO(bodies[record_name].decode("utf-8"))))
    need(len(installed_rows) == len(bodies)
         and len({row[0] for row in installed_rows}) == len(bodies),
         "complete installed RECORD roster")
    for name, digest, size in installed_rows:
        need(name in bodies, "installed RECORD stays in the exact distribution")
        if name == record_name:
            need(digest == size == "", "installed RECORD self entry")
        else:
            raw = bodies[name]
            expected_digest = "sha256=" + base64.urlsafe_b64encode(
                hashlib.sha256(raw).digest()).rstrip(b"=").decode("ascii")
            need(digest == expected_digest and size == str(len(raw)),
                 "whole installed RECORD hash and length")
    for name, pin in PROGRAMS.items():
        need(same(identity(bodies[PACKAGE + "/" + name]), pin),
             "fixed installed public loader before import")
    need(PACKAGE not in sys.modules
         and not any(name.startswith(PACKAGE + ".") for name in sys.modules),
         "fresh actual installed package import")
    package = importlib.import_module(PACKAGE)
    need(Path(package.__file__).resolve(strict=True) == site / PACKAGE / "__init__.py",
         "normal isolated import selects the offline installed wheel")
    bundle = package.inspect_bundle(site, profile=PROFILE)
    need(bundle["status"] == "PASS_COMPLETE_INSTALLED_OPERATOR775_CONTENTS_ONLY"
         and bundle["package_root"] == str(site / PACKAGE)
         and same(only(bundle["binary"]), exported["binary"])
         and same(bundle["manifest"], exported["manifest"])
         and same(bundle["origin_readback"], exported["origin_readback"])
         and same(bundle["qualification"], exported["qualification"]),
         "installed public full reader binds original exporter and selected binary")
    for name, raw in bodies.items():
        need(read_file(member_path(site, name)) == raw, "all installed files unchanged after inspection")
    need(read_file(wheel, exported["wheel"], WHEEL_LIMIT) == wheel_raw
         and read_file(export_report) == export_raw and read_file(pip_report) == pip_raw
         and read_file(venv / "pyvenv.cfg", limit=1 << 20) == config_raw,
         "whole original wheel receipts and venv configuration unchanged")
    return dict(
        schema="heptatorch.operator775.offline-wheel-installation-readback.v1",
        status="PASS_COMPLETE_OFFLINE_INSTALLED_OPERATOR775_WHEEL",
        profile=PROFILE, venv=str(venv), installation=str(site),
        interpreter=dict(path=str(executable), **identity(read_file(executable))),
        base_prefix=str(Path(sys.base_prefix).resolve(strict=True)),
        venv_config=dict(path=str(venv / "pyvenv.cfg"), **identity(config_raw), value=config),
        export_report=dict(path=str(export_report), **identity(export_raw)),
        pip_report=dict(path=str(pip_report), **identity(pip_raw), value=installed),
        wheel=exported["wheel"], original_wheel_members=exported["members"],
        installed_files={name: identity(raw) for name, raw in sorted(bodies.items())},
        installed_distribution=info_name, public_bundle_readback=bundle,
        fixed_loader_before_import=PROGRAMS, imported_from_fresh_venv=True,
        original_profile_qualification_unchanged=True,
        actual_wheel_installation=True, actual_native_processes_started=0,
        actual_Torch_execution=False, full_PyTorch_qualification=False,
        native_numeric_qualification=False, historical_qualification_transferred=False)


def put(path, value):
    raw = encode(value)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(read_file(path) == raw, "complete installed-wheel inspection report readback")
    return dict(path=str(path), **identity(raw))


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    for name in ("venv", "export-report", "export-sha256", "pip-report", "pip-sha256", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    requested = Path(args.output).expanduser()
    output = requested.parent.resolve(strict=True) / requested.name
    need(not output.exists() and not output.is_symlink(), "fresh ordinary wheel inspection output")
    output.mkdir(mode=0o700)
    try:
        result = inspect_installed(args.venv, args.export_report, args.export_sha256,
                                   args.pip_report, args.pip_sha256)
        pin = put(output / "INSPECTION.json", result)
        print(json.dumps(dict(status=result["status"], installation=result["installation"],
                              binary=result["public_bundle_readback"]["binary"], report=pin),
                         sort_keys=True, allow_nan=False), flush=True)
        return 0
    except BaseException as error:
        failure = dict(schema="heptatorch.operator775.offline-wheel-inspection-failure.v1",
            status="FAIL_COMPLETE_OFFLINE_INSTALLATION_PRESERVED",
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
            actual_native_processes_started=0, actual_Torch_execution=False,
            full_PyTorch_qualification=False)
        pin = put(output / "FAILURE.json", failure)
        print(json.dumps(dict(status=failure["status"], report=pin),
                         sort_keys=True, allow_nan=False), flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
