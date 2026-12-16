#!/usr/bin/env python3
"""Observe actual public layout/memory-format values in the complete fixed private environment."""
import argparse
import copy
import copyreg
import pickle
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
CONTRACT_SHA = "649bee4ff2bf04a0e63f459e238892ca408f0bcf89c7a24cb448417d59769ac9"
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if len(_common_raw) != COMMON["bytes"] or hashlib.sha256(_common_raw).hexdigest() != COMMON["sha256"]:
    raise ValueError("complete fixed ordinary reference helpers")
_spec = importlib.util.spec_from_file_location("layout_memory_format_reference_common", _common_path)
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


def materialize(recipe, results, dtypes):
    kind = recipe["kind"]
    value = recipe.get("value")
    if kind == "binding":
        common.need(type(value) is int and 0 <= value < len(dtypes["bindings"]),
                    "complete result-free public binding reference")
        return dtypes["bindings"][value]
    if kind == "public_type":
        common.need(value in ("layout", "memory_format"), "declared public type input")
        return dtypes["value_types"][value]
    if kind == "dtype":
        return getattr(dtypes["torch"], value)
    if kind == "str_codepoints":
        return "".join(chr(item) for item in value)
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
    for family, value_type in dtypes["value_types"].items():
        if type(value) is value_type:
            address = id(value)
            if address not in dtypes["by_id"]:
                dtypes["by_id"][address] = len(dtypes["objects"])
                dtypes["objects"].append(value)
            return dict(python_type=python_type(value), value_kind="public_value",
                        family=family, object_ref=dtypes["by_id"][address])
    if isinstance(value, dtypes["torch"].Tensor):
        return dict(python_type=python_type(value), value_kind="tensor")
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
    elif value is NotImplemented:
        result.update(value_kind="not_implemented")
    elif isinstance(value, type):
        result.update(value_kind="type", module=value.__module__,
                      name=value.__name__, qualname=value.__qualname__)
    elif type(value) in (tuple, list):
        result.update(value_kind="tuple" if type(value) is tuple else "list",
                      items=[returned(item, dtypes) for item in value])
    elif type(value) is dict:
        result.update(value_kind="dict",
                      items=[[returned(key, dtypes), returned(item, dtypes)]
                             for key, item in value.items()])
    elif callable(value):
        owner = getattr(value, "__self__", None)
        declaring_type = getattr(value, "__objclass__", None)
        result.update(value_kind="callable", module=getattr(value, "__module__", None),
                      name=getattr(value, "__name__", None),
                      qualname=getattr(value, "__qualname__", None),
                      bound_self=returned(owner, dtypes) if owner is not None else None,
                      declaring_type=returned(declaring_type, dtypes) if declaring_type is not None else None)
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


VALUE_SNAPSHOTS = ("repr", "str", "hash", "type_name", "type_module",
                   "type_dict_keys", "type_owns_reduce", "own_reduce_descriptor")
TENSOR_SNAPSHOTS = ("repr", "shape", "dtype", "device", "layout", "stride")


def snapshots(value, dtypes):
    if type(value) in dtypes["value_types"].values():
        calls = (
            ("repr", lambda: repr(value)), ("str", lambda: str(value)),
            ("hash", lambda: hash(value)), ("type_name", lambda: type(value).__name__),
            ("type_module", lambda: type(value).__module__),
            ("type_dict_keys", lambda: list(type(value).__dict__)),
            ("type_owns_reduce", lambda: "__reduce__" in type(value).__dict__),
            ("own_reduce_descriptor", lambda: type(value).__dict__.get("__reduce__")),
        )
    elif isinstance(value, dtypes["torch"].Tensor):
        calls = (("repr", lambda: repr(value)), ("shape", lambda: tuple(value.shape)),
                 ("dtype", lambda: value.dtype), ("device", lambda: value.device),
                 ("layout", lambda: value.layout), ("stride", lambda: value.stride()))
    else:
        return []
    result = []
    for name, call in calls:
        _, outcome, observed_warnings = capture(call, dtypes)
        result.append(dict(operation=name, outcome=outcome, warnings=observed_warnings))
    return result


def observed_scalar(observations, operation, kind):
    selected = [row for row in observations if row["operation"] == operation]
    common.need(len(selected) == 1, "one complete actual metadata observation")
    outcome = selected[0]["outcome"]
    if outcome["kind"] != "returned" or outcome["result"]["value_kind"] != kind:
        return None
    return outcome["result"]["value"]


