"""Copy the fixed private wheel independently before the original preparation.

The original custody helper and complete private-environment verifier remain
unchanged. This entry creates the repository wheel before calling that helper,
so its absent-target hardlink branch is not entered. No qualification is given.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

STABLE = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns",
          "st_ctime_ns", "st_nlink")
WHEEL = {"bytes": 209530490,
         "sha256": "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"}
H = {"path": "tests/pinned_reference_custody.py", "bytes": 52536,
     "sha256": "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e",
     "blob_sha": "bd8f02a22ebee134580e87781352fe9f00a06598"}
V = {"path": "tests/rankn_float_copysign_v1/reference_environment.py",
     "bytes": 7644, "sha256": "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1",
     "blob_sha": "3097ffe23e71e1dfc30e296f75d1fb546d8c9186"}
CHUNK = 4 * 1024 * 1024


def need(value, message):
    if not value:
        raise ValueError(message)


def stable(info):
    return {key: getattr(info, key) for key in STABLE}


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def ordinary(path):
    path = Path(path)
    info = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path and
         stat.S_ISREG(info.st_mode) and not path.is_symlink() and info.st_nlink == 1,
         "ordinary singly-linked independent file: " + str(path))
    return stable(info)


def complete_fact(path):
    before = ordinary(path)
    count, digest = 0, hashlib.sha256()
    with path.open("rb") as stream:
        need(stable(os.fstat(stream.fileno())) == before, "opened complete file identity")
        while True:
            block = stream.read(CHUNK)
            if not block:
                break
            count += len(block)
            digest.update(block)
        need(stable(os.fstat(stream.fileno())) == before, "complete file descriptor unchanged")
    need(ordinary(path) == before and count == before["st_size"],
         "complete file path unchanged")
    return {"path": str(path), "physical": before,
            "identity": {"bytes": count, "sha256": digest.hexdigest()}}


def copy_independent(source, target, expected, retained):
    """Create one owned destination, or remove only that owned failed copy."""
    before = complete_fact(source)
    retained["source_before"] = before
    need(before["identity"] == expected, "exact complete source bytes")
    need(not target.exists() and not target.is_symlink(), "fresh repository wheel")
    created = None
    try:
        count, digest = 0, hashlib.sha256()
        with source.open("rb") as incoming, target.open("xb") as outgoing:
            created_stat = os.fstat(outgoing.fileno())
            created = created_stat.st_dev, created_stat.st_ino
            retained["created_destination_inode"] = list(created)
            need(stable(os.fstat(incoming.fileno())) == before["physical"],
                 "source descriptor matches complete beforeimage")
            while True:
                block = incoming.read(CHUNK)
                if not block:
                    break
                need(outgoing.write(block) == len(block), "complete streamed copy write")
                count += len(block)
                digest.update(block)
            outgoing.flush()
            os.fchmod(outgoing.fileno(), stat.S_IMODE(before["physical"]["st_mode"]))
            os.fsync(outgoing.fileno())
            need(stable(os.fstat(incoming.fileno())) == before["physical"],
                 "source descriptor unchanged during copy")
        retained["streamed_identity"] = {"bytes": count, "sha256": digest.hexdigest()}
        need(retained["streamed_identity"] == expected, "exact entire streamed wheel")
        after_source = complete_fact(source)
        retained["source_after"] = after_source
        target_fact = complete_fact(target)
        retained["destination_after"] = target_fact
        need(after_source == before and target_fact["identity"] == expected,
             "complete source stability and complete target readback")
        need((target_fact["physical"]["st_dev"], target_fact["physical"]["st_ino"]) !=
             (before["physical"]["st_dev"], before["physical"]["st_ino"]),
             "distinct source and destination inodes")
        retained["shared_hardlink"] = False
        return target_fact
    except BaseException:
        retained["complete_primary_failure"] = traceback.format_exc()
        retained["cleanup"] = {"attempted": created is not None, "removed_owned_copy": False,
                               "complete_secondary_failures": []}
        if created is not None:
            try:
                current = target.lstat()
                need(stat.S_ISREG(current.st_mode) and current.st_nlink == 1 and
                     (current.st_dev, current.st_ino) == created,
                     "only this newly created regular destination may be removed")
                retained["cleanup"]["destination_before_removal"] = stable(current)
                target.unlink()
                retained["cleanup"]["removed_owned_copy"] = True
            except BaseException:
                retained["cleanup"]["complete_secondary_failures"].append(traceback.format_exc())
        try:
            retained["source_after_failure"] = complete_fact(source)
            need(retained["source_after_failure"] == before,
                 "original source remains complete after copy failure")
        except BaseException:
            retained["cleanup"]["complete_secondary_failures"].append(traceback.format_exc())
        raise


def module(repository, pin, name, retained):
    path = repository / pin["path"]
    fact = complete_fact(path)
    raw = path.read_bytes()
    need(identity(raw) == {key: pin[key] for key in ("bytes", "sha256")} and
         complete_fact(path) == fact, "complete fixed original Python source")
    need(hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
         == pin["blob_sha"], "fixed original source Git identity")
    retained.append({"declared": pin, "physical": fact})
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def run(args):
    repository, prefix, wheel, copied = (
        Path(value).absolute() for value in
        (args.repository, args.prefix, args.wheel, args.copied_manifest))
    output = Path(args.output).absolute()
    need(output.parent.resolve(strict=True) == output.parent and
         not output.exists() and not output.is_symlink(), "one fresh ordinary evidence scope")
    output.mkdir()
    report = {"schema": "heptatorch.private-reference.independent-wheel-preparation.v1",
              "status": "ENTERED_ONCE", "repository": str(repository),
              "private_prefix": str(prefix), "wheel": str(wheel),
              "copied_manifest": str(copied), "fixed_sources": [], "copy": {},
              "private_before": None, "private_after": None,
              "original_prepare_return": None, "final_complete_facts": {},
              "complete_primary_failure": None, "complete_secondary_failures": [],
              "actual_Torch": False, "actual_native": False, "qualification_granted": False}
    primary, original, verifier = None, None, None
    verified_before = False
    target = repository / "build/pytorch-reference-wheel.whl"
    try:
        need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
             and sys.flags.isolated == 1 and sys.flags.dont_write_bytecode == 1,
             "original isolated CPython3.12 private interpreter")
        need(repository.resolve(strict=True) == repository and repository.is_dir()
             and prefix.resolve(strict=True) == prefix and prefix.is_dir(),
             "canonical original source and private prefix")
        need(Path(sys.executable).resolve(strict=True) == prefix / "bin/python3.12"
             and Path(sys.prefix).resolve(strict=True) == prefix,
             "same actual private interpreter and installation")
        need(wheel == prefix / "pytorch-reference-wheel.whl"
             and copied.resolve(strict=True) == copied and not copied.is_relative_to(prefix),
             "original complete private wheel and external copy manifest")
        need((repository / "build").resolve(strict=True) == repository / "build"
             and not (repository / "build/pytorch-reference-installed").exists()
             and not (repository / "build/pytorch-reference-installed").is_symlink(),
             "original fresh repository installed snapshot")
        need("torch" not in sys.modules, "no Torch execution during preparation")
        original = module(repository, H, "independent_wheel_original_custody", report["fixed_sources"])
        verifier = module(repository, V, "independent_wheel_original_verifier", report["fixed_sources"])
        need(original.WHEEL_BYTES == WHEEL["bytes"] and
             original.WHEEL_SHA256 == WHEEL["sha256"], "exact original wheel declaration")
        report["private_before"] = verifier.verify(prefix, wheel, copied)
        verified_before = True
        copy_independent(wheel, target, WHEEL, report["copy"])
        # Target now exists independently. The unchanged original helper therefore
        # skips only its absent-target hardlink creation; all original checks run.
        report["original_prepare_return"] = original.prepare_installed(
            repository, wheel=wheel, snapshot_pool=None)
        need(report["original_prepare_return"]["Torch_executed"] is False and
             report["original_prepare_return"]["native_executed"] is False and
             "torch" not in sys.modules, "unchanged non-executing original preparation")
    except BaseException as error:
        primary = error
        report["complete_primary_failure"] = traceback.format_exc()
    finally:
        if verified_before:
            try:
                report["private_after"] = verifier.verify(prefix, wheel, copied)
                need(report["private_after"] == report["private_before"],
                     "entire original private-environment return unchanged")
            except BaseException as error:
                report["complete_secondary_failures"].append(traceback.format_exc())
                if primary is None:
                    primary = error
                    report["complete_primary_failure"] = traceback.format_exc()
        for role, path in (("private_wheel", wheel), ("repository_wheel", target)):
            try:
                if role == "repository_wheel" and not path.exists() and not path.is_symlink():
                    report["final_complete_facts"][role] = {"absent": True}
                    continue
                fact = complete_fact(path)
                report["final_complete_facts"][role] = fact
                need(fact["identity"] == WHEEL, "complete fixed final wheel bytes")
                expected = report["copy"].get(
                    "source_before" if role == "private_wheel" else "destination_after")
                if expected is not None:
                    need(fact == expected, "same complete file and seven physical fields after original helper")
            except BaseException as error:
                report["complete_secondary_failures"].append(traceback.format_exc())
                if primary is None:
                    primary = error
                    report["complete_primary_failure"] = traceback.format_exc()
        report["status"] = "FAIL" if primary is not None else "PASS_INDEPENDENT_WHEEL_AND_UNCHANGED_ORIGINAL_PRIVATE_CUSTODY"
        raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
        try:
            path = output / "report.json"
            with path.open("xb") as stream:
                need(stream.write(raw) == len(raw), "complete evidence write")
                stream.flush()
                os.fsync(stream.fileno())
            need(path.read_bytes() == raw, "entire evidence readback")
            print(json.dumps({"status": report["status"], "report": complete_fact(path)},
                             sort_keys=True, allow_nan=False), flush=True)
        except BaseException:
            if primary is not None:
                print(raw.decode("utf-8"), file=sys.stderr, flush=True)
                print(traceback.format_exc(), file=sys.stderr, flush=True)
                raise primary
            raise
    if primary is not None:
        raise primary
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "prefix", "wheel", "copied-manifest", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
