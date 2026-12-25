"""Run the unchanged three examples in ordinary site-enabled CPython.

This adapter records the real caller flags and retained reader proofs. It does
not change the original example functions, expected values, timeout or cleanup.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

FUNCTIONAL = {
    "blob_sha": "b71d28fe4cfc3f34ad9aebfa03d755d3807259ed",
    "bytes": 12044,
    "path": "continuation/installed_profile_isolated_reader_v1/functional_smoke.py",
    "sha256": "f93fdb0efcf8d749c48f1d4d696e2b62d66d12e35e3c813143e0c969b2bf5f79"
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    need(len(raw) <= 64 << 20, "complete ordinary entry report within original64MiB")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "whole ordinary entry report")
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "whole ordinary entry stopped readback")
    return dict(path=str(path), **identity(raw))


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    for name in ("repository", "installation", "output", "entry-report"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    repository = Path(args.repository).resolve(strict=True)
    installation = Path(args.installation).resolve(strict=True)
    output = Path(args.output)
    report_path = Path(args.entry_report)
    report = dict(
        schema="heptatorch.installed-profile.ordinary-site-entry.v1", status="FAIL",
        pid=os.getpid(), ppid=os.getppid(), argv=list(sys.argv), cwd=str(Path.cwd()),
        environment=dict(os.environ), executable=str(Path(sys.executable).resolve(strict=True)),
        flags=dict(isolated=sys.flags.isolated, no_site=sys.flags.no_site,
                   dont_write_bytecode=sys.flags.dont_write_bytecode, optimize=sys.flags.optimize),
        functional=FUNCTIONAL, installation=str(installation), output=str(output),
        original_examples_modified=False, additional_numerical_cases=0,
        complete_reader_evidence=[], retention_errors=[])
    primary = None
    previous = list(sys.argv)
    code = 1
    try:
        need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
             and report["flags"] == dict(isolated=0, no_site=0, dont_write_bytecode=0, optimize=0),
             "actual ordinary site-enabled CPython3.12 without synthetic flags")
        need(dict(os.environ) == {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
             and Path.cwd() == repository, "actual original BASE3 example environment and cwd")
        need(not output.exists() and not report_path.exists() and not report_path.is_symlink()
             and report_path.parent.resolve(strict=True) == report_path.parent,
             "fresh ordinary example output and separate retained entry report")
        path = repository / FUNCTIONAL["path"]
        raw = path.read_bytes()
        need(identity(raw) == {key: FUNCTIONAL[key] for key in ("blob_sha", "bytes", "sha256")},
             "entire unchanged original three-example program")
        spec = importlib.util.spec_from_file_location("_original_profile_three_examples", path)
        module = importlib.util.module_from_spec(spec)
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        sys.argv = [str(path), "--installation", str(installation), "--output", str(output)]
        report["original_argv"] = list(sys.argv)
        code = module.main()
        need(type(code) is int and code in (0, 1), "original complete example exit contract")
        report["original_exit_code"] = code
        need(path.read_bytes() == raw, "whole original example program unchanged after execution")
        report["status"] = "PASS_ORDINARY_SITE_ENABLED_THREE_EXAMPLES" if code == 0 else "FAIL"
    except BaseException as error:
        primary = error
        report["error"] = dict(type=type(error).__name__, message=str(error),
                               traceback=traceback.format_exc(),
                               notes=list(getattr(error, "__notes__", ())))
        raise
    finally:
        sys.argv = previous
        try:
            reader = sys.modules.get("heptatorch_integrated._isolated_reader")
            if reader is not None:
                report["complete_reader_evidence"] = reader.complete_evidence()
        except BaseException as retention:
            report["retention_errors"].append(dict(type=type(retention).__name__,
                                                   message=str(retention)))
            if primary is not None:
                primary.add_note("ordinary reader evidence: " + repr(retention))
            else:
                code = 1
                report["status"] = "FAIL"
        try:
            save(report_path, report)
        except BaseException as retention:
            if primary is None:
                raise
            primary.add_note("ordinary entry report: " + repr(retention))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
