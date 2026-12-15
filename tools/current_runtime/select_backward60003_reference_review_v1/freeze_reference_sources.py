#!/usr/bin/env python3
"""Write acyclic whole-source contracts for the prepared reference and CI entry."""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE / "package/repository"
PACKAGE = "tests/rankn_select_backward60003_v2_reference"
CI = "tools/ci/select_backward60003_reference_v1"


def fact(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    return fact(path.read_bytes())


def main():
    original = HERE.parent / "native_narrow60002_reference_actual_v1/recovered-v1/payload/frozen-sources"
    template = json.loads((original / "tests/rankn_narrow_copy60002_v1/reference-source-lock.json").read_text())
    ref_path = ROOT / PACKAGE / "reference-source-lock.json"
    previous_ref_sha = fact(ref_path.read_bytes())["sha256"] if ref_path.exists() else "REFERENCE_LOCK_PIN"
    local = {}
    for path in sorted((ROOT / PACKAGE).iterdir()):
        if path.is_file() and path.name != "reference-source-lock.json":
            full = fact(path.read_bytes())
            local[path.name] = {key: full[key] for key in ("bytes", "sha256")}
    assert len(local) == 11
    for relative, wanted in template["repository"].items():
        observed = fact((ROOT / relative).read_bytes())
        assert all(observed[key] == value for key, value in wanted.items())
    reference_lock = dict(schema="heptatorch.select-backward60003.reference-sources.v1",
        package_path=PACKAGE, local=local, repository=template["repository"],
        actual_Torch_reference=None, actual_strict_comparison=None,
        exact_population_sha256="c1ddb519623ab073d01c3b41fb5c8f26de3175312b50c204a0b1baa7963446fa",
        operator="aten.select_backward.default", native_execution=False,
        scope="New official public tensor observations and pure comparison with exact original standalone v2 production records.")
    ref_pin = write(ref_path, reference_lock)
    verify = ROOT / CI / "verify.py"
    body = verify.read_text()
    body = re.sub(r'REFERENCE_LOCK = "[A-Za-z0-9_]+"', 'REFERENCE_LOCK = "' + ref_pin["sha256"] + '"', body)
    support_sha = fact((ROOT / PACKAGE / "support.py").read_bytes())["sha256"]
    body = re.sub(r'SUPPORT = "[A-Za-z0-9_]+"', 'SUPPORT = "' + support_sha + '"', body)
    verify.write_text(body)
    verify_pin = fact(verify.read_bytes())
    ci_path = ROOT / CI / "source-lock.json"
    previous_ci_sha = fact(ci_path.read_bytes())["sha256"] if ci_path.exists() else "CI_LOCK_PIN"
    files = {}
    for path in sorted(ROOT.rglob("*")):
        if path.is_file():
            rel = str(path.relative_to(ROOT))
            if rel not in (CI + "/source-lock.json", ".github/workflows/select-backward60003-reference.yml"):
                files[rel] = fact(path.read_bytes())
    contract = dict(schema="heptatorch.select60003.reference-ci-sources.v1",
        template_head="72224c58193bfc350f70bbee1e6922d6da620bcd", template_run_id="49572840056",
        reference_source_lock=ref_pin["sha256"], files=files,
        native_execution=False, actual_reference=None, actual_comparison=None,
        fixed_production_source=dict(bytes=7221013,
            sha256="2c79be5f8addb18d347d1ae7a31d7692302db653f0904ce98d8869e76e471d9a",
            git_blob_sha1="38a7e59f7a75c5156671cbfaf83975263ad55078"),
        counts=dict(recipes=72, release_orders=2, lifecycles=144, planned_snapshots=1152,
            planned_fields=19584, shared_public_error_observations=1128,
            rank65_domain_observations=144, public_argument_observations=1272,
            staged_reference_files=18, retained_original_files=2598,
            private_immutable_wheel_members=12567, reference_process_timeout_seconds=900),
        scope="New official Torch capture through the allowed branch/path push or manual entry, plus pure exact17/numeric/public-error comparison; restored original HIA/ELF files are data and are never executed.",
        contract_population="Every code/data dependency and all original-data carriers are pinned; contract and triggered workflow are separately observed and rechecked before/after.")
    ci_pin = write(ci_path, contract)
    workflow = ROOT / ".github/workflows/select-backward60003-reference.yml"
    body = workflow.read_text().replace(previous_ref_sha, ref_pin["sha256"]).replace("REFERENCE_LOCK_PIN", ref_pin["sha256"])
    body = body.replace(previous_ci_sha, ci_pin["sha256"]).replace("CI_LOCK_PIN", ci_pin["sha256"])
    body = body.replace("VERIFY_BYTES_PIN", str(verify_pin["bytes"])).replace("VERIFY_SHA_PIN", verify_pin["sha256"])
    body = re.sub(r'assert len\(b\)==\d+ and hashlib\.sha256\(b\)\.hexdigest\(\)=="[0-9a-f]{64}"',
                  f'assert len(b)=={verify_pin["bytes"]} and hashlib.sha256(b).hexdigest()=="{verify_pin["sha256"]}"', body)
    carrier_pin = fact((ROOT / CI / "production-carriers.json").read_bytes())
    body = re.sub(r'--carrier-lock-sha256 [A-Za-z0-9_]+', '--carrier-lock-sha256 ' + carrier_pin["sha256"], body)
    assert not re.search(r'[A-Z_]+_PIN', body)
    workflow.write_text(body)
    result = dict(schema="heptatorch.select60003.prepared-reference-contracts.v1",
        status="PREPARED_NOT_EXECUTED", reference_source_lock=ref_pin, ci_source_lock=ci_pin,
        verifier=verify_pin, workflow=fact(workflow.read_bytes()), carrier_lock=carrier_pin,
        exact_ci_files=len(files), staged_reference_files=len(local) + len(template["repository"]) + 1,
        native_executed=False, Torch_executed=False, actual_official_reference=None,
        actual_strict_comparison=None)
    write(HERE / "evidence/prepared-contract-pins.json", result)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
