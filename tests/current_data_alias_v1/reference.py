#!/usr/bin/env python3
"""Execute the original three Torch lifecycle observers in a fresh installation."""
import argparse
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from support import FROZEN, OBSERVATIONS_SHA, frozen_inventory, identity, load, need, read, save, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.dont_write_bytecode
         and not sys.flags.optimize and __debug__, "isolated Python3.12 reference")
    need(os.environ.get("ATEN_CPU_CAPABILITY") == "avx2", "explicit AVX2 reference")
    before = frozen_inventory()
    cases = load(FROZEN / "origin/reference/cases.py", "current_alias_original_cases")
    observer = load(FROZEN / "origin/reference/reference.py", "current_alias_original_observer")
    specs = cases.rows()
    need(len(specs) == 3 and cases.digest(specs) ==
         "acc2de5c5ad0ea9e044847fad3e4ce81d001fdb7a0f22f1a8a3fe2f09ffe4abd",
         "exact original cases and input bytes")
    import torch
    torch.set_num_threads(1)
    need(torch.__version__ == "2.15.0+cpu" and torch._C._get_cpu_capability() == "AVX2"
         and torch.get_num_threads() == 1, "fixed actual Torch version, backend and thread count")
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "observations.jsonl").open("x") as stream:
        for spec in specs:
            stream.write(json.dumps(observer.observe(torch, spec), sort_keys=True, allow_nan=False) + "\n")
    observations = read(args.output / "observations.jsonl")
    need(sha(observations) == OBSERVATIONS_SHA
         and observations == read(FROZEN / "evidence/reference14f32/observations.jsonl"),
         "fresh actual observations preserve every original observed byte")
    need(frozen_inventory() == before, "original observer inputs unchanged")
    report = dict(schema="heptatorch.current-data-alias.reference.v1",
        status="PASS_FRESH_FIXED3_REFERENCE_ONLY", pid=os.getpid(), python=sys.executable,
        torch_version=torch.__version__, torch_file=str(Path(torch.__file__).resolve()),
        cpu_capability=torch._C._get_cpu_capability(), threads=torch.get_num_threads(),
        cases=3, cases_sha256=cases.digest(specs), observations=identity(args.output / "observations.jsonl"),
        counts=dict(data_aliases=6, fills=12, releases=9, reference_snapshots=48, reference_fields=672),
        fresh_torch_execution=True, standalone_private_custody_claim=False,
        frozen_sources=before, native_executed=False, full_pytorch_rewrite_complete=False)
    save(args.output / "report.json", report)
    print(json.dumps(dict(status=report["status"], cases=3, observations_sha256=sha(observations)),
                     sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
