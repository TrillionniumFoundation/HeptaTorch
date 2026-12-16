#!/usr/bin/env python3
"""Run the complete current329-plus-object pure reader at its exact source path and argv."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "tests/public_dtype_object_v1"
COLLECTOR = HERE / "collect.py"
COLLECTOR_PIN = dict(bytes=20308,sha256="0d7b463ac4aa01cbccf39f4834d7cf61e21e0bb2a956a78b5ef19b2cd769cc85")
REFERENCE = HERE / "reference.py"


def need(ok,reason):
    if not ok:
        raise ValueError("complete dtype property reference: "+reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)


def read(directory,inputs):
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "ordinary pure property reader imports no Torch")
    directory = Path(directory).resolve(strict=True)
    inputs.read(Path(__file__))
    collection = inputs.json(directory / "report.json")
    saved = inputs.json(directory / "readback.json")
    actual = inputs.json(directory / "observed/report.json")
    argv = saved["actual_argv"]
    options = ("--prefix","--wheel","--copied-manifest","--source-evidence","--output")
    need(type(argv) is list and len(argv) == 14
         and all(type(value) is str for value in argv)
         and argv[1:4] == ["-I","-B",str(REFERENCE)]
         and tuple(argv[index] for index in range(4,14,2)) == options
         and argv == actual["process"]["argv"]
         and Path(argv[13]).resolve(strict=True) == directory / "observed",
         "all original actual private producer arguments and the complete selected observed directory")
    selected = {option:Path(argv[5+2*index]).resolve(strict=True)
                for index,option in enumerate(options)}
    need(argv[0] == str(selected["--prefix"] / "bin/python3.12")
         and selected["--wheel"] == selected["--prefix"] / "pytorch-reference-wheel.whl",
         "the real private Python and whole private official wheel remain explicit")
    raw = inputs.read(COLLECTOR,COLLECTOR_PIN)
    spec = importlib.util.spec_from_file_location("properties_runtime_complete_frozen_collector",COLLECTOR)
    collector = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(COLLECTOR),"exec",dont_inherit=True,optimize=0),collector.__dict__)
    need(Path(collector.__file__).resolve(strict=True) == COLLECTOR
         and inputs.read(COLLECTOR,COLLECTOR_PIN) == raw,
         "whole unmodified collector executes only its original pure main at its real source path")
    wanted = [str(COLLECTOR)]
    for option in options:
        wanted.extend([option,str(directory if option == "--output" else selected[option])])
    wanted.append("--verify-only")
    previous = sys.argv
    captured = io.StringIO()
    try:
        sys.argv = wanted
        with contextlib.redirect_stdout(captured):
            proof = collector.main()
    finally:
        sys.argv = previous
    need(sys.argv is previous and captured.getvalue() == canonical(proof)+"\n",
         "complete original pure main returned and emitted the same entire proof, with argv restored")
    need(proof["schema"] == "heptatorch.dtype-properties.reference-custody-readback.v1"
         and proof["status"] == "READ_COMPLETE329_PUBLIC_REFERENCE_AND_ALL_CUSTODY"
         and proof["population"]["public_observations"] == 329
         and proof["native_executed_by_reader"] is False and proof["Torch_executed_by_reader"] is False
         and proof["historical_lock_equals_current_inode_required"] is False
         and proof["no_historical_inode_reclassified_as_current"] is True
         and proof["public_acceptance_promoted"] is False and proof["public_qualification"] == "HOLD",
         "all complete original private/process/source/outcome predicates ran without qualification transfer")
    for path,fact in proof["all_inputs"].items():
        inputs.read(path,fact)
    packed = inputs.read(directory / "actual-packed.raw")
    need(identity(packed) == proof["actual_packed"] == collection["actual_packed"]
         and collection == inputs.json(directory / "report.json")
         and saved == inputs.json(directory / "readback.json")
         and actual == inputs.json(directory / "observed/report.json")
         and inputs.read(COLLECTOR,COLLECTOR_PIN) == raw,
         "the complete current collection, original live proof and actual bytes remain unchanged")
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "complete pure readback starts no Torch or retained executable")
    return dict(schema="heptatorch.dtype-properties.runtime-reference-readback.v1",
        status="READ_COMPLETE329_PROPERTIES_AND_OBJECT_SURFACE_WITH_FULL_PURE_MAIN",
        complete_actual_object_surface=proof["complete_actual_object_surface"],
        complete_actual_object_surface_identity=proof["object_surface"],
        object_observation_population=proof["object_observation_population"],
        all_original329_property_and_custody_predicates_retained=True,
        complete_original_property_reference_readback=proof,
        complete_original_collection_report=collection,complete_original_saved_live_readback=saved,
        complete_original_actual_observation_report=actual,
        complete_current_collector=COLLECTOR_PIN,complete_original_pure_argv=wanted,
        complete_original_emitted_proof=identity(captured.getvalue().encode("utf-8")),
        population=proof["population"],actual_packed=identity(packed),
        full_current_main_executed_at_its_own_source_path=True,
        original_argv_restored=True,current_reader_native_executed=False,
        current_reader_Torch_executed=False,retained_executable_started=False,
        property_ABI_runtime_qualified=False,public_acceptance_promoted=False,
        public_qualification="HOLD"),packed
