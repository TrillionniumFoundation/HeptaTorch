#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
import binding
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
