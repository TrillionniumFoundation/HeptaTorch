"""Prepare the original whole-wheel and installed-member inputs; no Torch import."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import types

PREFIX = "continuation/nll252_fixed_reference_only_v1/"
CONTRACT = {
  "path": "continuation/nll252_fixed_reference_only_v1/contract.py",
  "blob_sha": "1a4caa8b38b2f02cf2742941b90f096809d4529e",
  "bytes": 14780,
  "sha256": "5c100dc4e9dc04c020ea0481f4cde9f8b4de5240186a225d37c12e8d0f9855ff"
}

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    repo = Path.cwd().resolve(strict=True)
    path = repo / CONTRACT["path"]
    raw = path.read_bytes()
    if len(raw) != CONTRACT["bytes"] or hashlib.sha256(raw).hexdigest() != CONTRACT["sha256"]:
        raise ValueError("complete fixed reference contract")
    K = types.ModuleType("nll252_preparation_contract")
    K.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), K.__dict__)
    K.complete(path, {key: CONTRACT[key] for key in ("blob_sha", "bytes", "sha256")})
    K.need(__debug__ and sys.flags.dont_write_bytecode
           and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
           "actual unchanged CPython3.12 preparation with assertions")
    K.need(Path(__file__).resolve(strict=True) == repo / PREFIX / "prepare.py",
           "exact reference-only preparation script")
    K.need(not os.environ.get("ATEN_CPU_CAPABILITY")
           and not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
           "no CPU override or Torch import before preparation")
    before = K.source_set(repo)
    out = args.output
    K.need(out.is_absolute() and out.resolve() == out and out.is_dir(),
           "existing fresh supervised preparation output")
    C = K.load_source(repo, "tests/pinned_reference_custody.py", "pinned_reference_custody")
    K.need(dict(os.environ) == C.BASE_ENVIRONMENT, "unchanged clean preparation environment")
    name = "pinned_reference_custody"
    K.need(name not in sys.modules, "no preexisting substitute custodian import")
    sys.modules[name] = C
    try:
        W = K.load_source(repo, "tests/prepare_independent_reference_wheel.py",
                          "nll252_original_independent_wheel_preparation")
    finally:
        del sys.modules[name]
    W.materialize(repo)
    proof = C.prepare_installed(repo)
    K.need(proof["installed_members"] == 12567 and proof["installed_bytes"] == 751277549
           and proof["Torch_executed"] is False and proof["native_executed"] is False,
           "unchanged complete original installation preparation")
    K.need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
           "preparation never imports Torch")
    records = {}
    for relative in ("build/pytorch-install.json", "build/pytorch-reference-support-install.json",
                     "build/pytorch-reference-wheel.whl"):
        _, records[relative] = K.complete(repo / relative)
    K.need(records["build/pytorch-reference-wheel.whl"]["bytes"] == C.WHEEL_BYTES
           and records["build/pytorch-reference-wheel.whl"]["sha256"] == C.WHEEL_SHA256
           and (repo / C.WHEEL_ARCHIVE_PATH).stat().st_nlink == 1,
           "exact original official wheel bytes under an independent ordinary inode")
    K.need(K.source_set(repo) == before, "all complete fixed source files unchanged")
    value = dict(schema="heptatorch.nll252.reference-only.installed-preparation.v1",
                 status="PREPARED_COMPLETE_ORIGINAL_INSTALLATION_INPUTS_ONLY",
                 actual_process=C.actual_process(__file__), actual_python=sys.executable,
                 original_prepare_installed=proof, complete_original_installation_inputs=records,
                 complete_source_inputs=before, ATEN_CPU_CAPABILITY_override=False,
                 Torch_imported=False, native_qualification=False, NLL252_numerical_qualification=False)
    fact = K.save_json(out / "PREPARATION.json", value)
    print(json.dumps(dict(status=value["status"], report_sha256=fact["sha256"],
                          installed_members=12567, installed_bytes=751277549,
                          native_qualification=False), sort_keys=True), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
