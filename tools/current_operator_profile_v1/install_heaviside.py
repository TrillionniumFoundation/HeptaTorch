"""Install the explicit I64 Heaviside client variant over an existing profile."""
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

SOURCE_PROFILE = "operator-inputs-gc-775ed"
CLIENT_VARIANT = "i64-heaviside-v1"
PROGRAMS = {
    "__init__.py": {
        "path": "tools/current_operator_profile_v1/python/heptatorch_variants/__init__.py",
        "blob_sha": "41d0ab3f29d1e704c098a74759270e4d33919add",
        "bytes": 173,
        "sha256": "aa6961703cff0429417e9e5501ddfbc7e3fb6ed2b1b7f536a67afbe0dec93972"
    },
    "_variant.py": {
        "path": "tools/current_operator_profile_v1/python/heptatorch_variants/_variant.py",
        "blob_sha": "546604f8e0aeac128e782b3c727054a315f327f0",
        "bytes": 22837,
        "sha256": "1be6b656eff79b66b3bc2f928ec7dddb6d3b7d8a855ce090c4646dd1e3d67e1d"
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
    """Execute only the three complete program versions checked above."""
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


def install(base_installation, repository, output, *, source_profile=SOURCE_PROFILE,
            client_variant=CLIENT_VARIANT):
    repository = Path(repository).expanduser().resolve(strict=True)
    need(repository.is_dir(), "fixed variant source repository")
    need(set(PROGRAMS) == {"__init__.py", "_variant.py"}, "exact two variant facade programs")
    programs = {name: read_program(repository, pin) for name, pin in PROGRAMS.items()}
    with package_from_complete_bytes(repository, programs) as package:
        module = sys.modules[package.__name__ + "._variant"]
        return module.install_variant(base_installation, repository, output,
                                      source_profile=source_profile, client_variant=client_variant)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-installation", required=True)
    parser.add_argument("--repository", default=str(Path(__file__).resolve(strict=True).parents[2]))
    parser.add_argument("--output", required=True)
    parser.add_argument("--source-profile", choices=(SOURCE_PROFILE,), default=SOURCE_PROFILE)
    parser.add_argument("--client-variant", choices=(CLIENT_VARIANT,), default=CLIENT_VARIANT)
    args = parser.parse_args()
    result = install(args.base_installation, args.repository, args.output,
                     source_profile=args.source_profile, client_variant=args.client_variant)
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