def bindings_metadata(torch, dtypes, cases, source_registration_order):
    keys = list(vars(torch))
    entries = []
    for position, name in enumerate(keys):
        value = vars(torch)[name]
        family = next((family for family, selected in dtypes["value_types"].items()
                       if type(value) is selected), None)
        if family is None:
            continue
        actual = returned(value, dtypes)
        entries.append(dict(namespace_position=position, binding_name=name, family=family,
            object_ref=actual["object_ref"], python_type=actual["python_type"],
            observations=snapshots(value, dtypes)))
    by_name = {row["binding_name"]: row for row in entries}
    primary_by_ref = {}
    for row in entries:
        representation = observed_scalar(row["observations"], "repr", "text")
        candidate = representation[6:] if type(representation) is str and representation.startswith("torch.") else None
        if candidate in by_name and by_name[candidate]["object_ref"] == row["object_ref"]:
            primary_by_ref[row["object_ref"]] = candidate
    families = {}
    for family in dtypes["value_types"]:
        selected = [row for row in entries if row["family"] == family]
        references = []
        for row in selected:
            if row["object_ref"] not in references:
                references.append(row["object_ref"])
        order = [row["binding_name"] for row in selected
                 if primary_by_ref.get(row["object_ref"]) == row["binding_name"]]
        expected_order = source_registration_order[family]
        families[family] = dict(unique_object_refs=references, count=len(references),
            actual_registration_order=order, source_registration_order=expected_order,
            registration_order_matches_source=order == expected_order)
    bindings = []
    for index, request in enumerate(cases.BINDINGS):
        common.need(request["name"] in by_name, "the declared actual binding exists")
        row = by_name[request["name"]]
        family = row["family"]
        primary = primary_by_ref.get(row["object_ref"])
        aliases = [other["binding_name"] for other in entries
                   if other["object_ref"] == row["object_ref"] and other["binding_name"] != primary]
        alias = (aliases[0] if aliases else "") if len(aliases) <= 1 else None
        representation = observed_scalar(row["observations"], "repr", "text")
        string = observed_scalar(row["observations"], "str", "text")
        own_reduce = observed_scalar(row["observations"], "type_owns_reduce", "bool")
        order = families[family]["actual_registration_order"]
        position = order.index(primary) if primary in order else None
        texts = dict(primary=primary, alias=alias, repr=representation, str=string)
        bindings.append(dict(request_index=index, request=request,
            object_ref=row["object_ref"], python_type=row["python_type"],
            primary=primary, alias=alias, aliases=aliases, repr=representation, str=string,
            text_utf8_hex={name: value.encode("utf-8", "surrogatepass").hex()
                           if type(value) is str else None for name, value in texts.items()},
            type_owns_reduce=own_reduce, reducer_kind=int(own_reduce) if type(own_reduce) is bool else None,
            registration_position=position, family_count=families[family]["count"],
            observations=row["observations"]))
    complete = all(row["python_type"]["module"] == "torch"
                   and row["python_type"]["name"] == row["request"]["family"]
                   and all(type(row[name]) is str for name in ("primary", "alias", "repr", "str"))
                   and type(row["type_owns_reduce"]) is bool
                   and type(row["registration_position"]) is int for row in bindings)
    return dict(schema="heptatorch.layout-memory-format.actual-bindings.v1",
        metadata_complete=complete, complete_namespace_keys=keys, namespace_entries=entries,
        bindings=bindings, family_observations=families,
        all_copy_pickle_outcomes_retained_in_python_rows=True,
        source_order_mismatch_is_preserved=True,
        registration_never_inferred_from_address_or_object_ref=True,
        metadata_snapshot_calls=sum(len(row["observations"]) for row in entries))


