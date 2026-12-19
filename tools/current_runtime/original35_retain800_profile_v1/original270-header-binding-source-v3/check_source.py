#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
import importlib.util
_header_path = Path(__file__).resolve().with_name("header_binding.py")
_header_spec = importlib.util.spec_from_file_location("heptatorch_original270_header_binding", _header_path)
binding = importlib.util.module_from_spec(_header_spec)
_header_spec.loader.exec_module(binding)
ap = argparse.ArgumentParser()
ap.add_argument("--repository", type=Path, required=True)
ap.add_argument("--output", type=Path, required=True)
args = ap.parse_args()
_, _, proof = binding.check_source(args.repository)
args.output.parent.mkdir(parents=True, exist_ok=True)
with args.output.open("x") as stream:
    stream.write(json.dumps(proof, indent=2, sort_keys=True) + "\n")
print(json.dumps({key:proof[key] for key in ("schema", "status", "changed_definitions",
                                          "original_source_tag_predicate_unchanged")}))
