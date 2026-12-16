#!/usr/bin/env python3
"""Observe actual public torch.device values in the complete fixed private environment."""
import argparse
import fcntl
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import operator
from pathlib import Path
import platform
import sys
import time
import traceback
import warnings

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON = dict(bytes=5265, sha256="af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f")
CONTRACT_SHA = "65223a5e8c7e01e9adc0e47621c10c3d8dabac36401f474f5c8870ed36dce670"
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if len(_common_raw) != COMMON["bytes"] or hashlib.sha256(_common_raw).hexdigest() != COMMON["sha256"]:
    raise ValueError("complete fixed ordinary reference helpers")
_spec = importlib.util.spec_from_file_location("device_value_reference_common", _common_path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
common.need(_common_path.read_bytes() == _common_raw, "whole helper source unchanged while loading")


def python_type(value):
    kind = type(value)
    return dict(module=kind.__module__, name=kind.__name__, qualname=kind.__qualname__)


class StringSubclass(str):
    pass


class IntSubclass(int):
    pass


class FloatSubclass(float):
    pass


class IndexOnly:
    def __init__(self, value):
        self.value = value
    def __index__(self):
        return self.value
    def __repr__(self):
        return "IndexOnly(" + repr(self.value) + ")"


class IntOnly:
    def __init__(self, value):
        self.value = value
    def __int__(self):
        return self.value
    def __repr__(self):
        return "IntOnly(" + repr(self.value) + ")"


class StrOnly:
    def __init__(self, value):
        self.value = value
    def __str__(self):
        return self.value
    def __repr__(self):
        return "StrOnly(" + repr(self.value) + ")"


class OrdinaryObject:
    def __repr__(self):
        return "OrdinaryObject()"


def materialize(recipe, results):
    kind = recipe["kind"]
    value = recipe.get("value")
    if kind == "device_ref":
        common.need(type(value) is int and value in results,
                    "referenced earlier actual device construction succeeded")
        return results[value]
    factories = {
        "str": str, "str_subclass": StringSubclass,
        "int": int, "int_subclass": IntSubclass,
        "float": float, "float_subclass": FloatSubclass,
        "bool": bool, "bytes": bytes.fromhex,
        "bytearray": lambda item: bytearray.fromhex(item),
        "memoryview": lambda item: memoryview(bytes.fromhex(item)),
        "index_only": lambda item: IndexOnly(int(item)),
        "int_only": lambda item: IntOnly(int(item)), "str_only": StrOnly,
        "none": lambda item: None, "tuple": lambda item: (),
        "list": lambda item: [], "dict": lambda item: {},
        "object": lambda item: OrdinaryObject(),
    }
    common.need(kind in factories, "complete declared result-free argument materializer")
    return factories[kind](value)


def returned(value, dtypes):
    if type(value) is dtypes["device_type"]:
        address = id(value)
        if address not in dtypes["by_id"]:
            dtypes["by_id"][address] = len(dtypes["objects"])
            dtypes["objects"].append(value)
        return dict(python_type=python_type(value), value_kind="device",
                    object_ref=dtypes["by_id"][address])
    result = dict(python_type=python_type(value), repr=repr(value))
    if type(value) is bool:
        result.update(value_kind="bool", value=value)
    elif isinstance(value, int):
        result.update(value_kind="integer", decimal=str(value))
    elif isinstance(value, str):
        result.update(value_kind="text", value=str(value),
                      utf8_hex=str(value).encode("utf-8", errors="surrogatepass").hex())
    elif isinstance(value, float):
        result.update(value_kind="float", hex=value.hex())
    elif isinstance(value, (bytes, bytearray, memoryview)):
        result.update(value_kind="bytes", bytes_hex=bytes(value).hex())
    elif value is None:
        result.update(value_kind="none")
    else:
        result.update(value_kind="other")
    return result


def exception_record(error, dtypes):
    message = str(error)
    return dict(python_type=python_type(error), message=message,
        message_utf8_hex=message.encode("utf-8", errors="surrogatepass").hex(),
        repr=repr(error), args_repr=repr(error.args),
        args=[returned(value, dtypes) for value in error.args],
        attributes_repr=repr(vars(error)),
        traceback="".join(traceback.format_exception(type(error), error, error.__traceback__, chain=True)))


def capture(call, dtypes):
    with warnings.catch_warnings(record=True) as observed_warnings:
        warnings.simplefilter("always")
        value = None
        try:
            value = call()
        except Exception as error:
            outcome = dict(kind="raised", exception=exception_record(error, dtypes))
        else:
            outcome = dict(kind="returned", result=returned(value, dtypes))
    captured = [dict(category=dict(module=item.category.__module__, name=item.category.__name__,
                                   qualname=item.category.__qualname__),
                     message=str(item.message),
                     message_utf8_hex=str(item.message).encode("utf-8", errors="surrogatepass").hex(),
                     message_repr=repr(item.message), filename=item.filename, lineno=item.lineno,
                     line=item.line, source_repr=repr(item.source)) for item in observed_warnings]
    return value, outcome, captured


def observe(request, torch, dtypes, results):
    args = [materialize(value, results) for value in request["args"]]
    pairs = [(materialize(key, results), materialize(value, results))
             for key, value in request["kwargs"]]
    arguments = dict(args=[returned(value, dtypes) for value in args],
                     kwargs=[[returned(key, dtypes), returned(value, dtypes)] for key, value in pairs])
    operation = request["operation"]
    def invoke():
        if operation == "construct":
            return torch.device(*args, **dict(pairs))
        common.need(not pairs and len(args) == 2, "complete binary comparison recipe")
        return getattr(operator, operation)(*args)
    value, outcome, actual_warnings = capture(invoke, dtypes)
    snapshots = []
    if outcome["kind"] == "returned" and type(value) is torch.device:
        results[request["index"]] = value
        for member, call in (
            ("type", lambda: value.type), ("index", lambda: value.index),
            ("hash", lambda: hash(value)), ("str", lambda: str(value)), ("repr", lambda: repr(value)),
        ):
            _, observed, captured = capture(call, dtypes)
            snapshots.append(dict(operation=member, outcome=observed, warnings=captured))
    return dict(index=request["index"], request=request, arguments=arguments, outcome=outcome,
                warnings=actual_warnings, snapshots=snapshots)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prefix", "wheel", "copied-manifest", "source-evidence", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    common.need(__debug__ and sys.flags.isolated and not sys.flags.no_site
                and sys.dont_write_bytecode and not sys.flags.optimize
                and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
                and sys.platform == "linux" and platform.machine() == "x86_64",
                "actual isolated private Linux x86_64 CPython3.12 with site and no bytecode")
    common.need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
                "no Torch import before the actual private lock and original custodians")
    prefix = args.prefix.resolve(strict=True)
    wheel = args.wheel.resolve(strict=True)
    manifest = args.copied_manifest.resolve(strict=True)
    source_evidence = args.source_evidence.resolve(strict=True)
    output = args.output.absolute()
    common.need(Path(sys.executable).resolve(strict=True) == prefix / "bin/python3.12"
                and Path(sys.prefix).resolve(strict=True) == prefix
                and Path(sys.base_prefix).resolve(strict=True) == prefix
                and wheel == prefix / "pytorch-reference-wheel.whl"
                and all(not Path(path).exists() or Path(path).resolve().is_relative_to(prefix) for path in sys.path),
                "only the complete copied private interpreter and its actual import paths")
    common.need(output == output.resolve() and not output.exists()
                and not output.is_relative_to(prefix), "fresh ordinary observation output outside the immutable prefix")
    initial_environment = dict(os.environ)
    common.need(initial_environment == dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8"),
                "the unchanged process supervisor supplied its complete clean environment")
    inputs = common.Inputs()
    inputs.read(Path(__file__))
    inputs.read(_common_path, COMMON)
    contract = inputs.json(HERE / "reference-contract.json", dict(sha256=CONTRACT_SHA))
    common.need(contract["schema"] == "heptatorch.device-value.reference-contract.v1"
                and contract["population"] == dict(cpp_descriptors=5376, cpp_parser_calls=1784,
                                                   python_requests=43688),
                "complete result-free fixed public reference contract")
    for group in ("support_sources", "reference_sources"):
        for path, expected in contract[group].items():
            inputs.read(ROOT / path, expected)
    support = contract["support_sources"]
    environment_path = "tests/rankn_float_copysign_v1/reference_environment.py"
    environment = common.module(ROOT / environment_path, support[environment_path], inputs,
                                "device_value_original_complete_private_environment")
    cases_path = "tests/device_value_reference_v1/cases.py"
    cases = common.module(ROOT / cases_path, contract["reference_sources"][cases_path], inputs,
                          "device_value_result_free_requests")
    upstream_path = "tests/device_value_reference_v1/upstream.py"
    upstream = common.module(ROOT / upstream_path, contract["reference_sources"][upstream_path], inputs,
                             "device_value_complete_fixed_source_pairs")
    requests = cases.requests()
    common.need(len(requests) == 43688 and cases.census() == contract["request_census"],
                "every complete result-free device input and operation census")
    output.mkdir(parents=True)
    started = time.monotonic()
    report = dict(schema="heptatorch.device-value.actual-reference.v1",
        status="FAIL_INCOMPLETE_DEVICE_PYTHON_OBSERVATION", observations_written=0,
        actual_primary_attempted=0, actual_Torch_imported=False,
        actual_Torch_reference_executed=False, HIA_executed=False,
        HIA_or_source_model_results_read=False, device_value_ABI_runtime_qualified=False,
        public_acceptance_promoted=False, public_qualification="HOLD")
    lock = None
    try:
        lock_path = prefix / "strict-oracle.lock"
        lock = lock_path.open("rb")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        locked = os.fstat(lock.fileno())
        report["private_lock"] = dict(path=str(lock_path), device=locked.st_dev, inode=locked.st_ino,
            operation="LOCK_EX|LOCK_NB", owner_pid=os.getpid(), held_before_Torch_import=True)
        inputs.read(manifest)
        python_identity = common.identity(inputs.read(Path(sys.executable)))
        wheel_identity = common.identity(inputs.read(wheel,
            {key: contract["official_wheel"][key] for key in ("bytes", "sha256")}))
        before = environment.verify(prefix, wheel, manifest)
        source_before = upstream.verify(source_evidence, inputs)
        common.dump(output / "private-before.json", before)
        common.dump(output / "upstream-before.json", source_before)
        for member, expected in contract["required_official_members"].items():
            inputs.read(prefix / "lib/python3.12/site-packages" / member,
                        {key: expected[key] for key in ("bytes", "sha256")})
        for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[name] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        import torch
        report["actual_Torch_imported"] = True
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        torch_root = prefix / "lib/python3.12/site-packages/torch"
        common.need(Path(torch.__file__).resolve(strict=True) == torch_root / "__init__.py"
                    and Path(torch.version.__file__).resolve(strict=True) == torch_root / "version.py"
                    and Path(torch._C.__file__).resolve(strict=True) ==
                        torch_root / "_C.cpython-312-x86_64-linux-gnu.so"
                    and str(torch.__version__) == contract["torch_version"]
                    and torch.version.git_version == contract["wheel_git_commit"],
                    "actual imported Torch package, extension, version and wheel Git identity")
        distribution = importlib.metadata.distribution("torch")
        common.need(Path(distribution.locate_file("")).resolve(strict=True) ==
                        prefix / "lib/python3.12/site-packages"
                    and distribution.version == contract["torch_version"],
                    "actual private installed distribution identity")
        dtypes = dict(device_type=torch.device, by_id={}, objects=[])
        results = {}
        device_type_record = dict(python_type=python_type(torch.device), repr=repr(torch.device))
        (output / "maps-before.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        counts = {operation: dict(returned=0, raised=0, warnings=0)
                  for operation in ("construct",) + cases.COMPARISONS}
        snapshot_counts = {member: dict(returned=0, raised=0, warnings=0)
                           for member in ("type", "index", "hash", "str", "repr")}
        report["operation_counts"] = counts
        report["snapshot_counts"] = snapshot_counts
        with (output / "device-value-python-rows.jsonl").open("xb") as stream:
            for request in requests:
                report["actual_primary_attempted"] += 1
                report["actual_Torch_reference_executed"] = True
                row = observe(request, torch, dtypes, results)
                stream.write((common.canonical(row) + "\n").encode("ascii"))
                stream.flush()
                counts[request["operation"]][row["outcome"]["kind"]] += 1
                counts[request["operation"]]["warnings"] += len(row["warnings"])
                for item in row["snapshots"]:
                    snapshot_counts[item["operation"]][item["outcome"]["kind"]] += 1
                    snapshot_counts[item["operation"]]["warnings"] += len(item["warnings"])
                report["observations_written"] += 1
        (output / "maps-after.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        common.need(report["observations_written"] == report["actual_primary_attempted"]
                    == contract["population"]["python_requests"],
                    "every declared actual Python request retained through EOF")
        bindings = [dict(request_index=index, object_ref=dtypes["by_id"][id(value)])
                    for index, value in results.items()]
        common.dump(output / "device-value-python-bindings.json", bindings)
        after = environment.verify(prefix, wheel, manifest)
        source_after = upstream.verify(source_evidence, inputs)
        common.need(before == after and source_before == source_after,
                    "every original private installation and upstream-source predicate holds before and after")
        common.dump(output / "private-after.json", after)
        common.dump(output / "upstream-after.json", source_after)
        common.need(torch.device is dtypes["device_type"],
                    "same actual public device constructor throughout all observations")
        process = dict(pid=os.getpid(), ppid=os.getppid(), argv=list(sys.orig_argv),
            executable=str(Path(sys.executable).resolve(strict=True)), python=python_identity,
            prefix=str(prefix), base_prefix=str(Path(sys.base_prefix).resolve(strict=True)),
            sys_path=list(sys.path), cwd=str(Path.cwd().resolve(strict=True)),
            flags={name: getattr(sys.flags, name) for name in
                   ("isolated", "no_site", "no_user_site", "ignore_environment", "dont_write_bytecode", "optimize")},
            implementation=sys.implementation.name, version=list(sys.version_info[:3]),
            platform=dict(sys_platform=sys.platform, machine=platform.machine()),
            initial_environment=initial_environment, final_environment=dict(os.environ))
        report.update(status="OBSERVED_COMPLETE_DEVICE_PYTHON_VALUES",
            process=process, device_python_type=device_type_record,
            actual_device_objects=len(dtypes["objects"]), successful_device_results=len(results),
            primary_requests=len(requests),
            actual_snapshot_calls=sum(item["returned"]+item["raised"] for item in snapshot_counts.values()),
            actual_total_python_device_calls=len(requests)
                +sum(item["returned"]+item["raised"] for item in snapshot_counts.values()),
            requests_sha256=hashlib.sha256(common.canonical(requests).encode("ascii")).hexdigest(),
            request_census=cases.census(),
            rows=common.identity(inputs.read(output / "device-value-python-rows.jsonl")),
            device_bindings=common.identity(inputs.read(output / "device-value-python-bindings.json")),
            torch_version=str(torch.__version__), torch_git_commit=torch.version.git_version,
            actual_imported_entities={name: dict(path=str(Path(path).resolve(strict=True)),
                                               **common.identity(inputs.read(path)))
                for name, path in (("torch_init", torch.__file__), ("torch_version", torch.version.__file__),
                                   ("torch_extension", torch._C.__file__))},
            cpu_capability=torch.backends.cpu.get_cpu_capability(),
            threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(),
            complete_private_before=before, complete_private_after=after,
            complete_source_before=source_before, complete_source_after=source_after,
            copied_manifest=common.identity(inputs.read(manifest)), wheel=wheel_identity,
            all_inputs=inputs.recheck(), elapsed_seconds=time.monotonic()-started)
        common.dump(output / "device-value-python-report.json", report)
        print(common.canonical(dict(status=report["status"], primary_requests=len(requests),
            actual_snapshot_calls=report["actual_snapshot_calls"],
            returned=sum(row["returned"] for row in counts.values()),
            raised=sum(row["raised"] for row in counts.values()))), flush=True)
        return report
    except BaseException as error:
        report["failure"] = dict(type=python_type(error), message=str(error), repr=repr(error),
                                traceback=traceback.format_exc())
        if not (output / "device-value-python-report.json").exists():
            common.dump(output / "device-value-python-report.json", report)
        raise
    finally:
        if lock is not None:
            fcntl.flock(lock, fcntl.LOCK_UN)
            lock.close()


if __name__ == "__main__":
    main()