def observe(request, torch, dtypes, results):
    args = [materialize(value, results, dtypes) for value in request["args"]]
    pairs = [(materialize(key, results, dtypes), materialize(value, results, dtypes))
             for key, value in request["kwargs"]]
    arguments = dict(args=[returned(value, dtypes) for value in args],
                     kwargs=[[returned(key, dtypes), returned(value, dtypes)] for key, value in pairs])
    operation = request["operation"]
    details = dict(serialization_calls=[], cleanup=[])
    def invoke():
        if operation in ("construct_layout", "construct_memory_format"):
            return dtypes["value_types"][operation.removeprefix("construct_")](*args, **dict(pairs))
        common.need(not pairs, "only declared constructor recipes contain keyword arguments")
        if operation in ("subclass_layout", "subclass_memory_format"):
            family = operation.removeprefix("subclass_")
            return type("LayoutMemoryFormatReferenceChild", (dtypes["value_types"][family],), {})
        if operation in ("eq", "ne", "lt", "le", "gt", "ge"):
            return getattr(operator, operation)(*args)
        if operation in ("repr", "str", "hash", "bool", "int", "float", "format", "getattr"):
            return {"repr": repr, "str": str, "hash": hash, "bool": bool, "int": int,
                    "float": float, "format": format, "getattr": getattr}[operation](*args)
        if operation == "index":
            return operator.index(*args)
        if operation == "reduce":
            return args[0].__reduce__()
        if operation == "reduce_ex":
            return args[0].__reduce_ex__(args[1])
        if operation == "copyreg_reduce":
            return copyreg.dispatch_table[type(args[0])](args[0])
        if operation in ("copy", "deepcopy"):
            return getattr(copy, operation)(*args)
        if operation == "pickle_roundtrip":
            details["serialization_calls"].append("pickle.dumps")
            data = pickle.dumps(args[0], protocol=args[1])
            details["pickle_bytes_hex"] = data.hex()
            details["serialization_calls"].append("pickle.loads")
            return pickle.loads(data)
        if operation in ("isinstance_layout", "isinstance_memory_format"):
            return isinstance(args[0], dtypes["value_types"][operation.removeprefix("isinstance_")])
        if operation == "setattr_probe":
            name = "_heptatorch_layout_reference_probe"
            common.need(not hasattr(args[0], name), "fresh ordinary public-attribute mutation input")
            setattr(args[0], name, 1729)
            try:
                return None
            finally:
                _, cleanup_outcome, cleanup_warnings = capture(lambda: delattr(args[0], name), dtypes)
                details["cleanup"].append(dict(operation="delattr", outcome=cleanup_outcome,
                                                warnings=cleanup_warnings))
        if operation == "delattr_probe":
            return delattr(args[0], "__class__")
        if operation == "empty_layout":
            return torch.empty(tuple(request["details"]["shape"]), dtype=torch.float32,
                               device="cpu", layout=args[0])
        if operation == "empty_memory_format":
            return torch.empty(tuple(request["details"]["shape"]), dtype=torch.float32,
                               device="cpu", memory_format=args[0])
        if operation == "layout_lookup":
            return torch.serialization._get_layout(*args)
        raise ValueError("undeclared complete reference operation")
    value, outcome, actual_warnings = capture(invoke, dtypes)
    observed = snapshots(value, dtypes) if outcome["kind"] == "returned" else []
    if outcome["kind"] == "returned" and type(value) in dtypes["value_types"].values():
        results[request["index"]] = value
    return dict(index=request["index"], request=request, arguments=arguments, outcome=outcome,
                warnings=actual_warnings, snapshots=observed, details=details)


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
    common.need(contract["schema"] == "heptatorch.layout-memory-format.reference-contract.v1"
                and contract["population"] == dict(cpp_requests=24, cpp_enum_rows=12,
                                                   cpp_alias_rows=10, cpp_count_rows=2,
                                                   python_requests=7043),
                "complete result-free fixed public reference contract")
    for group in ("support_sources", "reference_sources"):
        for path, expected in contract[group].items():
            inputs.read(ROOT / path, expected)
    support = contract["support_sources"]
    environment_path = "tests/rankn_float_copysign_v1/reference_environment.py"
    environment = common.module(ROOT / environment_path, support[environment_path], inputs,
                                "layout_memory_format_original_complete_private_environment")
    cases_path = "tests/layout_memory_format_reference_v1/cases.py"
    cases = common.module(ROOT / cases_path, contract["reference_sources"][cases_path], inputs,
                          "layout_memory_format_result_free_requests")
    upstream_path = "tests/layout_memory_format_reference_v1/upstream.py"
    upstream = common.module(ROOT / upstream_path, contract["reference_sources"][upstream_path], inputs,
                             "layout_memory_format_complete_fixed_source_pairs")
    requests = cases.requests()
    common.need(len(requests) == 7043 and cases.census() == contract["request_census"],
                "every complete result-free public-value input and operation census")
    output.mkdir(parents=True)
    started = time.monotonic()
    report = dict(schema="heptatorch.layout-memory-format.actual-reference.v1",
        status="FAIL_INCOMPLETE_LAYOUT_MEMORY_FORMAT_PYTHON_OBSERVATION", observations_written=0,
        actual_primary_attempted=0, actual_Torch_imported=False,
        actual_Torch_reference_executed=False, HIA_executed=False,
        HIA_or_source_model_results_read=False, layout_memory_format_ABI_runtime_qualified=False,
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
        dtypes = dict(value_types=dict(layout=torch.layout, memory_format=torch.memory_format),
                      by_id={}, objects=[], torch=torch,
                      bindings=[getattr(torch, row["name"]) for row in cases.BINDINGS])
        results = {}
        report["actual_Torch_reference_executed"] = True
        binding_metadata = bindings_metadata(torch, dtypes, cases, contract["source_registration_order"])
        public_types = {family: dict(module=selected.__module__, name=selected.__name__,
                                    qualname=selected.__qualname__)
                        for family, selected in dtypes["value_types"].items()}
        (output / "maps-before.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        counts = {operation: dict(returned=0, raised=0, warnings=0)
                  for operation in contract["request_census"]["python_operations"]}
        snapshot_counts = {member: dict(returned=0, raised=0, warnings=0)
                           for member in dict.fromkeys((*VALUE_SNAPSHOTS, *TENSOR_SNAPSHOTS))}
        serialization_calls = cleanup_calls = 0
        report["operation_counts"] = counts
        report["snapshot_counts"] = snapshot_counts
        with (output / "layout-memory-format-python-rows.jsonl").open("xb") as stream:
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
                serialization_calls += len(row["details"]["serialization_calls"])
                cleanup_calls += len(row["details"]["cleanup"])
                report["observations_written"] += 1
        (output / "maps-after.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        common.need(report["observations_written"] == report["actual_primary_attempted"]
                    == contract["population"]["python_requests"],
                    "every declared actual Python request retained through EOF")
        binding_metadata["returned_value_relations"] = [
            dict(request_index=index, object_ref=dtypes["by_id"][id(value)])
            for index, value in results.items()]
        binding_metadata["all_value_object_refs"] = [
            dict(object_ref=index, python_type=python_type(value))
            for index, value in enumerate(dtypes["objects"])]
        binding_metadata["complete_namespace_keys_after"] = list(vars(torch))
        common.need(all(getattr(torch, row["name"]) is value
                        for row, value in zip(cases.BINDINGS, dtypes["bindings"])),
                    "all original public bindings retain their exact actual identities")
        common.dump(output / "layout-memory-format-python-bindings.json", binding_metadata)
        after = environment.verify(prefix, wheel, manifest)
        source_after = upstream.verify(source_evidence, inputs)
        common.need(before == after and source_before == source_after,
                    "every original private installation and upstream-source predicate holds before and after")
        common.dump(output / "private-after.json", after)
        common.dump(output / "upstream-after.json", source_after)
        common.need(torch.layout is dtypes["value_types"]["layout"]
                    and torch.memory_format is dtypes["value_types"]["memory_format"],
                    "both actual public types stay identical throughout all observations")
        process = dict(pid=os.getpid(), ppid=os.getppid(), argv=list(sys.orig_argv),
            executable=str(Path(sys.executable).resolve(strict=True)), python=python_identity,
            prefix=str(prefix), base_prefix=str(Path(sys.base_prefix).resolve(strict=True)),
            sys_path=list(sys.path), cwd=str(Path.cwd().resolve(strict=True)),
            flags={name: getattr(sys.flags, name) for name in
                   ("isolated", "no_site", "no_user_site", "ignore_environment", "dont_write_bytecode", "optimize")},
            implementation=sys.implementation.name, version=list(sys.version_info[:3]),
            platform=dict(sys_platform=sys.platform, machine=platform.machine()),
            initial_environment=initial_environment, final_environment=dict(os.environ))
        report.update(status="OBSERVED_COMPLETE_LAYOUT_MEMORY_FORMAT_PYTHON_VALUES",
            process=process, value_python_types=public_types,
            actual_value_objects=len(dtypes["objects"]), successful_value_results=len(results),
            metadata_snapshot_calls=binding_metadata["metadata_snapshot_calls"],
            serialization_subcalls=serialization_calls, mutation_cleanup_calls=cleanup_calls,
            serialization_subcalls_overlap_primary_requests=True,
            primary_requests=len(requests),
            actual_snapshot_calls=sum(item["returned"]+item["raised"] for item in snapshot_counts.values()),
            actual_total_python_value_calls=len(requests)+binding_metadata["metadata_snapshot_calls"]
                +sum(item["returned"]+item["raised"] for item in snapshot_counts.values()),
            requests_sha256=hashlib.sha256(common.canonical(requests).encode("ascii")).hexdigest(),
            request_census=cases.census(),
            rows=common.identity(inputs.read(output / "layout-memory-format-python-rows.jsonl")),
            value_bindings=common.identity(inputs.read(output / "layout-memory-format-python-bindings.json")),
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
        common.dump(output / "layout-memory-format-python-report.json", report)
        print(common.canonical(dict(status=report["status"], primary_requests=len(requests),
            actual_snapshot_calls=report["actual_snapshot_calls"],
            returned=sum(row["returned"] for row in counts.values()),
            raised=sum(row["raised"] for row in counts.values()))), flush=True)
        return report
    except BaseException as error:
        report["failure"] = dict(type=python_type(error), message=str(error), repr=repr(error),
                                traceback=traceback.format_exc())
        if not (output / "layout-memory-format-python-report.json").exists():
            common.dump(output / "layout-memory-format-python-report.json", report)
        raise
    finally:
        if lock is not None:
            fcntl.flock(lock, fcntl.LOCK_UN)
            lock.close()


if __name__ == "__main__":
    main()
