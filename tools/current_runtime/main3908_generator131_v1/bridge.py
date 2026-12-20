"""Explicit actual-build and original-source bridge; no native process starts here."""
import hashlib
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
COMMON_SHA = "dc3f3a1feb3af1184631e8fa329ff9a91bc894b86f24ac23a3ab2718def08bdf"
_raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != COMMON_SHA:
    raise ValueError("complete Generator131 common")
C = types.ModuleType("generator3908_bridge_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def scoped(repository, original_inputs):
    inputs = C.Inputs(original_inputs.bind)
    spec = C.contract(Path(repository), inputs)
    return inputs, spec


def verify_package(repository, package, original_inputs):
    inputs, spec = scoped(repository, original_inputs)
    source = C.local_module("source.py", spec["package_inputs"]["source.py"], inputs,
                            "generator3908_complete_source_reader")
    result = source.verify(Path(repository), Path(package), spec, inputs)
    inputs.recheck()
    return result


def admit(args, original_inputs):
    inputs, spec = scoped(args.repository, original_inputs)
    C.actual_source_gate(args.repository, spec, inputs)
    candidate, built = C.context(args.repository, args.candidate_context, inputs, spec)
    provider_proof = C.decode(C.encode(candidate.proof))
    C.need(Path(args.build_directory) == candidate.build
           and args.expected_native_sha256 == spec["candidate_native"]["sha256"]
           and C.identity(inputs.bind(candidate.build / "build.json"))["sha256"]
           == args.expected_build_sha256,
           "original actual current cold side and complete build SHA")
    root = Path(args.preparation).resolve(strict=True)
    C.need(Path(args.stack_build).resolve(strict=True) == root / "stack-build",
           "only the separately built image16 tools are used for original probes")
    reader = C.local_module("preparation_readback.py",
                            spec["package_inputs"]["preparation_readback.py"], inputs,
                            "generator3908_full_preparation_reader")
    proof = reader.readback(Path(args.repository), Path(args.candidate_context),
                            Path(args.qualifier_package), root, spec, inputs,
                            args.expected_preparation_sha256)
    C.need(proof["actual_preparation_processes"] == 9
           and proof["original11_compiles_claimed"] == proof["original71_processes_claimed"] == 0,
           "separate preparation cannot replace the original tool ledger")
    original = inputs.bind(candidate.build / "build.json", args.expected_build_sha256)
    image = inputs.bind(candidate.build / "heptatorch", spec["candidate_native"])
    C.need(C.decode(original) == built, "return the complete untouched original build")
    candidate.recheck()
    inputs.recheck()
    return {"build": built, "build_raw": original, "image": image,
            "candidate_admission": provider_proof, "preparation_readback": proof,
            "preparation_raw": inputs.bind(root / "preparation.json", args.expected_preparation_sha256)}
