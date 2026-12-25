"""Export an entirely revalidated operator775 HIA build to an offline wheel."""
import argparse
import base64
import contextlib
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types
import uuid
import zipfile

PROFILE = "operator-inputs-gc-775ed"
PACKAGE = "heptatorch_bundled"
DISTRIBUTION = "heptatorch_operator775"
TAG = "cp312-none-linux_x86_64"
FIXED = {
    "base_installer": {
        "path": "tools/current_operator_profile_v1/install_python.py",
        "blob_sha": "4a010284f7d72ea58ce0c348d880c3ee64daac40",
        "bytes": 7977,
        "sha256": "a91159a344f25c56d23e529d85f3bf6a79863474c752e55d6d22cf1ade85cf57"
    },
    "base_programs": {
        "__init__.py": {
            "path": "tools/current_operator_profile_v1/python/heptatorch_profiles/__init__.py",
            "blob_sha": "4fd98805290cde24ecb79701d8fc679e8be89b99",
            "bytes": 142,
            "sha256": "0469adab3d17adc8869c07c96f0605c7f51a616ae805b196b1a36c497228c594"
        },
        "_client.py": {
            "path": "tools/current_operator_profile_v1/python/heptatorch_profiles/_client.py",
            "blob_sha": "9043a66add6b1e6d1914ac67d8d52fe368e39f14",
            "bytes": 11423,
            "sha256": "646f5cb1632e0058e62a8d3de8c2358e7393ee7085c183681346d8d5f3218046"
        },
        "_profile.py": {
            "path": "tools/current_operator_profile_v1/python/heptatorch_profiles/_profile.py",
            "blob_sha": "0683507695965f85202b03ce44cbdc182b013479",
            "bytes": 11190,
            "sha256": "31708e90a7c0e3632602df8892d89ca0cc0b8e0281825c37d23d72214635a459"
        }
    },
    "wheel_programs": {
        "__init__.py": {
            "path": "tools/current_operator_wheel_v1/python/heptatorch_bundled/__init__.py",
            "blob_sha": "a09b93e5731ffa8aead81add99dbc91dcdf11cc3",
            "bytes": 147,
            "sha256": "2812120154c3d0c5d5ea3dd64d1a6f1dbe3df0f3109b32c590233c3dc6579ded"
        },
        "_runtime.py": {
            "path": "tools/current_operator_wheel_v1/python/heptatorch_bundled/_runtime.py",
            "blob_sha": "da09cf8e35d5d8929c24c1eb5ede14b38830b941",
            "bytes": 9254,
            "sha256": "26f811680c9ea26692839b3a5c4032f13a3b176b3926cfa7ab4fb6de548fb22c"
        },
        "_client.py": {
            "path": "tools/current_operator_profile_v1/python/heptatorch_profiles/_client.py",
            "blob_sha": "9043a66add6b1e6d1914ac67d8d52fe368e39f14",
            "bytes": 11423,
            "sha256": "646f5cb1632e0058e62a8d3de8c2358e7393ee7085c183681346d8d5f3218046"
        }
    },
    "notices": {
        "LICENSE": {
            "path": "LICENSE",
            "blob_sha": "06e5593d3a886284625d22664fd6062a21de9046",
            "bytes": 3624,
            "sha256": "56949dad217187f33c66bd498606b9408143c23f3f4066ea17a3fd86cc0ba8de"
        },
        "NOTICE": {
            "path": "NOTICE",
            "blob_sha": "aaa182ebbeae69c22a73e837de4a7ea928a21523",
            "bytes": 414,
            "sha256": "f4f96374ea60ea4722994cf2abab0ed9d7b02945492906785297c952bb6f302f"
        }
    }
}
MAX_WHEEL = 128 << 20


