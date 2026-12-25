"""Install an explicit Python facade for one fully verified local HIA profile."""
import argparse
import contextlib
import hashlib
import importlib
import importlib.abc
import importlib.util
import json
from pathlib import Path
import stat
import sys
import uuid

PROFILE = "operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1"
PROGRAMS = {
    "__init__.py": {
        "path": "continuation/installed_profile_isolated_reader_v1/python/heptatorch_integrated/__init__.py",
        "blob_sha": "4fd98805290cde24ecb79701d8fc679e8be89b99",
        "bytes": 142,
        "sha256": "0469adab3d17adc8869c07c96f0605c7f51a616ae805b196b1a36c497228c594"
    },
    "_client.py": {
        "path": "continuation/installed_profile_isolated_reader_v1/python/heptatorch_integrated/_client.py",
        "blob_sha": "f5ba8ceb601d71f069a5a81d7da8e21d1a43d163",
        "bytes": 11454,
        "sha256": "ea329469c28da60641c63e47bac2757925d41812d05e98b6c531d50c28d45fa2"
    },
    "_profile.py": {
        "path": "continuation/installed_profile_isolated_reader_v1/python/heptatorch_integrated/_profile.py",
        "blob_sha": "ab2139107d287d1655dcc1d0cb9175f33cd4a1d9",
        "bytes": 12136,
        "sha256": "a5fe1c86115fe4fd62df6b2af1bc9f1d12e30e66bf15d7cd41863b5a1ae07795"
    },
    "_isolated_reader.py": {
        "path": "continuation/installed_profile_isolated_reader_v1/python/heptatorch_integrated/_isolated_reader.py",
        "blob_sha": "d0f457187000086a2c7ec6feb90489b999f87d96",
        "bytes": 18305,
        "sha256": "3ce7b7199526e8a79210f2ba5e479b662fc1a5b23147f5cd12608db5df1eb425"
    },
    "_supervisor.py": {
        "path": "continuation/installed_profile_isolated_reader_v1/python/heptatorch_integrated/_supervisor.py",
        "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
        "bytes": 9586,
        "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
    }
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read_program(repository, pin):
    path = repository / pin["path"]
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_size == pin["bytes"],
         "whole fixed installation program " + str(path))
    with path.open("rb") as stream:
        raw = stream.read(pin["bytes"] + 1)
    after = path.lstat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
         == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
         and identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
         "stable complete installation program " + str(path))
    compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    return raw


@contextlib.contextmanager
def package_from_complete_bytes(repository, programs):
    """Execute only the five complete program versions checked above."""
    name = "_heptatorch_profile_installer_" + uuid.uuid4().hex
    mapping = {}
    for filename, raw in programs.items():
        module_name = name if filename == "__init__.py" else name + "." + filename[:-3]
        mapping[module_name] = (repository / PROGRAMS[filename]["path"], raw,
                                filename == "__init__.py")
    class Loader(importlib.abc.MetaPathFinder, importlib.abc.Loader):
        def find_spec(self, fullname, path=None, target=None):
            if fullname not in mapping:
                if fullname.startswith(name + "."):
                    raise ImportError("undeclared profile loader module " + fullname)
                return None
            return importlib.util.spec_from_loader(
                fullname, self, is_package=mapping[fullname][2])
        def create_module(self, spec):
            return None
        def exec_module(self, module):
            path, raw, package = mapping[module.__name__]
            module.__file__ = str(path)
            if package:
                module.__path__ = [str(path.parent)]
            exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0),
                 module.__dict__)
    loader = Loader()
    need(not any(key == name or key.startswith(name + ".") for key in sys.modules),
         "fresh installer module namespace")
    sys.meta_path.insert(0, loader)
    try:
        yield importlib.import_module(name)
    finally:
        sys.meta_path.remove(loader)
        for key in tuple(sys.modules):
            if key == name or key.startswith(name + "."):
                del sys.modules[key]


def install(repository, profile_root, output, *, profile=PROFILE):
    need(type(profile) is str and profile == PROFILE, "explicit supported profile")
    repository = Path(repository).expanduser().resolve(strict=True)
    profile_root = Path(profile_root).expanduser().resolve(strict=True)
    requested = Path(output).expanduser()
    parent = requested.parent.resolve(strict=True)
    output = parent / requested.name
    need(repository.is_dir() and profile_root.is_dir() and parent.is_dir(),
         "existing repository, profile, and installation parent directories")
    need(not output.exists() and not output.is_symlink(),
         "fresh independent Python installation root")
    need(not output.is_relative_to(profile_root)
         and not profile_root.is_relative_to(output),
         "installation does not add or relocate any profile receipt")
    need(set(PROGRAMS) == {"__init__.py", "_client.py", "_profile.py", "_isolated_reader.py", "_supervisor.py"},
         "exact installed facade program roster")
    programs = {name: read_program(repository, pin) for name, pin in PROGRAMS.items()}
    with package_from_complete_bytes(repository, programs) as package:
        api = sys.modules[package.__name__ + "._profile"]
        readback, raw = api._read_full_profile(repository, profile_root)
        retained_root = Path(readback["full_report"]["value"]["retained_root"]).resolve(strict=True)
        need(retained_root.is_dir()
             and str(retained_root) == readback["full_report"]["value"]["retained_root"],
             "complete retained source checkout remains at the producer-bound location")
        output.mkdir(mode=0o755)
        package_root = output / "heptatorch_integrated"
        package_root.mkdir(mode=0o755)
        for name, body in programs.items():
            with (package_root / name).open("xb") as stream:
                stream.write(body)
        with (output / "install-readback.json").open("xb") as stream:
            stream.write(raw)
        installation = dict(
            schema=api.INSTALL_SCHEMA, profile=PROFILE, installation_root=str(output),
            repository=str(repository), profile_root=str(profile_root), retained_root=str(retained_root),
            reader=api.READER, input=api.INPUT,
            programs={name: identity(body) for name, body in programs.items()},
            complete_install_readback=dict(path="install-readback.json", **identity(raw)))
        with (output / "INSTALLATION.json").open("xb") as stream:
            stream.write(api._encode(installation))
        # Reopen the public loader: complete producer replay and actual all14
        # import, without starting a native session or numerical computation.
        with package.open_profile(output, profile=PROFILE) as bound:
            summary = dict(
                schema="heptatorch.integrated-operator-profile.python-install-result.v1",
                status="PASS_COMPLETE_EXPLICIT_PROFILE_PYTHON_INSTALLATION",
                profile=PROFILE, installation_root=str(output), retained_root=str(retained_root),
                binary=bound.binary, complete_client14=readback["complete_client14"],
                qualification=bound.qualification,
                complete_install_readback=installation["complete_install_readback"],
                imported_exact_client14=True, native_process_started_by_installer=False,
                default_heptatorch_package_modified=False,
                default_main800_profile_modified=False)
        reader_evidence = api._isolated_reader.complete_evidence()
        need(len(reader_evidence) == 3, "initial read plus complete public entry and exit reads")
        summary["complete_isolated_reader_evidence"] = api._isolated_reader.write(
            output / "isolated-reader-evidence.json", dict(
                schema="heptatorch.installed-profile.install-reader-evidence.v1",
                complete_reads=reader_evidence, individual_child_seconds=600,
                ordinary_public_body_deadline_added=False, actual_native_numeric_qualification=False))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--profile-root", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--profile", choices=(PROFILE,), default=PROFILE)
    args = parser.parse_args()
    result = install(args.repository, args.profile_root, args.output, profile=args.profile)
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
