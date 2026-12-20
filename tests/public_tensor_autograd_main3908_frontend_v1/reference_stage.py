#!/usr/bin/env python3
"""Copy exact reference sources and bind the existing complete private wheel."""
import argparse
import hashlib
import importlib.util
import os
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
REFERENCE = "tests/public_tensor_autograd_main3908_reference_v1"


def helper():
    path = HERE / "common.py"
    spec = importlib.util.spec_from_file_location("public_autograd_reference_stage_support", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def copy_regular(c, source, destination, expected, observed):
    source, destination = Path(source).absolute(), Path(destination).absolute()
    c.need(source == source.resolve(strict=True) and destination == destination.resolve(),
           "canonical source and fresh destination")
    before = source.lstat()
    c.need(stat.S_ISREG(before.st_mode) and not destination.exists(), "complete regular original source")
    destination.parent.mkdir(parents=True, exist_ok=True)
    state, length = hashlib.sha256(), 0
    with source.open("rb") as stream, destination.open("xb") as out:
        opened = os.fstat(stream.fileno())
        c.need(all(getattr(before, key) == getattr(opened, key) for key in c.FIELDS),
               "same exact original source opened")
        while block := stream.read(1 << 20):
            state.update(block)
            length += len(block)
            out.write(block)
        out.flush()
        os.fsync(out.fileno())
        after = os.fstat(stream.fileno())
    final = source.lstat()
    actual = dict(bytes=length, sha256=state.hexdigest())
    c.need(length == before.st_size and (expected is None or actual == expected)
           and all(getattr(before, key) == getattr(after, key) == getattr(final, key) for key in c.FIELDS),
           "entire original source unchanged during streaming copy")
    source_fact = dict(path=str(source), identity=actual,
        physical={key: getattr(final, key) for key in c.FIELDS})
    previous = observed.get(str(source))
    c.need(previous is None or previous == source_fact, "same original source incarnation")
    observed[str(source)] = source_fact
    os.chmod(destination, stat.S_IMODE(before.st_mode))
    raw, target = c.whole(destination, actual)
    c.need(len(raw) == length and stat.S_IMODE(destination.stat().st_mode) == stat.S_IMODE(before.st_mode),
           "complete fresh copy bytes and original mode")
    return target


def main():
    c = helper()
    c.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "isolated source-only staging host")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("original-root", "prefix", "wheel", "copied-manifest", "install-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    contract, observed = c.sources()
    original = args.original_root.resolve(strict=True)
    prefix = args.prefix.resolve(strict=True)
    output = args.output.absolute()
    c.need(output == output.resolve() and not output.exists()
           and output != original and output != prefix and not output.is_relative_to(prefix),
           "fresh independent source root and unchanged private installation")
    output.mkdir(parents=True)
    source_contract = c.ROOT / REFERENCE / "source-contract.json"
    raw, source_contract_fact = c.whole(source_contract, contract["reference_contract"])
    ref = c.decode(raw)
    c.need(ref["schema"] == "heptatorch.public.tensor-autograd-reference-contract.v1"
           and ref["fixture"] == contract["autograd_fixture"]
           and ref["allow_unverified_local"] is False, "same entire source-owned reference fixture")
    result = dict(schema="heptatorch.public.tensor-autograd-reference-staging.v1",
        status="FAIL_INCOMPLETE_REFERENCE_SOURCE_STAGING", reference_root=str(output),
        original_root=str(original), current_source_root=str(c.ROOT), private_prefix=str(prefix),
        complete_staged_files={}, complete_inputs={}, original_private_environment=None,
        reference_contract=None, private_reference_python=None,
        native_executed=False, Torch_executed=False, full_frontend_qualified=False)
    def save():
        result["complete_inputs"] = dict(sorted(observed.items()))
        c.dump(output / "source-staging.json", result)
    save()
    try:
        for relative, pin in ref["complete_original_sources"].items():
            result["complete_staged_files"][relative] = copy_regular(
                c, original / relative, output / relative, pin, observed)
        for relative, pin in ref["complete_reference_files"].items():
            result["complete_staged_files"][relative] = copy_regular(
                c, c.ROOT / relative, output / relative, pin, observed)
        result["reference_contract"] = copy_regular(c, source_contract,
            output / REFERENCE / "source-contract.json", contract["reference_contract"], observed)
        result["complete_staged_files"][REFERENCE + "/source-contract.json"] = result["reference_contract"]
        verifier_path = original / "tests/rankn_float_copysign_v1/reference_environment.py"
        verifier = c.module(verifier_path, "public_autograd_original_private_environment",
            ref["complete_original_sources"]["tests/rankn_float_copysign_v1/reference_environment.py"])
        environment = verifier.verify(prefix, args.wheel, args.copied_manifest)
        c.dump(output / "original-private-environment.json", environment)
        result["original_private_environment"] = c.whole(output / "original-private-environment.json")[1]
        wheel = args.wheel.resolve(strict=True)
        c.need(wheel.is_relative_to(prefix), "complete original wheel within original private prefix")
        wheel_relative = "build/pytorch-reference-wheel.whl"
        result["complete_staged_files"][wheel_relative] = copy_regular(
            c, wheel, output / wheel_relative, ref["pinned_Torch"]["wheel"], observed)
        pip_raw, pip_fact = c.whole(args.install_report.resolve(strict=True))
        observed[pip_fact["path"]] = pip_fact
        pip = c.decode(pip_raw)
        lock = c.decode(c.whole(output / "compatibility/pytorch-oracle-lock.json")[0])
        torch_rows = [row for row in pip["install"] if row.get("metadata", {}).get("name", "").lower() == "torch"]
        numpy_rows = [row for row in pip["install"] if row.get("metadata", {}).get("name", "").lower() == "numpy"]
        requirements = c.whole(output / "compatibility/pytorch-reference-requirements.txt")[0].decode("utf-8")
        lines = [line.strip() for line in requirements.splitlines() if line.strip() and not line.lstrip().startswith("#")]
        c.need(len(torch_rows) == len(numpy_rows) == len(lines) == 1, "whole original requested install rows")
        numpy_url, numpy_sha = lines[0].split("#sha256=")
        for row, url, sha, version in (
                (torch_rows[0], lock["oracle"]["wheel"]["url"], ref["pinned_Torch"]["wheel"]["sha256"], "2.15.0+cpu"),
                (numpy_rows[0], numpy_url, numpy_sha, "2.3.5")):
            c.need(row["download_info"]["url"] == url
                   and row["download_info"]["archive_info"]["hashes"]["sha256"] == sha
                   and row["metadata"]["version"] == version and row["requested"] is True,
                   "complete same-execution original pip provenance")
        for relative in ("build/pytorch-install.json", "build/pytorch-reference-support-install.json"):
            result["complete_staged_files"][relative] = copy_regular(
                c, args.install_report.resolve(strict=True), output / relative, pip_fact["identity"], observed)
        copied_raw, copied_fact = c.whole(args.copied_manifest.resolve(strict=True))
        observed[copied_fact["path"]] = copied_fact
        result["original_private_copy_manifest"] = copied_fact
        python = prefix / "bin/python3.12"
        python_raw, python_fact = c.whole(python.resolve(strict=True))
        c.need(python == python.resolve() and python_raw[:4] == b"\x7fELF"
               and stat.S_IMODE(python.stat().st_mode) & 0o111, "whole private executable interpreter")
        observed[python_fact["path"]] = python_fact
        result["private_reference_python"] = python_fact
        result["same_full_pip_report_copied_without_filtering_for_two_original_roles"] = True
        result["reference_source_contract_origin"] = source_contract_fact
        c.recheck(observed)
        result["status"] = "PASS_COMPLETE_REFERENCE_SOURCE_STAGING_UNEXECUTED"
        save()
        print(result["status"], flush=True)
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        save()
        raise


if __name__ == "__main__":
    main()