def need(ok, message):
    if not ok:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def bootstrap_read(path, pin):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_size == pin["bytes"] <= 1 << 20,
         "bounded fixed whole loader")
    raw = path.read_bytes()
    after = path.lstat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
         == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
         and len(raw) == pin["bytes"]
         and hashlib.sha256(raw).hexdigest() == pin["sha256"]
         and hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
             == pin["blob_sha"], "whole fixed loader identity")
    compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    return raw


@contextlib.contextmanager
def wheel_programs(repository):
    sources = {name: bootstrap_read(repository / pin["path"], pin)
               for name, pin in FIXED["wheel_programs"].items()}
    name = "_heptatorch_wheel_programs_" + uuid.uuid4().hex
    package = types.ModuleType(name)
    package.__file__ = str(repository / FIXED["wheel_programs"]["__init__.py"]["path"])
    package.__package__ = name
    package.__path__ = []
    need(not any(k == name or k.startswith(name + ".") for k in sys.modules),
         "fresh wheel program namespace")
    sys.modules[name] = package
    try:
        for filename in ("_client.py", "_runtime.py"):
            child = name + "." + filename[:-3]
            module = types.ModuleType(child)
            module.__package__ = name
            module.__file__ = str(repository / FIXED["wheel_programs"][filename]["path"])
            sys.modules[child] = module
            setattr(package, filename[:-3], module)
            exec(compile(sources[filename], module.__file__, "exec",
                         dont_inherit=True, optimize=0), module.__dict__)
        exec(compile(sources["__init__.py"], package.__file__, "exec",
                     dont_inherit=True, optimize=0), package.__dict__)
        yield package._runtime, sources
    finally:
        for key in tuple(sys.modules):
            if key == name or key.startswith(name + "."):
                del sys.modules[key]

@contextlib.contextmanager
def base_profile(installation, R):
    base = Path(installation).expanduser().resolve(strict=True)
    need(base.is_dir(), "existing exact base Python installation")
    marker_raw = R.read_file(base / "INSTALLATION.json", limit=1 << 20)
    marker = R.parse(marker_raw)
    need(marker["schema"] == "heptatorch.explicit-operator-profile.python-installation.v1"
         and marker["profile"] == PROFILE and marker["installation_root"] == str(base),
         "original explicit installation contract")
    repository = Path(marker["repository"]).resolve(strict=True)
    need(str(repository) == marker["repository"], "original repository location")
    installer_pin = FIXED["base_installer"]
    installer_raw = R.read_file(repository / installer_pin["path"], installer_pin)
    name = "_heptatorch_wheel_base_" + uuid.uuid4().hex
    module = types.ModuleType(name)
    module.__file__ = str(repository / installer_pin["path"])
    sys.modules[name] = module
    try:
        exec(compile(installer_raw, module.__file__, "exec", dont_inherit=True, optimize=0),
             module.__dict__)
        need(module.PROGRAMS == FIXED["base_programs"], "unchanged complete base loader contract")
        sources = {filename: R.read_file(base / "heptatorch_profiles" / filename, pin)
                   for filename, pin in FIXED["base_programs"].items()}
        with module.package_from_complete_bytes(repository, sources) as package:
            B = sys.modules[package.__name__ + "._profile"]
            C = sys.modules[package.__name__ + "._client"]
            declared, original_repository, profile_root, installed = B._installation(base)
            need(B._same(declared, marker) and original_repository == repository,
                 "whole unchanged original installation")
            current, current_raw = B._read_full_profile(repository, profile_root)
            need(B._same(installed, current), "entire original build revalidated before export")
            binary, client_root, client14 = B._validate_binding(current, profile_root)
            raw14 = {name: B._pinned(client14[name]["path"], client14[name]) for name in C.AFTER}
            C.checked_client_sources(raw14)
            image = B._pinned(binary["path"], binary)
            yield dict(base=base, repository=repository, profile_root=profile_root,
                       binary=binary, image=image, client14=raw14,
                       origin=current, origin_raw=current_raw)
            after, after_raw = B._read_full_profile(repository, profile_root)
            need(B._same(current, after) and current_raw == after_raw
                 and R.read_file(base / "INSTALLATION.json", limit=1 << 20) == marker_raw,
                 "entire original build and installation unchanged after export")
    finally:
        need(sys.modules.get(name) is module, "same original exporter module")
        del sys.modules[name]


