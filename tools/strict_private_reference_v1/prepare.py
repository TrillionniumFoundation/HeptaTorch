#!/usr/bin/env python3
"""Copy a private CPython/reference installation, then run the fixed custodian."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import sysconfig
import time

ROOT = Path(__file__).resolve().parents[2]
ENVIRONMENT = "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
WHEEL = "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"


def need(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(1 << 20):
            result.update(block)
    return result.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("installed-prefix", "wheel", "output", "manifest", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python 3.12 -I -S -B")
    need(sys.version_info[:2] == (3, 12) and sys.platform == "linux", "Linux CPython 3.12")
    installed = args.installed_prefix.resolve(strict=True)
    wheel = args.wheel.resolve(strict=True)
    need(wheel.stat().st_size == 209530490 and digest(wheel) == WHEEL, "entire pinned official wheel")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "new canonical private prefix")
    need(not output.is_relative_to(installed) and not installed.is_relative_to(output), "disjoint trees")
    need(not args.manifest.absolute().is_relative_to(output)
         and not args.report.absolute().is_relative_to(output), "reports outside immutable private tree")
    output.mkdir(parents=True)
    copied = {}

    def copy(source, relative):
        source = source.resolve(strict=True)
        before = source.stat()
        need(stat.S_ISREG(before.st_mode), "ordinary source file")
        target = output / relative
        need(target.is_relative_to(output) and not target.exists(), "unique private target")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        target.chmod(stat.S_IMODE(before.st_mode))
        after = source.stat()
        need(all(getattr(before, field) == getattr(after, field) for field in
                 ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")), "stable source copy")
        value = digest(source)
        need(target.stat().st_size == before.st_size and digest(target) == value, "complete copy bytes")
        actual = target.stat()
        need(actual.st_nlink == 1 and (actual.st_dev, actual.st_ino) != (before.st_dev, before.st_ino),
             "independent singly linked private file")
        copied[str(relative)] = dict(source=str(source), source_device=before.st_dev,
            source_inode=before.st_ino, bytes=before.st_size, sha256=value,
            source_mode=stat.S_IMODE(before.st_mode), mode=stat.S_IMODE(actual.st_mode))

    def tree(source, relative, omit=()):
        source = source.resolve(strict=True)
        for directory, subdirs, files in os.walk(source):
            subdirs[:] = sorted(name for name in subdirs if name not in (*omit, "__pycache__"))
            need(not any((Path(directory) / name).is_symlink() for name in subdirs), "ordinary source directories")
            for name in sorted(files):
                if not name.endswith((".pyc", ".pyo")):
                    selected = Path(directory) / name
                    copy(selected, Path(relative) / selected.relative_to(source))

    tree(Path(sysconfig.get_path("stdlib")), "lib/python3.12", ("site-packages", "dist-packages"))
    tree(installed / "lib/python3.12/site-packages", "lib/python3.12/site-packages")
    tree(installed / "bin", "bin")
    # Debian's unmodified site.py searches dist-packages for a standalone
    # interpreter. Register the same private wheel tree with a plain relative
    # path, preserving every copied CPython and wheel member byte.
    copy(Path(__file__).with_name("private-site-packages.pth"),
         Path("lib/python3/dist-packages/private-site-packages.pth"))
    need((output / "bin/python3.12").is_file(), "complete actual interpreter copy")
    copy(wheel, Path("pytorch-reference-wheel.whl"))
    (output / "strict-oracle.lock").touch(exist_ok=False)
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    with args.manifest.open("x") as stream:
        stream.write(json.dumps(copied, sort_keys=True, indent=2) + "\n")
    source = ROOT / "tests/rankn_float_copysign_v1/reference_environment.py"
    need(digest(source) == ENVIRONMENT, "unchanged complete original environment custodian")
    code = '''
import hashlib, importlib.util, json, site, sys
from pathlib import Path
prefix, source, manifest, report = map(Path, sys.argv[1:])
assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert Path(sys.executable).resolve() == prefix / "bin/python3.12"
assert Path(sys.prefix).resolve() == prefix and Path(sys.base_prefix).resolve() == prefix
assert all(not Path(p).exists() or Path(p).resolve().is_relative_to(prefix) for p in sys.path)
torch_spec = importlib.util.find_spec("torch")
assert torch_spec is not None, ("private Torch must be discoverable", sys.path, site.getsitepackages())
assert Path(torch_spec.origin).resolve() == prefix / "lib/python3.12/site-packages/torch/__init__.py"
assert all(Path(p).resolve().is_relative_to(prefix) for p in torch_spec.submodule_search_locations)
raw = source.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
spec = importlib.util.spec_from_file_location("original_complete_private_custodian", source)
module = importlib.util.module_from_spec(spec)
exec(compile(raw, str(source), "exec"), module.__dict__)
result = module.verify(prefix, prefix / "pytorch-reference-wheel.whl", manifest)
result.update(preparation_only=True, torch_executed=False, native_executed=False,
              actual_python=sys.executable, actual_prefix=sys.prefix, actual_sys_path=sys.path,
              actual_site_packages=site.getsitepackages(), torch_discoverable=True,
              torch_origin=torch_spec.origin)
with report.open("x") as stream:
    stream.write(json.dumps(result, sort_keys=True, indent=2) + "\\n")
print(json.dumps(result, sort_keys=True))
'''
    args.report.parent.mkdir(parents=True, exist_ok=True)
    argv = [str(output / "bin/python3.12"), "-I", "-B", "-c", code,
            str(output), str(source), str(args.manifest.resolve()), str(args.report.absolute())]
    started = time.monotonic()
    stdout = stderr = b""
    process = dict(argv=argv, started=False, exit_code=None, stdout_EOF=False,
                   stderr_EOF=False, timed_out=False)
    try:
        result = subprocess.run(argv, capture_output=True, timeout=900)
        stdout, stderr = result.stdout, result.stderr
        process.update(started=True, exit_code=result.returncode, stdout_EOF=True, stderr_EOF=True)
    except subprocess.TimeoutExpired as error:
        stdout, stderr = error.stdout or b"", error.stderr or b""
        process.update(started=True, timed_out=True, execution_error=repr(error))
        raise
    except OSError as error:
        process["execution_error"] = repr(error)
        raise
    finally:
        args.report.with_suffix(".stdout").write_bytes(stdout)
        args.report.with_suffix(".stderr").write_bytes(stderr)
        process.update(elapsed_seconds=time.monotonic() - started,
            stdout_bytes=len(stdout), stdout_sha256=hashlib.sha256(stdout).hexdigest(),
            stderr_bytes=len(stderr), stderr_sha256=hashlib.sha256(stderr).hexdigest(),
            producer_sha256=digest(Path(__file__).resolve()), copied_manifest_sha256=digest(args.manifest))
        args.report.with_suffix(".process.json").write_text(json.dumps(process, sort_keys=True, indent=2) + "\n")
    need(process["exit_code"] == 0 and not stderr, "complete actual private-interpreter verification")
    print(stdout.decode(), end="")


if __name__ == "__main__":
    main()
