#!/usr/bin/env python3
"""Execute the entire original observer-v2 source check on current3125."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapter

def main():
    installed = adapter.install()
    derive = sys.modules["derive"]
    raw = adapter.read(adapter.V2 / "check.py")
    text, proof = derive.apply(raw, [
        ('x.build_report = a.aggregate.parent / "native/build.json"',
         'x.build_report = a.aggregate.parent / "native/build.json"\n        x.aggregate = a.aggregate', 1),
        ('schema="heptatorch.typed2990.ad48.observer-successor-source-check.v2"',
         'schema="heptatorch.current3125.ad48.observer-v2-source-check.v1"', 1),
    ], "complete original visited/work observer controls with explicit actual aggregate")
    installed["proofs"]["complete_original_v2_source_check"] = proof
    installed["effective"]["complete_original_v2_source_check"] = text
    module = adapter.load_module("current3125_original_v2_source_check", text, adapter.HERE / "check.py")
    return module.main()

if __name__ == "__main__":
    main()