def put_json(path, value, R):
    raw = encode(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(R.read_file(path) == raw, "whole export report readback")
    return dict(path=str(path), **R.identity(raw))


def record_bytes(files, record_name):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    for path, raw in sorted(files.items()):
        digest = base64.urlsafe_b64encode(hashlib.sha256(raw).digest()).rstrip(b"=").decode()
        writer.writerow((path, "sha256=" + digest, str(len(raw))))
    writer.writerow((record_name, "", ""))
    return stream.getvalue().encode()

def write_wheel(path, files, record_name, R):
    need(not path.exists(), "fresh wheel archive")
    need(all(type(name) is str and not name.startswith("/") and "\\" not in name
             and all(part not in ("", ".", "..") for part in name.split("/"))
             for name in files), "normalized wheel member names")
    complete = dict(files)
    complete[record_name] = record_bytes(files, record_name)
    need(sum(map(len, complete.values())) <= MAX_WHEEL - (1 << 20),
         "whole wheel content within fixed archive bound")
    names = sorted(name for name in complete if ".dist-info/" not in name)
    names += sorted(name for name in complete if ".dist-info/" in name and name != record_name)
    names.append(record_name)
    with path.open("xb") as stream:
        with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_STORED, allowZip64=False) as archive:
            for name in names:
                info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                info.create_system = 3
                permission = 0o755 if name == PACKAGE + "/bin/heptatorch" else 0o644
                info.external_attr = (stat.S_IFREG | permission) << 16
                info.compress_type = zipfile.ZIP_STORED
                archive.writestr(info, complete[name])
        stream.flush()
        os.fsync(stream.fileno())
    with zipfile.ZipFile(path) as archive:
        info = archive.infolist()
        need([p.filename for p in info] == names
             and len({p.filename for p in info}) == len(names),
             "complete original wheel member order and uniqueness")
        for item in info:
            expected_mode = 0o755 if item.filename == PACKAGE + "/bin/heptatorch" else 0o644
            need(item.file_size == len(complete[item.filename])
                 and stat.S_ISREG(item.external_attr >> 16)
                 and stat.S_IMODE(item.external_attr >> 16) == expected_mode
                 and archive.read(item.filename) == complete[item.filename],
                 "complete wheel member and installation mode " + item.filename)
        need(archive.read(record_name) == record_bytes(files, record_name),
             "complete standard sha256 RECORD")
    body = R.read_file(path, limit=MAX_WHEEL)
    return dict(path=str(path), **R.identity(body)), {
        name: R.identity(raw) for name, raw in complete.items()}


