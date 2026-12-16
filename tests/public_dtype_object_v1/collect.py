#!/usr/bin/env python3
"""Collect or reread all329 properties and1252 object controls with complete original custody."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import traceback

CURRENT = Path(__file__).resolve().parent
ROOT = CURRENT.parents[1]
HERE = ROOT / "tests/dtype_properties_v1"
OBJECTS = dict(bytes=9080, sha256="27c2490a6a78baf91c7d897efa0aecc4cb104eb370e02ff3f90884ba3bbda8fb")
SURFACE = dict(bytes=10050, sha256="31401b08564a4ad496208ce58a00b563a52bd573442f7b3383ff44dff343ecae")
COMMON = dict(bytes=5265, sha256="af8fa79e5b584679f42e31cbb3b420887b647f7dab4e46c1d28f4735c290168f")
REFERENCE = dict(bytes=16740, sha256="1431cf6cd6053b58d6fbed12a1022e2fcf4e5f14e86d60e3af50285f502bafbe")
OBJECT_UPSTREAM = dict(bytes=6994, sha256="1881b2bd58a2ef9f6f04dc5ec325a45b0aad9b16cf874c5d1f5092a451b24798")
ROWS = dict(bytes=10627, sha256="a0848e069d65fea87799ddc6ef7c2c8eca4a9b08ca6f4bfb711af1708d5d722d")
CONTRACT_SHA = "c1cee74a067dcba3902c1f87b5a9afa433c27b7acbbb98a63ff4ec6bc71709b1"
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if len(_common_raw) != COMMON["bytes"] or hashlib.sha256(_common_raw).hexdigest() != COMMON["sha256"]:
    raise ValueError("complete fixed reference byte and process helpers")
_spec = importlib.util.spec_from_file_location("dtype_property_collection_common", _common_path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
common.need(_common_path.read_bytes() == _common_raw, "whole helper source stable while loading")


def context():
    common.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
                and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
                and sys.platform == "linux" and platform.machine() == "x86_64",
                "unoptimized isolated Linux x86_64 CPython3.12 collector or pure reader")
    common.need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
                "host collector/reader imports no Torch")
    inputs = common.Inputs()
    inputs.read(Path(__file__))
    inputs.read(_common_path, COMMON)
    inputs.read(CURRENT / "reference.py", REFERENCE)
    inputs.read(HERE / "reference_rows.py", ROWS)
    contract = inputs.json(HERE / "reference-contract.json", dict(sha256=CONTRACT_SHA))
    common.need(contract["schema"] == "heptatorch.dtype-properties.reference-contract.v1"
                and contract["population"]["observations"] == 329
                and contract["process_budgets_seconds"] == dict(observe=180),
                "whole independent property-reference source contract")
    for group in ("support_sources", "reference_sources"):
        for path, expected in contract[group].items():
            inputs.read(ROOT / path, expected)
    modules = {}
    for name, path in (
        ("environment", "tests/rankn_float_copysign_v1/reference_environment.py"),
        ("upstream", "tests/public_dtype_object_v1/upstream.py"),
        ("cases", "tests/dtype_properties_v1/cases.py"),
        ("rows", "tests/dtype_properties_v1/reference_rows.py"),
    ):
        expected = (ROWS if name == "rows" else OBJECT_UPSTREAM if name == "upstream" else
                    contract["support_sources"].get(path, contract["reference_sources"].get(path)))
        modules[name] = common.module(ROOT / path, expected, inputs, "dtype_property_collection_" + name)
    modules["objects"] = common.module(CURRENT / "observations.py", OBJECTS, inputs,
        "dtype_object_complete_result_free_observations")
    modules["surface"] = common.module(CURRENT / "surface.py", SURFACE, inputs,
        "dtype_object_complete_actual_surface_reader")
    return inputs, contract, modules


def selected_paths(args):
    prefix = args.prefix.resolve(strict=True)
    wheel = args.wheel.resolve(strict=True)
    manifest = args.copied_manifest.resolve(strict=True)
    sources = args.source_evidence.resolve(strict=True)
    output = args.output.absolute()
    common.need(output == output.resolve() and wheel == prefix / "pytorch-reference-wheel.whl"
                and (prefix / "bin/python3.12").is_file() and not output.is_relative_to(prefix),
                "one complete original private installation and separate canonical evidence")
    return prefix, wheel, manifest, sources, output


def command(prefix, wheel, manifest, sources, output):
    return [str(prefix / "bin/python3.12"), "-I", "-B", str(CURRENT / "reference.py"),
            "--prefix", str(prefix), "--wheel", str(wheel), "--copied-manifest", str(manifest),
            "--source-evidence", str(sources), "--output", str(output / "observed")]


def verify_collection(prefix, wheel, manifest, sources, output, inputs, contract, modules, live):
    """Pure filesystem/JSON replay; no native, Torch or child process call."""
    observed, execution = output / "observed", output / "execution"
    report = inputs.json(observed / "report.json")
    receipt = inputs.json(execution / "runner.json")
    receipt_identity = common.completed(receipt, execution, inputs, True)
    wanted = command(prefix, wheel, manifest, sources, output)
    process = report["process"]
    supervisor = inputs.json(output / "supervisor.json")
    common.need(supervisor["schema"] == "heptatorch.dtype-properties.reference-supervisor.v1"
                and supervisor["argv"] == wanted and supervisor["cwd"] == str(ROOT)
                and supervisor["environment"] == dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8")
                and supervisor["timeout_seconds"] == 180
                and supervisor["process"]["script"] == str(Path(__file__).resolve())
                and supervisor["process"]["source"] == common.identity(inputs.read(Path(__file__)))
                and supervisor["process"]["source"] ==
                    common.identity(inputs.read(output / "supervisor-source.py"))
                and supervisor["process"]["python"] ==
                    common.identity(inputs.read(output / "supervisor-python.bin")),
                "whole actual supervising source/interpreter and original clean-environment intent")
    common.need(receipt["argv"] == wanted == process["argv"]
                and receipt["timeout_seconds"] == 180 and receipt["pid"] == process["pid"]
                and type(process["pid"]) is int and process["pid"] > 0
                and process["ppid"] == supervisor["process"]["pid"]
                and process["executable"] == str(prefix / "bin/python3.12")
                and process["python"] == common.identity(inputs.read(prefix / "bin/python3.12"))
                and process["prefix"] == process["base_prefix"] == str(prefix)
                and process["cwd"] == str(ROOT)
                and process["flags"] == dict(isolated=1, no_site=0, no_user_site=1,
                    ignore_environment=1, dont_write_bytecode=1, optimize=0)
                and process["implementation"] == "cpython" and process["version"][:2] == [3, 12]
                and process["platform"] == dict(sys_platform="linux", machine="x86_64")
                and process["initial_environment"] == supervisor["environment"]
                and all(not Path(path).exists() or Path(path).resolve().is_relative_to(prefix)
                        for path in process["sys_path"]),
                "entire actual private child identity and owned command, flags, paths and both EOFs")
    for name, value in (("OMP_NUM_THREADS", "1"), ("MKL_NUM_THREADS", "1"),
                        ("OPENBLAS_NUM_THREADS", "1"), ("ATEN_CPU_CAPABILITY", "avx2")):
        common.need(process["final_environment"].get(name) == value,
                    "recorded actual reference environment setting: " + name)
    if live:
        common.need(supervisor["process"]["pid"] == os.getpid(),
                    "actual child belongs to this live collecting process")
    lock_path = prefix / "strict-oracle.lock"
    locked = lock_path.stat()
    lock = report["private_lock"]
    common.need(set(lock) == {"path", "device", "inode", "operation", "owner_pid", "held_before_Torch_import"}
                and lock["path"] == str(lock_path) and lock["operation"] == "LOCK_EX|LOCK_NB"
                and lock["owner_pid"] == process["pid"] and lock["held_before_Torch_import"] is True
                and type(lock["device"]) is int and lock["device"] >= 0
                and type(lock["inode"]) is int and lock["inode"] > 0
                and (not live or (lock["device"], lock["inode"]) == (locked.st_dev, locked.st_ino)),
                "actual child held the original private lock before import; restored inodes remain distinct")
    for path, expected in report["all_inputs"].items():
        inputs.read(path, expected)
    common.need(report["all_inputs"].get(str(CURRENT / "reference.py")) == REFERENCE
                and report["all_inputs"].get(str(_common_path)) == COMMON,
                "actual child read exactly the complete independent current producer and original helpers")

    private_before = inputs.json(observed / "private-before.json")
    private_after = inputs.json(observed / "private-after.json")
    private_current = modules["environment"].verify(prefix, wheel, manifest)
    common.need(private_before == private_after == private_current
                == report["complete_private_before"] == report["complete_private_after"],
                "complete original wheel/member/mode/private-inode/dependency predicates before and after")
    upstream_before = inputs.json(observed / "upstream-before.json")
    upstream_after = inputs.json(observed / "upstream-after.json")
    upstream_current = modules["upstream"].verify(sources, inputs)
    common.need(upstream_before == upstream_after == upstream_current
                == report["complete_source_before"] == report["complete_source_after"],
                "all original15 source pairs plus complete23 property/type/trait source pairs")
    common.need(report["copied_manifest"] == common.identity(inputs.read(manifest))
                and report["wheel"] == common.identity(inputs.read(wheel))
                == {key: contract["official_wheel"][key] for key in ("bytes", "sha256")}
                and report["torch_version"] == contract["torch_version"]
                and report["torch_git_commit"] == contract["wheel_git_commit"]
                and report["threads"] == report["interop_threads"] == 1,
                "same complete copied private installation, official wheel and actual import identity")
    anchor = inputs.json(ROOT / "compatibility/pytorch-official-wheel-members.json",
                         contract["official_wheel_anchor"])
    torch_root = prefix / "lib/python3.12/site-packages/torch"
    maps = common.mapped_libraries(observed, torch_root, anchor, inputs)
    required = {"torch/_C.cpython-312-x86_64-linux-gnu.so", "torch/lib/libtorch_cpu.so",
                "torch/lib/libtorch_python.so", "torch/lib/libc10.so"}
    common.need(all(required <= set(row["official"]) for row in maps),
                "actual private Python extension and all three implementation libraries mapped in both phases")
    for label, member in (("torch_init", "torch/__init__.py"),
                          ("torch_version", "torch/version.py"),
                          ("torch_extension", "torch/_C.cpython-312-x86_64-linux-gnu.so")):
        path = prefix / "lib/python3.12/site-packages" / member
        expected = {key: anchor["members"][member][key] for key in ("bytes", "sha256")}
        common.need(report["actual_imported_entities"][label] ==
                    dict(path=str(path), **common.identity(inputs.read(path, expected))),
                    "complete actual imported entity equals the independent official wheel member")

    packed, population = modules["rows"].read(observed, contract, inputs, common, modules["cases"])
    surface = modules["surface"].read_surface(observed / "object-surface.json", inputs, modules["objects"])
    surface_identity = common.identity(inputs.read(observed / "object-surface.json"))
    common.need(report["complete_actual_object_surface"] == surface_identity
                and report["object_observation_source"] == OBJECTS
                and report["actual_object_controls"] == surface["object_controls"] == 1252
                and report["actual_object_name_bindings"] == len(surface["bindings"]) == 57
                and report["all_inputs"].get(str(CURRENT / "observations.py")) == OBJECTS,
                "all actual object names, controls and exact observation source are retained")
    common.need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
                "independent reader loaded no Torch or HIA")
    proof = dict(schema="heptatorch.dtype-properties.reference-custody-readback.v1",
        status="READ_COMPLETE329_PUBLIC_REFERENCE_AND_ALL_CUSTODY",
        population=population, actual_packed=common.identity(packed),
        complete_actual_object_surface=surface, object_surface=surface_identity,
        object_observation_population=dict(names=57, canonical_objects=47, controls=1252),
        complete_object_API_qualified=False,
        complete_actual_observation_report=report,
        complete_original_process_receipt=receipt, complete_original_process_receipt_identity=receipt_identity,
        complete_supervisor_intent=supervisor, actual_argv=wanted,
        complete_private_installation=private_current, complete_fixed_sources=upstream_current,
        complete_mapped_libraries=maps,
        historical_private_lock=lock,
        current_private_lock=dict(path=str(lock_path), device=locked.st_dev, inode=locked.st_ino),
        historical_lock_equals_current_inode_required=live,
        no_historical_inode_reclassified_as_current=True,
        all_inputs=inputs.recheck(), native_executed_by_reader=False,
        Torch_executed_by_reader=False, property_ABI_runtime_qualified=False,
        public_acceptance_promoted=False, public_qualification="HOLD")
    return packed, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prefix", "wheel", "copied-manifest", "source-evidence", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--readback-output", type=Path)
    args = parser.parse_args()
    inputs, contract, modules = context()
    prefix, wheel, manifest, sources, output = selected_paths(args)
    if args.verify_only:
        common.need(output.is_dir(), "existing complete observation collection for pure replay")
        packed, proof = verify_collection(prefix, wheel, manifest, sources, output,
                                           inputs, contract, modules, False)
        collection = inputs.json(output / "report.json")
        common.need(collection["status"] == "OBSERVED_COMPLETE329_PUBLIC_REFERENCE_WITH_FULL_CUSTODY"
                    and collection["actual_packed"] == common.identity(packed)
                    and inputs.read(output / "actual-packed.raw") == packed
                    and collection["population"] == proof["population"]
                    and collection["object_surface"] == proof["object_surface"]
                    and collection["object_observation_population"] == proof["object_observation_population"]
                    and collection["complete_readback"] == common.identity(inputs.read(output / "readback.json")),
                    "entire same-byte saved collection and independently regenerated actual ABI values")
        if args.readback_output is not None:
            common.dump(args.readback_output, proof)
        print(common.canonical(proof), flush=True)
        return proof
    common.need(args.readback_output is None and not output.exists(),
                "fresh collection directory; readback-output belongs only to pure replay")
    output.mkdir(parents=True)
    execution = output / "execution"
    execution.mkdir()
    result = dict(schema="heptatorch.dtype-properties.reference-collection.v1",
        status="FAIL_INCOMPLETE_PUBLIC_REFERENCE_COLLECTION",
        actual_Torch_reference_executed=False, Torch_executed_by_collector=False,
        HIA_executed=False, property_ABI_runtime_qualified=False,
        public_acceptance_promoted=False, public_qualification="HOLD")
    try:
        supervisor_path = "tests/current_runtime_process.py"
        supervisor = common.module(ROOT / supervisor_path, contract["support_sources"][supervisor_path],
                                   inputs, "dtype_property_unchanged_process_supervisor")
        wanted = command(prefix, wheel, manifest, sources, output)
        host_python = inputs.read(Path(sys.executable))
        own_source = inputs.read(Path(__file__))
        (output / "supervisor-python.bin").write_bytes(host_python)
        (output / "supervisor-source.py").write_bytes(own_source)
        intent = dict(schema="heptatorch.dtype-properties.reference-supervisor.v1",
            argv=wanted, cwd=str(ROOT), environment=dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8"),
            timeout_seconds=180,
            process=dict(pid=os.getpid(), ppid=os.getppid(), argv=list(sys.orig_argv),
                executable=str(Path(sys.executable).resolve(strict=True)), python=common.identity(host_python),
                script=str(Path(__file__).resolve(strict=True)), source=common.identity(own_source)))
        common.dump(output / "supervisor.json", intent)
        result["reference_process_attempted"] = True
        result["actual_Torch_reference_executed"] = None
        receipt = supervisor.execute(wanted, execution, 180, cwd=ROOT)
        result["complete_original_process_receipt"] = receipt
        observed = inputs.json(output / "observed/report.json")
        result["actual_Torch_reference_executed"] = observed.get("actual_Torch_reference_executed")
        packed, proof = verify_collection(prefix, wheel, manifest, sources, output,
                                           inputs, contract, modules, True)
        with (output / "actual-packed.raw").open("xb") as stream:
            stream.write(packed)
        common.need(inputs.read(output / "actual-packed.raw") == packed,
                    "all actual ABI expectation bytes read back unchanged")
        common.dump(output / "readback.json", proof)
        result.update(status="OBSERVED_COMPLETE329_PUBLIC_REFERENCE_WITH_FULL_CUSTODY",
            actual_Torch_reference_executed=True, population=proof["population"],
            object_surface=proof["object_surface"],
            object_observation_population=proof["object_observation_population"],
            actual_packed=common.identity(packed),
            complete_readback=common.identity(inputs.read(output / "readback.json")),
            observation_report=common.identity(inputs.read(output / "observed/report.json")),
            all_inputs=inputs.recheck())
        common.dump(output / "report.json", result)
        print(common.canonical(dict(status=result["status"], public_observations=329,
            actual_ABI_requests=proof["population"]["actual_ABI_requests"],
            actual_abbreviation_bytes=proof["population"]["actual_abbreviation_bytes"])), flush=True)
        return result
    except BaseException as error:
        if (output / "observed/report.json").is_file():
            actual = inputs.json(output / "observed/report.json")
            result["complete_partial_actual_observation_report"] = actual
            result["actual_Torch_reference_executed"] = actual.get("actual_Torch_reference_executed")
        if (execution / "runner.json").is_file():
            result["complete_original_process_receipt"] = inputs.json(execution / "runner.json")
        result["failure"] = dict(type=type(error).__name__, message=str(error), repr=repr(error),
                                 traceback=traceback.format_exc())
        if not (output / "report.json").exists():
            common.dump(output / "report.json", result)
        raise


if __name__ == "__main__":
    main()
