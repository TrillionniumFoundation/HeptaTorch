"""Admit the actual complete main3908 build for the unchanged live32 oracle."""
import hashlib
import importlib.util
from pathlib import Path
import sys

ROOT = None
CONTEXT = None
SOURCE = "b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"
IMAGE = "29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166"
BINDING_SHA = "b629d036dae2229f2d41fa5b57270765548a0d8ffcea25f38b8e81ad91c3b01b"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def bind_repository(repository, candidate_context):
    global ROOT, CONTEXT
    repository = Path(repository).resolve(strict=True)
    candidate_context = Path(candidate_context).resolve(strict=True)
    need(ROOT is None or ROOT == repository, "one fixed repository")
    need(CONTEXT is None or CONTEXT == candidate_context, "one explicit candidate context")
    ROOT, CONTEXT = repository, candidate_context

def admit_build(directory, expected_build_sha256, binary, source):
    need(ROOT is not None and CONTEXT is not None and not sys.flags.optimize,
         "explicit candidate context and enabled assertions")
    directory = Path(directory).resolve(strict=True)
    need(Path(binary).resolve(strict=True) == directory / "heptatorch"
         and Path(source).resolve(strict=True) == directory / "runtime.hepta",
         "the exact complete build source and executable")
    sys.path.insert(0, str(ROOT / "tests"))
    from main3908_original35_candidate_v1 import context
    path = ROOT / "tests/main3908_original35_candidate_v1/current_runtime_original35/binding.py"
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == BINDING_SHA, "fixed whole current3908 binding")
    spec = importlib.util.spec_from_file_location("live32_complete3908_binding", path)
    binding = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), binding.__dict__)
    inputs = context.with_context(binding.Inputs(), CONTEXT)
    inputs.bind(path, BINDING_SHA)
    bridge = ROOT / "tests/main3908_original35_candidate_v1/live32_build_bridge.py"
    need(inputs.bind(bridge) == inputs.bind(Path(__file__)), "the executed bridge is unchanged")
    built, bodies = binding.bind_build(directory, expected_build_sha256, inputs)
    need(built["source_sha256"] == SOURCE and built["native_sha256"] == IMAGE
         and built["functions"] == len(bodies) == 3908
         and built["units_planned"] == len(built["units"]) == 64
         and len(built["processes"]) == 65,
         "all current3908 bodies and all64 compiled units plus original linker")
    scope = inputs.scope()
    need(len(scope["complete_build_admissions"]) == 1, "one complete actual candidate build proof")
    proof = scope["complete_build_admissions"][0]
    need(proof["whole_cold_products_compared"] == 132
         and proof["fresh_runtime_children"] == 130
         and proof["fresh_linker_children"] == 8
         and proof["actual_all_call_sites"] == 43583
         and proof["actual_external_call_sites"] == 32732
         and proof["actual_external_call_sites"] < proof["strict_global_limit"] == 32768
         and proof["returned_original_build_unmodified"] is True
         and proof["canonical800_build_envelope_created"] is False,
         "all original native products, source objects, stack and exact linker custody")
    need(not inputs.recheck(), "all actual admitted inputs remain unchanged")
    return dict(schema="heptatorch.main3908.live32.complete-build-bridge.v1",
        source_sha256=SOURCE, native_sha256=IMAGE, functions=3908, units=64,
        actual_build_sha256=expected_build_sha256, complete_current_build=built,
        complete_current_build_admission=proof, explicit_candidate_scope=scope,
        files=inputs.records, native_executed=False, runtime_qualified=False,
        old701_admission_executed=False, canonical800_build_envelope_created=False,
        full_pytorch_rewrite_complete=False)