def export(installation, repository, output):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "actual CPython3.12 exporter")
    repository = Path(repository).expanduser().resolve(strict=True)
    requested = Path(output).expanduser()
    output = requested.parent.resolve(strict=True) / requested.name
    need(not output.exists() and not output.is_symlink(), "fresh wheel output directory")
    with wheel_programs(repository) as (R, programs):
        try:
            with base_profile(installation, R) as base:
                need(not output.is_relative_to(base["base"])
                     and not output.is_relative_to(base["profile_root"]),
                     "wheel output outside original installation and profile")
                output.mkdir(mode=0o700)
                contents = dict(programs)
                contents["bin/heptatorch"] = base["image"]
                contents["ORIGIN.json"] = base["origin_raw"]
                contents.update({"client14/" + name: body for name, body in base["client14"].items()})
                qualification = dict(
                    original_profile_qualification=base["origin"]["qualification"],
                    original_profile_readback_retained=True,
                    original_filesystem_revalidated_at_export=True,
                    original_filesystem_accessed_at_open=False,
                    relocated_native_execution_qualified=False,
                    native_numeric_qualification=False, full_PyTorch_qualification=False)
                manifest = dict(
                    schema=R.MANIFEST_SCHEMA, profile=PROFILE, source_runtime=R.SOURCE_RUNTIME,
                    platform=dict(system="linux", machine="x86_64", implementation="cpython", python=[3, 12]),
                    files={name: R.identity(body) for name, body in contents.items()},
                    binary="bin/heptatorch", client14=R.C.AFTER, origin="ORIGIN.json",
                    qualification=qualification)
                contents["BUNDLE.json"] = encode(manifest)
                def member(name, pin):
                    body = contents[name]
                    need(pin is None or R.identity(body) == R.only(pin), "complete in-archive content")
                    return body
                inspected, raw14 = R.inspect_members(Path(PACKAGE), member)
                need(raw14 == base["client14"], "all fourteen packaged clients match original build")
                version = "0.1.0+gc775ed." + base["binary"]["sha256"][:16]
                info = DISTRIBUTION + "-" + version + ".dist-info"
                files = {PACKAGE + "/" + name: body for name, body in contents.items()}
                files[info + "/METADATA"] = (
                    "Metadata-Version: 2.4\nName: heptatorch-operator775\nVersion: " + version +
                    "\nSummary: Explicit HIA operator775 runtime and Python client\n"
                    "Requires-Python: >=3.12,<3.13\nLicense-Expression: BSD-3-Clause\n"
                    "License-File: LICENSE\nLicense-File: NOTICE\n\n").encode()
                files[info + "/WHEEL"] = (
                    "Wheel-Version: 1.0\nGenerator: HeptaTorch operator775 exporter v1\n"
                    "Root-Is-Purelib: false\nTag: " + TAG + "\n").encode()
                for name, pin in FIXED["notices"].items():
                    files[info + "/licenses/" + name] = R.read_file(repository / pin["path"], pin)
                wheel, members = write_wheel(
                    output / (DISTRIBUTION + "-" + version + "-" + TAG + ".whl"),
                    files, info + "/RECORD", R)
                result = dict(
                    schema="heptatorch.operator775.portable-wheel-export.v1",
                    status="PASS_COMPLETE_OPERATOR775_WHEEL_EXPORT_ONLY",
                    source_profile=PROFILE, wheel=wheel, tag=TAG, members=members,
                    origin_readback=R.identity(base["origin_raw"]),
                    manifest=R.identity(contents["BUNDLE.json"]),
                    binary=R.only(base["binary"]), source_runtime=R.SOURCE_RUNTIME,
                    complete_client14=R.C.AFTER, in_archive_readback=inspected,
                    original_complete_reader_called_before_and_after=True,
                    qualification=qualification, actual_wheel_installation=False,
                    actual_relocated_native_execution=False)
            result["report"] = put_json(output / "EXPORT.json", result, R)
            return result
        except BaseException as error:
            if output.is_dir():
                try:
                    put_json(output / "FAILURE.json", dict(
                        schema="heptatorch.operator775.portable-wheel-export-failure.v1",
                        status="FAIL_EXPORT_PRESERVED", error=dict(type=type(error).__name__,
                            message=str(error), traceback=traceback.format_exc()),
                        native_numeric_qualification=False, full_PyTorch_qualification=False), R)
                except BaseException as retention_error:
                    error.add_note("export failure retention: " + str(retention_error))
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-installation", required=True)
    parser.add_argument("--repository", default=str(Path(__file__).resolve(strict=True).parents[2]))
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    result = export(args.base_installation, args.repository, args.output)
    print(json.dumps(dict(status=result["status"], wheel=result["wheel"], report=result["report"],
                         actual_wheel_installation=False, full_PyTorch_qualification=False),
                     sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
